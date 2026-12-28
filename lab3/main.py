"""Система приоритезации инцидентов на основе нечёткого вывода Сугено."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from fuzzy.engine import InputError, SugenoModel, load_json, load_model, parse_incidents
from fuzzy.render import render_incident, render_table


ROOT = Path(__file__).resolve().parent


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stdin, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def process(model: SugenoModel, incidents_path: Path) -> tuple[list, str]:
    payload = load_json(incidents_path)
    incidents = parse_incidents(payload)
    results = []
    chunks = []
    for item in incidents:
        result = model.infer(
            item["id"], item["impact"], item["urgency"], item["order_index"]
        )
        results.append(result)
        chunks.append(render_incident(result, model))
        chunks.append("\n" + "=" * 72 + "\n")
    chunks.append("Сводная таблица по Priority (WA):")
    chunks.append(render_table(results, "priority_wa"))
    chunks.append("\nСводная таблица по Priority (RMS):")
    chunks.append(render_table(results, "priority_rms"))
    return results, "\n".join(chunks) + "\n"


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="Нечёткий вывод Сугено для инцидентов")
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "config" / "default.json",
        help="конфигурационный файл модели",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data" / "incidents.json",
        help="JSON с инцидентами",
    )
    parser.add_argument("--output", type=Path, help="файл для полного отчёта")
    args = parser.parse_args()
    try:
        model = load_model(args.config)
        _results, text = process(model, args.input)
    except (InputError, ValueError, KeyError) as exc:
        print(f"Ошибка входных данных: {exc}")
        return 1
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
