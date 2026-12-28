"""t-нормы и t-конормы."""

from __future__ import annotations


def t_min(a: float, b: float) -> float:
    return min(a, b)


def t_prod(a: float, b: float) -> float:
    return a * b


def s_max(a: float, b: float) -> float:
    return max(a, b)


def s_prob(a: float, b: float) -> float:
    return a + b - a * b


PAIRS = {
    "min_max": (t_min, s_max, "минимум / максимум"),
    "prod_sum": (t_prod, s_prob, "алгебраическое произведение / вероятностная сумма"),
}


def resolve_pair(name: str):
    key = name.strip().lower()
    aliases = {
        "min_max": "min_max",
        "minmax": "min_max",
        "min/max": "min_max",
        "1": "min_max",
        "prod_sum": "prod_sum",
        "prodsum": "prod_sum",
        "product": "prod_sum",
        "2": "prod_sum",
    }
    if key not in aliases:
        raise ValueError(
            "Неизвестная пара операций. Допустимо: min_max или prod_sum."
        )
    return PAIRS[aliases[key]]
