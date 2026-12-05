"""Session 24 analysis — decision-grade contrasts for the powered re-evaluation.

Reads the out-of-fold predictions written by ``scripts/session24_powered_eval.py`` and applies the
analysis plan fixed in ``research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`` §6:

* per-condition metrics per repeat (AUROC, log-loss, Brier, balanced accuracy, calibration slope);
* paired contrasts on repeat-averaged predictions with a case-level cluster bootstrap (B=2000);
* non-inferiority / equivalence / inferiority verdicts at delta = 0.02 and 0.05 (TOST);
* Holm correction over the six declared AUROC contrasts;
* a power statement derived from the observed paired variance.

Usage:
    .venv/bin/python scripts/session24_analysis.py [--encoder r50] [--encoder dermlip]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402

OUT = ROOT / "reports" / "session24_powered"
BOOT_N = 2000
BOOT_SEED = 0
MARGINS = (0.02, 0.05)
#: Declared confirmatory family (protocol §4). Direction is (left - right).
FAMILY = [
    ("H-A1", "C1L", "BB"),
    ("H-A2", "C3S", "BB"),
    ("H-B1", "C3L", "C1L"),
    ("H-C1", "R3", "C3L"),
    ("H-C3", "R3", "R3perm"),
]
#: Secondary / exploratory contrasts. Reported with their own intervals, NOT multiplicity-corrected
#: and never used to overturn a confirmatory verdict.
SECONDARY = [
    ("S-1", "C3L", "BB"),
    ("S-2", "C1S", "BB"),
    ("S-3", "R3S", "C3S"),
    ("S-4", "R7", "C1L"),
    ("S-5", "OR7", "BB"),
    ("S-6", "OR7", "C1L"),
    ("S-7", "R3perm", "R3"),
    ("S-8", "C1S", "C1L"),
]
DISPLAY_ORDER = ["RULE", "OR7", "OR3", "BB", "C1L", "C3L", "C1S", "C3S",
                 "R7", "R3", "R3S", "R3perm"]


def calibration_slope(proba: np.ndarray, y: np.ndarray) -> float:
    logits = np.log(np.clip(proba, 1e-6, 1 - 1e-6) / (1 - np.clip(proba, 1e-6, 1 - 1e-6)))
    model = LogisticRegression(C=1e6, max_iter=1000).fit(logits.reshape(-1, 1), y)
    return float(model.coef_[0, 0])


def metrics(proba: np.ndarray, y: np.ndarray, threshold: float = 0.5) -> dict[str, float]:
    predicted = (proba >= threshold).astype(int)
    positives = y == 1
    sensitivity = float(predicted[positives].mean()) if positives.any() else float("nan")
    specificity = float(1 - predicted[~positives].mean()) if (~positives).any() else float("nan")
    return dict(
        auroc=float(roc_auc_score(y, proba)),
        log_loss=float(log_loss(y, np.clip(proba, 1e-9, 1 - 1e-9), labels=[0, 1])),
        brier=float(brier_score_loss(y, proba)),
        balanced_accuracy=float(np.nanmean([sensitivity, specificity])),
        sensitivity=sensitivity,
        specificity=specificity,
        calibration_slope=calibration_slope(proba, y),
        mean_predicted=float(proba.mean()),
    )


def bootstrap_difference(proba_a: np.ndarray, proba_b: np.ndarray, y: np.ndarray,
                         seed: int = BOOT_SEED, n_boot: int = BOOT_N):
    rng = np.random.default_rng(seed)
    n = len(y)
    draws = []
    for _ in range(n_boot):
        index = rng.integers(0, n, n)
        if y[index].min() == y[index].max():
            continue
        draws.append(roc_auc_score(y[index], proba_a[index])
                     - roc_auc_score(y[index], proba_b[index]))
    draws = np.asarray(draws)
    point = float(roc_auc_score(y, proba_a) - roc_auc_score(y, proba_b))
    return dict(point=point, low=float(np.percentile(draws, 2.5)),
                high=float(np.percentile(draws, 97.5)), sd=float(draws.std(ddof=1)),
                frac_le_zero=float((draws <= 0).mean()), n_boot=int(draws.size))


def verdict(low: float, high: float, delta: float) -> str:
    """The protocol's decision rule (§4). Order matters: inferiority/superiority first."""
    if high < -delta:
        return f"inferior at {delta}"
    if low > delta:
        return f"superior at {delta}"
    if low > -delta and high < delta:
        return f"equivalent at {delta}"
    return f"inconclusive at {delta}"


def holm(p_values: list[tuple[str, float]], alpha: float = 0.05) -> list[dict]:
    """Holm step-down over the declared family, full precision, no p-floor."""
    ordered = sorted(p_values, key=lambda item: item[1])
    m = len(ordered)
    out, running = [], 0.0
    for rank, (name, p) in enumerate(ordered):
        adjusted = max(running, min(1.0, (m - rank) * p))
        running = adjusted
        out.append(dict(contrast=name, p=p, p_holm=adjusted, significant=adjusted < alpha))
    return out


def tost_p_value(draws: np.ndarray, delta: float) -> tuple[float, float]:
    """One-sided bootstrap p-values for the two TOST hypotheses."""
    lower = float(np.mean(draws <= -delta))      # H0: difference <= -delta
    upper = float(np.mean(draws >= delta))       # H0: difference >= +delta
    return lower, upper


def analyse(encoder: str) -> dict:
    with np.load(OUT / f"oof_predictions_{encoder}.npz") as handle:
        oof = {key: handle[key] for key in handle.files}
    results = json.loads((OUT / f"results_{encoder}.json").read_text())
    names = sorted({key.split("__r")[0] for key in oof})
    repeats = sorted({int(key.split("__r")[1]) for key in oof})

    frame = __import__("pandas").read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    y = frame["y"].to_numpy()

    # ---- per-condition, per-repeat metrics
    per_repeat: dict[str, dict[str, float]] = {}
    for name in names:
        per_repeat[name] = {}
        for repeat in repeats:
            per_repeat[name][f"r{repeat}"] = metrics(oof[f"{name}__r{repeat}"], y)

    averaged = {name: np.mean([oof[f"{name}__r{r}"] for r in repeats], axis=0) for name in names}
    summary = {}
    for name in names:
        values = per_repeat[name]
        summary[name] = {
            key: dict(mean=float(np.mean([v[key] for v in values.values()])),
                      sd_across_repeats=float(np.std([v[key] for v in values.values()], ddof=1)),
                      on_averaged=float(metrics(averaged[name], y)[key]))
            for key in ("auroc", "log_loss", "brier", "balanced_accuracy",
                        "calibration_slope", "sensitivity", "specificity")
        }

    # ---- declared contrasts
    contrasts = {}
    for cid, left, right in FAMILY + SECONDARY:
        if left not in averaged or right not in averaged:
            continue
        boot = bootstrap_difference(averaged[left], averaged[right], y)
        draws = None
        rng = np.random.default_rng(BOOT_SEED)
        draws = []
        for _ in range(BOOT_N):
            index = rng.integers(0, len(y), len(y))
            if y[index].min() == y[index].max():
                continue
            draws.append(roc_auc_score(y[index], averaged[left][index])
                         - roc_auc_score(y[index], averaged[right][index]))
        draws = np.asarray(draws)
        low_p, high_p = tost_p_value(draws, MARGINS[0])
        p_two_sided = float(min(1.0, 2 * min((draws <= 0).mean(), (draws >= 0).mean())))
        p_two_sided = max(p_two_sided, 1.0 / (draws.size + 1))
        rng_ll = np.random.default_rng(BOOT_SEED)
        ll_draws = []
        for _ in range(BOOT_N):
            index = rng_ll.integers(0, len(y), len(y))
            if y[index].min() == y[index].max():
                continue
            ll_draws.append(
                log_loss(y[index], np.clip(averaged[left][index], 1e-9, 1 - 1e-9), labels=[0, 1])
                - log_loss(y[index], np.clip(averaged[right][index], 1e-9, 1 - 1e-9), labels=[0, 1]))
        ll_draws = np.asarray(ll_draws)
        n = len(y)
        record = dict(
            left=left, right=right, **boot,
            verdicts={f"delta_{d}": verdict(boot["low"], boot["high"], d) for d in MARGINS},
            tost_p={f"delta_{MARGINS[0]}_one_sided": [low_p, high_p]},
            p_two_sided=p_two_sided,
            auroc_left=float(roc_auc_score(y, averaged[left])),
            auroc_right=float(roc_auc_score(y, averaged[right])),
            log_loss_left=float(metrics(averaged[left], y)["log_loss"]),
            log_loss_right=float(metrics(averaged[right], y)["log_loss"]),
            calibration_slope_left=float(metrics(averaged[left], y)["calibration_slope"]),
            calibration_slope_right=float(metrics(averaged[right], y)["calibration_slope"]),
            delta_log_loss=float(metrics(averaged[left], y)["log_loss"]
                                 - metrics(averaged[right], y)["log_loss"]),
            delta_log_loss_ci=[float(np.percentile(ll_draws, 2.5)),
                               float(np.percentile(ll_draws, 97.5))],
            delta_brier=float(metrics(averaged[left], y)["brier"]
                              - metrics(averaged[right], y)["brier"]),
            family="confirmatory" if cid.startswith("H-") else "secondary",
        )
        # power: cases needed for 80% power at each margin, from the observed paired variance
        sigma_case = boot["sd"] * np.sqrt(n)
        record["power"] = {
            f"delta_{d}": dict(
                cases_for_80pct_power=float((1.959964 + 0.841621) ** 2
                                            * sigma_case ** 2 / d ** 2),
                observed_cases=n,
                detectable_at_80pct_power=float((1.959964 + 0.841621) * boot["sd"]))
            for d in MARGINS
        }
        contrasts[cid] = record

    holm_records = holm([(cid, contrasts[cid]["p_two_sided"])
                        for cid in contrasts if cid.startswith("H-")]) if contrasts else []

    payload = dict(
        encoder=encoder,
        n_cases=int(len(y)),
        n_repeats=len(repeats),
        prevalence=float(y.mean()),
        conditions=summary,
        contrasts=contrasts,
        holm_equivalent_tests=holm_records,
        ledger=results["ledger"],
        display_order=DISPLAY_ORDER,
    )
    (OUT / f"analysis_{encoder}.json").write_text(cfgmod.dump_json(payload))

    rows = ["condition,auroc,auroc_sd,log_loss,brier,balanced_accuracy,calibration_slope"]
    for name in DISPLAY_ORDER:
        if name not in summary:
            continue
        s = summary[name]
        rows.append(f"{name},{s['auroc']['on_averaged']:.4f},{s['auroc']['sd_across_repeats']:.4f},"
                    f"{s['log_loss']['on_averaged']:.4f},{s['brier']['on_averaged']:.4f},"
                    f"{s['balanced_accuracy']['on_averaged']:.4f},"
                    f"{s['calibration_slope']['on_averaged']:.3f}")
    (OUT / f"condition_metrics_{encoder}.csv").write_text("\n".join(rows) + "\n")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--encoder", action="append", default=None)
    args = parser.parse_args()
    encoders = args.encoder or ["r50", "dermlip"]
    for encoder in encoders:
        path = OUT / f"oof_predictions_{encoder}.npz"
        if not path.is_file():
            print(f"skip {encoder}: {path.name} absent")
            continue
        payload = analyse(encoder)
        print(f"\n=== {encoder} (n={payload['n_cases']}, repeats={payload['n_repeats']}) ===")
        for name in DISPLAY_ORDER:
            if name in payload["conditions"]:
                s = payload["conditions"][name]
                print(f"  {name:7s} AUROC {s['auroc']['on_averaged']:.4f} "
                      f"(repeat SD {s['auroc']['sd_across_repeats']:.4f})  "
                      f"logloss {s['log_loss']['on_averaged']:.4f}")
        print("  contrasts:")
        for cid, record in payload["contrasts"].items():
            print(f"    {cid} {record['left']}-{record['right']}: "
                  f"{record['point']:+.4f} [{record['low']:+.4f}, {record['high']:+.4f}]  "
                  f"{record['verdicts']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
