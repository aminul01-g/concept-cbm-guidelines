#!/usr/bin/env python3
"""Generate every figure in the evidence package from machine-readable output.

The three PNGs committed from the v1 run (``tti_curves.png``, ``tti_v3.png``,
``concept_masking.png``) have no generator anywhere in the tree: they were made by hand, they
describe the superseded case set, and nothing can regenerate them. That is not a reproducible
figure pipeline. These replacements are built from the CSV and JSON this run wrote, so a changed
number changes the picture.

matplotlib is already pinned in ``environment.lock`` (3.11.2), so nothing is added to the
environment to produce a figure.

Run from the repository root::

    .venv/bin/python scripts/render_figures.py
    .venv/bin/python scripts/render_figures.py --config configs/prospective_v2.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")          # no display on a headless reproduction host
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np              # noqa: E402
import pandas as pd             # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod            # noqa: E402
from concept_cbm import provenance as provenancemod  # noqa: E402

DEFAULT_CONFIG = "configs/prospective_v2.json"
DPI = 140


def _save(fig: plt.Figure, path: Path, sources: dict[str, str]) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    return dict(path=str(path.relative_to(ROOT)), derived_from=sources)


def classification_figure(results: pd.DataFrame, out_dir: Path) -> dict[str, Any]:
    """Test AUROC per condition, with unevaluable conditions shown rather than dropped."""
    ok = results[results["status"] == "ok"].copy()
    unevaluable = results[results["status"] != "ok"]
    ok = ok.sort_values("auroc", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 0.42 * len(ok) + 1.6))
    colours = ["#b0b0b0" if name.endswith("_nn") else "#3b6ea5" for name in ok["condition"]]
    ax.barh(ok["condition"], ok["auroc"], color=colours)
    for y, (name, value) in enumerate(zip(ok["condition"], ok["auroc"])):
        ax.text(value + 0.004, y, f"{value:.4f}", va="center", fontsize=8)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("AUROC on the primary test split (n = 80, 23 melanoma)")
    ax.set_title("Prospective v2 -- classification by condition\n"
                 "grey = neural (averaged over 10 seeds, not bit-reproducible); "
                 "blue = linear (bitwise deterministic)", fontsize=10)
    ax.grid(axis="x", alpha=0.25)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    if not unevaluable.empty:
        ax.text(0.0, -0.13 / len(ok) - 0.02,
                "not shown: " + ", ".join(unevaluable["condition"]) +
                " (unevaluable: empty bank; reported as such, never substituted)",
                transform=ax.transAxes, fontsize=8, color="#a03030")
    return _save(fig, out_dir / "classification_auroc.png",
                 {"reports/prospective_v2/results_test.csv": "auroc, status, condition"})


def faithfulness_figure(faithfulness: pd.DataFrame, out_dir: Path) -> dict[str, Any]:
    """The A15 primary contrast against the retained v1 endpoint, with both intervals."""
    frame = faithfulness.dropna(subset=["v2_symmetry", "v2_ci_low", "v2_ci_high"]).copy()
    frame = frame.sort_values("v2_symmetry")
    y = np.arange(len(frame))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 0.42 * len(frame) + 1.8), sharey=True)

    for ax, column, low, high, title in (
        (ax1, "v2_symmetry", "v2_ci_low", "v2_ci_high",
         "A15 primary: corrective vs decoy symmetry"),
        (ax2, "v1_paired", "v1_ci_low", "v1_ci_high",
         "Sec. 6.2 retained: targeted minus matched random"),
    ):
        values = frame[column].to_numpy(dtype=float)
        errors = np.vstack([values - frame[low].to_numpy(dtype=float),
                            frame[high].to_numpy(dtype=float) - values])
        ax.errorbar(values, y, xerr=errors, fmt="o", color="#3b6ea5", capsize=3)
        ax.axvline(0.0, color="#a03030", linewidth=1, linestyle="--")
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("mean improvement in target-class loss")
        ax.grid(axis="x", alpha=0.25)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    ax2.set_yticks(y)
    ax2.set_yticklabels(frame["condition"])
    fig.suptitle("Faithfulness endpoints -- eligibility fraction differs by arm; "
                 "see the CSV, not the axis", fontsize=10)
    return _save(fig, out_dir / "faithfulness_endpoints.png",
                 {"reports/prospective_v2/interventions/faithfulness_v2.csv":
                  "v2_symmetry, v2_ci_low/high, v1_paired, v1_ci_low/high"})


def concept_quality_figure(quality: pd.DataFrame, out_dir: Path) -> dict[str, Any]:
    """Per-concept accuracy against the majority baseline, on the primary test split."""
    fig, ax = plt.subplots(figsize=(9, 5))
    conditions = sorted(quality["condition"].unique())
    width = 0.8 / len(conditions)
    concepts = sorted(quality["concept_id"].unique())
    x = np.arange(len(concepts))
    for i, condition in enumerate(conditions):
        sub = quality[quality["condition"] == condition].set_index("concept_id")
        ax.bar(x + i * width - 0.4 + width / 2,
               [sub.loc[c, "accuracy"] if c in sub.index else np.nan for c in concepts],
               width, label=condition)
    for j, concept in enumerate(concepts):
        sub = quality[quality["concept_id"] == concept]
        ax.plot([j - 0.4, j + 0.4],
                [sub["majority_baseline_accuracy"].iloc[0]] * 2,
                color="#a03030", linewidth=1.4)
    ax.set_xticks(x)
    ax.set_xticklabels([c.replace("_", "\n") for c in concepts], fontsize=8)
    ax.set_ylim(0, 1)
    ax.set_ylabel("accuracy against the annotated level")
    ax.set_title("Per-concept accuracy, primary test split (n = 80)\n"
                 "red rule = majority-class baseline for that concept", fontsize=10)
    ax.legend(fontsize=8, ncol=len(conditions))
    ax.grid(axis="y", alpha=0.25)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    return _save(fig, out_dir / "concept_quality.png",
                 {"reports/prospective_v2/concept_quality.csv":
                  "accuracy, majority_baseline_accuracy, condition, concept_id"})


def grouped_figure(sensitivity: dict[str, Any], primary: pd.DataFrame,
                   out_dir: Path) -> dict[str, Any]:
    """S-f against the primary split: per-fold and pooled, for both arms."""
    folds = sensitivity["folds"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    x = np.arange(len(folds))
    for arm, colour in (("C0", "#3b6ea5"), ("C3", "#c47f2c")):
        ax1.plot(x, [f[f"{arm}_auroc"] for f in folds], "o-", color=colour, label=arm)
    ax1.axhline(primary_lookup(primary, "C0"), color="#3b6ea5", linestyle=":", alpha=0.6)
    ax1.axhline(primary_lookup(primary, "C3"), color="#c47f2c", linestyle=":", alpha=0.6)
    ax1.set_xticks(x)
    ax1.set_xlabel("fold (grouped by directory prefix; no prefix spans a fold boundary)")
    ax1.set_ylabel("AUROC on the held-out fold")
    ax1.set_title("S-f prefix-grouped 5-fold\ndotted = the primary 80-case split", fontsize=10)
    ax1.legend(fontsize=8)
    ax1.grid(alpha=0.25)

    pooled = sensitivity["pooled_out_of_fold_auroc"]
    labels = ["primary\n80-case", "S-f pooled\n534-case"]
    for arm, colour, offset in (("C0", "#3b6ea5", -0.12), ("C3", "#c47f2c", 0.12)):
        ax2.bar([0 + offset, 1 + offset],
                [primary_lookup(primary, arm), pooled[arm]], 0.2, color=colour, label=arm)
        ax2.text(1 + offset, pooled[arm] + 0.004, f"{pooled[arm]:.4f}", ha="center", fontsize=8)
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(labels, fontsize=9)
    ax2.set_ylim(0, 1)
    ax2.set_title("Grouped re-partition raises both arms\n"
                  "not like-for-like: the evaluation set differs", fontsize=10)
    ax2.legend(fontsize=8)
    ax2.grid(axis="y", alpha=0.25)
    for ax in (ax1, ax2):
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    return _save(fig, out_dir / "grouped_sensitivity.png",
                 {"reports/prospective_v2/sensitivity_grouped.json": "folds, pooled_out_of_fold_auroc",
                  "reports/prospective_v2/results_test.csv": "auroc"})


def primary_lookup(primary: pd.DataFrame, condition: str) -> float:
    rows = primary[(primary["condition"] == condition) & (primary["status"] == "ok")]
    return float(rows["auroc"].iloc[0]) if not rows.empty else float("nan")


def unfiltered_figure(unfiltered: dict[str, Any], quality: pd.DataFrame,
                      out_dir: Path) -> dict[str, Any]:
    """S-g: concept accuracy on the 75 recovered cases against the primary test split."""
    rows = [r for r in unfiltered["results"] if r.get("status") == "ok" and r.get("concept_accuracy")]
    if not rows:
        return {}
    labels = [r["condition"] for r in rows]
    recovered = [r["concept_accuracy"] for r in rows]
    majority = [r["majority_baseline_accuracy"] for r in rows]
    primary_map = quality.groupby("condition")["accuracy"].mean().to_dict()
    primary_values = [primary_map.get(c, np.nan) for c in labels]

    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = np.arange(len(labels))
    width = 0.26
    ax.bar(x - width, primary_values, width, label="primary test split (n=80)",
           color="#3b6ea5")
    ax.bar(x, recovered, width, label="recovered cases, unfiltered (n=75)", color="#c47f2c")
    ax.bar(x + width, majority, width, label="majority-class baseline (recovered)",
           color="#a03030", alpha=0.75)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1)
    ax.set_ylabel("mean per-concept accuracy")
    ax.set_title("S-g: concept accuracy on the cases option C removed\n"
                 "all 75 are benign and outside every primary split", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    return _save(fig, out_dir / "unfiltered_concept_accuracy.png",
                 {"reports/prospective_v2/unfiltered.json":
                  "results[].concept_accuracy, majority_baseline_accuracy",
                  "reports/prospective_v2/concept_quality.csv": "accuracy"})


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args(argv)

    config_path = ROOT / args.config
    config = json.loads(config_path.read_text())
    report_dir = ROOT / config["outputs"]["report_dir"]
    out_dir = report_dir / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)

    figures: list[dict[str, Any]] = []
    figures.append(classification_figure(
        pd.read_csv(report_dir / "results_test.csv"), out_dir))
    faithfulness_path = report_dir / "interventions" / "faithfulness_v2.csv"
    if faithfulness_path.is_file():
        figures.append(faithfulness_figure(pd.read_csv(faithfulness_path), out_dir))
    quality = pd.read_csv(report_dir / "concept_quality.csv")
    figures.append(concept_quality_figure(quality, out_dir))
    sensitivity_path = report_dir / "sensitivity_grouped.json"
    if sensitivity_path.is_file():
        figures.append(grouped_figure(
            json.loads(sensitivity_path.read_text()),
            pd.read_csv(report_dir / "results_test.csv"), out_dir))
    unfiltered_path = report_dir / "unfiltered.json"
    if unfiltered_path.is_file():
        figure = unfiltered_figure(json.loads(unfiltered_path.read_text()), quality, out_dir)
        if figure:
            figures.append(figure)

    index = dict(
        generated=dt.datetime.now().isoformat(timespec="seconds"),
        library=f"matplotlib {matplotlib.__version__} (already pinned in environment.lock)",
        config_path=str(config_path.relative_to(ROOT)),
        config_sha256=provenancemod.sha256_file(config_path),
        figures=figures,
        superseded=[],
        superseded_note=(
            "The three PNGs committed from the v1 run are retained as history and marked "
            "superseded: no script in the tree generates them and they describe the superseded "
            "case set. They are not deleted, because deleting a historical artifact is not the "
            "same as correcting a current one."
        ),
    )
    for name in config["figures"]["superseded"]:
        index["superseded"].append(dict(
            path=name, exists=(ROOT / name).is_file(),
            superseded_by=[f["path"] for f in figures]))
    (out_dir / "index.json").write_text(cfgmod.dump_json(index) + "\n")
    print(f"[fig] {len(figures)} figures written to {out_dir.relative_to(ROOT)}")
    for figure in figures:
        print(f"[fig]   {figure['path']}")
    return index


if __name__ == "__main__":
    main()