"""Session 32 — calibration audit on Session-30 v2 OOF predictions (prespecified, descriptive)."""
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
d = np.load(ROOT / "experiments/prefix_grouped_cv_encoding/oof_predictions_v2.npz")
y = d["y"].astype(float)
CONDS = ["BB", "CBM3-L-3lvl", "CBM3-S-3lvl"]

def calibration(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    logit = np.log(p / (1 - p)).reshape(-1, 1)
    m = LogisticRegression(C=1e6, max_iter=1000).fit(logit, y)
    slope, intercept = float(m.coef_[0][0]), float(m.intercept_[0])
    # ECE, 10 equal-count bins
    order = np.argsort(p)
    bins = np.array_split(order, 10)
    ece = float(np.sum([len(b) / len(y) * abs(p[b].mean() - y[b].mean()) for b in bins]))
    rows = [{"bin": i, "n": len(b), "mean_pred": float(p[b].mean()), "frac_pos": float(y[b].mean())}
            for i, b in enumerate(bins)]
    return slope, intercept, ece, float(brier_score_loss(y, p)), rows

rows, rel_rows = [], []
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, enc in zip(axes, ("r50", "dermlip")):
    for cond in CONDS:
        for scheme in ("grouped",):  # primary interest; random in tables only
            p = d[f"{enc}__{scheme}__{cond}"]
            slope, intercept, ece, brier, rel = calibration(p)
            rows.append({"encoder": enc, "scheme": scheme, "condition": cond,
                         "calib_intercept": intercept, "calib_slope": slope, "ece": ece, "brier": brier})
            for r in rel:
                rel_rows.append({"encoder": enc, "scheme": scheme, "condition": cond, **r})
            ax.plot([r["mean_pred"] for r in rel], [r["frac_pos"] for r in rel], "o-", label=cond)
    ax.plot([0, 1], [0, 1], "--", color="grey", lw=1, label="perfect")
    ax.set_title(f"{enc} — grouped folds (repeat-averaged OOF)")
    ax.set_xlabel("mean predicted probability"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.grid(linestyle="--", alpha=0.4); ax.legend(fontsize=8)
axes[0].set_ylabel("observed frequency")
fig.suptitle("Session 32 — reliability (grouped folds): AUROC parity ≠ calibrated probabilities")
fig.tight_layout(); fig.savefig(OUT / "fig_reliability_grouped.png", dpi=150)

# random-scheme metrics too (tables)
for enc in ("r50", "dermlip"):
    for cond in CONDS:
        p = d[f"{enc}__random__{cond}"]
        slope, intercept, ece, brier, _ = calibration(p)
        rows.append({"encoder": enc, "scheme": "random", "condition": cond,
                     "calib_intercept": intercept, "calib_slope": slope, "ece": ece, "brier": brier})

metrics = pd.DataFrame(rows)
metrics.to_csv(OUT / "calibration_metrics.csv", index=False)
pd.DataFrame(rel_rows).to_csv(OUT / "reliability_bins_grouped.csv", index=False)
results = {"session": 32, "kind": "prespecified descriptive calibration audit (no refitting)",
           "inputs": "experiments/prefix_grouped_cv_encoding/oof_predictions_v2.npz (repeat-averaged)",
           "metrics": metrics.round(4).to_dict("records")}
(OUT / "results.json").write_text(json.dumps(results, indent=1))
print(metrics.round(3).to_string(index=False))
print(f"done -> {OUT}")
