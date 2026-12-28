"""Текстовый вывод результатов."""

from __future__ import annotations

from .engine import IncidentResult, SugenoModel


def fmt(value: float) -> str:
    return f"{value:.3f}"


def render_incident(result: IncidentResult, model: SugenoModel) -> str:
    lines = [
        f"Инцидент: {result.incident_id}",
        f"Impact = {fmt(result.impact)}",
        f"Urgency = {fmt(result.urgency)}",
        f"Операции: {model.ops_title}",
        "",
        "Фаззификация:",
        f"Impact.Low     = {fmt(result.memberships['impact']['low'])}",
        f"Impact.Medium  = {fmt(result.memberships['impact']['medium'])}",
        f"Impact.High    = {fmt(result.memberships['impact']['high'])}",
        f"Urgency.Low    = {fmt(result.memberships['urgency']['low'])}",
        f"Urgency.Medium = {fmt(result.memberships['urgency']['medium'])}",
        f"Urgency.High   = {fmt(result.memberships['urgency']['high'])}",
        "",
        "Правила:",
    ]
    for rule in result.rules:
        status = "активировано" if rule.alpha > 0 else "не активировано"
        lines.append(f"{rule.rule_id}: {rule.text}")
        lines.append(f"THEN Priority={fmt(rule.consequent)}")
        for detail in rule.details:
            lines.append(f"  {detail}")
        lines.append(f"Активация: {fmt(rule.alpha)} ({status})")
        lines.append(f"Вклад (WA): {fmt(rule.wa_contribution)}")
        lines.append(f"Вклад (RMS): {fmt(rule.rms_contribution)}")
        lines.append("")
    lines.extend(
        [
            "Итоговый расчёт:",
            f"Сумма степеней активации = {fmt(result.alpha_sum)}",
            f"Сумма взвешенных заключений (WA) = {fmt(result.wa_weighted_sum)}",
            f"Сумма взвешенных квадратов заключений (RMS) = {fmt(result.rms_weighted_sum)}",
            f"Priority (WA) = {fmt(result.priority_wa)}",
            f"Priority (RMS) = {fmt(result.priority_rms)}",
        ]
    )
    return "\n".join(lines)


def render_table(results: list[IncidentResult], key: str = "priority_wa") -> str:
    ordered = sorted(
        results,
        key=lambda item: (-getattr(item, key), item.order_index),
    )
    lines = [
        "ID      Impact  Urgency  Priority_WA  Priority_RMS",
        "------  ------  -------  -----------  ------------",
    ]
    for item in ordered:
        lines.append(
            f"{item.incident_id:<6}  {fmt(item.impact):>6}  {fmt(item.urgency):>7}  "
            f"{fmt(item.priority_wa):>11}  {fmt(item.priority_rms):>12}"
        )
    lines.append("")
    lines.append(
        "Сортировка выполнена по убыванию выбранного приоритета; "
        "при равенстве сохраняется порядок поступления."
    )
    return "\n".join(lines)
