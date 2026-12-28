"""Графики функций принадлежности."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .engine import SugenoModel


def _grid(variable: str) -> np.ndarray:
    if variable == "impact":
        return np.linspace(0, 100, 501)
    return np.linspace(0, 10, 501)


def plot_model_memberships(model: SugenoModel, out_dir: Path, prefix: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for variable, title, xlabel in (
        ("impact", "Impact", "Impact, %"),
        ("urgency", "Urgency", "Urgency"),
    ):
        xs = _grid(variable)
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for term, fn in model.terms[variable].items():
            ys = [fn(float(x)) for x in xs]
            ax.plot(xs, ys, label=f"{title}.{term}")
        ax.set_ylim(-0.05, 1.05)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Степень принадлежности")
        ax.set_title(f"Функции принадлежности: {title}")
        ax.grid(True, alpha=0.3)
        ax.legend()
        path = out_dir / f"{prefix}_{variable}.png"
        fig.tight_layout()
        fig.savefig(path, dpi=140)
        plt.close(fig)
        paths.append(path)
    return paths


def plot_comparison(
    model_a: SugenoModel,
    model_b: SugenoModel,
    variable: str,
    term: str,
    label_a: str,
    label_b: str,
    out_path: Path,
    title: str,
) -> Path:
    xs = _grid(variable)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(xs, [model_a.terms[variable][term](float(x)) for x in xs], label=label_a)
    ax.plot(xs, [model_b.terms[variable][term](float(x)) for x in xs], label=label_b)
    ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel("Impact, %" if variable == "impact" else "Urgency")
    ax.set_ylabel("Степень принадлежности")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.legend()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path
