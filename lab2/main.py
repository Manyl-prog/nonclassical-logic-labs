"""Интерпретатор многозначных логик. Лабораторная работа №2, вариант 3."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from interpreter.parser import ParseError, parse_formula
from interpreter.report import (
    format_assignment,
    render_entailment,
    render_semantic_report,
    render_truth_table,
)
from interpreter.semantics import (
    SYSTEMS,
    analyze_formula,
    build_truth_table,
    check_entailment,
    evaluate,
    format_value,
    parse_value,
)
from interpreter.variant3 import ENTAILMENTS, FORMULAS


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stdin, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def choose_system() -> str:
    print("Системы: classical, k3, l3")
    name = input("система> ").strip().lower()
    if name not in SYSTEMS:
        raise ValueError("Неизвестная логическая система.")
    return name


def read_assignment(formula, system) -> dict[str, int]:
    assignment = {}
    print("Введите значения переменных. Для трёхзначных логик допустимы 0, 1/2, 1.")
    for name in sorted(formula.vars()):
        raw = input(f"  {name} = ").strip()
        value = parse_value(raw)
        if value not in system.values:
            raise ValueError(
                f"Значение {format_value(value)} недопустимо в системе {system.title}"
            )
        assignment[name] = value
    return assignment


def scenario_evaluate() -> None:
    text = input("формула> ").strip()
    formula = parse_formula(text)
    system = SYSTEMS[choose_system()]
    mode = input("режим (value/table)> ").strip().lower() or "table"
    if mode == "value":
        assignment = read_assignment(formula, system)
        value = evaluate(formula, assignment, system)
        print(f"{formula.pretty()} при {format_assignment(assignment)} равно {format_value(value)}")
        return
    report = analyze_formula(formula, system)
    print(render_semantic_report(formula, report))


def scenario_entailment() -> None:
    system = SYSTEMS[choose_system()]
    n = int(input("число посылок> ").strip())
    premises = []
    for i in range(n):
        premises.append(parse_formula(input(f"посылка {i + 1}> ").strip()))
    conclusion = parse_formula(input("заключение> ").strip())
    report = check_entailment(premises, conclusion, system)
    print(render_entailment(report))


def scenario_compare() -> None:
    formula = parse_formula(input("формула> ").strip())
    reports = {name: analyze_formula(formula, system) for name, system in SYSTEMS.items()}
    print(f"Формула: {formula.pretty()}")
    signatures = {}
    for name, report in reports.items():
        print()
        print(render_semantic_report(formula, report))
        signatures[name] = (
            report.valid,
            report.satisfiable,
            report.unsatisfiable,
            report.identically_false,
        )
    print("\nСравнение семантических свойств:")
    print(f"  classical: {signatures['classical']}")
    print(f"  k3:        {signatures['k3']}")
    print(f"  l3:        {signatures['l3']}")
    if signatures["classical"] == signatures["k3"] == signatures["l3"]:
        print("Наборы свойств во всех трёх системах совпали.")
    else:
        print("Наборы свойств различаются хотя бы в одной системе.")

    # Отдельно сравним значения на классических наборах, где все переменные из {0,1}.
    variables = sorted(formula.vars())
    print("\nСравнение значений на классических интерпретациях:")
    from interpreter.semantics import all_interpretations

    classical_rows = all_interpretations(variables, SYSTEMS["classical"])
    differ = False
    for assignment in classical_rows:
        values = {
            name: evaluate(formula, assignment, system) for name, system in SYSTEMS.items()
        }
        mark = ""
        if len(set(values.values())) != 1:
            differ = True
            mark = "  <-- значения различаются"
        rendered = ", ".join(f"{name}={format_value(val)}" for name, val in values.items())
        print(f"  {format_assignment(assignment)}  =>  {rendered}{mark}")
    if not differ:
        print("На классических наборах значения совпали. Различия, если они есть,")
        print("проявляются на интерпретациях с 1/2.")


def run_variant3(output: Path | None = None) -> str:
    chunks: list[str] = []

    def emit(text: str = "") -> None:
        chunks.append(text)

    emit("Лабораторная работа №2. Проверка варианта 3")
    emit("=" * 72)
    emit()
    emit("Задание 1. Исследование формул")
    emit()
    for key, source in FORMULAS.items():
        formula = parse_formula(source)
        emit(f"{key} = {source}")
        emit(f"Разобранный вид: {formula.pretty()}")
        reports = {}
        for sys_name, system in SYSTEMS.items():
            report = analyze_formula(formula, system)
            reports[sys_name] = report
            emit()
            emit(render_semantic_report(formula, report))
        emit()
        emit("Сводка по системам:")
        for sys_name, report in reports.items():
            emit(
                f"  {sys_name}: общезначима={report.valid}, выполнима={report.satisfiable}, "
                f"невыполнима={report.unsatisfiable}, тождественно ложна={report.identically_false}"
            )
        emit("-" * 72)

    emit()
    emit("Задание 2. Логическое следование")
    emit()
    for key, item in ENTAILMENTS.items():
        premises = [parse_formula(p) for p in item["premises"]]
        conclusion = parse_formula(item["conclusion"])
        emit(f"{key}: {', '.join(item['premises'])}  |=  {item['conclusion']}")
        for system in SYSTEMS.values():
            report = check_entailment(premises, conclusion, system)
            emit()
            emit(render_entailment(report))
        emit("-" * 72)

    # Контрольный пример из задания: p -> q при p = q = 1/2.
    emit()
    emit("Контрольный пример из методички: p → q при p = q = 1/2")
    formula = parse_formula("p → q")
    assignment = {"p": 1, "q": 1}
    emit(f"  K3: {format_value(evaluate(formula, assignment, SYSTEMS['k3']))}")
    emit(f"  L3: {format_value(evaluate(formula, assignment, SYSTEMS['l3']))}")

    text = "\n".join(chunks) + "\n"
    if output is not None:
        output.write_text(text, encoding="utf-8")
    return text


def repl() -> int:
    print("Интерпретатор многозначных логик. Лабораторная №2, вариант 3.")
    print("Сценарии: 1 — оценка формулы, 2 — следование, 3 — сравнение систем,")
    print("4 — автоматическая проверка варианта 3, 0 — выход.")
    while True:
        try:
            choice = input("\nсценарий> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        try:
            if choice in {"0", "quit", "exit"}:
                return 0
            if choice == "1":
                scenario_evaluate()
            elif choice == "2":
                scenario_entailment()
            elif choice == "3":
                scenario_compare()
            elif choice == "4":
                print(run_variant3())
            else:
                print("Неизвестный сценарий.")
        except (ParseError, ValueError) as exc:
            print(exc)


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Интерпретатор логик C, K3, L3")
    parser.add_argument("--variant3", action="store_true", help="проверить формулы варианта 3")
    parser.add_argument("--output", type=Path, help="куда сохранить отчёт проверки")
    args = parser.parse_args()
    if args.variant3:
        text = run_variant3(args.output)
        print(text)
        return 0
    return repl()


if __name__ == "__main__":
    raise SystemExit(main())
