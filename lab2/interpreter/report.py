"""Печать таблиц истинности и отчётов."""

from __future__ import annotations

from .ast_nodes import Node
from .semantics import (
    EntailmentReport,
    SemanticReport,
    TruthTable,
    format_value,
)


def format_assignment(assignment: dict[str, int]) -> str:
    if not assignment:
        return "(нет переменных)"
    return ", ".join(f"{name}={format_value(value)}" for name, value in assignment.items())


def render_truth_table(formula: Node, table: TruthTable) -> str:
    headers = [*table.variables, formula.pretty()]
    lines = [
        f"Система: {table.system.title}",
        f"Формула: {formula.pretty()}",
        f"Число интерпретаций: {len(table.rows)}",
        " | ".join(headers),
        "-+-".join("-" * max(3, len(h)) for h in headers),
    ]
    for assignment, value in table.rows:
        cells = [format_value(assignment[name]) for name in table.variables]
        cells.append(format_value(value))
        lines.append(" | ".join(cells))
    return "\n".join(lines)


def render_semantic_report(formula: Node, report: SemanticReport) -> str:
    lines = [
        render_truth_table(formula, report.table),
        "",
        f"Общезначима: {'да' if report.valid else 'нет'}",
        f"Выполнима (есть значение 1): {'да' if report.satisfiable else 'нет'}",
        f"Невыполнима (нет значения 1): {'да' if report.unsatisfiable else 'нет'}",
        f"Тождественно ложна (всюду 0): {'да' if report.identically_false else 'нет'}",
    ]
    if report.valid:
        lines.append("Контрпримеров к общезначимости нет.")
    else:
        lines.append("Контрпримеры к общезначимости (формула не равна 1):")
        for assignment in report.counterexamples[:12]:
            value = next(v for a, v in report.table.rows if a == assignment)
            lines.append(f"  {format_assignment(assignment)}  =>  {format_value(value)}")
        extra = len(report.counterexamples) - 12
        if extra > 0:
            lines.append(f"  ... и ещё {extra}")
    if report.models:
        lines.append("Модели (формула равна 1):")
        for assignment in report.models[:12]:
            lines.append(f"  {format_assignment(assignment)}")
        extra = len(report.models) - 12
        if extra > 0:
            lines.append(f"  ... и ещё {extra}")
    return "\n".join(lines)


def render_entailment(report: EntailmentReport) -> str:
    lines = [f"Система: {report.system.title}", report.message]
    if report.counterexample is not None:
        lines.append("Контрпример: " + format_assignment(report.counterexample))
    return "\n".join(lines)
