#!/usr/bin/env python
"""Render the final manuscript and defence figures from frozen artifacts only.

Every panel is a pure re-plot of values already committed in the evidence base; no
experiment, model fit, or held-out read occurs.  Outputs land in ``paper/figures/``
and the mapping to source artifacts is written to ``paper/figures/SOURCES.md``.

Usage:
    .venv/bin/python scripts/render_final_figures.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#102a43"
TEAL = "#1f7a8c"
TEAL_L = "#8fc4cf"
AMBER = "#c98a1b"
RED = "#a63a4a"
GREEN = "#2f7d5b"
GREY = "#6b7280"
LIGHT = "#eef2f5"
MID = "#d9e2e8"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.edgecolor": "#9aa5ad",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 200,
        "savefig.dpi": 220,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
    }
)

SOURCES: list[tuple[str, str]] = []


def save(fig: plt.Figure, name: str, source: str) -> None:
    path = OUT / name
    fig.savefig(path)
    plt.close(fig)
    SOURCES.append((name, source))
    print(f"wrote {path.relative_to(ROOT)}")


# ---------------------------------------------------------------------------
# 1. Pipeline / architecture
# ---------------------------------------------------------------------------
def fig_pipeline() -> None:
    fig, ax = plt.subplots(figsize=(12.4, 4.5))
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 4.5)
    ax.axis("off")

    def box(x, y, w, h, title, body, color, text_color="white"):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.035,rounding_size=0.10",
                linewidth=0, facecolor=color, zorder=2,
            )
        )
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center",
                fontsize=9.4, fontweight="bold", color=text_color, zorder=3)
        ax.text(x + w / 2, y + h * 0.28, body, ha="center", va="center",
                fontsize=7.9, color=text_color, zorder=3, linespacing=1.25)

    def arrow(x1, y1, x2, y2, color=NAVY, style="-|>", lw=1.4, ls="-"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                     mutation_scale=12, linewidth=lw,
                                     color=color, linestyle=ls, zorder=1))

    # Main image pathway
    box(0.15, 2.55, 1.55, 1.10, "Derm7pt", "1,010 dermoscopic\nimages", NAVY)
    box(1.95, 2.55, 1.75, 1.10, "Frozen encoder", "ResNet-50\n(ImageNet-1k)", TEAL)
    box(3.95, 2.55, 1.55, 1.10, "Projection", "PCA 128\n(train-only fit)", TEAL)
    box(5.75, 2.55, 1.90, 1.10, "Concept heads", "one 3-level softmax\nper concept", TEAL)
    box(7.90, 2.55, 1.70, 1.10, "Label head", "logistic head on\nK x 3 concepts", TEAL)
    box(9.85, 2.55, 1.55, 1.10, "Prediction", "melanoma /\nnon-melanoma", GREEN)
    for x1, x2 in [(1.70, 1.95), (3.70, 3.95), (5.50, 5.75), (7.65, 7.90), (9.60, 9.85)]:
        arrow(x1, 3.10, x2, 3.10)

    # Bank construction
    box(4.35, 0.45, 1.75, 1.25, "Clinical guideline", "7-point checklist\n(machine-readable)", AMBER)
    box(6.35, 0.45, 1.75, 1.25, "LLM agent", "qwen2.5:3b\nT = 0.0", AMBER)
    box(8.35, 0.45, 2.00, 1.25, "Concept bank", "author / edit / fixed\npruning rules R1-R3", AMBER)
    arrow(6.10, 1.08, 6.35, 1.08, color=AMBER)
    arrow(8.10, 1.08, 8.35, 1.08, color=AMBER)
    arrow(7.22, 1.70, 7.22, 2.55, color=AMBER, ls=(0, (4, 2)))
    ax.text(7.36, 2.12, "defines the concept vocabulary", fontsize=7.6, color=AMBER, rotation=90, va="center")

    # Explanation trace
    box(9.10, 0.45, 2.30, 1.25, "Explanation trace", "per-concept levels,\ncontributions, counterfactual", GREY)
    arrow(8.75, 2.55, 9.65, 1.70, color=GREY, ls=(0, (4, 2)))
    arrow(9.10, 1.08, 8.60, 1.08, color=GREY, ls=(0, (4, 2)))
    ax.text(8.62, 1.32, "audited", fontsize=7.2, color=GREY)

    ax.text(0.15, 4.20, "A. Prediction pathway", fontsize=10, fontweight="bold", color=NAVY)
    ax.text(4.35, 2.10, "B. Concept-bank construction (the manipulated variable)", fontsize=10,
            fontweight="bold", color=AMBER)
    ax.text(9.10, 2.10, "C. Explanations", fontsize=10, fontweight="bold", color=GREY)
    save(fig, "fig01_pipeline.png",
         "Conceptual diagram assembled from configs/prospective_v2.json, "
         "reports/model_architecture_audit.md, and the manuscript Sec. 4.1-4.5.")


# ---------------------------------------------------------------------------
# 2. Case flow
# ---------------------------------------------------------------------------
def fig_case_flow() -> None:
    summary = json.loads((ROOT / "data/manifests/split_summary.json").read_text())
    fig, ax = plt.subplots(figsize=(12.4, 2.5))
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 2.5)
    ax.axis("off")

    stages = [
        ("Released rows", "1,011", NAVY),
        ("Dermoscopic pool", "1,010", NAVY),
        ("Train + valid pool", "616", TEAL),
        ("PD-06 exclusion", "609", TEAL),
        ("Strategy-C filter", "534", AMBER),
    ]
    x = 0.15
    for i, (label, value, color) in enumerate(stages):
        ax.add_patch(FancyBboxPatch((x, 1.15), 1.75, 0.95,
                                    boxstyle="round,pad=0.03,rounding_size=0.08",
                                    facecolor=color, edgecolor="none"))
        ax.text(x + 0.875, 1.76, value, ha="center", va="center", color="white",
                fontsize=15, fontweight="bold")
        ax.text(x + 0.875, 1.36, label, ha="center", va="center", color="white", fontsize=7.8)
        if i < len(stages) - 1:
            ax.annotate("", xy=(x + 2.05, 1.62), xytext=(x + 1.90, 1.62),
                        arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
        x += 2.20

    # Splits
    ax.text(12.05, 2.28, "Primary splits", ha="center", fontsize=9, fontweight="bold", color=NAVY)
    splits = [("train", 374, NAVY), ("valid", 80, TEAL), ("test", 80, GREEN)]
    y = 1.58
    for name, n, color in splits:
        ax.add_patch(FancyBboxPatch((11.35, y - 0.16), 1.40, 0.32,
                                    boxstyle="round,pad=0.02,rounding_size=0.05",
                                    facecolor=color, edgecolor="none"))
        ax.text(12.05, y, f"{name}  {n}", ha="center", va="center", color="white",
                fontsize=7.8, fontweight="bold")
        y -= 0.42
    ax.annotate("", xy=(11.32, 1.62), xytext=(10.78, 1.62),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
    ax.text(12.05, 0.42, "official test\n393 cases (reporting only)", fontsize=6.8,
            color=GREY, ha="center", va="center")
    save(fig, "fig02_case_flow.png",
         "data/manifests/split_summary.json (counts and exclusions).")


# ---------------------------------------------------------------------------
# 3. Condition design matrix
# ---------------------------------------------------------------------------
def fig_condition_matrix() -> None:
    rows = list(csv.DictReader((ROOT / "reports/prospective_v2/results_test.csv").open()))
    wanted = ["C0", "C1", "C2", "C3", "C4", "X1", "X2"]
    by = {r["condition"]: r for r in rows}
    fig, ax = plt.subplots(figsize=(11.2, 3.4))
    ax.axis("off")
    headers = ["Condition", "Role", "Guideline", "LLM mode", "Bank size", "Evaluable", "AUROC"]
    col_x = [0.05, 1.30, 4.55, 5.90, 7.60, 8.95, 10.30]
    widths = [1.15, 3.10, 1.25, 1.60, 1.20, 1.25, 1.20]
    ax.set_xlim(0, 11.7)
    ax.set_ylim(0, 3.55)
    ax.add_patch(FancyBboxPatch((0.0, 3.10), 11.7, 0.42, boxstyle="square,pad=0",
                                facecolor=NAVY, edgecolor="none"))
    for j, h in enumerate(headers):
        ax.text(col_x[j] + 0.04, 3.31, h, color="white", fontsize=8.4, fontweight="bold", va="center")

    meta = {
        "C0": ("Black-box probe", "n/a", "n/a"),
        "C1": ("Fixed full checklist", "no", "none (fixed)"),
        "C2": ("Unconstrained authored", "no", "author"),
        "C3": ("Guideline-conditioned edit", "yes", "edit"),
        "C4": ("Unedited twin of C3", "yes", "edit"),
        "X1": ("Edit, guideline off", "no", "edit"),
        "X2": ("Author, guideline on", "yes", "author"),
    }
    for i, cond in enumerate(wanted):
        r = by[cond]
        y = 2.78 - i * 0.37
        if i % 2 == 0:
            ax.add_patch(FancyBboxPatch((0.0, y - 0.16), 11.7, 0.34,
                                        boxstyle="square,pad=0", facecolor=LIGHT, edgecolor="none"))
        role, guide, mode = meta[cond]
        auroc = "—" if r["status"] != "ok" or not r["auroc"] else f"{float(r['auroc']):.4f}"
        evaluable = "no (empty)" if r["status"] != "ok" else "yes"
        values = [cond, role, guide, mode, r["bank_size"] or "0", evaluable, auroc]
        for j, v in enumerate(values):
            weight = "bold" if j == 0 else "normal"
            color = RED if (j == 5 and evaluable.startswith("no")) else NAVY
            ax.text(col_x[j] + 0.04, y, str(v), fontsize=8.2, va="center",
                    color=color, fontweight=weight)
    ax.text(0.0, 0.18, "C1 ≡ C4 and C3 ≡ X1: identical banks and byte-identical checkpoints, "
                       "so those pairs are the same model, not a measured zero.",
            fontsize=7.6, color=GREY)
    save(fig, "fig03_condition_matrix.png",
         "reports/prospective_v2/results_test.csv; configs/conditions/*.json; manuscript Sec. 4.2.")


# ---------------------------------------------------------------------------
# 4. Verdict matrix
# ---------------------------------------------------------------------------
def fig_verdict_matrix() -> None:
    hyp = json.loads((ROOT / "reports/adjudication_v2/hypothesis_verdicts.json").read_text())
    rq = json.loads((ROOT / "reports/adjudication_v2/rq_verdicts.json").read_text())
    entries: list[tuple[str, str, str]] = []
    for v in hyp["verdicts"]:
        entries.append((v["name"], v["verdict"].replace("_", " "), "hypothesis"))
    for v in rq["verdicts"]:
        entries.append((v["name"], v["verdict"].replace("_", " "), "question"))

    colors = {
        "confirmed": GREEN,
        "not identifiable": RED,
        "not testable under the original protocol": AMBER,
        "inconclusive due to insufficient precision": AMBER,
        "not confirmed": RED,
    }
    fig, ax = plt.subplots(figsize=(11.6, 3.5))
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.6)
    ax.text(0.1, 3.38, "Confirmatory verdicts (frozen adjudication, reports/adjudication_v2/)",
            fontsize=10.5, fontweight="bold", color=NAVY)
    x0, y0 = 0.1, 2.95
    w, h, gap = 1.12, 0.62, 0.14
    for i, (name, verdict, kind) in enumerate(entries):
        row, col = i // 5, i % 5
        x = x0 + col * (w + gap)
        y = y0 - row * (h + 0.30)
        color = colors.get(verdict, GREY)
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    facecolor=color, edgecolor="none"))
        ax.text(x + w / 2, y + h * 0.66, name, ha="center", va="center",
                color="white", fontsize=10, fontweight="bold")
        label = {"hypothesis": "H", "question": "RQ"}[kind]
        ax.text(x + w / 2, y + h * 0.28, label, ha="center", va="center",
                color="white", fontsize=6.8)
        ax.text(x + w / 2, y - 0.10, verdict, ha="center", va="top",
                fontsize=6.2, color=NAVY, wrap=True)
    ax.text(0.1, 0.12, "4 confirmed · 3 non-identifiable / untestable · 2 inconclusive · "
                       "1 not confirmed · 0 tested and rejected",
            fontsize=7.8, color=GREY)
    save(fig, "fig04_verdict_matrix.png",
         "reports/adjudication_v2/hypothesis_verdicts.json; reports/adjudication_v2/rq_verdicts.json.")


# ---------------------------------------------------------------------------
# 5. AUROC ladder
# ---------------------------------------------------------------------------
def fig_auroc_ladder() -> None:
    rows = list(csv.DictReader((ROOT / "reports/prospective_v2/results_test.csv").open()))
    order = ["C-Rule", "oracle", "C0", "C1_nn", "C4_nn", "C1", "C4", "C3", "X1", "X2", "C3_nn", "X2_nn"]
    by = {r["condition"]: r for r in rows}
    labels, values, colors = [], [], []
    for c in order:
        r = by[c]
        if r["status"] != "ok" or not r["auroc"]:
            continue
        labels.append(c)
        values.append(float(r["auroc"]))
        if c == "C-Rule":
            colors.append(AMBER)
        elif c == "oracle":
            colors.append("#b9a06a")
        elif c == "C0":
            colors.append(NAVY)
        elif c.endswith("_nn"):
            colors.append("#9aa5ad")
        else:
            colors.append(TEAL)

    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=colors, height=0.62, edgecolor="none")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0.60, 1.0)
    ax.set_xlabel("Test AUROC (80 primary test cases)")
    ax.set_title("Classification performance: every learned bottleneck trails the annotation rule", loc="left")
    for yi, v in zip(y, values):
        ax.text(v + 0.006, yi, f"{v:.4f}", va="center", fontsize=8.2, color=NAVY)
    ax.axvline(0.9443, color=AMBER, lw=1.0, ls=(0, (3, 2)))
    ax.axvline(0.6972, color=TEAL, lw=0.9, ls=":")
    ax.text(0.9455, y[0] - 0.35, "dataset rule\n0.9443", color=AMBER, fontsize=7.4, va="top")
    ax.text(0.6915, y[-1] + 0.55, "C3\n0.6972", color=TEAL, fontsize=7.4, ha="right")
    ax.text(0.605, 0.25, "Grey = neural bottleneck variants; teal = linear bottlenecks. "
                         "C-Rule and oracle consume annotations and are not deployable.",
            fontsize=7.2, color=GREY)
    save(fig, "fig05_auroc_ladder.png",
         "reports/prospective_v2/results_test.csv (auroc, status, condition).")


# ---------------------------------------------------------------------------
# 6. E3 encoder follow-up
# ---------------------------------------------------------------------------
def fig_e3() -> None:
    e = json.loads((ROOT / "reports/session17_e3_results.json").read_text())
    c1 = e["secondary"]["per_concept_c3"]["c1"]
    c2 = e["secondary"]["per_concept_c3"]["c2"]
    names = [d["concept"].replace("_", " ") for d in c1]
    a1 = [d["accuracy"] for d in c1]
    a2 = [d["accuracy"] for d in c2]
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 3.9), gridspec_kw={"width_ratios": [1.55, 1]})

    ax = axes[0]
    x = np.arange(len(names))
    ax.bar(x - 0.19, a1, width=0.36, color=TEAL, label="DermLIP ViT-B/16 (frozen)")
    ax.bar(x + 0.19, a2, width=0.36, color=GREY, label="ResNet-50 control (frozen)")
    for xi, v in zip(x - 0.19, a1):
        ax.text(xi, v + 0.015, f"{v:.3f}", ha="center", fontsize=7.2, color=TEAL)
    for xi, v in zip(x + 0.19, a2):
        ax.text(xi, v + 0.015, f"{v:.3f}", ha="center", fontsize=7.2, color=GREY)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=7.9)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Per-concept level accuracy")
    ax.set_title("A. Concept accuracy (three-concept bank, n=240 predictions)", loc="left")
    ax.legend(frameon=False, fontsize=7.4, loc="upper left")

    ax = axes[1]
    diff = e["primary"]["observed_diff"]
    ci = e["primary"]["bootstrap"]
    ax.errorbar([0], [diff], yerr=[[diff - ci["ci_low"]], [ci["ci_high"] - diff]],
                fmt="o", color=GREEN, capsize=5, lw=1.6, ms=6)
    ax.axhline(0, color=GREY, lw=0.9)
    ax.axhline(0.05, color=AMBER, lw=1.0, ls=(0, (3, 2)))
    ax.text(0.12, 0.052, "preregistered\nminimum +0.05", fontsize=7.0, color=AMBER, va="bottom")
    ax.set_xlim(-0.55, 0.55)
    ax.set_ylim(-0.02, 0.23)
    ax.set_xticks([])
    ax.set_ylabel("Paired accuracy difference")
    ax.set_title("B. Preregistered primary endpoint", loc="left")
    ax.text(0, diff + 0.018, f"+{diff:.4f}\n[{ci['ci_low']:.4f}, {ci['ci_high']:.4f}]",
            ha="center", fontsize=8.0, color=GREEN, fontweight="bold")
    save(fig, "fig06_e3_encoder.png",
         "reports/session17_e3_results.json (primary; secondary.per_concept_c3).")


# ---------------------------------------------------------------------------
# 7. Intervention endpoint
# ---------------------------------------------------------------------------
def fig_intervention() -> None:
    f = json.loads((ROOT / "reports/prospective_v2/interventions/faithfulness_v2.json").read_text())
    specs = [
        ("C3 primary (corrective vs decoy)", "C3", "v2_primary_symmetry", GREEN),
        ("C3 prefix-cluster sensitivity", "C3", "v2_primary_symmetry", TEAL),
        ("C1 fixed-bank twin", "C1", "v2_primary_symmetry", GREY),
        ("X2 author-arm twin", "X2", "v2_primary_symmetry", GREY),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 3.5))
    ys, labels = [], []
    for i, (label, cond, key, color) in enumerate(specs):
        block = f["primary"][cond][key]
        if "cluster" in label:
            pd = block["cluster_sensitivity_S1"]["paired_difference"]
            n = block["cluster_sensitivity_S1"]["n_clusters"]
            label = f"{label} (n={n} clusters)"
        else:
            pd = block["paired_difference"]
            n = block["n_eligible"]
        y = len(specs) - i
        ys.append(y)
        labels.append(label)
        ax.errorbar([pd["mean_diff"]], [y], xerr=[[pd["mean_diff"] - pd["ci_low"]],
                                                  [pd["ci_high"] - pd["mean_diff"]]],
                    fmt="o", color=color, capsize=4, lw=1.5, ms=6)
        ax.text(pd["ci_high"] + 0.012, y, f"{pd['mean_diff']:.3f}  [{pd['ci_low']:.3f}, {pd['ci_high']:.3f}]",
                va="center", fontsize=7.4, color=NAVY)
    ax.axvline(0, color=NAVY, lw=0.9)
    ax.axvline(0.05, color=AMBER, lw=1.0, ls=(0, (3, 2)))
    ax.text(0.052, 0.35, "δmin = 0.05", fontsize=7.2, color=AMBER)
    ax.set_yticks(ys)
    ax.set_yticklabels(labels, fontsize=8.0)
    ax.set_xlim(-0.03, 0.55)
    ax.set_xlabel("Log-loss improvement: corrective minus matched decoy")
    ax.set_title("Concept interventions carry label-relevant signal under an exact null", loc="left")
    ax.text(-0.025, 0.12, "C3 primary n=55/80 eligible cases; exact null = 0; "
                          "0 excluded in 10/10 conditions.",
            fontsize=7.2, color=GREY)
    save(fig, "fig07_intervention.png",
         "reports/prospective_v2/interventions/faithfulness_v2.json (primary.v2_primary_symmetry).")


# ---------------------------------------------------------------------------
# 8. Pruning, coverage and redundancy
# ---------------------------------------------------------------------------
def fig_pruning_coverage() -> None:
    h = json.loads((ROOT / "reports/adjudication_v2/h2_analysis.json").read_text())
    rows = h["B3_coverage_redundancy"]["rows"]
    bank = {r["bank"]: r for r in rows}
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.4), gridspec_kw={"width_ratios": [1, 1, 1]})

    ax = axes[0]
    labels = ["C1\n(7 concepts)", "C3\n(3 concepts)"]
    ax.bar(labels, [0.7002, 0.6972], color=[TEAL, AMBER], width=0.55)
    ax.set_ylim(0.60, 0.74)
    ax.set_ylabel("Test AUROC")
    ax.set_title("A. Pruning: accuracy", loc="left")
    ax.text(0.5, 0.712, "Δ = −0.0034\n[−0.0489, +0.0377]", ha="center", fontsize=7.4, color=NAVY)
    ax.text(0.5, 0.607, "not an equivalence claim", ha="center", fontsize=6.8, color=RED)

    ax = axes[1]
    sizes = [bank[k]["bank_size"] for k in ["C2_unpruned", "C3", "C1"]]
    cov = [bank[k]["coverage"] for k in ["C2_unpruned", "C3", "C1"]]
    ax.plot([0, 7], [0, 1], color=GREY, lw=0.9, ls=(0, (3, 2)))
    ax.scatter(sizes, cov, s=55, color=[GREY, AMBER, TEAL], zorder=3)
    for s, c, name in zip(sizes, cov, ["C2 unpruned", "C3", "C1"]):
        ax.text(s + 0.15, c - 0.035, f"{name}\n{c:.4f}", fontsize=7.0, color=NAVY)
    ax.set_xlim(0, 7.8)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("Bank size (concepts)")
    ax.set_ylabel("Guideline coverage")
    ax.set_title("B. Coverage = bank size / 7", loc="left")

    ax = axes[2]
    names = ["C2 unpruned", "C3", "C1"]
    vals = [bank[k]["mean_abs_redundancy"] for k in ["C2_unpruned", "C3", "C1"]]
    ax.bar(names, vals, color=[GREY, AMBER, TEAL], width=0.55)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.004, f"{v:.4f}", ha="center", fontsize=7.8, color=NAVY)
    ax.set_ylim(0, 0.17)
    ax.set_ylabel("Mean absolute pairwise redundancy")
    ax.set_title("C. Redundancy (R1 corrected)", loc="left")
    ax.text(1.0, 0.155, "C3 > C1: above the full bank", ha="center", fontsize=6.9, color=RED)
    save(fig, "fig08_pruning_coverage.png",
         "reports/adjudication_v2/h2_analysis.json (B3_coverage_redundancy.rows); "
         "reports/prospective_v2/results_test.csv; reports/prospective_v2/comparisons.json.")


# ---------------------------------------------------------------------------
# 9. Faithfulness audit
# ---------------------------------------------------------------------------
def fig_faithfulness() -> None:
    f = json.loads((ROOT / "reports/session21_faithfulness_results.json").read_text())
    p1 = f["p1_mechanism_closure"]
    s1 = f["s1_rank_agreement"]
    p2 = f["p2_display_sufficiency"]
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 3.5), gridspec_kw={"width_ratios": [1.15, 1, 1]})

    ax = axes[0]
    names = ["closure\n(640)", "mask to\nneutral (240)", "counterfactual\n(80)"]
    vals = [p1["closure"]["max_residual"], p1["mask_to_neutral"]["max_residual"],
            p1["correction_counterfactual"]["max_residual"]]
    ax.bar(names, vals, color=TEAL, width=0.55)
    ax.set_yscale("log")
    ax.set_ylim(1e-17, 1e-11)
    ax.axhline(1e-12, color=RED, ls=(0, (3, 2)), lw=1.0)
    ax.text(2.35, 1.6e-12, "tolerance 1e-12", ha="right", fontsize=7.0, color=RED)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.6, f"{v:.2e}", ha="center", fontsize=7.0, color=NAVY)
    ax.set_ylabel("Max absolute residual (log scale)")
    ax.set_title("A. Arithmetic closure", loc="left")

    ax = axes[1]
    ax.bar(["Displayed\nvs mask", "Null\nmean"], [s1["top1_agreement_displayed_vs_mask"],
                                                  s1["null_top1_mean"]],
           color=[RED, GREY], width=0.55)
    for i, v in enumerate([s1["top1_agreement_displayed_vs_mask"], s1["null_top1_mean"]]):
        ax.text(i, v + 0.012, f"{v:.3f}", ha="center", fontsize=7.8, color=NAVY)
    ax.set_ylim(0, 0.42)
    ax.set_ylabel("Top-1 rank agreement")
    ax.set_title("B. Displayed vs mechanical rank", loc="left")
    ax.text(0.5, 0.045, "Kendall τ = −0.533\n(permutation p = 1.0)",
            ha="center", fontsize=7.0, color=GREY)

    ax = axes[2]
    r1 = p2["rule_r1"]
    r2 = p2["rule_r2"]
    ax.bar(["Rule R1", "Rule R2"], [r1["delta_logit_mean_abs"], r2["delta_logit_mean_abs"]],
           color=[AMBER, TEAL], width=0.55)
    for i, (v, lo, hi) in enumerate([
        (r1["delta_logit_mean_abs"], r1["delta_logit_mean_abs_ci_low"], r1["delta_logit_mean_abs_ci_high"]),
        (r2["delta_logit_mean_abs"], r2["delta_logit_mean_abs_ci_low"], r2["delta_logit_mean_abs_ci_high"]),
    ]):
        ax.errorbar([i], [v], yerr=[[v - lo], [hi - v]], fmt="none", ecolor=NAVY, capsize=4, lw=1.2)
        ax.text(i, hi + 0.02, f"{v:.3f}", ha="center", fontsize=7.8, color=NAVY)
    ax.set_ylim(0, 0.68)
    ax.set_ylabel("Mean |Δ logit|")
    ax.set_title("C. Display sufficiency", loc="left")
    ax.text(0.5, 0.58, "4/80 and 2/80 class flips", ha="center", fontsize=7.0, color=GREY)
    save(fig, "fig09_faithfulness.png",
         "reports/session21_faithfulness_results.json (p1_mechanism_closure, s1_rank_agreement, "
         "p2_display_sufficiency).")


# ---------------------------------------------------------------------------
# 10. Guideline effect on authoring
# ---------------------------------------------------------------------------
def fig_guideline_effect() -> None:
    h = json.loads((ROOT / "reports/adjudication_v2/h2_analysis.json").read_text())
    b1 = h["B1_guideline_effect"]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.5), gridspec_kw={"width_ratios": [1, 1.15]})
    ax = axes[0]
    labels = ["Guideline\noff (C2)", "Guideline\non (X2)"]
    vals = [0.3, 6.3]
    ax.bar(labels, vals, color=[GREY, AMBER], width=0.55)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.18, f"{v:.1f}", ha="center", fontsize=9, fontweight="bold", color=NAVY)
    ax.set_ylim(0, 7.6)
    ax.set_ylabel("Annotated concepts retained per draw")
    ax.set_title("A. Guideline effect on authoring", loc="left")
    ax.text(0.5, 6.9, "Δ = +6.0 per draw; 10/10 positive;\nsigned-rank p = 0.00195 (floor)",
            ha="center", fontsize=7.2, color=NAVY)

    ax = axes[1]
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.text(0.02, 0.90, "B. Sensitivity: which guideline?", fontsize=9.5, fontweight="bold", color=NAVY)
    lines = [
        ("real vs absent", "p = 0.0", GREEN, "separates"),
        ("real vs permuted", "p = 0.1", RED, "does not separate"),
        ("real vs distractor", "p = 0.4", RED, "does not separate"),
    ]
    y = 0.70
    for label, p, color, verdict in lines:
        ax.add_patch(FancyBboxPatch((0.02, y - 0.05), 0.94, 0.13,
                                    boxstyle="round,pad=0.01,rounding_size=0.03",
                                    facecolor=LIGHT, edgecolor="none"))
        ax.text(0.05, y + 0.015, label, fontsize=8.0, color=NAVY, va="center")
        ax.text(0.60, y + 0.015, p, fontsize=8.0, color=color, va="center", fontweight="bold")
        ax.text(0.76, y + 0.015, verdict, fontsize=7.2, color=color, va="center")
        y -= 0.17
    ax.text(0.02, 0.03, "The agent responds to some guideline, not to its content.",
            fontsize=7.6, color=RED, style="italic")
    save(fig, "fig10_guideline_effect.png",
         "reports/adjudication_v2/h2_analysis.json (B1_guideline_effect); "
         "reports/agent_sensitivity.md (five guideline variants, 10 repeats).")


def main() -> None:
    fig_pipeline()
    fig_case_flow()
    fig_condition_matrix()
    fig_verdict_matrix()
    fig_auroc_ladder()
    fig_e3()
    fig_intervention()
    fig_pruning_coverage()
    fig_faithfulness()
    fig_guideline_effect()

    lines = ["# Figure sources", "",
             "Every panel is a re-plot of committed evidence; no experiment was run to make these figures.", "",
             "| Figure | Source of record |", "|---|---|"]
    for name, source in SOURCES:
        lines.append(f"| `{name}` | {source} |")
    lines += ["", "Rendered by `scripts/render_final_figures.py` (matplotlib).",
              "Superseded v1 figures (`reports/tti_curves.png`, `reports/tti_v3.png`, "
              "`reports/concept_masking.png`) are not used.", ""]
    (OUT / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {(OUT / 'SOURCES.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
