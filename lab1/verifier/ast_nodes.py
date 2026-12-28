"""Абстрактное синтаксическое дерево формул варианта 3.

Базовые связки языка: отрицание ¬ и дизъюнкция ∨.
Импликация не является базовой и сразу раскрывается по определению

    A ⊃ B  :=  ¬A ∨ B.

Поэтому внутреннее представление любой формулы строится только
из переменных, узлов Not и узлов Or.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Union


class Node:
    """Базовый узел АСД."""

    def vars(self) -> set[str]:
        raise NotImplementedError

    def pretty(self) -> str:
        raise NotImplementedError

    def canonical(self) -> str:
        """Полностью скобочная запись, удобная для сравнения и журнала."""
        raise NotImplementedError


@dataclass(frozen=True)
class Var(Node):
    name: str

    def vars(self) -> set[str]:
        return {self.name}

    def pretty(self) -> str:
        return self.name

    def canonical(self) -> str:
        return self.name


@dataclass(frozen=True)
class Not(Node):
    arg: Node

    def vars(self) -> set[str]:
        return self.arg.vars()

    def pretty(self) -> str:
        inner = self.arg.pretty()
        if isinstance(self.arg, (Var, Not)):
            return f"¬{inner}"
        return f"¬({inner})"

    def canonical(self) -> str:
        return f"(¬{self.arg.canonical()})"


@dataclass(frozen=True)
class Or(Node):
    left: Node
    right: Node

    def vars(self) -> set[str]:
        return self.left.vars() | self.right.vars()

    def pretty(self) -> str:
        return f"({self.left.pretty()} ∨ {self.right.pretty()})"

    def canonical(self) -> str:
        return f"({self.left.canonical()} ∨ {self.right.canonical()})"


Formula = Union[Var, Not, Or]


def substitute(formula: Node, variable: str, replacement: Node) -> Node:
    """Подставить формулу replacement вместо всех вхождений variable."""
    if isinstance(formula, Var):
        return replacement if formula.name == variable else formula
    if isinstance(formula, Not):
        return Not(substitute(formula.arg, variable, replacement))
    if isinstance(formula, Or):
        return Or(
            substitute(formula.left, variable, replacement),
            substitute(formula.right, variable, replacement),
        )
    raise TypeError(f"Неизвестный узел АСД: {type(formula)!r}")


def implication(antecedent: Node, consequent: Node) -> Or:
    """Раскрыть импликацию A ⊃ B как ¬A ∨ B."""
    return Or(Not(antecedent), consequent)


def as_implication(formula: Node) -> tuple[Node, Node] | None:
    """Если формула имеет вид ¬A ∨ B, вернуть пару (A, B)."""
    if isinstance(formula, Or) and isinstance(formula.left, Not):
        return formula.left.arg, formula.right
    return None


def iter_subformulas(formula: Node) -> Iterable[Node]:
    yield formula
    if isinstance(formula, Not):
        yield from iter_subformulas(formula.arg)
    elif isinstance(formula, Or):
        yield from iter_subformulas(formula.left)
        yield from iter_subformulas(formula.right)
