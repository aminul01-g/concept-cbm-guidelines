#!/usr/bin/env python3
"""Session 15 — repaired concept bottleneck and oracle-gap audit.

Independent re-derivation of the Session 13 oracle diagnostic and the Session 14
repaired-versus-shipped comparison from raw frozen artifacts, plus one new, clearly
labelled exploratory diagnostic (the frozen-head oracle) and the provenance
reconstructions defined in ``reports/session15_oracle_gap_protocol.md``.

Everything here is a read of frozen artifacts plus train-only fits:

* shipped/repaired/C1/oracle arms are replayed from stored checkpoints
  (``confirmatory.apply_checkpoint``); nothing is persisted as a new checkpoint;
* the repaired arm is also reconstructed by re-running Session 14's exact fitting
  procedure and compared against the stored ``repaired_C3.npz`` (verification only);
* the C3 refit-oracle head (never persisted by Session 13) is reconstructed
  deterministically and verified against Session 13's recorded per-case probabilities;
* the frozen-head oracle is a pure forward pass of the stored shipped C3 label head on
  true one-hot concepts -- no fitting of any kind;
* every input is SHA-256-checked against the digests recorded in the Session 13/14
  artifacts before anything is computed; a mismatch aborts without writing.

Writes ``reports/session15_oracle_gap_results.json``,
``experiments/session15_oracle_gap_audit/hash_ledger.json`` and
``experiments/session15_oracle_gap_audit/per_case_predictions.csv``, and refuses to
overwrite any of them. Protocol: ``reports/session15_oracle_gap_protocol.md`` (written first).

Run from the repository root::

    .venv/bin/python scripts/session15_oracle_gap_audit.py
"""

from __future__ import annotations

import csv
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
LEVELS = 3

SHIPPED_GRID = [0.01, 0.1, 1.0, 10.0]
EXTENDED_GRID = [1e-6, 1e-5, 1e-4, 1e-3, 0.01, 0.1, 1.0, 10.0]
TIE_TOL = 1e-12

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
REPAIRED_DIR = ROOT / "experiments" / "session14_concept_head_regularization"
MANIFEST = ROOT / "data" / "manifests" / "primary_splits.csv"

#: Inputs with a SHA-256 recorded in a historical ledger (Session 13 results audit,
#: Session 14 post-run ledger, checkpoint index.json). These are hard gates.
RECORDED_INPUTS = [
    ("feature_cache", "train", ROOT / "data" / "features" / CACHE["train"], CACHE_SHA["train"]),
    ("feature_cache", "valid", ROOT / "data" / "features" / CACHE["valid"], CACHE_SHA["valid"]),
    ("feature_cache", "test", ROOT / "data" / "features" / CACHE["test"], CACHE_SHA["test"]),
    ("split_manifest", "all", MANIFEST,
     "5bfae41ba0e96953ca97c7c7045c46f76349f4b5589c921ab5438a58bbcbad1e"),
    ("checkpoint", "C1", CHECKPOINT_DIR / "C1.npz",
     "bad45aedf5e0e897ed5b2c82521dcaf94c692234b54230640cc78f632370b93c"),
    ("checkpoint", "C3", CHECKPOINT_DIR / "C3.npz",
     "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc"),
    ("checkpoint", "oracle", CHECKPOINT_DIR / "oracle.npz",
     "24a9c583bb939ab39f3ede2e4cb61e9472011c04e6d099cc5d7b240b8d8a82ed"),
    ("checkpoint_index", "checkpoints", CHECKPOINT_DIR / "index.json",
     "unrecorded"),  # verified by content (bank/shape) below, hash first recorded here
    ("checkpoint", "repaired_C3", REPAIRED_DIR / "repaired_C3.npz",
     "bcd37d655320cee52b3627eae76e0d09cb6b525931a20fb8ae825b8b24788fd3"),
    ("checkpoint", "refit_gate_C3", REPAIRED_DIR / "refit_gate_C3.npz",
     "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc"),
    ("checkpoint", "repaired_C1", REPAIRED_DIR / "repaired_C1.npz",
     "7bac77082002b6ef021b31d80e23beb216f7ff0bb3e219b0fe21f5fc5ca34a75"),
    ("session13_protocol", "s13", ROOT / "reports" / "session13_oracle_bottleneck_protocol.md",
     "c4e10e3dc60b4cba6aec885868bc4bdf37a21b4cd1dd7a6440a6fe6d626de3aa"),
    ("session13_script", "s13", ROOT / "scripts" / "session13_oracle_bottleneck.py",
     "8ebaab623c84870345549faac41d5a35a5e018ed30948fa9cc1fa3436d715ccd"),
    ("session14_protocol", "s14", ROOT / "reports" / "session14_concept_prediction_protocol.md",
     "cef715d35acb7c85973563367b1eb71b6d5a7eda0db8263eacb67b5a2fe58a1d"),
    ("session14_script", "s14", ROOT / "scripts" / "session14_concept_head_regularization.py",
     "553fb474921589bfef81bfd505571aea2d06a20d980bbeea4de37055407949cb"),
    ("session14_results", "s14", ROOT / "reports" / "session14_concept_head_regularization_results.json",
     "330f3727f4ca8c0cf371a4c1e3aa6993dae261027e8230828d4b773c9cc3978f"),
    ("session14_index", "s14", REPAIRED_DIR / "index.json",
     "4c9b50f48001e73b99db356a38e4f1f3010a8502252fdb2c5da123335125f3d6"),
    ("session13_results", "s13",
     ROOT / "reports" / "session13_oracle_bottleneck_results.json",
     "01e5cdcf69df80ac2d0088d3cf9e3ca02a5b7b06ac95734576d2b32b8e5264d3"),
]
#: Inputs with no historical digest; hash recorded here for the first time and verified
#: by content where the contents are an analytic input (the diagnostic JSON values).
FIRST_RECORD_INPUTS = [
    ("diagnostic_json", "encoder", ROOT / "reports" / "encoder_diagnostic.json"),
    ("diagnostic_script", "encoder", ROOT / "scripts" / "encoder_diagnostic.py"),
]

PROTOCOL = ROOT / "reports" / "session15_oracle_gap_protocol.md"
RESULTS = ROOT / "reports" / "session15_oracle_gap_results.json"
EXPERIMENT_DIR = ROOT / "experiments" / "session15_oracle_gap_audit"
LEDGER = EXPERIMENT_DIR / "hash_ledger.json"
PER_CASE = EXPERIMENT_DIR / "per_case_predictions.csv"

TOL_EXACT = 5e-7
TOL_INTERVAL = 1e-6
TOL_S13_INTERVAL = 1e-3  # Session 13's intervals were recorded at 4 dp
BOOT_N, BOOT_SEED = 2000, 0
#: ``sklearn.metrics.log_loss`` (1.9.x, pinned) clips at ``np.finfo(dtype).eps`` and does
#: not renormalise after clipping (Session 14 deviation PREREG-CLIP).
LOG_EPS = float(np.finfo(np.float64).eps)

#: Expected reproductions from the historical artifacts. Checks, not results.
ANCHORS = [
    ("auroc", "shipped_C3", 0.697178, TOL_EXACT),
    ("auroc", "repaired_C3", 0.703280, TOL_EXACT),
    ("auroc", "predicted_C1", 0.700229, TOL_EXACT),
    ("auroc", "oracle_all7", 0.941648, TOL_EXACT),
    ("auroc", "oracle_C3_refit", 0.913806, TOL_EXACT),
    ("comparison_observed_diff", "phase3a_downstream_auroc_repaired_minus_shipped", 0.006102,
     TOL_EXACT),
    ("comparison_interval_low", "phase3a_downstream_auroc_repaired_minus_shipped", -0.040555,
     TOL_INTERVAL),
    ("comparison_interval_high", "phase3a_downstream_auroc_repaired_minus_shipped", 0.053827,
     TOL_INTERVAL),
    ("comparison_observed_diff", "phase3a_concept_logloss_repaired_minus_shipped", -0.165442,
     TOL_INTERVAL),
    ("comparison_interval_low", "phase3a_concept_logloss_repaired_minus_shipped", -0.265622,
     TOL_INTERVAL),
    ("comparison_interval_high", "phase3a_concept_logloss_repaired_minus_shipped", -0.077780,
     TOL_INTERVAL),
    ("comparison_observed_diff", "oracle_refit_minus_shipped", 0.216629, TOL_EXACT),
    ("comparison_interval_low", "oracle_refit_minus_shipped", 0.0927, TOL_S13_INTERVAL),
    ("comparison_interval_high", "oracle_refit_minus_shipped", 0.3446, TOL_S13_INTERVAL),
    ("comparison_observed_diff", "secondary_oracle_all7_minus_predicted_C1", 0.241419, TOL_EXACT),
    ("comparison_interval_low", "secondary_oracle_all7_minus_predicted_C1", 0.1238,
     TOL_S13_INTERVAL),
    ("comparison_interval_high", "secondary_oracle_all7_minus_predicted_C1", 0.3682,
     TOL_S13_INTERVAL),
    ("mean_endpoint", "shipped_C3", 0.903151, TOL_INTERVAL),
    ("mean_endpoint", "repaired_C3", 0.737709, TOL_INTERVAL),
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


def _refuse_existing(paths: list[Path]) -> None:
    existing = [str(p.relative_to(ROOT)) for p in paths if p.exists()]
    if existing:
        raise SystemExit(f"refusing to overwrite existing output(s): {existing}")


def _auc(y_true: np.ndarray, score: np.ndarray) -> float:
    return metricsmod.auc(y_true, score)


def _concept_matrix(arrays: dict, x: np.ndarray, n_levels: int = LEVELS) -> np.ndarray:
    """Concept-probability matrix from stored head coefficients (apply_checkpoint's block)."""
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


def _frozen_head_proba(arrays: dict, onehot: np.ndarray) -> np.ndarray:
    """Class-1 probability of a stored label head on precomputed one-hot inputs.

    Pure forward pass: no fitting, no split, no tuning. This is the frozen-head oracle --
    the shipped model's own downstream function applied to true concept levels.
    """
    logit = onehot @ arrays["label_coef"][0] + arrays["label_intercept"][0]
    return 1.0 / (1.0 + np.exp(-logit))


def _per_case_log_loss(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> np.ndarray:
    """Per-case per-concept log-loss of the true level, replicating sklearn 1.9.x internals."""
    n = len(levels)
    out = np.zeros((n, len(indices)))
    for col, j in enumerate(indices):
        block = np.clip(
            probabilities[:, LEVELS * col:LEVELS * col + LEVELS], LOG_EPS, 1.0 - LOG_EPS
        )
        out[:, col] = -np.log(block[np.arange(n), levels[:, j]])
    return out


def _sklearn_consistency(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> list[dict]:
    per_case = _per_case_log_loss(probabilities, levels, indices)
    rows = []
    for col, j in enumerate(indices):
        block = probabilities[:, LEVELS * col:LEVELS * col + LEVELS]
        reference = float(log_loss(levels[:, j], block, labels=list(range(LEVELS))))
        diff = abs(float(per_case[:, col].mean()) - reference)
        rows.append(dict(concept=CONCEPTS[j], max_abs_diff=diff, passed=diff <= 1e-12))
    return rows


def _validation_curve(z: dict, levels: dict, indices: list[int], grid: list[float]) -> list[float]:
    """Mean validation concept log-loss at every grid point (Session 14's helper)."""
    train_levels = levels["train"][:, indices]
    valid_levels = levels["valid"][:, indices]
    curve = []
    for c in grid:
        heads = modelsmod.fit_concept_heads(z["train"], train_levels, c, LEVELS)
        predicted = modelsmod.predict_concepts(heads, z["valid"], LEVELS)
        losses = [
            float(log_loss(
                valid_levels[:, col],
                predicted[:, LEVELS * col:LEVELS * col + LEVELS],
                labels=list(range(LEVELS)),
            ))
            for col in range(len(indices))
        ]
        curve.append(float(np.mean(losses)))
    return curve


def _select_c(curve: list[float], grid: list[float], tol: float = TIE_TOL) -> tuple[float, bool]:
    """Session 14's predeclared rule: argmin; on a float tie (< tol) prefer the LARGER C."""
    best = min(curve)
    candidates = [grid[i] for i, value in enumerate(curve) if value <= best + tol]
    return float(max(candidates)), len(candidates) > 1


def _arrays_from_heads(heads, label_head) -> dict[str, np.ndarray]:
    arrays: dict[str, np.ndarray] = {}
    for j, (kind, head) in enumerate(heads):
        if kind == "const":
            arrays[f"concept_{j}_const"] = np.asarray(head, dtype=float)
        else:
            arrays[f"concept_{j}_coef"] = np.asarray(head.coef_, dtype=float)
            arrays[f"concept_{j}_intercept"] = np.asarray(head.intercept_, dtype=float)
            arrays[f"concept_{j}_classes"] = np.asarray(head.classes_, dtype=int)
    arrays["label_coef"] = np.asarray(label_head.coef_, dtype=float)
    arrays["label_intercept"] = np.asarray(label_head.intercept_, dtype=float)
    return arrays


def _fit_condition(name, indices, z, levels, y, grid, selection) -> dict:
    """Session 14's ``_fit_condition`` (reconstruction of the repaired arm; verification only)."""
    train_levels, valid_levels = levels["train"][:, indices], levels["valid"][:, indices]
    curve = _validation_curve(z, levels, indices, grid)
    tune_ret = float(modelsmod.tune_concept_c(
        z["train"], train_levels, z["valid"], valid_levels, grid=grid
    ))
    rule_c, tied = _select_c(curve, grid)
    concept_c = tune_ret if selection == "tune" else rule_c

    heads = modelsmod.fit_concept_heads(z["train"], train_levels, concept_c, LEVELS)
    p_train = modelsmod.predict_concepts(heads, z["train"], LEVELS)
    p_valid = modelsmod.predict_concepts(heads, z["valid"], LEVELS)
    p_test = modelsmod.predict_concepts(heads, z["test"], LEVELS)

    label_c = float(modelsmod.tune_c(p_train, y["train"], p_valid, y["valid"], grid=SHIPPED_GRID))
    label_head = LogisticRegression(C=label_c, max_iter=5000).fit(p_train, y["train"])
    test_proba = label_head.predict_proba(p_test)[:, 1]

    train_argmax = p_train.reshape(len(p_train), -1, LEVELS).argmax(axis=2)
    constant_heads = [
        CONCEPTS[j] for col, j in enumerate(indices)
        if len(np.unique(train_argmax[:, col])) == 1
    ]
    return dict(
        name=name, grid=list(grid), validation_curve=[round(v, 10) for v in curve],
        selected_C=concept_c, rule_C=rule_c, rule_tie_break_applied=tied,
        models_tune_concept_c_returned=tune_ret, selection=selection, label_C=label_c,
        constant_heads=constant_heads, heads=heads, label_head=label_head,
        p_test=p_test, test_proba=test_proba, arrays=_arrays_from_heads(heads, label_head),
    )


def _tuned_oracle(store: dict, indices: list[int]) -> dict:
    """Session 13's ``_tuned_oracle``: label head on true one-hots, C tuned on validation only."""
    design = {
        s: modelsmod.onehot_levels(store[s]["c"][:, indices], LEVELS)
        for s in ("train", "valid", "test")
    }
    y = {s: store[s]["y"] for s in ("train", "valid", "test")}
    losses = []
    for c in SHIPPED_GRID:
        head = LogisticRegression(C=c, max_iter=5000).fit(design["train"], y["train"])
        losses.append(
            float(log_loss(y["valid"], head.predict_proba(design["valid"])[:, 1], labels=[0, 1]))
        )
    selected = float(modelsmod.tune_c(design["train"], y["train"], design["valid"], y["valid"]))
    if selected != SHIPPED_GRID[int(np.argmin(losses))]:
        raise AssertionError(
            f"grid scan and models.tune_c disagree on C: {selected} vs "
            f"{SHIPPED_GRID[int(np.argmin(losses))]}"
        )
    head = LogisticRegression(C=selected, max_iter=5000).fit(design["train"], y["train"])
    return {
        "C_label": selected,
        "valid_log_loss_by_C": [round(v, 8) for v in losses],
        "proba": head.predict_proba(design["test"])[:, 1],
        "design_test": design["test"],
    }


def _auroc_comparison(y_test: np.ndarray, a: np.ndarray, b: np.ndarray) -> dict:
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
        "direction": "positive favors the first-named arm",
    }


def _logloss_comparison(repaired_case: np.ndarray, shipped_case: np.ndarray) -> dict:
    result = metricsmod.paired_mean_difference(repaired_case, shipped_case, n=BOOT_N, seed=BOOT_SEED)
    return {
        "mean_logloss_repaired": float(repaired_case.mean()),
        "mean_logloss_shipped": float(shipped_case.mean()),
        "observed_diff": float(repaired_case.mean() - shipped_case.mean()),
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
        "direction": "negative favors the repaired arm (lower log-loss is better)",
    }


def _diff_vs_stored(arrays_new: dict, arrays_stored: dict) -> dict:
    coef_diffs, intercept_diffs, classes_ok = [], [], True
    keys = [k for k in arrays_stored if k.startswith("concept_") and k.endswith("_coef")]
    for key in keys:
        j = int(key.split("_")[1])
        coef_diffs.append(float(np.max(np.abs(arrays_new[key] - arrays_stored[key]))))
        intercept_diffs.append(float(np.max(np.abs(
            arrays_new[f"concept_{j}_intercept"] - arrays_stored[f"concept_{j}_intercept"]))))
        classes_ok = classes_ok and bool(np.array_equal(
            arrays_new[f"concept_{j}_classes"].astype(int),
            arrays_stored[f"concept_{j}_classes"].astype(int),
        ))
    label_diff = float(np.max(np.abs(arrays_new["label_coef"] - arrays_stored["label_coef"])))
    label_intercept_diff = float(np.max(np.abs(
        arrays_new["label_intercept"] - arrays_stored["label_intercept"])))
    max_diff = max(coef_diffs + intercept_diffs + [label_diff, label_intercept_diff])
    return dict(
        max_abs_concept_coef_diff=max(coef_diffs),
        max_abs_concept_intercept_diff=max(intercept_diffs),
        classes_equal=classes_ok,
        max_abs_label_coef_diff=label_diff,
        max_abs_label_intercept_diff=label_intercept_diff,
        max_abs_diff=max_diff,
        tolerance=TOL_EXACT,
        passed=max_diff <= TOL_EXACT and classes_ok,
    )


def main() -> int:
    _refuse_existing([RESULTS, LEDGER, PER_CASE])
    if not PROTOCOL.is_file():
        raise SystemExit(f"protocol {PROTOCOL.relative_to(ROOT)} is missing; write it before running")

    warnings.filterwarnings("ignore", category=FutureWarning)

    # ------------------------------------------------------------------ input integrity
    ledger_rows = []
    for kind, split, path, expected in RECORDED_INPUTS:
        actual = _sha256(path)
        if expected == "unrecorded":
            ledger_rows.append(dict(
                kind=kind, split=split, path=str(path.relative_to(ROOT)), sha256=actual,
                expected=None, expected_source="session15_first_record", match=None))
        else:
            ledger_rows.append(dict(
                kind=kind, split=split, path=str(path.relative_to(ROOT)), sha256=actual,
                expected=expected, expected_source="recorded", match=actual == expected))
    for kind, split, path in FIRST_RECORD_INPUTS:
        ledger_rows.append(dict(
            kind=kind, split=split, path=str(path.relative_to(ROOT)), sha256=_sha256(path),
            expected=None, expected_source="session15_first_record", match=None))
    mismatched = [row["path"] for row in ledger_rows if row["match"] is False]
    if mismatched:
        raise SystemExit(f"input hash mismatch, refusing to compute against moved artifacts: {mismatched}")

    # ------------------------------------------------------------------ reference artifacts
    s13 = json.loads((ROOT / "reports" / "session13_oracle_bottleneck_results.json").read_text())
    s14 = json.loads((ROOT / "reports" / "session14_concept_head_regularization_results.json").read_text())
    diagnostic = json.loads((ROOT / "reports" / "encoder_diagnostic.json").read_text())
    cp_index = json.loads((CHECKPOINT_DIR / "index.json").read_text())
    repaired_index = json.loads((REPAIRED_DIR / "index.json").read_text())

    diagnostic_rows = [
        dict(name="ceiling_shipped_pruned_bank",
             expected=0.913806,
             actual=float(diagnostic["B_gap_decomposition"]["ceiling_shipped_pruned_bank"]),
             tolerance=TOL_EXACT,
             passed=abs(float(diagnostic["B_gap_decomposition"]["ceiling_shipped_pruned_bank"])
                        - 0.913806) <= TOL_EXACT),
        dict(name="bottleneck_shipped_pruned_bank",
             expected=0.6972,
             actual=float(diagnostic["B_gap_decomposition"]["bottleneck_shipped_pruned_bank"]),
             tolerance=5e-5,
             passed=abs(float(diagnostic["B_gap_decomposition"]["bottleneck_shipped_pruned_bank"])
                        - 0.6972) <= 5e-5),
    ]

    bank_rows = []
    for label, index_payload, name in (
        ("shipped_C3", cp_index, "C3"),
        ("repaired_C3", repaired_index, "repaired_C3"),
    ):
        entry = index_payload["conditions"][name]
        # The prospective index records ``bank`` at the entry level; Session 14's records it
        # under ``metadata``. Both are read so the two schemas cannot silently skip the gate.
        entry_bank = entry["bank"] if "bank" in entry else entry["metadata"]["bank"]
        bank_ok = list(entry_bank) == C3_BANK
        bank_rows.append(dict(condition=label, bank=list(entry_bank), expected_bank=C3_BANK,
                              passed=bank_ok))

    # ------------------------------------------------------------------ data + split alignment
    store = {}
    for split, name in CACHE.items():
        with np.load(ROOT / "data" / "features" / name) as handle:
            store[split] = {
                "X": handle["X"],
                "y": handle["y"].astype(int),
                "c": handle["c"].astype(int),
            }
    frame = pd.read_csv(MANIFEST)
    level_columns = [f"{cid}_lvl" for cid in CONCEPTS]
    split_rows = []
    case_order = {}
    for split, name in CACHE.items():
        rows = frame.loc[frame["split"] == split]
        digest = ""
        try:
            from concept_cbm import features as featmod
            digest = featmod.split_digest(rows["case_num"].tolist(), split)
        except Exception as exc:  # pragma: no cover - surfaced as a recorded failure
            raise SystemExit(f"split digest computation failed: {exc}")
        seq = ",".join(str(c) for c in rows["case_num"].tolist())
        case_order[split] = hashlib.sha256(seq.encode()).hexdigest()
        y_in_order = bool((rows["y"].to_numpy(dtype=int) == store[split]["y"]).all())
        c_in_order = bool((rows[level_columns].to_numpy(dtype=int) == store[split]["c"]).all())
        split_rows.append(dict(
            split=split, n=len(rows), digest=digest, digest_in_cache_name=digest in name,
            labels_aligned_in_order=y_in_order, concepts_aligned_in_order=c_in_order,
            case_order_sha256=case_order[split]))
    if not all(r["digest_in_cache_name"] and r["labels_aligned_in_order"] and r["concepts_aligned_in_order"]
               for r in split_rows):
        raise SystemExit(f"split alignment failed, refusing to compute: {split_rows}")

    y_test = store["test"]["y"]
    y_cross = (
        [int(v) for v in y_test] == [int(v) for v in s13["y_test"]]
        and [int(v) for v in y_test] == [int(v) for v in s14["y_test"]]
    )
    if not y_cross:
        raise SystemExit("y_test differs across Sessions 13/14 artifacts and the cache")

    # ------------------------------------------------------------------ representations + replays
    projection = modelsmod.fit_projection(store["train"]["X"])
    z = {split: projection(store[split]["X"]) for split in ("train", "valid", "test")}
    levels = {s: store[s]["c"] for s in ("train", "valid", "test")}
    y_all = {s: store[s]["y"] for s in ("train", "valid", "test")}

    checkpoint_arrays = {
        name: confirmmod.load_checkpoint(CHECKPOINT_DIR, name) for name in ("C1", "C3", "oracle")
    }
    repaired_arrays = confirmmod.load_checkpoint(REPAIRED_DIR, "repaired_C3")

    replays = {
        "shipped_C3": confirmmod.apply_checkpoint(checkpoint_arrays["C3"], z["test"], "concept_probabilities"),
        "repaired_C3": confirmmod.apply_checkpoint(repaired_arrays, z["test"], "concept_probabilities"),
        "predicted_C1": confirmmod.apply_checkpoint(checkpoint_arrays["C1"], z["test"], "concept_probabilities"),
        "oracle_all7": confirmmod.apply_checkpoint(
            checkpoint_arrays["oracle"], z["test"], "onehot_true_concepts", levels=levels["test"]),
    }

    matrix_consistency = []
    for name, arrays in (("C3", checkpoint_arrays["C3"]), ("repaired_C3", repaired_arrays),
                         ("C1", checkpoint_arrays["C1"])):
        matrix = _concept_matrix(arrays, z["test"])
        manual = _frozen_head_proba(arrays, matrix)
        diff = float(np.max(np.abs(manual - replays[{
            "C3": "shipped_C3", "repaired_C3": "repaired_C3", "C1": "predicted_C1"}[name]])))
        matrix_consistency.append(dict(condition=name, max_abs_diff=diff, passed=diff <= 1e-12))

    shipped_matrix = _concept_matrix(checkpoint_arrays["C3"], z["test"])
    repaired_matrix = _concept_matrix(repaired_arrays, z["test"])

    # ------------------------------------------------------------------ repaired reconstruction
    reconstructed = _fit_condition(
        "repaired_C3_reconstruction", C3_INDICES, z, levels, y_all, EXTENDED_GRID, "rule")
    recon_identity = _diff_vs_stored(reconstructed["arrays"], repaired_arrays)
    recon_proba_diff = float(np.max(np.abs(reconstructed["test_proba"] - replays["repaired_C3"])))
    recon_curve_diff = max(
        abs(reconstructed["validation_curve"][i]
            - float(repaired_index["conditions"]["repaired_C3"]["metadata"]["validation_curve"][i]))
        for i in range(len(EXTENDED_GRID))
    )
    reconstruction = dict(
        identity=recon_identity,
        max_abs_test_proba_diff=recon_proba_diff,
        max_abs_validation_curve_diff=recon_curve_diff,
        selected_Concept_C=reconstructed["selected_C"],
        label_C=reconstructed["label_C"],
        rule_tie_break_applied=reconstructed["rule_tie_break_applied"],
        constant_heads=reconstructed["constant_heads"],
        passed=(
            recon_identity["passed"] and recon_proba_diff <= TOL_EXACT
            and recon_curve_diff <= 1e-9
            and reconstructed["selected_C"] == 0.001
            and reconstructed["label_C"] == 1.0
            and reconstructed["rule_tie_break_applied"] is False
            and reconstructed["constant_heads"] == []
        ),
    )

    # ------------------------------------------------------------------ oracle conditions
    oracle_refit = _tuned_oracle(store, C3_INDICES)
    s13_oracle_rec = np.asarray(s13["conditions"]["oracle_C3_tuned"]["per_case_proba"], dtype=float)
    oracle_repro_diff = float(np.max(np.abs(oracle_refit["proba"] - s13_oracle_rec)))
    onehot_c3_test = modelsmod.onehot_levels(levels["test"][:, C3_INDICES], LEVELS)
    oracle_frozen = _frozen_head_proba(checkpoint_arrays["C3"], onehot_c3_test)
    oracle_reconstruction = dict(
        refit_C_label=oracle_refit["C_label"],
        refit_valid_log_loss_by_C=oracle_refit["valid_log_loss_by_C"],
        max_abs_per_case_proba_diff_vs_session13=oracle_repro_diff,
        tolerance=TOL_EXACT,
        passed=oracle_repro_diff <= TOL_EXACT and oracle_refit["C_label"] == 1.0,
    )

    # ------------------------------------------------------------------ concept endpoints
    ll_ship = _per_case_log_loss(shipped_matrix, levels["test"], C3_INDICES)
    ll_rep = _per_case_log_loss(repaired_matrix, levels["test"], C3_INDICES)
    ship_case = ll_ship.mean(axis=1)
    rep_case = ll_rep.mean(axis=1)
    sklearn_rows = (
        _sklearn_consistency(shipped_matrix, levels["test"], C3_INDICES)
        + _sklearn_consistency(repaired_matrix, levels["test"], C3_INDICES)
    )
    accuracy_rows = []
    for col, j in enumerate(C3_INDICES):
        truth = levels["test"][:, j]
        ship_argmax = shipped_matrix[:, LEVELS * col:LEVELS * col + LEVELS].argmax(axis=1)
        rep_argmax = repaired_matrix[:, LEVELS * col:LEVELS * col + LEVELS].argmax(axis=1)
        accuracy_rows.append(dict(
            concept=CONCEPTS[j],
            accuracy_shipped=float((ship_argmax == truth).mean()),
            accuracy_repaired=float((rep_argmax == truth).mean()),
            n_test_cases=int(len(truth)),
        ))

    # ------------------------------------------------------------------ paired comparisons
    comparisons = {
        "phase3a_downstream_auroc_repaired_minus_shipped": _auroc_comparison(
            y_test, replays["repaired_C3"], replays["shipped_C3"]),
        "phase3a_concept_logloss_repaired_minus_shipped": _logloss_comparison(rep_case, ship_case),
        "oracle_refit_minus_shipped": _auroc_comparison(y_test, oracle_refit["proba"], replays["shipped_C3"]),
        "oracle_frozen_minus_shipped": _auroc_comparison(y_test, oracle_frozen, replays["shipped_C3"]),
        "oracle_refit_minus_frozen": _auroc_comparison(y_test, oracle_refit["proba"], oracle_frozen),
        "oracle_refit_minus_repaired": _auroc_comparison(y_test, oracle_refit["proba"], replays["repaired_C3"]),
        "oracle_frozen_minus_repaired": _auroc_comparison(y_test, oracle_frozen, replays["repaired_C3"]),
        "secondary_oracle_all7_minus_predicted_C1": _auroc_comparison(
            y_test, replays["oracle_all7"], replays["predicted_C1"]),
    }

    # ------------------------------------------------------------------ conditions + anchors
    conditions = {
        "shipped_C3": dict(
            role="frozen shipped checkpoint replay (comparator)",
            provenance="experiments/prospective_v2/checkpoints/C3.npz",
            bank=C3_BANK, input_space="concept_probabilities",
            auroc=round(_auc(y_test, replays["shipped_C3"]), 6),
            per_case_proba=[float(v) for v in replays["shipped_C3"]],
            per_case_mean_logloss=[float(v) for v in ship_case]),
        "repaired_C3": dict(
            role="frozen repaired checkpoint replay (intervention arm)",
            provenance="experiments/session14_concept_head_regularization/repaired_C3.npz",
            bank=C3_BANK, input_space="concept_probabilities",
            auroc=round(_auc(y_test, replays["repaired_C3"]), 6),
            per_case_proba=[float(v) for v in replays["repaired_C3"]],
            per_case_mean_logloss=[float(v) for v in rep_case]),
        "oracle_C3_refit": dict(
            role="refit-head oracle: true C3 one-hots, label head fit on train only, C tuned on validation (Session 13 reproduction)",
            provenance="deterministic reconstruction; verified against session13_oracle_bottleneck_results.json",
            bank=C3_BANK, input_space="onehot_true_concepts", C_label=oracle_refit["C_label"],
            auroc=round(_auc(y_test, oracle_refit["proba"]), 6),
            per_case_proba=[float(v) for v in oracle_refit["proba"]]),
        "oracle_C3_frozen": dict(
            role="EXPLORATORY frozen-head oracle: stored shipped C3 label head applied to true C3 one-hots (no fitting)",
            provenance="experiments/prospective_v2/checkpoints/C3.npz (label_coef/label_intercept)",
            bank=C3_BANK, input_space="onehot_true_concepts",
            auroc=round(_auc(y_test, oracle_frozen), 6),
            per_case_proba=[float(v) for v in oracle_frozen]),
        "predicted_C1": dict(
            role="all-seven predicted bottleneck replay (secondary verification anchor)",
            provenance="experiments/prospective_v2/checkpoints/C1.npz",
            bank=list(CONCEPTS), input_space="concept_probabilities",
            auroc=round(_auc(y_test, replays["predicted_C1"]), 6),
            per_case_proba=[float(v) for v in replays["predicted_C1"]]),
        "oracle_all7": dict(
            role="all-seven oracle checkpoint replay (secondary verification anchor)",
            provenance="experiments/prospective_v2/checkpoints/oracle.npz",
            bank=list(CONCEPTS), input_space="onehot_true_concepts",
            auroc=round(_auc(y_test, replays["oracle_all7"]), 6),
            per_case_proba=[float(v) for v in replays["oracle_all7"]]),
    }

    anchor_rows = []
    for kind, name, expected, tol in ANCHORS:
        if kind == "auroc":
            actual = conditions[name]["auroc"]
        elif kind == "comparison_observed_diff":
            actual = comparisons[name]["observed_diff"]
        elif kind == "comparison_interval_low":
            actual = comparisons[name]["ci_low"]
        elif kind == "comparison_interval_high":
            actual = comparisons[name]["ci_high"]
        elif kind == "mean_endpoint":
            actual = float(np.mean(conditions[name]["per_case_mean_logloss"]))
        else:  # pragma: no cover - guarded by the literal ANCHORS table
            raise AssertionError(f"unknown anchor kind {kind}")
        anchor_rows.append(dict(
            kind=kind, name=name, expected=expected, recomputed=round(float(actual), 8),
            abs_diff=round(abs(float(actual) - expected), 10), tolerance=tol,
            passed=abs(float(actual) - expected) <= tol))
    anchors_ok = all(r["passed"] for r in anchor_rows)

    # ------------------------------------------------------------------ status + payload
    checks = {
        "input_hashes_all_match": not mismatched,
        "split_alignment_all_match": all(
            r["digest_in_cache_name"] and r["labels_aligned_in_order"] and r["concepts_aligned_in_order"]
            for r in split_rows),
        "cross_artifact_y_test_equal": y_cross,
        "bank_consistency": bank_rows,
        "diagnostic_provenance": diagnostic_rows,
        "replay_matrix_consistency": matrix_consistency,
        "repaired_reconstruction": reconstruction,
        "oracle_reconstruction": oracle_reconstruction,
        "logloss_sklearn_consistency": sklearn_rows,
        "anchors": anchor_rows,
        "anchors_all_passed": anchors_ok,
    }
    all_ok = (
        checks["input_hashes_all_match"] and checks["split_alignment_all_match"]
        and checks["cross_artifact_y_test_equal"] and all(r["passed"] for r in bank_rows)
        and all(r["passed"] for r in diagnostic_rows)
        and all(r["passed"] for r in matrix_consistency)
        and reconstruction["passed"] and oracle_reconstruction["passed"]
        and all(r["passed"] for r in sklearn_rows) and anchors_ok
    )
    status = "PASS" if all_ok else "PARTIAL"

    git_status = _git("status", "--porcelain")
    payload = {
        "schema": "session15_oracle_gap_audit/v1",
        "session": 15,
        "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
        "question": (
            "Independent re-derivation and audit of (a) the Session 14 repaired-vs-shipped C3 "
            "comparison and (b) the Session 13 oracle diagnostic whose ceiling 0.913806 anchors "
            "the claim that concept-prediction error is the bottleneck; plus an exploratory "
            "frozen-head oracle that holds the downstream head literally fixed."
        ),
        "status": status,
        "audit": {
            "git_head": _git("rev-parse", "HEAD"),
            "git_status_porcelain_count": len(git_status.splitlines()) if git_status else 0,
            "git_status_porcelain_sha256": hashlib.sha256(git_status.encode()).hexdigest(),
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
            "inputs": ledger_rows,
            "splits": split_rows,
            "tolerances": {
                "exact_recomputation": TOL_EXACT,
                "interval_reproduction": TOL_INTERVAL,
                "session13_interval_4dp": TOL_S13_INTERVAL,
                "logloss_sklearn": 1e-12,
            },
            "preregistered_vs_exploratory": {
                "preregistered_this_session": [
                    "phase3a_downstream_auroc_repaired_minus_shipped",
                    "phase3a_concept_logloss_repaired_minus_shipped",
                    "oracle_refit_minus_shipped",
                    "secondary_oracle_all7_minus_predicted_C1",
                    "repaired_reconstruction",
                    "oracle_reconstruction",
                ],
                "exploratory": [
                    "oracle_frozen_minus_shipped",
                    "oracle_refit_minus_frozen",
                    "oracle_refit_minus_repaired",
                    "oracle_frozen_minus_repaired",
                ],
                "note": (
                    "Session 13's refit-oracle protocol was written before its execution (hash "
                    "recorded in its results artifact); Session 15 re-verifies it as a "
                    "reproduction. The frozen-head oracle and every residual-gap comparison are "
                    "new to Session 15 and carry no confirmatory weight."
                ),
            },
        },
        "conditions": {
            name: {k: v for k, v in row.items()}
            for name, row in conditions.items()
        },
        "y_test": [int(v) for v in y_test],
        "concept_levels_test": {
            "concepts": list(CONCEPTS),
            "C3_bank": C3_BANK,
            "levels": [[int(v) for v in row] for row in levels["test"]],
        },
        "concept_endpoints": {
            "mean_per_case_logloss_shipped": float(ship_case.mean()),
            "mean_per_case_logloss_repaired": float(rep_case.mean()),
            "per_concept_accuracy": accuracy_rows,
            "sklearn_consistency": sklearn_rows,
        },
        "paired_comparisons": comparisons,
        "checks": checks,
        "limitations": [
            "oracle conditions consume ground-truth annotations at inference and are upper bounds, not deployable systems",
            "the oracle fits or consumes the same annotations that define its ceiling; annotation quality cannot be adjudicated",
            "the shipped-vs-repaired contrast measures the combined Session 14 intervention (concept heads + refit label head), not concept-head regularization alone",
            "the frozen-head oracle is an out-of-distribution forward pass of a head fitted on soft probabilities; it is a diagnostic, not a model",
            "the paired intervals capture test-sampling variance only: not label-head tuning variance, not concept-head selection variance, not annotation noise, and not patient/lesion clustering (no patient identifier exists in Derm7pt)",
            "a CI containing zero is not evidence of equivalence; no equivalence margin is claimed at n=80",
            "Derm7pt-only evidence; no clinical-validity, deployment, or patient-level-generalisation claim is supported",
        ],
    }

    # ------------------------------------------------------------------ outputs
    EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")

    with PER_CASE.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "case_num", "y",
            *[f"{cid}_lvl" for cid in C3_BANK],
            "shipped_C3", "repaired_C3", "oracle_C3_refit", "oracle_C3_frozen",
            "predicted_C1", "oracle_all7",
        ])
        test_rows = frame.loc[frame["split"] == "test"]
        for i, (_, row) in enumerate(test_rows.iterrows()):
            writer.writerow([
                int(row["case_num"]), int(y_test[i]),
                *[int(levels["test"][i, j]) for j in C3_INDICES],
                repr(float(replays["shipped_C3"][i])), repr(float(replays["repaired_C3"][i])),
                repr(float(oracle_refit["proba"][i])), repr(float(oracle_frozen[i])),
                repr(float(replays["predicted_C1"][i])), repr(float(replays["oracle_all7"][i])),
            ])

    output_rows = []
    for kind, path in (("results", RESULTS), ("per_case_predictions", PER_CASE)):
        output_rows.append(dict(kind=kind, path=str(path.relative_to(ROOT)), sha256=_sha256(path)))
    ledger_payload = {
        "schema": "session15_oracle_gap_audit_ledger/v1",
        "session": 15,
        "generated": payload["generated"],
        "git_head": payload["audit"]["git_head"],
        "protocol_sha256": payload["audit"]["protocol_sha256"],
        "script_sha256": payload["audit"]["script_sha256"],
        "inputs": ledger_rows,
        "outputs": output_rows,
        "note": (
            "expected_source='recorded' rows are hard gates against the SHA-256 digests recorded "
            "in the Session 13/14 artifacts; 'session15_first_record' rows had no historical "
            "digest and are anchored by content checks instead (diagnostic JSON values, oracle "
            "per-case probability reproduction, split digests). This ledger's own SHA-256 is "
            "recorded in reports/session15_oracle_gap_analysis.md."
        ),
    }
    LEDGER.write_text(json.dumps(ledger_payload, indent=2, sort_keys=False) + "\n")
    ledger_sha = _sha256(LEDGER)

    print(f"status: {status}")
    for row in anchor_rows:
        print(f"anchor {row['kind']:28s} {row['name']:50s} {row['recomputed']:.6f} "
              f"(expected {row['expected']}) {'ok' if row['passed'] else 'OUT OF TOLERANCE'}")
    print(f"reconstruction repaired_C3: passed={reconstruction['passed']} "
          f"max_diff={recon_identity['max_abs_diff']:.2e} proba_diff={recon_proba_diff:.2e}")
    print(f"oracle reconstruction: passed={oracle_reconstruction['passed']} "
          f"proba_diff={oracle_repro_diff:.2e} C={oracle_refit['C_label']}")
    for key in ("phase3a_downstream_auroc_repaired_minus_shipped", "oracle_refit_minus_shipped",
                "oracle_frozen_minus_shipped", "oracle_refit_minus_frozen"):
        c = comparisons[key]
        print(f"{key:52s} {c['auroc_a']:.6f} vs {c['auroc_b']:.6f} diff {c['observed_diff']:+.6f} "
              f"95% CI [{c['ci_low']:+.4f}, {c['ci_high']:+.4f}]")
    print(f"wrote {RESULTS.relative_to(ROOT)}, {PER_CASE.relative_to(ROOT)}, {LEDGER.relative_to(ROOT)}")
    print(f"ledger sha256: {ledger_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
