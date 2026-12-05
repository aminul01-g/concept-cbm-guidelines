"""Session 24 — cross-encoder contrasts (identical cases and folds, two frozen encoders).

Computes, for matched conditions, the paired AUROC difference between the domain-pretrained encoder
and the generic one, plus the difference-in-differences that asks whether the *cost of concept
mediation* depends on the encoder:

    DiD = (bottleneck - black box)_DermLIP - (bottleneck - black box)_R50

Writes ``reports/session24_powered/cross_encoder.json``.

Usage: .venv/bin/python scripts/session24_cross_encoder.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402

OUT = ROOT / "reports" / "session24_powered"
BOOT_N = 2000
SEED = 0
CONDITIONS = ["BB", "C1L", "C3L", "C1S", "C3S", "R3", "R7", "R3S"]


def averaged(encoder: str) -> dict[str, np.ndarray]:
    with np.load(OUT / f"oof_predictions_{encoder}.npz") as handle:
        keys = [k for k in handle.files]
        repeats = sorted({int(k.split("__r")[1]) for k in keys})
        names = sorted({k.split("__r")[0] for k in keys})
        return {name: np.mean([handle[f"{name}__r{r}"] for r in repeats], axis=0)
                for name in names}


def paired_difference(a: np.ndarray, b: np.ndarray, y: np.ndarray) -> dict:
    rng = np.random.default_rng(SEED)
    draws = []
    for _ in range(BOOT_N):
        index = rng.integers(0, len(y), len(y))
        if y[index].min() == y[index].max():
            continue
        draws.append(roc_auc_score(y[index], a[index]) - roc_auc_score(y[index], b[index]))
    draws = np.asarray(draws)
    return dict(point=float(roc_auc_score(y, a) - roc_auc_score(y, b)),
                low=float(np.percentile(draws, 2.5)),
                high=float(np.percentile(draws, 97.5)),
                sd=float(draws.std(ddof=1)))


def main() -> int:
    y = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")["y"].to_numpy()
    r50, dermlip = averaged("r50"), averaged("dermlip")

    encoder_effect = {name: paired_difference(dermlip[name], r50[name], y)
                      for name in CONDITIONS if name in r50 and name in dermlip}

    did = {}
    for left, right in (("C1L", "BB"), ("C3L", "BB"), ("C3S", "BB"), ("R3", "C3L")):
        gap = {enc: roc_auc_score(y, tables[left]) - roc_auc_score(y, tables[right])
               for enc, tables in (("r50", r50), ("dermlip", dermlip))}
        did[f"{left}-{right}"] = dict(gap_r50=float(gap["r50"]),
                                      gap_dermlip=float(gap["dermlip"]),
                                      difference_in_differences=float(gap["dermlip"] - gap["r50"]))

    payload = dict(
        n=int(len(y)),
        encoder_effect_dermlip_minus_r50=encoder_effect,
        cost_of_concept_mediation=did,
        note=("positive encoder effect = the domain-pretrained encoder scores higher on the same "
              "cases with the same folds. The difference-in-differences asks whether the "
              "bottleneck-vs-black-box gap changes with the encoder; a value near zero means the "
              "encoder shifts every condition together."),
    )
    (OUT / "cross_encoder.json").write_text(cfgmod.dump_json(payload))
    for name, record in encoder_effect.items():
        print(f"dermlip-r50 {name:5s} {record['point']:+.4f} "
              f"[{record['low']:+.4f}, {record['high']:+.4f}]")
    print()
    for name, record in did.items():
        print(f"DiD {name:9s} r50 {record['gap_r50']:+.4f}  dermlip "
              f"{record['gap_dermlip']:+.4f}  DiD {record['difference_in_differences']:+.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
