"""Session 24 — what a 0.05 AUROC margin means in balanced accuracy, and repeat-level inference.

Two robustness analyses requested by the simulated peer review:

1. **Margin translation.** An AUROC margin is only meaningful if it corresponds to a difference a
   reader would recognise. We resample cases, and for each resample record both the AUROC difference
   and the balanced-accuracy difference between a bottleneck and the black box; the slope of ΔBA on
   ΔAUROC says what 0.05 AUROC is worth in balanced-accuracy points on this population.
2. **Repeat-level inference.** The primary intervals use a case-level bootstrap on repeat-averaged
   predictions, which ignores fold dependence. A t-interval over the ten repeat-level differences is
   the conservative complement; verdicts must survive both.

Usage: .venv/bin/python scripts/session24_margin_justification.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402

OUT = ROOT / "reports" / "session24_powered"
CONTRASTS = [("C1L", "BB"), ("C3S", "BB"), ("C3L", "C1L"), ("R3", "C3L"), ("R3", "R3perm")]


def balanced_accuracy(proba: np.ndarray, y: np.ndarray) -> float:
    predicted = (proba >= 0.5).astype(int)
    positives = y == 1
    return float(0.5 * (predicted[positives].mean() + 1 - predicted[~positives].mean()))


def main() -> int:
    y = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")["y"].to_numpy()
    rng = np.random.default_rng(0)
    payload = {"margin_translation": {}, "repeat_level": {}}

    for encoder in ("r50", "dermlip"):
        with np.load(OUT / f"oof_predictions_{encoder}.npz") as handle:
            repeats = sorted({int(k.split("__r")[1]) for k in handle.files})
            averaged = {name: np.mean([handle[f"{name}__r{r}"] for r in repeats], axis=0)
                        for name in {k.split("__r")[0] for k in handle.files}}
            per_repeat = {(name, r): handle[f"{name}__r{r}"]
                          for name in {k.split("__r")[0] for k in handle.files} for r in repeats}

        # ---- 1. joint bootstrap of (dAUROC, dBA)
        for left, right in CONTRASTS:
            draws_auc, draws_ba = [], []
            for _ in range(2000):
                index = rng.integers(0, len(y), len(y))
                if y[index].min() == y[index].max():
                    continue
                draws_auc.append(roc_auc_score(y[index], averaged[left][index])
                                 - roc_auc_score(y[index], averaged[right][index]))
                draws_ba.append(balanced_accuracy(averaged[left][index], y[index])
                                - balanced_accuracy(averaged[right][index], y[index]))
            draws_auc, draws_ba = np.asarray(draws_auc), np.asarray(draws_ba)
            slope = float(np.polyfit(draws_auc, draws_ba, 1)[0])
            payload["margin_translation"][f"{encoder}:{left}-{right}"] = dict(
                d_auroc=float(roc_auc_score(y, averaged[left])
                              - roc_auc_score(y, averaged[right])),
                d_balanced_accuracy=float(balanced_accuracy(averaged[left], y)
                                          - balanced_accuracy(averaged[right], y)),
                delta_ba_per_delta_auroc_slope=slope,
                delta_ba_at_0p05_auroc=float(0.05 * slope),
                delta_ba_at_0p02_auroc=float(0.02 * slope),
            )

        # ---- 2. repeat-level t intervals
        for left, right in CONTRASTS:
            diffs = [roc_auc_score(y, per_repeat[(left, r)]) - roc_auc_score(y, per_repeat[(right, r)])
                     for r in repeats]
            diffs = np.asarray(diffs)
            se = diffs.std(ddof=1) / np.sqrt(len(diffs))
            tcrit = 2.262          # t_{0.975, 9}
            payload["repeat_level"][f"{encoder}:{left}-{right}"] = dict(
                mean=float(diffs.mean()), sd=float(diffs.std(ddof=1)),
                ci_low=float(diffs.mean() - tcrit * se), ci_high=float(diffs.mean() + tcrit * se),
                n_repeats=int(len(diffs)),
                sign_consistency=float((np.sign(diffs) == np.sign(diffs.mean())).mean()),
            )

    (OUT / "margin_and_repeat_level.json").write_text(cfgmod.dump_json(payload))
    for key, record in payload["margin_translation"].items():
        print(f"{key:34s} dBA/dAUROC {record['delta_ba_per_delta_auroc_slope']:.3f}  "
              f"0.05 AUROC -> {record['delta_ba_at_0p05_auroc']:+.3f} BA")
    print()
    for key, record in payload["repeat_level"].items():
        print(f"{key:34s} {record['mean']:+.4f} [{record['ci_low']:+.4f}, {record['ci_high']:+.4f}] "
              f"sign {record['sign_consistency']:.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
