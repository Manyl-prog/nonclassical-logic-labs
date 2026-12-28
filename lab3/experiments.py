"""Запуск трёх исследовательских экспериментов и построение графиков."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from fuzzy.engine import load_model, parse_incidents, load_json
from fuzzy.plots import plot_comparison, plot_model_memberships
from fuzzy.render import render_incident, render_table
from main import process


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stdin, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def run_case(name: str, config_name: str) -> list:
    model = load_model(ROOT / "config" / config_name)
    results, text = process(model, ROOT / "data" / "incidents.json")
    (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
    plot_model_memberships(model, OUT / "plots", name)
    return results


def write_comparison_csv(rows: list[dict], path: Path) -> None:
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    configure_stdio()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "plots").mkdir(parents=True, exist_ok=True)

    baseline = run_case("baseline_min_max", "default.json")
    prod = run_case("experiment1_prod_sum", "prod_sum.json")
    bell = run_case("experiment2_bell", "experiment2_bell.json")
    shifted = run_case("experiment3_shifted", "experiment3_shifted.json")

    base_model = load_model(ROOT / "config" / "default.json")
    bell_model = load_model(ROOT / "config" / "experiment2_bell.json")
    shifted_model = load_model(ROOT / "config" / "experiment3_shifted.json")

    plot_comparison(
        base_model,
        bell_model,
        "impact",
        "medium",
        "базовая гауссиана",
        "Generalized Bell",
        OUT / "plots" / "compare_impact_medium_gauss_vs_bell.png",
        "Impact.Medium: гауссиана и Generalized Bell",
    )
    plot_comparison(
        base_model,
        shifted_model,
        "impact",
        "low",
        "база",
        "эксперимент 3",
        OUT / "plots" / "compare_impact_low.png",
        "Impact.Low до и после изменения параметров",
    )
    plot_comparison(
        base_model,
        shifted_model,
        "impact",
        "high",
        "база",
        "эксперимент 3",
        OUT / "plots" / "compare_impact_high.png",
        "Impact.High до и после изменения параметров",
    )
    plot_comparison(
        base_model,
        shifted_model,
        "urgency",
        "medium",
        "база",
        "эксперимент 3",
        OUT / "plots" / "compare_urgency_medium.png",
        "Urgency.Medium до и после изменения параметров",
    )

    by_id = {
        "baseline": {item.incident_id: item for item in baseline},
        "prod": {item.incident_id: item for item in prod},
        "bell": {item.incident_id: item for item in bell},
        "shifted": {item.incident_id: item for item in shifted},
    }
    rows = []
    for incident_id in by_id["baseline"]:
        b = by_id["baseline"][incident_id]
        p = by_id["prod"][incident_id]
        e2 = by_id["bell"][incident_id]
        e3 = by_id["shifted"][incident_id]
        rows.append(
            {
                "id": incident_id,
                "impact": f"{b.impact:.3f}",
                "urgency": f"{b.urgency:.3f}",
                "base_WA": f"{b.priority_wa:.3f}",
                "base_RMS": f"{b.priority_rms:.3f}",
                "prod_WA": f"{p.priority_wa:.3f}",
                "prod_RMS": f"{p.priority_rms:.3f}",
                "bell_WA": f"{e2.priority_wa:.3f}",
                "bell_RMS": f"{e2.priority_rms:.3f}",
                "shift_WA": f"{e3.priority_wa:.3f}",
                "shift_RMS": f"{e3.priority_rms:.3f}",
            }
        )
    write_comparison_csv(rows, OUT / "comparison.csv")

    # Порядок обработки по базовому WA и после эксперимента 3.
    def order(items):
        return [
            item.incident_id
            for item in sorted(items, key=lambda x: (-x.priority_wa, x.order_index))
        ]

    summary = [
        "Порядок по базовому WA: " + ", ".join(order(baseline)),
        "Порядок после prod_sum WA: " + ", ".join(order(prod)),
        "Порядок после Bell WA: " + ", ".join(order(bell)),
        "Порядок после сдвига параметров WA: " + ", ".join(order(shifted)),
        "",
        render_table(baseline, "priority_wa"),
    ]
    (OUT / "orders.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("Эксперименты завершены. Результаты записаны в", OUT)
    print("\n".join(summary[:4]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
