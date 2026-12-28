"""Фаззификация, активация правил Сугено и две схемы дефаззификации."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

from .membership import build_membership
from .ops import resolve_pair


class InputError(ValueError):
    """Некорректные входные данные инцидента или конфигурации."""


UNIVERSE = {
    "impact": (0.0, 100.0),
    "urgency": (0.0, 10.0),
}


@dataclass
class RuleActivation:
    rule_id: str
    text: str
    consequent: float
    alpha: float
    details: list[str] = field(default_factory=list)
    wa_contribution: float = 0.0
    rms_contribution: float = 0.0


@dataclass
class IncidentResult:
    incident_id: str
    impact: float
    urgency: float
    memberships: dict[str, dict[str, float]]
    rules: list[RuleActivation]
    alpha_sum: float
    wa_weighted_sum: float
    rms_weighted_sum: float
    priority_wa: float
    priority_rms: float
    order_index: int


class SugenoModel:
    def __init__(self, config: dict):
        self.config = config
        self.tnorm, self.tconorm, self.ops_title = resolve_pair(
            str(config.get("tnorm", "min_max"))
        )
        self.terms = {"impact": {}, "urgency": {}}
        membership_cfg = config["membership"]
        for variable in ("impact", "urgency"):
            for term, spec in membership_cfg[variable].items():
                self.terms[variable][term.lower()] = build_membership(spec)
        self.rules = config["rules"]
        if not self.rules:
            raise InputError("В конфигурации нет ни одного правила.")

    def fuzzify(self, impact: float, urgency: float) -> dict[str, dict[str, float]]:
        return {
            "impact": {term: fn(impact) for term, fn in self.terms["impact"].items()},
            "urgency": {term: fn(urgency) for term, fn in self.terms["urgency"].items()},
        }

    def _eval_condition(self, condition: dict, mu: dict[str, dict[str, float]]) -> tuple[float, list[str]]:
        if "var" in condition:
            variable = condition["var"].lower()
            term = condition["term"].lower()
            value = mu[variable][term]
            detail = f"{variable}.{term} = {value:.6f}"
            return value, [detail]
        op = condition["op"].lower()
        left_val, left_details = self._eval_condition(condition["left"], mu)
        right_val, right_details = self._eval_condition(condition["right"], mu)
        if op == "and":
            value = self.tnorm(left_val, right_val)
            op_name = "AND"
        elif op == "or":
            value = self.tconorm(left_val, right_val)
            op_name = "OR"
        else:
            raise InputError(f"Неизвестная связка в правиле: {op}")
        details = left_details + right_details
        details.append(
            f"{op_name}({left_val:.6f}, {right_val:.6f}) = {value:.6f}"
        )
        return value, details

    def infer(self, incident_id: str, impact: float, urgency: float, order_index: int) -> IncidentResult:
        mu = self.fuzzify(impact, urgency)
        activations: list[RuleActivation] = []
        for rule in self.rules:
            alpha, details = self._eval_condition(rule["if"], mu)
            activations.append(
                RuleActivation(
                    rule_id=rule["id"],
                    text=rule.get("text", rule["id"]),
                    consequent=float(rule["then"]),
                    alpha=alpha,
                    details=details,
                )
            )
        alpha_sum = sum(item.alpha for item in activations)
        if alpha_sum <= 0:
            raise InputError(
                f"Инцидент {incident_id}: сумма степеней активации равна нулю, приоритет не определён."
            )
        wa_weighted_sum = sum(item.alpha * item.consequent for item in activations)
        rms_weighted_sum = sum(item.alpha * (item.consequent ** 2) for item in activations)
        priority_wa = wa_weighted_sum / alpha_sum
        priority_rms = math.sqrt(rms_weighted_sum / alpha_sum)
        for item in activations:
            item.wa_contribution = (item.alpha * item.consequent) / alpha_sum
            item.rms_contribution = (item.alpha * (item.consequent ** 2)) / alpha_sum
        return IncidentResult(
            incident_id=incident_id,
            impact=impact,
            urgency=urgency,
            memberships=mu,
            rules=activations,
            alpha_sum=alpha_sum,
            wa_weighted_sum=wa_weighted_sum,
            rms_weighted_sum=rms_weighted_sum,
            priority_wa=priority_wa,
            priority_rms=priority_rms,
            order_index=order_index,
        )


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise InputError(f"Файл не найден: {path}") from exc
    except json.JSONDecodeError as exc:
        raise InputError(f"Некорректный JSON в файле {path}: {exc}") from exc


def load_model(path: Path) -> SugenoModel:
    return SugenoModel(load_json(path))


def _as_finite_number(value, field_name: str, incident_label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(
            f"{incident_label}: поле {field_name} должно быть числом, получено {value!r}."
        )
    number = float(value)
    if not math.isfinite(number):
        raise InputError(
            f"{incident_label}: поле {field_name} содержит недопустимое число {value!r}."
        )
    return number


def parse_incidents(payload: dict) -> list[dict]:
    if not isinstance(payload, dict) or "incidents" not in payload:
        raise InputError("Во входном JSON должен быть массив incidents.")
    incidents = payload["incidents"]
    if not isinstance(incidents, list) or not incidents:
        raise InputError("Массив incidents должен быть непустым списком.")
    seen: set[str] = set()
    parsed = []
    for index, item in enumerate(incidents, start=1):
        label = f"Инцидент #{index}"
        if not isinstance(item, dict):
            raise InputError(f"{label}: ожидался объект JSON.")
        for field_name in ("id", "impact", "urgency"):
            if field_name not in item:
                raise InputError(f"{label}: отсутствует обязательное поле {field_name}.")
        incident_id = item["id"]
        if not isinstance(incident_id, str) or not incident_id.strip():
            raise InputError(f"{label}: поле id должно быть непустой строкой.")
        if incident_id in seen:
            raise InputError(f"Повторяющийся идентификатор инцидента: {incident_id}.")
        seen.add(incident_id)
        impact = _as_finite_number(item["impact"], "impact", incident_id)
        urgency = _as_finite_number(item["urgency"], "urgency", incident_id)
        lo, hi = UNIVERSE["impact"]
        if not (lo <= impact <= hi):
            raise InputError(
                f"{incident_id}: impact={impact} вне универсума [{lo}; {hi}]."
            )
        lo, hi = UNIVERSE["urgency"]
        if not (lo <= urgency <= hi):
            raise InputError(
                f"{incident_id}: urgency={urgency} вне универсума [{lo}; {hi}]."
            )
        parsed.append(
            {
                "id": incident_id,
                "impact": impact,
                "urgency": urgency,
                "order_index": index,
            }
        )
    return parsed
