"""Аксиомы варианта 3.

В таблице задания базовые символы — ¬ и ∨, но сами аксиомы записаны
с символом ⊃. Поэтому импликация понимается как сокращение:

    A ⊃ B  :=  ¬A ∨ B.

Седьмая строка таблицы выглядит так:

    ¬p ∨ p = ¬p ⊃ p ⊃ p

Символ '=' не принадлежит языку варианта 3, поэтому левая часть
¬p ∨ p считается собственно аксиомой (закон исключённого третьего),
а правая часть — пояснением. Заметим, что по определению импликации

    p ⊃ p  ≡  ¬p ∨ p,

то есть исключённое третье совпадает с тождественной импликацией.
Запись ¬p ⊃ p ⊃ p при правоассоциативности означает ¬p ⊃ (p ⊃ p)
и является уже другой формулой; в систему она не включается.
"""

from __future__ import annotations

from .ast_nodes import Node, Not, Or, Var, implication
from .parser import parse_formula


# Исходные записи аксиом ровно в том виде, как они заданы для варианта 3.
AXIOM_SOURCES: list[tuple[str, str]] = [
    ("A1", "p ⊃ p ∨ q"),
    ("A2", "p ∨ p ⊃ p"),
    ("A3", "p ∨ (q ∨ r) ⊃ q ∨ (p ∨ r)"),
    ("A4", "(q ⊃ s) ⊃ (p ∨ q ⊃ p ∨ s)"),
    ("A5", "¬¬p ⊃ p"),
    ("A6", "(¬q ⊃ ¬p) ⊃ (p ⊃ q)"),
    ("A7", "¬p ∨ p"),
]


def _build_axioms() -> list[tuple[str, str, Node]]:
    built: list[tuple[str, str, Node]] = []
    for name, source in AXIOM_SOURCES:
        built.append((name, source, parse_formula(source)))
    return built


AXIOMS: list[tuple[str, str, Node]] = _build_axioms()


def axiom_by_formula(formula: Node) -> tuple[str, str, Node] | None:
    for item in AXIOMS:
        if item[2] == formula:
            return item
    return None


# Явные деревья для самопроверки раскрытия импликации.
def axiom_trees_expanded() -> dict[str, Node]:
    p, q, r, s = Var("p"), Var("q"), Var("r"), Var("s")
    return {
        "A1": implication(p, Or(p, q)),
        "A2": implication(Or(p, p), p),
        "A3": implication(Or(p, Or(q, r)), Or(q, Or(p, r))),
        "A4": implication(implication(q, s), implication(Or(p, q), Or(p, s))),
        "A5": implication(Not(Not(p)), p),
        "A6": implication(implication(Not(q), Not(p)), implication(p, q)),
        "A7": Or(Not(p), p),
    }
