"""Revision-2 figures: every panel is a re-plot of committed evidence.

No experiment runs here. Each figure reads the machine-readable artifact named in
``paper/figures/SOURCES.md`` and draws it, so a changed number changes the picture. The v1.0 figures
(``fig01``-``fig10``) are untouched; these are additional panels for the Session-24/25/27 evidence.

    .venv/bin/python scripts/build_v2_figures.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIGDIR = ROOT / "paper" / "figures"
S24 = ROOT / "reports" / "session24_powered"
S25 = ROOT / "reports" / "session25_attribution"
S27 = ROOT / "reports" / "session27_consistency_bound"

R50 = "#1f4e79"
DERM = "#c55a11"
GREY = "#6b6b6b"
plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def load(path: Path) -> dict:
    return json.loads(path.read_text())


# ---------------------------------------------------------------- fig11: contrast forest
def fig_contrast_forest() -> Path:
    ids = ["H-A1", "H-A2", "H-B1", "H-C1", "H-C3"]
    labels = {"H-A1": "C1L − BB\n(hard 7-concept)", "H-A2": "C3S − BB\n(soft 3-concept)",
              "H-B1": "C3L − C1L\n(bank 3 vs 7)", "H-C1": "R3 − C3L\n(rule head vs free)",
              "H-C3": "R3 − R3perm\n(weights permuted)"}
    arms = [("ResNet-50", load(S24 / "analysis_r50.json"), R50, 0.16),
            ("DermLIP", load(S24 / "analysis_dermlip.json"), DERM, -0.16)]

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.axvspan(-0.02, 0.02, color="#dfe8f2", zorder=0, label="±0.02 margin")
    ax.axvspan(-0.05, -0.02, color="#f2f5f9", zorder=0)
    ax.axvspan(0.02, 0.05, color="#f2f5f9", zorder=0, label="±0.05 margin")
    ax.axvline(0, color=GREY, lw=0.8, zorder=1)

    yticks, ylabels = [], []
    for i, cid in enumerate(ids):
        base = len(ids) - 1 - i
        for arm, payload, colour, offset in arms:
            rec = payload["contrasts"][cid]
            y = base + offset
            verdict = rec["verdicts"]["delta_0.05"]
            marker = "o" if "equivalent" in verdict else "s"
            ax.errorbar(rec["point"], y, xerr=[[rec["point"] - rec["low"]],
                                              [rec["high"] - rec["point"]]],
                        fmt=marker, color=colour, ms=5, lw=1.2, capsize=2.5,
                        label=arm if (i == 0 and offset > 0) or (i == 0 and offset < 0) else None)
            if offset > 0:
                yticks.append(base)
                ylabels.append(labels[cid])
    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, fontsize=8)
    ax.set_xlabel("ΔAUROC (left − right), paired case bootstrap, 95% CI")
    ax.set_title("Declared contrasts at n = 534 (5-fold × 10 repeats, nested selection)\n"
                 "circle = equivalent at δ = 0.05; square = not", fontsize=9)
    handles, names = ax.get_legend_handles_labels()
    seen, h2, n2 = set(), [], []
    for h, n in zip(handles, names):
        if n in seen:
            continue
        seen.add(n)
        h2.append(h)
        n2.append(n)
    ax.legend(h2, n2, fontsize=8, frameon=False, loc="lower right")
    ax.set_xlim(-0.06, 0.06)
    path = FIGDIR / "fig11_contrast_forest.png"
    fig.savefig(path)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig12: AUROC by condition
def fig_auroc_by_condition() -> Path:
    r50 = load(S24 / "analysis_r50.json")
    dl = load(S24 / "analysis_dermlip.json")
    order = ["OR7", "OR3", "BB", "C1L", "C1S", "C3L", "C3S", "R7", "R3S", "R3", "R3perm"]
    names = {"OR7": "OR7 · true 7 concepts (reference)",
             "OR3": "OR3 · true 3 concepts (reference)",
             "BB": "BB · black box", "C1L": "C1L · hard, 7 concepts",
             "C1S": "C1S · soft 7×3", "C3L": "C3L · hard, 3 concepts",
             "C3S": "C3S · soft 3×3", "R7": "R7 · monotone rule head (7)",
             "R3S": "R3S · monotone rule head (soft 3)", "R3": "R3 · monotone rule head (3)",
             "R3perm": "R3perm · permuted weights"}

    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    y = np.arange(len(order))[::-1]
    h = 0.38
    vals_r50 = [r50["conditions"][c]["auroc"]["on_averaged"] for c in order]
    vals_dl = [dl["conditions"][c]["auroc"]["on_averaged"] for c in order]
    ax.barh(y + h / 2, vals_r50, height=h, color=R50, label="ResNet-50")
    ax.barh(y - h / 2, vals_dl, height=h, color=DERM, label="DermLIP ViT-B/16")
    for yi, v in zip(y + h / 2, vals_r50):
        ax.text(v + 0.004, yi, f"{v:.3f}", va="center", fontsize=7, color=R50)
    for yi, v in zip(y - h / 2, vals_dl):
        ax.text(v + 0.004, yi, f"{v:.3f}", va="center", fontsize=7, color=DERM)
    ax.set_yticks(y)
    ax.set_yticklabels([names[c] for c in order], fontsize=8)
    ax.set_xlim(0.6, 1.0)
    ax.set_xlabel("AUROC on out-of-fold predictions, n = 534 (repeat-averaged)")
    ax.axhline(len(order) - 2.5, color=GREY, lw=0.7, ls=":")
    ax.set_title("Conditions on identical frozen features and identical folds", fontsize=9)
    ax.legend(fontsize=8, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.20), ncol=2)
    path = FIGDIR / "fig12_auroc_by_condition.png"
    fig.savefig(path)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig13: encoding ceiling
def fig_ceiling_by_encoding() -> Path:
    bound = load(S27 / "consistency_bound.json")
    censuses = bound["S27_H2_H3_pool"]["censuses"]
    meas = bound["S27_H4_achievable_ceiling"]["measured"]
    labels = ["raw criteria\n(7 categorical)", "shipped\n(3-level)", "binary collapse\n(absent/present)"]
    keys = ["raw", "level3", "binary"]
    ceilings = [censuses[k]["ceiling"] for k in keys]
    forced = [censuses[k]["forced_misclassifications"] for k in keys]

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw={"width_ratios": [1.25, 1]})
    colours = ["#4d7f4a", "#b08a2e", "#a33a3a"]
    bars = ax.bar(labels, ceilings, color=colours, width=0.6)
    for bar, c, f, k in zip(bars, ceilings, forced, keys):
        ax.text(bar.get_x() + bar.get_width() / 2, c - 0.045, f"{c*100:.2f}%",
                ha="center", color="white", fontsize=9, fontweight="bold")
        ax.text(bar.get_x() + bar.get_width() / 2, c + 0.008,
                f"{f} forced error{'s' if f != 1 else ''}", ha="center", fontsize=7.5)
    ax.axhline(1.0, color=GREY, lw=0.7, ls=":")
    ax.set_ylim(0.80, 1.06)
    ax.set_ylabel("hard accuracy ceiling")
    ax.set_title("The encoding sets the ceiling\n(534 cases, any function of the 7 concepts)", fontsize=9)

    names = ["OR7\n(true 7)", "C1L\n(hard 7)", "BB\n(black box)"]
    vals = [meas["OR7"]["accuracy_mean"], meas["C1L"]["accuracy_mean"], meas["BB"]["accuracy_mean"]]
    ax2.bar(names, vals, color=["#4d7f4a", R50, GREY], width=0.6)
    for i, v in enumerate(vals):
        ax2.text(i, v + 0.006, f"{v:.3f}", ha="center", fontsize=8)
    ax2.axhline(censuses["level3"]["ceiling"], color="#b08a2e", lw=1.0, ls="--",
                label=f"3-level bound {censuses['level3']['ceiling']:.3f}")
    ax2.set_ylim(0.6, 1.05)
    ax2.set_ylabel("measured accuracy")
    ax2.set_title("OR7 sits 6.5 points below the bound", fontsize=9)
    ax2.legend(fontsize=7.5, frameon=False, loc="upper right",
               bbox_to_anchor=(1.02, 1.02))
    fig.tight_layout()
    path = FIGDIR / "fig13_encoding_ceiling.png"
    fig.savefig(path)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig14: encoder transfer
def fig_encoder_transfer() -> Path:
    r50 = load(S24 / "analysis_r50.json")
    dl = load(S24 / "analysis_dermlip.json")
    cross = load(S24 / "cross_encoder.json")
    order = ["BB", "C1L", "C3L", "C1S", "C3S", "R7", "R3", "R3S"]
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    y = np.arange(len(order))[::-1]
    for yi, c in zip(y, order):
        a = r50["conditions"][c]["auroc"]["on_averaged"]
        b = dl["conditions"][c]["auroc"]["on_averaged"]
        ax.plot([a, b], [yi, yi], color="#c9d3de", lw=2.0, zorder=1)
        ax.scatter([a], [yi], color=R50, s=26, zorder=2)
        ax.scatter([b], [yi], color=DERM, s=26, zorder=2)
        ax.annotate(f"{b - a:+.3f}", (b + 0.0025, yi), fontsize=7, va="center", color=GREY)
    ax.set_yticks(y)
    ax.set_yticklabels(order, fontsize=8)
    ax.set_xlim(0.76, 0.925)
    ax.set_xlabel("AUROC (repeat-averaged out-of-fold, n = 534)")
    ax.scatter([], [], color=R50, s=26, label="ResNet-50")
    ax.scatter([], [], color=DERM, s=26, label="DermLIP ViT-B/16")
    ax.legend(fontsize=8, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.20), ncol=2)
    did = cross["cost_of_concept_mediation"]
    ax.set_title("Encoder lifts every condition\n"
                 f"DiD of mediation cost: {did['C1L-BB']['difference_in_differences']:+.4f} (C1L), "
                 f"{did['C3S-BB']['difference_in_differences']:+.4f} (C3S)", fontsize=8.5)
    path = FIGDIR / "fig14_encoder_transfer.png"
    fig.savefig(path)
    plt.close(fig)
    return path


# ---------------------------------------------------------------- fig15: attribution
def fig_attribution() -> Path:
    att = load(S25 / "attribution_results.json")
    key = att["key_agreements"]
    order = ["s1_as_frozen_audit", "mechanism_vs_removal_trainmean",
             "shipped_vs_shapley_trainmean", "s1_corrected_orientation",
             "shapley_vs_removal_same_ref"]
    labels = ["frozen audit\n(post-masking vs display)",
              "display vs removal\n(train-mean reference)",
              "display vs Shapley\n(train-mean reference)",
              "display vs mechanism\n(corrected orientation)",
              "Shapley vs removal\n(same reference)"]
    vals = [key[k]["top1_agreement"] for k in order]
    taus = [key[k]["mean_kendall_tau"] for k in order]

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.9), gridspec_kw={"width_ratios": [1.3, 1]})
    colours = ["#a33a3a", GREY, GREY, "#4d7f4a", "#1f6f43"]
    ypos = np.arange(len(order))[::-1]
    bars = ax.barh(ypos, vals, color=colours, height=0.62)
    for bar, v, t in zip(bars, vals, taus):
        ax.text(v + 0.02, bar.get_y() + bar.get_height() / 2, f"{v:.3f}  τ={t:+.2f}",
                va="center", fontsize=7.5)
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=7)
    ax.set_xlim(0, 1.30)
    ax.set_xlabel("top-1 concept agreement")
    ax.set_title("The v1.0 result was an orientation error", fontsize=9)

    refs = ["neutral_typical", "uniform", "train_mean", "absent"]
    ref_labels = ["neutral", "uniform", "train mean", "absent"]
    dist = att["decision_faithfulness"]
    left = np.zeros(len(refs))
    for size, colour in zip(["1", "2", "3"], ["#1f4e79", "#7ba2c6", "#c9d8e6"]):
        vals_size = np.array([dist[r]["distribution"][size] for r in refs], dtype=float)
        ax2.barh(ref_labels, vals_size, left=left, color=colour, height=0.6,
                 label=f"minimal subset = {size} concept{'s' if size != '1' else ''}")
        left += vals_size
    ax2.set_xlabel("cases (n = 80)")
    ax2.set_xlim(0, 80)
    ax2.set_title("One concept usually preserves the decision", fontsize=9)
    ax2.legend(fontsize=7, frameon=False, loc="upper center",
               bbox_to_anchor=(0.5, -0.20), ncol=3)
    ax2.tick_params(axis="y", labelsize=7.5)
    fig.tight_layout(w_pad=4.0)
    path = FIGDIR / "fig15_attribution_orientation.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def main() -> int:
    FIGDIR.mkdir(parents=True, exist_ok=True)
    for builder in (fig_contrast_forest, fig_auroc_by_condition, fig_ceiling_by_encoding,
                    fig_encoder_transfer, fig_attribution):
        print("wrote", builder().relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
