"""АСД формул с полным набором связок: ¬, ∧, ∨, →."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union


class Node:
    def vars(self) -> set[str]:
        raise NotImplementedError

    def pretty(self) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class Var(Node):
    name: str

    def vars(self) -> set[str]:
        return {self.name}

    def pretty(self) -> str:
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


@dataclass(frozen=True)
class And(Node):
    left: Node
    right: Node

    def vars(self) -> set[str]:
        return self.left.vars() | self.right.vars()

    def pretty(self) -> str:
        return f"({self.left.pretty()} ∧ {self.right.pretty()})"


@dataclass(frozen=True)
class Or(Node):
    left: Node
    right: Node

    def vars(self) -> set[str]:
        return self.left.vars() | self.right.vars()

    def pretty(self) -> str:
        return f"({self.left.pretty()} ∨ {self.right.pretty()})"


@dataclass(frozen=True)
class Imp(Node):
    left: Node
    right: Node

    def vars(self) -> set[str]:
        return self.left.vars() | self.right.vars()

    def pretty(self) -> str:
        return f"({self.left.pretty()} → {self.right.pretty()})"


Formula = Union[Var, Not, And, Or, Imp]
