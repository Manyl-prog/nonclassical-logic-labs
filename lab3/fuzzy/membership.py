"""Функции принадлежности и проверка их параметров."""

from __future__ import annotations

import math
from dataclasses import dataclass


class MembershipError(ValueError):
    """Некорректные параметры или значение функции принадлежности."""


def _check_unit_interval(value: float, context: str) -> float:
    if not math.isfinite(value):
        raise MembershipError(f"{context}: получено нечисловое значение {value!r}.")
    # Из-за погрешности double допускаем крошечный выход за границы и зажимаем.
    if value < -1e-12 or value > 1 + 1e-12:
        raise MembershipError(
            f"{context}: степень принадлежности {value} вышла из диапазона [0; 1]."
        )
    return min(1.0, max(0.0, value))


@dataclass(frozen=True)
class Sigmoid:
    a: float
    c: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.a) or not math.isfinite(self.c):
            raise MembershipError("Сигмоида: параметры a и c должны быть конечными числами.")
        if self.a == 0:
            raise MembershipError("Сигмоида: параметр a не должен быть равен нулю.")

    def __call__(self, x: float) -> float:
        # Защита от переполнения exp.
        z = -self.a * (x - self.c)
        if z >= 700:
            value = 0.0
        elif z <= -700:
            value = 1.0
        else:
            value = 1.0 / (1.0 + math.exp(z))
        return _check_unit_interval(value, "Сигмоида")

    def describe(self) -> str:
        return f"sigmoid(a={self.a}, c={self.c})"


@dataclass(frozen=True)
class Gaussian:
    c: float
    sigma: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.c) or not math.isfinite(self.sigma):
            raise MembershipError("Гауссиана: параметры c и sigma должны быть конечными числами.")
        if self.sigma <= 0:
            raise MembershipError("Гауссиана: параметр sigma должен быть положительным.")

    def __call__(self, x: float) -> float:
        value = math.exp(-((x - self.c) ** 2) / (2.0 * self.sigma ** 2))
        return _check_unit_interval(value, "Гауссиана")

    def describe(self) -> str:
        return f"gaussian(c={self.c}, sigma={self.sigma})"


@dataclass(frozen=True)
class Bell:
    a: float
    b: float
    c: float

    def __post_init__(self) -> None:
        if not all(math.isfinite(v) for v in (self.a, self.b, self.c)):
            raise MembershipError("Bell: параметры a, b, c должны быть конечными числами.")
        if self.a == 0:
            raise MembershipError("Bell: параметр ширины a не должен быть равен нулю.")
        if self.b <= 0:
            raise MembershipError("Bell: параметр крутизны b должен быть положительным.")

    def __call__(self, x: float) -> float:
        ratio = abs((x - self.c) / self.a)
        value = 1.0 / (1.0 + ratio ** (2.0 * self.b))
        return _check_unit_interval(value, "Bell")

    def describe(self) -> str:
        return f"bell(a={self.a}, b={self.b}, c={self.c})"


def build_membership(spec: dict):
    kind = str(spec.get("type", "")).strip().lower()
    if kind in {"sigmoid", "sigmoidal", "сигмоидальная"}:
        return Sigmoid(a=float(spec["a"]), c=float(spec["c"]))
    if kind in {"gaussian", "gauss", "гауссова"}:
        sigma = spec.get("sigma", spec.get("s"))
        return Gaussian(c=float(spec["c"]), sigma=float(sigma))
    if kind in {"bell", "gbell", "generalized_bell", "generalized bell"}:
        return Bell(a=float(spec["a"]), b=float(spec["b"]), c=float(spec["c"]))
    raise MembershipError(f"Неизвестный тип функции принадлежности: {spec.get('type')!r}")
