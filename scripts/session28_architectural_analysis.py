"""Session 28 analysis — architecture contrasts and the pre-registered verdict rules.

Reads ``reports/session28_architectural_baselines/oof_predictions_*.npz`` plus the Session-24
out-of-fold predictions (for the conditions not re-fitted), and applies
``research_audit/PROTOCOL_ADDENDUM_S28.md`` §S28-H2…H4 mechanically:

* declared family H-D0…H-D4: paired case bootstrap, TOST at 0.02 and 0.05, Holm correction;
* the H2 decision rule (does any architecture supersede the "head family" row?);
* the H3 gap-closure rule (how much of ``OR7 − C1L`` is label-head capacity?);
* the H4 leakage anchor, reported and never allowed into a family.

Usage
-----
    .venv/bin/python scripts/session28_architectural_analysis.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


s24 = _load("session24_powered_eval", "session24_powered_eval.py")
analysis = _load("session24_analysis", "session24_analysis.py")
from concept_cbm import config as cfgmod  # noqa: E402

S28 = ROOT / "reports" / "session28_architectural_baselines"
S24 = ROOT / "reports" / "session24_powered"
MARGINS = (0.02, 0.05)

#: Declared family (protocol S28-H2). Direction is (left - right).
FAMILY = [
    ("H-D0", "CEM7", "C1S"),
    ("H-D1", "CEM7", "C1L"),
    ("H-D2", "CEM7", "BB"),
    ("H-D3", "C1MLP7", "C1L"),
    ("H-D4", "C1DIST7", "C1L"),
]
#: Reported, never in the family (protocol S28-H4).
EXPLORATORY = [
    ("X-1", "C1HYB7", "BB"),
    ("X-2", "C1HYB7", "C1L"),
    ("X-3", "OR7", "CEM7"),
    ("X-4", "OR7", "C1MLP7"),
    ("X-5", "C1S", "C1L"),
]


def load_predictions(encoder: str) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    with np.load(S28 / f"oof_predictions_{encoder}.npz") as handle:
        new = {key: handle[key] for key in handle.files}
    with np.load(S24 / f"oof_predictions_{encoder}.npz") as handle:
        old = {key: handle[key] for key in handle.files}
    return new, old


def averaged(source: dict[str, np.ndarray], name: str, repeats: int = 10) -> np.ndarray | None:
    keys = [f"{name}__r{r}" for r in range(repeats)]
    if not all(key in source for key in keys):
        return None
    return np.mean([source[key] for key in keys], axis=0)


def analyse(encoder: str) -> dict:
    frame = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    y = frame["y"].to_numpy()
    new, old = load_predictions(encoder)
    conditions = ["BB", "C1L", "C1S", "CEM7", "C1MLP7", "C1DIST7", "C1HYB7", "OR7"]
    predictions = {}
    for name in conditions:
        value = averaged(new, name)
        if value is None:
            value = averaged(old, name)
        if value is not None:
            predictions[name] = value

    def pick(name: str, repeat: int) -> np.ndarray:
        key = f"{name}__r{repeat}"
        return new[key] if key in new else old[key]

    summary = {}
    for name, proba in predictions.items():
        predicted = (proba >= 0.5).astype(int)
        summary[name] = dict(
            auroc=float(roc_auc_score(y, proba)),
            accuracy=float((predicted == y).mean()),
            log_loss=float(log_loss(y, np.clip(proba, 1e-9, 1 - 1e-9), labels=[0, 1])),
            auroc_sd_across_repeats=float(np.std(
                [roc_auc_score(y, pick(name, r)) for r in range(10)], ddof=1)),
        )

    contrasts = {}
    for cid, left, right in FAMILY + EXPLORATORY:
        if left not in predictions or right not in predictions:
            continue
        record = analysis.bootstrap_difference(predictions[left], predictions[right], y)
        rng = np.random.default_rng(analysis.BOOT_SEED)
        draws = []
        for _ in range(analysis.BOOT_N):
            index = rng.integers(0, len(y), len(y))
            if y[index].min() == y[index].max():
                continue
            draws.append(roc_auc_score(y[index], predictions[left][index])
                         - roc_auc_score(y[index], predictions[right][index]))
        draws = np.asarray(draws)
        low_p, high_p = analysis.tost_p_value(draws, MARGINS[0])
        p_two = float(min(1.0, 2 * min((draws <= 0).mean(), (draws >= 0).mean())))
        sigma = record["sd"] * np.sqrt(len(y))
        contrasts[cid] = dict(
            left=left, right=right, **record,
            verdicts={f"delta_{d}": analysis.verdict(record["low"], record["high"], d)
                      for d in MARGINS},
            tost_p={"delta_0.02": [low_p, high_p]},
            p_two_sided=max(p_two, 1.0 / (draws.size + 1)),
            auroc_left=summary[left]["auroc"], auroc_right=summary[right]["auroc"],
            accuracy_left=summary[left]["accuracy"], accuracy_right=summary[right]["accuracy"],
            power=dict(observed_cases=int(len(y)),
                       detectable_at_80pct_power=float((1.959964 + 0.841621) * record["sd"]),
                       cases_for_80pct_power_at_0p05=float(
                           (1.959964 + 0.841621) ** 2 * sigma ** 2 / 0.05 ** 2)),
            family="declared" if cid.startswith("H-") else "exploratory",
        )

    holm_records = analysis.holm([(cid, contrasts[cid]["p_two_sided"])
                                 for cid in contrasts if cid.startswith("H-")])

    # ---- protocol S28-H2 decision rule ------------------------------------------------------
    declared = [cid for cid in contrasts if cid.startswith("H-")]
    superior = [cid for cid in declared
                if contrasts[cid]["verdicts"]["delta_0.05"].startswith("superior")]
    inferior = [cid for cid in declared
                if contrasts[cid]["verdicts"]["delta_0.05"].startswith("inferior")]
    equivalent_at_002 = [cid for cid in declared
                         if contrasts[cid]["verdicts"]["delta_0.02"].startswith("equivalent")]
    h2 = dict(
        superior_at_0_05=superior,
        inferior_at_0_05=inferior,
        equivalent_at_0_02=equivalent_at_002,
        supersedes_head_family_row=bool(superior or inferior),
        verdict=(
            "architecture-conditional: the §6.3 head-family row is superseded and the abstract's "
            "equivalence claim must name the architecture" if (superior or inferior) else
            "unchanged: no declared architecture contrast is non-equivalent at 0.05; the "
            "equivalence claim stands with the architecture control added"),
    )

    # ---- protocol S28-H3 decision rule ------------------------------------------------------
    if "OR7" in predictions and "C1L" in predictions:
        gap = summary["OR7"]["auroc"] - summary["C1L"]["auroc"]
        concept_only = {name: summary[name]["auroc"] for name in conditions
                        if name not in ("BB", "OR7", "C1HYB7") and name in summary}
        best_name = max(concept_only, key=concept_only.get)
        best_gap = summary["OR7"]["auroc"] - concept_only[best_name]
        closure = float(1 - best_gap / gap) if gap > 0 else float("nan")
        h3 = dict(
            or7_minus_c1l=float(gap), best_concept_only=best_name,
            or7_minus_best=float(best_gap), gap_closed_fraction=closure,
            rule=(">=50% closed -> replace §6.3's 'concept prediction' sentence with the measured "
                  "split; <25% closed -> the sentence stands with this control cited"),
            verdict=("head capacity explains the gap" if closure >= 0.5 else
                     "the sentence stands: label-head capacity does not explain the gap"
                     if closure < 0.25 else "partial: report the split without changing direction"),
        )
    else:
        h3 = {}

    payload = dict(
        encoder=encoder, n_cases=int(len(y)), prevalence=float(y.mean()),
        conditions=summary, contrasts=contrasts,
        holm_declared=holm_records, h2=h2, h3=h3,
        ceiling=dict(source="reports/session27_consistency_bound/consistency_bound.json",
                     three_level_ceiling=0.97378),
        concept_accuracy=json.loads((S28 / f"results_{encoder}.json").read_text())["concept_accuracy"],
        h1_gate=json.loads((S28 / f"results_{encoder}.json").read_text())["h1_gate"],
    )
    (S28 / f"analysis_{encoder}.json").write_text(cfgmod.dump_json(payload))

    rows = ["condition,auroc,auroc_sd,accuracy,log_loss,or7_gap,accuracy_gap_to_bound"]
    for name in ["OR7", "CEM7", "C1DIST7", "C1S", "C1L", "C1MLP7", "C1HYB7", "BB"]:
        if name not in summary:
            continue
        s = summary[name]
        rows.append(f"{name},{s['auroc']:.4f},{s['auroc_sd_across_repeats']:.4f},"
                    f"{s['accuracy']:.4f},{s['log_loss']:.4f},"
                    f"{summary['OR7']['auroc'] - s['auroc']:+.4f},"
                    f"{0.97378 - s['accuracy']:+.4f}")
    (S28 / f"condition_metrics_{encoder}.csv").write_text("\n".join(rows) + "\n")
    return payload


def main() -> int:
    for encoder in ("r50", "dermlip"):
        if not (S28 / f"oof_predictions_{encoder}.npz").is_file():
            print(f"skip {encoder}: no Session-28 predictions")
            continue
        payload = analyse(encoder)
        print(f"\n=== {encoder} (n={payload['n_cases']}) ===")
        for name, s in payload["conditions"].items():
            print(f"  {name:8s} AUROC {s['auroc']:.4f}  acc {s['accuracy']:.4f}")
        for cid, record in payload["contrasts"].items():
            print(f"  {cid:5s} {record['left']}-{record['right']}: {record['point']:+.4f} "
                  f"[{record['low']:+.4f}, {record['high']:+.4f}] {record['verdicts']}")
        print("  H2:", payload["h2"]["verdict"])
        print("  H3:", {k: v for k, v in payload["h3"].items() if k != "rule"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
