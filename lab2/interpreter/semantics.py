"""Семантика классической логики, сильной логики Клини K3 и логики Лукасевича L3.

Значения хранятся как целые 0, 1, 2, что соответствует 0, 1/2, 1.
Выделенное значение во всех трёх системах — только 1 (внутренний код 2).
Именно поэтому формула может быть невыполнимой (нигде не равна 1)
и при этом не быть тождественно ложной (где-то равна 1/2).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Callable, Iterable

from .ast_nodes import And, Imp, Node, Not, Or, Var


FALSE = 0
HALF = 1
TRUE = 2

VALUE_LABELS = {FALSE: "0", HALF: "1/2", TRUE: "1"}


def format_value(value: int) -> str:
    return VALUE_LABELS[value]


def parse_value(text: str) -> int:
    raw = text.strip().replace(",", ".")
    mapping = {
        "0": FALSE,
        "1/2": HALF,
        "0.5": HALF,
        "1": TRUE,
        "и": TRUE,
        "л": FALSE,
    }
    if raw not in mapping:
        raise ValueError(f"Недопустимое истинностное значение: {text!r}")
    return mapping[raw]


@dataclass(frozen=True)
class LogicSystem:
    name: str
    title: str
    values: tuple[int, ...]
    implication: Callable[[int, int], int]

    def neg(self, a: int) -> int:
        return TRUE - a

    def conj(self, a: int, b: int) -> int:
        return min(a, b)

    def disj(self, a: int, b: int) -> int:
        return max(a, b)


def classical_impl(a: int, b: int) -> int:
    # На множестве {0, 1} совпадает и с max(1-a, b), и с min(1, 1-a+b).
    return TRUE if (a == FALSE or b == TRUE) else FALSE


def k3_impl(a: int, b: int) -> int:
    return max(TRUE - a, b)


def l3_impl(a: int, b: int) -> int:
    return min(TRUE, TRUE - a + b)


SYSTEMS: dict[str, LogicSystem] = {
    "classical": LogicSystem(
        name="classical",
        title="Классическая двузначная логика",
        values=(FALSE, TRUE),
        implication=classical_impl,
    ),
    "k3": LogicSystem(
        name="k3",
        title="Сильная трёхзначная логика Клини (K3)",
        values=(FALSE, HALF, TRUE),
        implication=k3_impl,
    ),
    "l3": LogicSystem(
        name="l3",
        title="Трёхзначная логика Лукасевича (L3)",
        values=(FALSE, HALF, TRUE),
        implication=l3_impl,
    ),
}


def evaluate(formula: Node, assignment: dict[str, int], system: LogicSystem) -> int:
    if isinstance(formula, Var):
        if formula.name not in assignment:
            raise KeyError(f"Нет оценки для переменной {formula.name}")
        value = assignment[formula.name]
        if value not in system.values:
            raise ValueError(
                f"Значение {format_value(value)} недопустимо в системе {system.title}"
            )
        return value
    if isinstance(formula, Not):
        return system.neg(evaluate(formula.arg, assignment, system))
    if isinstance(formula, And):
        return system.conj(
            evaluate(formula.left, assignment, system),
            evaluate(formula.right, assignment, system),
        )
    if isinstance(formula, Or):
        return system.disj(
            evaluate(formula.left, assignment, system),
            evaluate(formula.right, assignment, system),
        )
    if isinstance(formula, Imp):
        return system.implication(
            evaluate(formula.left, assignment, system),
            evaluate(formula.right, assignment, system),
        )
    raise TypeError(f"Неизвестный узел: {type(formula)!r}")


def all_variables(formulas: Iterable[Node]) -> list[str]:
    names: set[str] = set()
    for formula in formulas:
        names |= formula.vars()
    return sorted(names)


def all_interpretations(variables: list[str], system: LogicSystem) -> list[dict[str, int]]:
    if not variables:
        return [{}]
    rows = []
    for combo in product(system.values, repeat=len(variables)):
        rows.append(dict(zip(variables, combo)))
    return rows


@dataclass
class TruthTable:
    system: LogicSystem
    variables: list[str]
    rows: list[tuple[dict[str, int], int]]

    def values(self) -> list[int]:
        return [value for _assignment, value in self.rows]


def build_truth_table(formula: Node, system: LogicSystem) -> TruthTable:
    variables = sorted(formula.vars())
    rows = []
    for assignment in all_interpretations(variables, system):
        rows.append((assignment, evaluate(formula, assignment, system)))
    return TruthTable(system=system, variables=variables, rows=rows)


@dataclass
class SemanticReport:
    system: LogicSystem
    table: TruthTable
    valid: bool
    satisfiable: bool
    unsatisfiable: bool
    identically_false: bool
    counterexamples: list[dict[str, int]]
    models: list[dict[str, int]]


def analyze_formula(formula: Node, system: LogicSystem) -> SemanticReport:
    table = build_truth_table(formula, system)
    values = table.values()
    models = [assignment for assignment, value in table.rows if value == TRUE]
    counterexamples = [assignment for assignment, value in table.rows if value != TRUE]
    valid = all(value == TRUE for value in values)
    satisfiable = any(value == TRUE for value in values)
    identically_false = all(value == FALSE for value in values)
    return SemanticReport(
        system=system,
        table=table,
        valid=valid,
        satisfiable=satisfiable,
        unsatisfiable=not satisfiable,
        identically_false=identically_false,
        counterexamples=counterexamples,
        models=models,
    )


@dataclass
class EntailmentReport:
    system: LogicSystem
    holds: bool
    premises_jointly_satisfiable: bool
    counterexample: dict[str, int] | None
    satisfying_premise_rows: int
    message: str


def check_entailment(
    premises: list[Node], conclusion: Node, system: LogicSystem
) -> EntailmentReport:
    variables = all_variables([*premises, conclusion])
    satisfying = 0
    counterexample = None
    for assignment in all_interpretations(variables, system):
        premises_true = all(evaluate(p, assignment, system) == TRUE for p in premises)
        if not premises_true:
            continue
        satisfying += 1
        if evaluate(conclusion, assignment, system) != TRUE:
            counterexample = assignment
            break
    if satisfying == 0:
        # Лекция 2, слайд 12: модель набора Γ — оценка, где каждая формула из Γ равна 1.
        # Если таких оценок нет, контрпримера к следованию тоже нет: Γ ⊨ B выполняется вакуумно.
        # Задание отдельно требует сообщить о совместной невыполнимости посылок.
        return EntailmentReport(
            system=system,
            holds=True,
            premises_jointly_satisfiable=False,
            counterexample=None,
            satisfying_premise_rows=0,
            message=(
                "Ни одна интерпретация не делает все посылки равными 1. "
                "Совместная выполнимость посылок отсутствует. "
                "Контрпримера к следованию нет, поэтому отношение "
                "логического следования выполняется вакуумно."
            ),
        )
    if counterexample is not None:
        return EntailmentReport(
            system=system,
            holds=False,
            premises_jointly_satisfiable=True,
            counterexample=counterexample,
            satisfying_premise_rows=satisfying,
            message="Логическое следование не выполняется: найден контрпример.",
        )
    return EntailmentReport(
        system=system,
        holds=True,
        premises_jointly_satisfiable=True,
        counterexample=None,
        satisfying_premise_rows=satisfying,
        message="Логическое следование выполняется: контрпримера нет.",
    )
