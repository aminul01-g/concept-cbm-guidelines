#!/usr/bin/env python3
"""Session 13 — oracle-concept bottleneck information-loss audit.

Measures the matched-convention oracle ceiling that no historical artifact contains: a label
head on the **true** C3 concepts, tuned exactly as the shipped pipeline tunes its label head,
against the frozen shipped C3 bottleneck on the identical corrected test cases.

Everything here is a read of frozen artifacts plus train-only fits:

* checkpoints are replayed from their stored coefficients (``confirmatory.apply_checkpoint``);
* the one new fit is the C3 oracle label head, tuned on validation per ``models.tune_c``;
* checkpoint identity is checked by refitting the pipeline and comparing coefficients back to
  the stored arrays -- no checkpoint is written, moved or modified;
* every input cache, checkpoint and the split manifest is SHA-256-checked against the digests
  recorded in the evidence dossier before anything is computed.

Writes ``reports/session13_oracle_bottleneck_results.json`` and refuses to overwrite it.
Protocol: ``reports/session13_oracle_bottleneck_protocol.md`` (written first).

Run from the repository root::

    .venv/bin/python scripts/session13_oracle_bottleneck.py
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confirmmod  # noqa: E402
from concept_cbm import experiments as expmod      # noqa: E402
from concept_cbm import features as featmod        # noqa: E402
from concept_cbm import metrics as metricsmod      # noqa: E402
from concept_cbm import models as modelsmod        # noqa: E402

# Schema order: the column order of the cached concept matrices, shared by every split.
CONCEPTS: tuple[str, ...] = (
    "pigment_network",
    "streaks",
    "pigmentation",
    "regression_structures",
    "dots_and_globules",
    "blue_whitish_veil",
    "vascular_structures",
)
C3_BANK = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]
C3_INDICES = [CONCEPTS.index(cid) for cid in C3_BANK]
ALL_INDICES = list(range(len(CONCEPTS)))
LEVELS = 3
C_GRID = [0.01, 0.1, 1.0, 10.0]

CACHE = {
    "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
    "valid": "valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz",
    "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
}
CACHE_SHA = {
    "train": "98a38530901cf68f3475bcf4ec7f4e30c52b84434d9d057846a58595978ff57e",
    "valid": "7dd19e23ed12c9c5510cf3a9a3cbfc41b871724a748e103673f3315741bd3916",
    "test": "423656d8213c6d447bf2c1d8e97021503adbb6c05deb6a929885a3bb8c7b4147",
}
CHECKPOINT_DIR = ROOT / "experiments" / "prospective_v2" / "checkpoints"
CHECKPOINT_SHA = {
    "C0": "001e4b48ede6549324eef12f45c87d630f1bb9da88c4dde639b5203c6a4d6f1d",
    "C1": "bad45aedf5e0e897ed5b2c82521dcaf94c692234b54230640cc78f632370b93c",
    "C3": "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc",
    "oracle": "24a9c583bb939ab39f3ede2e4cb61e9472011c04e6d099cc5d7b240b8d8a82ed",
}
MANIFEST = ROOT / "data" / "manifests" / "primary_splits.csv"
MANIFEST_SHA = "5bfae41ba0e96953ca97c7c7045c46f76349f4b5589c921ab5438a58bbcbad1e"

PROTOCOL = ROOT / "reports" / "session13_oracle_bottleneck_protocol.md"
OUTPUT = ROOT / "reports" / "session13_oracle_bottleneck_results.json"

# Exact recomputations are deterministic in this environment and must agree to rounding noise;
# 4-dp historical values are compared at their recorded precision.
TOL_EXACT = 5e-7
TOL_ROUNDED = 5e-5
BOOT_N, BOOT_SEED = 2000, 0

#: Expected reproductions, from the dossier and prospective manifest. Checks, not results.
ANCHORS = [
    ("predicted_C3_checkpoint", 0.697178, TOL_EXACT),
    ("predicted_C1_checkpoint", 0.700229, TOL_EXACT),
    ("features_only_C0_checkpoint", 0.745233, TOL_EXACT),
    ("oracle_all7_tuned_checkpoint", 0.9416, TOL_ROUNDED),
    ("oracle_C3_fixed_C1", 0.913806, TOL_EXACT),
    ("oracle_all7_fixed_C1", 0.940885, TOL_EXACT),
]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return result.stdout.strip()


def _auc(y_true: np.ndarray, score: np.ndarray) -> float:
    return metricsmod.auc(y_true, score)


def _logistic_proba(arrays: dict, features: np.ndarray) -> np.ndarray:
    logit = features @ arrays["label_coef"][0] + arrays["label_intercept"][0]
    return 1.0 / (1.0 + np.exp(-logit))


def _concept_matrix(arrays: dict, x: np.ndarray, n_levels: int = LEVELS) -> np.ndarray:
    """Concept-probability matrix from stored head coefficients.

    Mirrors ``confirmatory.apply_checkpoint``'s concept block. Kept here because the
    checkpoint replay stops at the class probability and the C-grid panel needs the matrix.
    The two paths are asserted equal on the test split before either is used.
    """
    keys = sorted(
        int(k.split("_")[1]) for k in arrays if k.startswith("concept_") and k.endswith("_coef")
    )
    blocks = []
    for j in keys:
        if f"concept_{j}_const" in arrays:
            blocks.append(np.tile(arrays[f"concept_{j}_const"], (len(x), 1)))
            continue
        coef = arrays[f"concept_{j}_coef"]
        intercept = arrays[f"concept_{j}_intercept"]
        classes = arrays[f"concept_{j}_classes"].astype(int)
        logits = x @ coef.T + intercept
        block = np.zeros((len(x), n_levels))
        if coef.shape[0] == 1:
            positive = 1.0 / (1.0 + np.exp(-logits[:, 0]))
            block[:, classes[1]] = positive
            block[:, classes[0]] = 1.0 - positive
        else:
            shifted = logits - logits.max(axis=1, keepdims=True)
            exponent = np.exp(shifted)
            block[:, classes] = exponent / exponent.sum(axis=1, keepdims=True)
        blocks.append(block)
    matrix = np.concatenate(blocks, axis=1).reshape(len(x), -1, n_levels)
    totals = matrix.sum(axis=2, keepdims=True)
    totals[totals == 0] = 1.0
    return (matrix / totals).reshape(len(x), -1)


def _tuned_oracle(store: dict, indices: list[int]) -> dict:
    """Label head on true one-hot levels of ``indices``, C tuned on validation only."""
    design = {
        s: modelsmod.onehot_levels(store[s]["c"][:, indices], LEVELS)
        for s in ("train", "valid", "test")
    }
    y = {s: store[s]["y"] for s in ("train", "valid", "test")}
    losses, coarse = [], []
    for c in C_GRID:
        head = LogisticRegression(C=c, max_iter=5000).fit(design["train"], y["train"])
        losses.append(
            float(log_loss(y["valid"], head.predict_proba(design["valid"])[:, 1], labels=[0, 1]))
        )
        coarse.append(head)
    selected = modelsmod.tune_c(design["train"], y["train"], design["valid"], y["valid"])
    if selected != C_GRID[int(np.argmin(losses))]:
        raise AssertionError(
            f"grid scan and models.tune_c disagree on C: {selected} vs {C_GRID[int(np.argmin(losses))]}"
        )
    head = LogisticRegression(C=selected, max_iter=5000).fit(design["train"], y["train"])
    return {
        "C_label": float(selected),
        "C_grid": list(C_GRID),
        "valid_log_loss_by_C": [round(v, 8) for v in losses],
        "proba": head.predict_proba(design["test"])[:, 1],
        "coef": head.coef_,
        "intercept": head.intercept_,
    }


def _fixed_oracle(store: dict, indices: list[int], c: float) -> np.ndarray:
    design = {s: modelsmod.onehot_levels(store[s]["c"][:, indices], LEVELS) for s in ("train", "test")}
    head = LogisticRegression(C=c, max_iter=5000).fit(design["train"], store["train"]["y"])
    return head.predict_proba(design["test"])[:, 1]


def _compare(y_test: np.ndarray, a: np.ndarray, b: np.ndarray) -> dict:
    result = metricsmod.paired_difference(y_test, a, b, n=BOOT_N, seed=BOOT_SEED)
    return {
        "auroc_a": round(_auc(y_test, a), 6),
        "auroc_b": round(_auc(y_test, b), 6),
        "observed_diff": round(_auc(y_test, a) - _auc(y_test, b), 6),
        "mean_diff": float(result.mean),
        "se": float(result.std_error),
        "ci_low": float(result.ci_low),
        "ci_high": float(result.ci_high),
        "n_resamples": int(result.n_resamples),
        "p_value_percentile_bootstrap": (
            None if not np.isfinite(result.p_value) else float(result.p_value)
        ),
        "resampling_unit": "case",
        "bootstrap_seed": BOOT_SEED,
    }


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite the existing {OUTPUT.relative_to(ROOT)}")

    warnings.filterwarnings("ignore", category=FutureWarning)

    # ------------------------------------------------------------------ input integrity
    input_rows = []
    for split, name in CACHE.items():
        path = ROOT / "data" / "features" / name
        actual = _sha256(path)
        input_rows.append(
            dict(kind="feature_cache", split=split, path=str(path.relative_to(ROOT)),
                 expected=CACHE_SHA[split], actual=actual, match=actual == CACHE_SHA[split])
        )
    checkpoint_arrays = {}
    for name in ("C0", "C1", "C3", "oracle"):
        path = CHECKPOINT_DIR / f"{name}.npz"
        actual = _sha256(path)
        input_rows.append(
            dict(kind="checkpoint", split=name, path=str(path.relative_to(ROOT)),
                 expected=CHECKPOINT_SHA[name], actual=actual, match=actual == CHECKPOINT_SHA[name])
        )
        checkpoint_arrays[name] = confirmmod.load_checkpoint(CHECKPOINT_DIR, name)
    manifest_actual = _sha256(MANIFEST)
    input_rows.append(
        dict(kind="split_manifest", split="all", path=str(MANIFEST.relative_to(ROOT)),
             expected=MANIFEST_SHA, actual=manifest_actual, match=manifest_actual == MANIFEST_SHA)
    )
    if not all(row["match"] for row in input_rows):
        bad = [row["path"] for row in input_rows if not row["match"]]
        raise SystemExit(f"input hash mismatch, refusing to compute against moved artifacts: {bad}")

    store = {}
    for split, name in CACHE.items():
        with np.load(ROOT / "data" / "features" / name) as handle:
            store[split] = {"X": handle["X"], "y": handle["y"].astype(int), "c": handle["c"].astype(int)}

    frame = pd.read_csv(MANIFEST)
    level_columns = [f"{cid}_lvl" for cid in CONCEPTS]
    split_rows = []
    case_order = {}
    for split, name in CACHE.items():
        rows = frame.loc[frame["split"] == split]
        digest = featmod.split_digest(rows["case_num"].tolist(), split)
        seq = ",".join(str(c) for c in rows["case_num"].tolist())
        case_order[split] = hashlib.sha256(seq.encode()).hexdigest()
        y_in_order = bool((rows["y"].to_numpy(dtype=int) == store[split]["y"]).all())
        c_in_order = bool((rows[level_columns].to_numpy(dtype=int) == store[split]["c"]).all())
        split_rows.append(
            dict(split=split, n=len(rows), digest=digest, digest_in_cache_name=digest in name,
                 labels_aligned_in_order=y_in_order, concepts_aligned_in_order=c_in_order,
                 case_order_sha256=case_order[split])
        )
    if not all(r["digest_in_cache_name"] and r["labels_aligned_in_order"] and r["concepts_aligned_in_order"] for r in split_rows):
        raise SystemExit(f"split alignment failed, refusing to compute: {split_rows}")

    # ------------------------------------------------------------------ representations
    projection = modelsmod.fit_projection(store["train"]["X"])
    z = {split: projection(store[split]["X"]) for split in ("train", "valid", "test")}
    y_test = store["test"]["y"]

    # ------------------------------------------------------------------ frozen replays
    replays = {
        "predicted_C3_checkpoint": confirmmod.apply_checkpoint(
            checkpoint_arrays["C3"], z["test"], "concept_probabilities"),
        "predicted_C1_checkpoint": confirmmod.apply_checkpoint(
            checkpoint_arrays["C1"], z["test"], "concept_probabilities"),
        "features_only_C0_checkpoint": confirmmod.apply_checkpoint(
            checkpoint_arrays["C0"], z["test"], "projected_features"),
        "oracle_all7_tuned_checkpoint": confirmmod.apply_checkpoint(
            checkpoint_arrays["oracle"], z["test"], "onehot_true_concepts", levels=store["test"]["c"]),
    }
    # The matrix helper must agree with the reference replay before the C-grid uses it.
    matrix_consistency = []
    for name in ("C1", "C3"):
        matrix = _concept_matrix(checkpoint_arrays[name], z["test"])
        manual = _logistic_proba(checkpoint_arrays[name], matrix)
        diff = float(np.max(np.abs(manual - replays[f"predicted_{name}_checkpoint"])))
        matrix_consistency.append(dict(condition=name, max_abs_diff=diff, passed=diff <= 1e-12))

    # ------------------------------------------------------------------ new fits
    oracle_c3 = _tuned_oracle(store, C3_INDICES)
    oracle_all7 = _tuned_oracle(store, ALL_INDICES)
    oracle_c3_fixed = _fixed_oracle(store, C3_INDICES, 1.0)
    oracle_all7_fixed = _fixed_oracle(store, ALL_INDICES, 1.0)

    # ------------------------------------------------------------------ pipeline refits
    levels = {s: store[s]["c"] for s in ("train", "valid", "test")}
    y_all = {s: store[s]["y"] for s in ("train", "valid", "test")}
    refit_c3 = expmod.run_linear_cbm("C3_refit", C3_BANK, CONCEPTS, levels, z, y_all)
    refit_c1 = expmod.run_linear_cbm("C1_refit", list(CONCEPTS), CONCEPTS, levels, z, y_all)
    oracle_refit_proba, oracle_refit_hp = expmod.run_oracle(
        levels["train"], y_all["train"], levels["valid"], y_all["valid"], levels["test"]
    )
    oracle_refit_head = LogisticRegression(C=oracle_refit_hp["C_label"], max_iter=5000).fit(
        modelsmod.onehot_levels(levels["train"], LEVELS), y_all["train"]
    )

    refit_checks = []
    for name, refit, arrays in (("C3", refit_c3, checkpoint_arrays["C3"]), ("C1", refit_c1, checkpoint_arrays["C1"])):
        proba_diff = float(np.max(np.abs(refit.test_proba - replays[f"predicted_{name}_checkpoint"])))
        label_head = refit.head.cbm.label_head
        coef_diff = float(np.max(np.abs(label_head.coef_ - arrays["label_coef"])))
        intercept_diff = float(np.max(np.abs(label_head.intercept_ - arrays["label_intercept"])))
        head_diffs = []
        for j, (kind, head) in enumerate(refit.concept_heads):
            if kind == "lr":
                head_diffs.append(float(np.max(np.abs(head.coef_ - arrays[f"concept_{j}_coef"]))))
                head_diffs.append(float(np.max(np.abs(head.intercept_ - arrays[f"concept_{j}_intercept"]))))
            else:
                head_diffs.append(float(np.max(np.abs(head - arrays[f"concept_{j}_const"]))))
        refit_checks.append(dict(
            condition=name,
            max_abs_test_proba_diff=proba_diff,
            max_abs_label_coef_diff=coef_diff,
            max_abs_label_intercept_diff=intercept_diff,
            max_abs_concept_head_diff=float(max(head_diffs)) if head_diffs else None,
            passed=proba_diff <= TOL_EXACT and coef_diff <= TOL_EXACT and intercept_diff <= TOL_EXACT
            and (not head_diffs or max(head_diffs) <= TOL_EXACT),
        ))
    oracle_proba_diff = float(np.max(np.abs(oracle_refit_proba - replays["oracle_all7_tuned_checkpoint"])))
    oracle_coef_diff = float(np.max(np.abs(oracle_refit_head.coef_ - checkpoint_arrays["oracle"]["label_coef"])))
    oracle_intercept_diff = float(np.max(np.abs(
        oracle_refit_head.intercept_ - checkpoint_arrays["oracle"]["label_intercept"])))
    refit_checks.append(dict(
        condition="oracle_all7",
        max_abs_test_proba_diff=oracle_proba_diff,
        max_abs_label_coef_diff=oracle_coef_diff,
        max_abs_label_intercept_diff=oracle_intercept_diff,
        max_abs_concept_head_diff=None,
        passed=oracle_proba_diff <= TOL_EXACT and oracle_coef_diff <= TOL_EXACT
        and oracle_intercept_diff <= TOL_EXACT,
    ))

    # ------------------------------------------------------------------ C-grid panel
    onehot_c3 = {s: modelsmod.onehot_levels(store[s]["c"][:, C3_INDICES], LEVELS) for s in ("train", "test")}
    predicted_c3_train = _concept_matrix(checkpoint_arrays["C3"], z["train"])
    predicted_c3_test = _concept_matrix(checkpoint_arrays["C3"], z["test"])
    panel = {"oracle_C3": {}, "predicted_C3": {}}
    for c in C_GRID:
        head_o = LogisticRegression(C=c, max_iter=5000).fit(onehot_c3["train"], y_all["train"])
        panel["oracle_C3"][str(c)] = round(_auc(y_test, head_o.predict_proba(onehot_c3["test"])[:, 1]), 6)
        head_p = LogisticRegression(C=c, max_iter=5000).fit(predicted_c3_train, y_all["train"])
        panel["predicted_C3"][str(c)] = round(_auc(y_test, head_p.predict_proba(predicted_c3_test)[:, 1]), 6)

    # ------------------------------------------------------------------ conditions + anchors
    conditions = {
        "predicted_C3_checkpoint": dict(
            role="predicted concept bottleneck, shipped bank (frozen checkpoint replay)",
            provenance="experiments/prospective_v2/checkpoints/C3.npz",
            bank=C3_BANK, input_space="concept_probabilities",
            proba=replays["predicted_C3_checkpoint"]),
        "oracle_C3_tuned": dict(
            role="PRIMARY oracle: true C3 one-hot concepts, label head tuned on validation",
            provenance="fit; models.tune_c over config C_grid, train-only final fit",
            bank=C3_BANK, input_space="onehot_true_concepts",
            C_label=oracle_c3["C_label"], valid_log_loss_by_C=oracle_c3["valid_log_loss_by_C"],
            proba=oracle_c3["proba"]),
        "oracle_C3_fixed_C1": dict(
            role="exact replay of the diagnostic's block B ceiling (fixed C=1.0)",
            provenance="scripts/encoder_diagnostic.py:174-184; reports/encoder_diagnostic.json",
            bank=C3_BANK, input_space="onehot_true_concepts", C_label=1.0,
            proba=oracle_c3_fixed),
        "predicted_C1_checkpoint": dict(
            role="all-seven predicted bottleneck (frozen checkpoint replay, secondary)",
            provenance="experiments/prospective_v2/checkpoints/C1.npz",
            bank=list(CONCEPTS), input_space="concept_probabilities",
            proba=replays["predicted_C1_checkpoint"]),
        "oracle_all7_tuned_checkpoint": dict(
            role="all-seven oracle, validation-tuned (frozen checkpoint replay, secondary)",
            provenance="experiments/prospective_v2/checkpoints/oracle.npz",
            bank=list(CONCEPTS), input_space="onehot_true_concepts",
            proba=replays["oracle_all7_tuned_checkpoint"]),
        "oracle_all7_fixed_C1": dict(
            role="all-seven oracle, fixed C=1.0 (diagnostic replay)",
            provenance="scripts/encoder_diagnostic.py:174-184", bank=list(CONCEPTS),
            input_space="onehot_true_concepts", C_label=1.0, proba=oracle_all7_fixed),
        "features_only_C0_checkpoint": dict(
            role="features-only context reference (frozen checkpoint replay; no concept channel)",
            provenance="experiments/prospective_v2/checkpoints/C0.npz",
            bank=[], input_space="projected_features", proba=replays["features_only_C0_checkpoint"]),
    }
    aurocs = {name: _auc(y_test, row["proba"]) for name, row in conditions.items()}
    anchor_rows = []
    for name, expected, tol in ANCHORS:
        recomputed = aurocs[name]
        anchor_rows.append(dict(
            condition=name, expected=expected, recomputed=round(recomputed, 6),
            abs_diff=round(abs(recomputed - expected), 8), tolerance=tol,
            passed=abs(recomputed - expected) <= tol))
    anchors_ok = all(r["passed"] for r in anchor_rows)

    # ------------------------------------------------------------------ paired comparisons
    comparisons = {
        "primary_oracle_C3_tuned_minus_predicted_C3": _compare(
            y_test, oracle_c3["proba"], replays["predicted_C3_checkpoint"]),
        "secondary_oracle_all7_tuned_minus_predicted_C1": _compare(
            y_test, replays["oracle_all7_tuned_checkpoint"], replays["predicted_C1_checkpoint"]),
        "historical_mixed_convention_oracle_C3_fixed_minus_predicted_C3": _compare(
            y_test, oracle_c3_fixed, replays["predicted_C3_checkpoint"]),
        "sensitivity_oracle_C3_tuned_minus_fixed_C1": _compare(
            y_test, oracle_c3["proba"], oracle_c3_fixed),
    }

    # ------------------------------------------------------------------ assembly
    refits_ok = all(r["passed"] for r in refit_checks)
    matrix_ok = all(r["passed"] for r in matrix_consistency)
    status = "PASS" if (anchors_ok and refits_ok and matrix_ok) else "PARTIAL"
    per_case = {name: [float(v) for v in row["proba"]] for name, row in conditions.items()}

    status_result = _git("status", "--porcelain")
    payload = {
        "schema": "session13_oracle_bottleneck/v1",
        "session": 13,
        "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
        "question": (
            "Does a matched-convention oracle-concept ceiling (true C3 concepts through the "
            "pipeline's own label-head tuning) recover the historical 0.913806, and how much of "
            "the shipped bottleneck's gap is concept-prediction error?"
        ),
        "audit": {
            "git_head": _git("rev-parse", "HEAD"),
            "git_status_porcelain_count": len(status_result.splitlines()) if status_result else 0,
            "git_status_porcelain_sha256": hashlib.sha256(status_result.encode()).hexdigest(),
            "environment": {
                "python": sys.version.split()[0],
                "platform": platform.platform(),
                "numpy": np.__version__,
                "pandas": pd.__version__,
                "scikit_learn": __import__("sklearn").__version__,
                "scipy": __import__("scipy").__version__,
            },
            "protocol_path": str(PROTOCOL.relative_to(ROOT)),
            "protocol_sha256": _sha256(PROTOCOL),
            "script_sha256": _sha256(Path(__file__)),
            "inputs": input_rows,
            "splits": split_rows,
            "tolerances": {"exact_recomputation": TOL_EXACT, "rounded_historical": TOL_ROUNDED},
        },
        "conditions": {
            name: {k: v for k, v in row.items() if k != "proba"} | {
                "auroc": round(aurocs[name], 6),
                "per_case_proba": per_case[name],
            }
            for name, row in conditions.items()
        },
        "y_test": [int(v) for v in y_test],
        "C_grid_panel": {
            "note": (
                "descriptive surface only; neither arm's primary estimate is selected here, "
                "no test-based selection occurs, and no maximum is promoted to a headline"
            ),
            "grid": list(C_GRID),
            "auroc": panel,
        },
        "paired_comparisons": comparisons,
        "checks": {
            "input_hashes_all_match": all(r["match"] for r in input_rows),
            "split_alignment_all_match": all(
                r["digest_in_cache_name"] and r["labels_aligned_in_order"] and r["concepts_aligned_in_order"]
                for r in split_rows),
            "replay_matrix_consistency": matrix_consistency,
            "anchors": anchor_rows,
            "anchors_all_passed": anchors_ok,
            "refit_identity": refit_checks,
            "refit_identity_all_passed": refits_ok,
            "status": status,
        },
        "limitations": [
            "the oracle consumes ground-truth annotations at inference time and is an upper bound, not a deployable system",
            "a high oracle bounds what is achievable given these annotations; it does not validate annotation quality or clinical utility",
            "the paired bootstrap captures test-sampling variance only, not label-head tuning variance, annotation noise, or patient-level clustering (no patient identifier exists in Derm7pt)",
            "the bootstrap resamples cases; a CI containing zero is not evidence of equivalence",
            "the oracle arm bypasses the encoder and concept heads by construction; the comparison isolates concept-prediction error within the shipped bank, not encoder capability in general",
            "the C-grid panel is exploratory and was not used for selection",
        ],
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")

    print(f"status: {status}")
    for row in anchor_rows:
        print(f"anchor {row['condition']:34s} {row['recomputed']:.6f} (expected {row['expected']}) "
              f"{'ok' if row['passed'] else 'OUT OF TOLERANCE'}")
    primary = comparisons["primary_oracle_C3_tuned_minus_predicted_C3"]
    print(f"primary  oracle_C3_tuned {primary['auroc_a']:.6f} vs predicted_C3 {primary['auroc_b']:.6f}")
    print(f"primary  diff {primary['observed_diff']:+.6f}  95% CI "
          f"[{primary['ci_low']:+.4f}, {primary['ci_high']:+.4f}]  n_resamples={primary['n_resamples']}")
    print(f"oracle_C3_tuned C_label = {oracle_c3['C_label']}  valid log-loss by C = {oracle_c3['valid_log_loss_by_C']}")
    print(f"panel oracle_C3 {panel['oracle_C3']}")
    print(f"panel predicted_C3 {panel['predicted_C3']}")
    print(f"wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
