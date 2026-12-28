"""Консольный верификатор доказательств. Лабораторная работа №1, вариант 3."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from verifier.engine import ProofSession
from verifier.parser import ParseError, parse_formula


HELP_TEXT = """
Команды:
  :help     показать эту справку
  :axioms   показать аксиомы варианта 3
  :list     показать уже выведенные формулы
  :tree F   разобрать формулу F и напечатать каноническое АСД
  :reset    очистить список выведенных формул
  :quit     завершить работу

Формулы можно записывать символами ¬ ∨ ⊃ либо ASCII-заменами !, |, -> .
Импликация A ⊃ B понимается как сокращение ¬A ∨ B.
""".strip()


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stdin, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def run_script(path: Path) -> int:
    session = ProofSession()
    print(f"Пакетная проверка файла: {path}")
    failures = 0
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        print(f"\n[{line_no}] Ввод: {line}")
        result = session.verify_text(line)
        print(result.message)
        if not result.ok:
            failures += 1
    print("\n" + session.snapshot())
    return 1 if failures else 0


def repl() -> int:
    session = ProofSession()
    print("Верификатор доказательств. Лабораторная работа №1, вариант 3.")
    print("Базовые связки: ¬, ∨. Импликация ⊃ раскрывается как ¬A ∨ B.")
    print("Введите формулу очередного шага доказательства. :help — справка.")
    while True:
        try:
            raw = input("\nформула> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nРабота завершена.")
            return 0
        if not raw:
            continue
        if raw in {":quit", ":exit", "quit", "exit"}:
            print("Работа завершена.")
            return 0
        if raw == ":help":
            print(HELP_TEXT)
            continue
        if raw == ":axioms" or raw == ":list":
            print(session.snapshot())
            continue
        if raw == ":reset":
            session.derived.clear()
            print("Список выведенных формул очищен.")
            continue
        if raw.startswith(":tree"):
            payload = raw[5:].strip()
            if not payload:
                print("Укажите формулу после команды :tree.")
                continue
            try:
                tree = parse_formula(payload)
            except ParseError as exc:
                print(exc)
                continue
            print("Каноническая запись:", tree.canonical())
            print("Читаемая запись:    ", tree.pretty())
            continue
        result = session.verify_text(raw)
        print(result.message)


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Верификатор доказательств исчисления высказываний, вариант 3."
    )
    parser.add_argument(
        "--script",
        type=Path,
        help="проверить последовательность формул из текстового файла",
    )
    args = parser.parse_args()
    if args.script:
        return run_script(args.script)
    return repl()


if __name__ == "__main__":
    raise SystemExit(main())
