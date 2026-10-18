#!/usr/bin/env python3
"""Session 14 — concept-head regularization-lattice repair of the deployed C3 bottleneck.

Session 12 documented defect D-2: every linear concept bottleneck's shared ``C_concept`` is
selected at the shipped grid edge ``0.01`` and the validation log-loss surface is monotone
toward that edge, so the tuning step never found an interior optimum. This script repairs the
lattice for the deployed C3 bank and evaluates the consequence against the frozen shipped
checkpoint on the identical corrected test cases.

Everything here is a read of frozen artifacts plus train-only fits:

* the shipped arms are replayed from stored coefficients (``confirmatory.apply_checkpoint``);
* the ``refit_gate`` arms refit the *shipped* procedure from scratch and must reproduce the
  stored checkpoint arrays and AUROCs before the repaired arm is computed;
* the repaired arm differs from the gate in exactly one respect: the concept-head tuning grid
  is extended below ``0.01`` (``[1e-6 ... 10]``; the label head's procedure is unchanged);
* every input cache, checkpoint and the split manifest is SHA-256-checked against the digests
  recorded in the evidence dossier before anything is computed.

Writes ``reports/session14_concept_head_regularization_results.json`` and the new namespace
``experiments/session14_concept_head_regularization/`` and refuses to overwrite any of them.
Protocol: ``reports/session14_concept_prediction_protocol.md`` (written first).

Run from the repository root::

    .venv/bin/python scripts/session14_concept_head_regularization.py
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
from sklearn.metrics import log_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confirmmod  # noqa: E402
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

SHIPPED_GRID = [0.01, 0.1, 1.0, 10.0]
EXTENDED_GRID = [1e-6, 1e-5, 1e-4, 1e-3, 0.01, 0.1, 1.0, 10.0]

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
    "C1": "bad45aedf5e0e897ed5b2c82521dcaf94c692234b54230640cc78f632370b93c",
    "C3": "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc",
}
MANIFEST = ROOT / "data" / "manifests" / "primary_splits.csv"
MANIFEST_SHA = "5bfae41ba0e96953ca97c7c7045c46f76349f4b5589c921ab5438a58bbcbad1e"

PROTOCOL = ROOT / "reports" / "session14_concept_prediction_protocol.md"
RESULTS = ROOT / "reports" / "session14_concept_head_regularization_results.json"
EXPERIMENT_DIR = ROOT / "experiments" / "session14_concept_head_regularization"
CHECKPOINTS = {
    "refit_gate_C3": EXPERIMENT_DIR / "refit_gate_C3.npz",
    "repaired_C3": EXPERIMENT_DIR / "repaired_C3.npz",
    "repaired_C1": EXPERIMENT_DIR / "repaired_C1.npz",
}
INDEX = EXPERIMENT_DIR / "index.json"

TOL_EXACT = 5e-7
BOOT_N, BOOT_SEED = 2000, 0
TIE_TOL = 1e-12
#: ``sklearn.metrics.log_loss`` (1.9.x, the pinned version) clips at ``np.finfo(dtype).eps``
#: and does not renormalise after clipping. The preregistration's ``1e-15`` parenthetical
#: described older versions; the deviation is recorded in ``audit["deviations"]``.
LOG_EPS = float(np.finfo(np.float64).eps)

#: Expected reproductions, from Session 13's audited run. Checks, not results.
ANCHORS = [
    ("shipped_C3_replay", 0.697178, TOL_EXACT),
    ("shipped_C1_replay", 0.700229, TOL_EXACT),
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
    """Abort if any output path already exists. Nothing is ever overwritten."""
    existing = [str(p.relative_to(ROOT)) for p in paths if p.exists()]
    if existing:
        raise SystemExit(f"refusing to overwrite existing output(s): {existing}")


def _auc(y_true: np.ndarray, score: np.ndarray) -> float:
    return metricsmod.auc(y_true, score)


def _concept_matrix(arrays: dict, x: np.ndarray, n_levels: int = LEVELS) -> np.ndarray:
    """Concept-probability matrix from stored head coefficients.

    Mirrors ``confirmatory.apply_checkpoint``'s concept block (softmax or sigmoid per stored
    class count). The two paths are asserted equal on the test split before either is used.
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


def _per_case_log_loss(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> np.ndarray:
    """Per-case per-concept log-loss of the true level, replicating sklearn's internals.

    The pinned ``sklearn.metrics.log_loss`` (1.9.x) computes ``eps = np.finfo(dtype).eps``,
    clips every probability to ``[eps, 1-eps]``, and averages ``-log p_true`` over cases --
    it does *not* renormalise after clipping (versions before 1.8 did, and the
    preregistration's ``1e-15`` parenthetical described those). Reproducing the installed
    arithmetic keeps the paired per-case endpoint numerically identical to the aggregate
    criterion the tuning procedure optimises; ``_sklearn_consistency`` asserts the equality.
    """
    n = len(levels)
    out = np.zeros((n, len(indices)))
    for col, j in enumerate(indices):
        block = np.clip(
            probabilities[:, LEVELS * col:LEVELS * col + LEVELS], LOG_EPS, 1.0 - LOG_EPS
        )
        out[:, col] = -np.log(block[np.arange(n), levels[:, j]])
    return out


def _sklearn_consistency(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> list[dict]:
    """Assert the per-case helper mean equals sklearn log_loss per concept, to 1e-12."""
    per_case = _per_case_log_loss(probabilities, levels, indices)
    rows = []
    for col, j in enumerate(indices):
        block = probabilities[:, LEVELS * col:LEVELS * col + LEVELS]
        reference = float(log_loss(levels[:, j], block, labels=list(range(LEVELS))))
        diff = abs(float(per_case[:, col].mean()) - reference)
        rows.append(dict(concept=CONCEPTS[j], max_abs_diff=diff, passed=diff <= 1e-12))
    return rows


def _validation_curve(
    z: dict[str, np.ndarray],
    levels: dict[str, np.ndarray],
    indices: list[int],
    grid: list[float],
) -> list[float]:
    """Mean validation concept log-loss at every grid point, exactly as ``tune_concept_c``."""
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
    """Predeclared rule: argmin; on a float-tie (< tol) prefer the LARGER C (weaker shrinkage)."""
    best = min(curve)
    candidates = [grid[i] for i, value in enumerate(curve) if value <= best + tol]
    return float(max(candidates)), len(candidates) > 1


def _arrays_from_heads(heads, label_head) -> dict[str, np.ndarray]:
    """Mirror ``confirmatory.export_checkpoints``'s array layout exactly."""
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


def _fit_condition(
    name: str,
    indices: list[int],
    z: dict[str, np.ndarray],
    levels: dict[str, np.ndarray],
    y: dict[str, np.ndarray],
    grid: list[float],
    selection: str,
) -> dict:
    """Fit one linear condition: concept heads on ``grid``, label head on the shipped procedure.

    ``selection="tune"`` reproduces the shipped pipeline exactly (``models.tune_concept_c``,
    used for the refit gate); ``selection="rule"`` applies the preregistered extended-lattice
    rule (argmin, larger-C float-tie break) for the repaired arm.
    """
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
        name=name,
        bank=[CONCEPTS[j] for j in indices],
        grid=list(grid),
        validation_curve=[round(v, 10) for v in curve],
        selected_C=concept_c,
        rule_C=rule_c,
        rule_tie_break_applied=tied,
        models_tune_concept_c_returned=tune_ret,
        selection=selection,
        label_C=label_c,
        constant_heads=constant_heads,
        heads=heads,
        label_head=label_head,
        p_train=p_train,
        p_valid=p_valid,
        p_test=p_test,
        test_proba=test_proba,
        arrays=_arrays_from_heads(heads, label_head),
    )


def _identity_vs_stored(arrays_new: dict, arrays_stored: dict) -> dict:
    """Max abs difference of the refit arrays against the stored checkpoint arrays."""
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
    result = metricsmod.paired_mean_difference(
        repaired_case, shipped_case, n=BOOT_N, seed=BOOT_SEED
    )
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


def _per_concept_deltas(
    repaired_probs: np.ndarray,
    shipped_probs: np.ndarray,
    levels_test: np.ndarray,
    indices: list[int],
) -> list[dict]:
    """Descriptive per-concept deltas: log-loss, accuracy, one-vs-rest macro AUROC."""
    truth = levels_test[:, indices]
    rows = []
    for col, j in enumerate(indices):
        rep_block = repaired_probs[:, LEVELS * col:LEVELS * col + LEVELS]
        ship_block = shipped_probs[:, LEVELS * col:LEVELS * col + LEVELS]
        level_true = truth[:, col]

        def _auc_rows(block: np.ndarray) -> float:
            scores = []
            for level in np.unique(level_true):
                scores.append(_auc((level_true == level).astype(int), block[:, level]))
            return float(np.mean(scores))

        rows.append(dict(
            concept=CONCEPTS[j],
            logloss_repaired=round(float(log_loss(level_true, rep_block, labels=list(range(LEVELS)))), 6),
            logloss_shipped=round(float(log_loss(level_true, ship_block, labels=list(range(LEVELS)))), 6),
            accuracy_repaired=round(float((rep_block.argmax(axis=1) == level_true).mean()), 6),
            accuracy_shipped=round(float((ship_block.argmax(axis=1) == level_true).mean()), 6),
            ovr_macro_auroc_repaired=round(_auc_rows(rep_block), 6),
            ovr_macro_auroc_shipped=round(_auc_rows(ship_block), 6),
            n_test_cases=int(len(level_true)),
        ))
    return rows


def _export_checkpoint(path: Path, arrays: dict, metadata: dict) -> dict:
    np.savez(path, **arrays)
    return dict(
        path=str(path.relative_to(ROOT)),
        sha256=_sha256(path),
        arrays={k: list(np.shape(v)) for k, v in sorted(arrays.items())},
        metadata=metadata,
    )


def _write_results(payload: dict) -> None:
    RESULTS.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")


def _blocked_payload(reason: str, audit: dict, checks: dict) -> dict:
    return {
        "schema": "session14_concept_head_regularization/v1",
        "session": 14,
        "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": "BLOCKED",
        "blocked_reason": reason,
        "audit": audit,
        "checks": checks,
    }


def main() -> int:
    _refuse_existing([RESULTS, INDEX, *CHECKPOINTS.values()])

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
    for name in ("C1", "C3"):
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
            store[split] = {
                "X": handle["X"],
                "y": handle["y"].astype(int),
                "c": handle["c"].astype(int),
            }

    frame = pd.read_csv(MANIFEST)
    level_columns = [f"{cid}_lvl" for cid in CONCEPTS]
    split_rows = []
    for split, name in CACHE.items():
        rows = frame.loc[frame["split"] == split]
        digest = featmod.split_digest(rows["case_num"].tolist(), split)
        y_in_order = bool((rows["y"].to_numpy(dtype=int) == store[split]["y"]).all())
        c_in_order = bool((rows[level_columns].to_numpy(dtype=int) == store[split]["c"]).all())
        split_rows.append(
            dict(split=split, n=len(rows), digest=digest, digest_in_cache_name=digest in name,
                 labels_aligned_in_order=y_in_order, concepts_aligned_in_order=c_in_order)
        )
    if not all(
        r["digest_in_cache_name"] and r["labels_aligned_in_order"] and r["concepts_aligned_in_order"]
        for r in split_rows
    ):
        raise SystemExit(f"split alignment failed, refusing to compute: {split_rows}")

    audit = {
        "git_head": _git("rev-parse", "HEAD"),
        "git_status_porcelain_count": len(_git("status", "--porcelain").splitlines())
        if _git("status", "--porcelain") else 0,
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
        "tolerances": {"exact_recomputation": TOL_EXACT, "lattice_tie": TIE_TOL,
                       "logloss_sklearn": 1e-12},
        "deviations": [
            {
                "id": "PREREG-CLIP",
                "preregistration": (
                    "the protocol's per-case log-loss definition wrote the clip as "
                    "[1e-15, 1-1e-15] with per-row renormalisation, described as 'exactly as "
                    "sklearn.metrics.log_loss does internally'"),
                "implemented": (
                    "sklearn 1.9.1 (pinned) uses eps = np.finfo(float64).eps = "
                    "2.220446049250313e-16 and does not renormalise after clipping; the helper "
                    "replicates the installed arithmetic, which the preregistered binding "
                    "check (mean equality with sklearn.metrics.log_loss <= 1e-12) tests "
                    "directly. The 1e-15/renormalise description matches pre-1.8 sklearn and "
                    "would have failed that check on cases whose true level is a structural "
                    "zero of a two-level concept"),
                "impact": (
                    "only probability blocks with structural zeros (two-level concepts) or "
                    "saturated probabilities are affected; both arms of every paired "
                    "comparison share the same structural zeros, so paired differences are "
                    "invariant to the clip constant and the fix changes no selection or "
                    "endpoint in expectation"),
            },
        ],
    }

    # ------------------------------------------------------------------ representation + replays
    projection = modelsmod.fit_projection(store["train"]["X"])
    z = {split: projection(store[split]["X"]) for split in ("train", "valid", "test")}
    levels = {s: store[s]["c"] for s in ("train", "valid", "test")}
    y_all = {s: store[s]["y"] for s in ("train", "valid", "test")}
    y_test = store["test"]["y"]

    replays = {
        "shipped_C3": confirmmod.apply_checkpoint(
            checkpoint_arrays["C3"], z["test"], "concept_probabilities"),
        "shipped_C1": confirmmod.apply_checkpoint(
            checkpoint_arrays["C1"], z["test"], "concept_probabilities"),
    }
    matrix_consistency = []
    for name, indices in (("C3", C3_INDICES), ("C1", ALL_INDICES)):
        matrix = _concept_matrix(checkpoint_arrays[name], z["test"])
        manual = 1.0 / (1.0 + np.exp(-(matrix @ checkpoint_arrays[name]["label_coef"][0]
                                        + checkpoint_arrays[name]["label_intercept"][0])))
        diff = float(np.max(np.abs(manual - replays[f"shipped_{name}"])))
        matrix_consistency.append(dict(condition=name, max_abs_diff=diff, passed=diff <= 1e-12))

    # ------------------------------------------------------------------ refit gates
    gate_c3 = _fit_condition("refit_gate_C3", C3_INDICES, z, levels, y_all, SHIPPED_GRID, "tune")
    gate_c1 = _fit_condition("refit_gate_C1", ALL_INDICES, z, levels, y_all, SHIPPED_GRID, "tune")
    gate_checks = []
    for name, fitted, stored, replay in (
        ("C3", gate_c3, checkpoint_arrays["C3"], replays["shipped_C3"]),
        ("C1", gate_c1, checkpoint_arrays["C1"], replays["shipped_C1"]),
    ):
        identity = _identity_vs_stored(fitted["arrays"], stored)
        proba_diff = float(np.max(np.abs(fitted["test_proba"] - replay)))
        auroc_diff = abs(_auc(y_test, fitted["test_proba"]) - _auc(y_test, replay))
        gate_checks.append(dict(
            condition=name,
            max_abs_test_proba_diff=proba_diff,
            max_abs_auroc_diff=auroc_diff,
            identity=identity,
            passed=identity["passed"] and proba_diff <= TOL_EXACT and auroc_diff <= TOL_EXACT,
        ))

    if not gate_checks[0]["passed"]:
        checks = {
            "input_hashes_all_match": all(r["match"] for r in input_rows),
            "split_alignment_all_match": all(
                r["digest_in_cache_name"] and r["labels_aligned_in_order"]
                and r["concepts_aligned_in_order"] for r in split_rows),
            "replay_matrix_consistency": matrix_consistency,
            "gate_checks": gate_checks,
        }
        _write_results(_blocked_payload(
            "refit_gate_C3 did not reproduce the shipped C3 checkpoint within tolerance; "
            "per protocol Sec. 9 the repaired arm is not reported.",
            audit, checks,
        ))
        print("status: BLOCKED — refit_gate_C3 failed; results artifact written for the record")
        return 2

    # ------------------------------------------------------------------ repaired arms
    repaired_c3 = _fit_condition("repaired_C3", C3_INDICES, z, levels, y_all, EXTENDED_GRID, "rule")
    repaired_c1 = _fit_condition("repaired_C1", ALL_INDICES, z, levels, y_all, EXTENDED_GRID, "rule")

    # ------------------------------------------------------------------ concept-level endpoint
    shipped_c3_matrix = _concept_matrix(checkpoint_arrays["C3"], z["test"])
    shipped_c1_matrix = _concept_matrix(checkpoint_arrays["C1"], z["test"])

    ll_rep_c3 = _per_case_log_loss(repaired_c3["p_test"], levels["test"], C3_INDICES)
    ll_ship_c3 = _per_case_log_loss(shipped_c3_matrix, levels["test"], C3_INDICES)
    ll_rep_c1 = _per_case_log_loss(repaired_c1["p_test"], levels["test"], ALL_INDICES)
    ll_ship_c1 = _per_case_log_loss(shipped_c1_matrix, levels["test"], ALL_INDICES)

    sklearn_checks = (
        _sklearn_consistency(repaired_c3["p_test"], levels["test"], C3_INDICES)
        + _sklearn_consistency(shipped_c3_matrix, levels["test"], C3_INDICES)
        + _sklearn_consistency(repaired_c1["p_test"], levels["test"], ALL_INDICES)
        + _sklearn_consistency(shipped_c1_matrix, levels["test"], ALL_INDICES)
    )

    rep_case_c3 = ll_rep_c3.mean(axis=1)
    ship_case_c3 = ll_ship_c3.mean(axis=1)
    rep_case_c1 = ll_rep_c1.mean(axis=1)
    ship_case_c1 = ll_ship_c1.mean(axis=1)

    # ------------------------------------------------------------------ comparisons
    comparisons = {
        "primary_downstream_auroc_repaired_C3_minus_shipped_C3": _auroc_comparison(
            y_test, repaired_c3["test_proba"], replays["shipped_C3"]),
        "primary_concept_logloss_repaired_C3_minus_shipped_C3": _logloss_comparison(
            rep_case_c3, ship_case_c3),
        "exploratory_downstream_auroc_repaired_C1_minus_shipped_C1": _auroc_comparison(
            y_test, repaired_c1["test_proba"], replays["shipped_C1"]),
        "exploratory_concept_logloss_repaired_C1_minus_shipped_C1": _logloss_comparison(
            rep_case_c1, ship_case_c1),
    }

    secondary = {
        "C3": _per_concept_deltas(repaired_c3["p_test"], shipped_c3_matrix, levels["test"], C3_INDICES),
        "C1_exploratory": _per_concept_deltas(
            repaired_c1["p_test"], shipped_c1_matrix, levels["test"], ALL_INDICES),
    }

    # ------------------------------------------------------------------ anchors
    aurocs = {
        "shipped_C3_replay": _auc(y_test, replays["shipped_C3"]),
        "shipped_C1_replay": _auc(y_test, replays["shipped_C1"]),
    }
    anchor_rows = []
    for name, expected, tol in ANCHORS:
        recomputed = aurocs[name]
        anchor_rows.append(dict(
            condition=name, expected=expected, recomputed=round(recomputed, 6),
            abs_diff=round(abs(recomputed - expected), 8), tolerance=tol,
            passed=abs(recomputed - expected) <= tol))

    # ------------------------------------------------------------------ checkpoint export
    EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)
    index_conditions = {}
    for key, fitted in (("refit_gate_C3", gate_c3), ("repaired_C3", repaired_c3),
                        ("repaired_C1", repaired_c1)):
        metadata = {
            "role": {
                "refit_gate_C3": "shipped procedure refit; harness gate against C3.npz",
                "repaired_C3": "PRIMARY intervention: extended concept-head lattice",
                "repaired_C1": "exploratory: extended lattice, all seven concepts",
            }[key],
            "bank": fitted["bank"],
            "concept_grid": fitted["grid"],
            "validation_curve": fitted["validation_curve"],
            "selected_Concept_C": fitted["selected_C"],
            "selection_rule": fitted["selection"],
            "rule_tie_break_applied": fitted["rule_tie_break_applied"],
            "models_tune_concept_c_returned": fitted["models_tune_concept_c_returned"],
            "label_C": fitted["label_C"],
            "label_grid": SHIPPED_GRID,
            "constant_heads": fitted["constant_heads"],
        }
        index_conditions[key] = _export_checkpoint(CHECKPOINTS[key], fitted["arrays"], metadata)
    INDEX.write_text(json.dumps({
        "schema": "session14_concept_head_regularization_checkpoints/v1",
        "conditions": index_conditions,
    }, indent=2) + "\n")

    # ------------------------------------------------------------------ status + payload
    anchors_ok = all(r["passed"] for r in anchor_rows)
    gates_ok = all(g["passed"] for g in gate_checks)
    sklearn_ok = all(r["passed"] for r in sklearn_checks)
    matrix_ok = all(r["passed"] for r in matrix_consistency)
    status = "PASS" if (anchors_ok and gates_ok and sklearn_ok and matrix_ok) else "PARTIAL"

    payload = {
        "schema": "session14_concept_head_regularization/v1",
        "session": 14,
        "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
        "question": (
            "Does repairing the concept-head regularization lattice (extending the selected C "
            "below the shipped grid edge 0.01) improve the deployed C3 bottleneck's "
            "concept-probability quality and its test AUROC?"
        ),
        "status": status,
        "audit": audit,
        "lattice": {
            "shipped_grid": SHIPPED_GRID,
            "extended_grid": EXTENDED_GRID,
            "primary_repaired_C3": {
                "validation_mean_logloss_by_C": dict(zip(map(str, EXTENDED_GRID),
                                                         repaired_c3["validation_curve"])),
                "selected_C": repaired_c3["selected_C"],
                "selection_rule": "extended-lattice argmin; larger-C float-tie break (tol 1e-12)",
                "rule_tie_break_applied": repaired_c3["rule_tie_break_applied"],
                "models_tune_concept_c_returned": repaired_c3["models_tune_concept_c_returned"],
                "selected_at_new_edge": repaired_c3["selected_C"] == EXTENDED_GRID[0],
                "selected_at_old_edge": repaired_c3["selected_C"] == 0.01,
                "label_C": repaired_c3["label_C"],
                "constant_heads": repaired_c3["constant_heads"],
            },
            "shipped_procedure_C3": {
                "validation_mean_logloss_by_C": dict(zip(map(str, SHIPPED_GRID),
                                                         gate_c3["validation_curve"])),
                "selected_C": gate_c3["selected_C"],
            },
            "exploratory_repaired_C1": {
                "validation_mean_logloss_by_C": dict(zip(map(str, EXTENDED_GRID),
                                                         repaired_c1["validation_curve"])),
                "selected_C": repaired_c1["selected_C"],
                "rule_tie_break_applied": repaired_c1["rule_tie_break_applied"],
                "models_tune_concept_c_returned": repaired_c1["models_tune_concept_c_returned"],
                "selected_at_new_edge": repaired_c1["selected_C"] == EXTENDED_GRID[0],
                "selected_at_old_edge": repaired_c1["selected_C"] == 0.01,
                "label_C": repaired_c1["label_C"],
                "constant_heads": repaired_c1["constant_heads"],
            },
        },
        "conditions": {
            "shipped_C3": dict(
                role="frozen shipped checkpoint replay (comparator)",
                provenance="experiments/prospective_v2/checkpoints/C3.npz",
                bank=C3_BANK, auroc=round(aurocs["shipped_C3_replay"], 6),
                per_case_proba=[float(v) for v in replays["shipped_C3"]],
                per_concept_logloss=[list(map(float, ll_ship_c3[:, c])) for c in range(3)],
                per_case_mean_logloss=[float(v) for v in ship_case_c3]),
            "repaired_C3": dict(
                role="PRIMARY repaired arm: extended concept-head lattice",
                provenance="fit; extended grid on validation; label head on shipped procedure",
                bank=C3_BANK, selected_Concept_C=repaired_c3["selected_C"],
                label_C=repaired_c3["label_C"],
                auroc=round(_auc(y_test, repaired_c3["test_proba"]), 6),
                per_case_proba=[float(v) for v in repaired_c3["test_proba"]],
                per_concept_logloss=[list(map(float, ll_rep_c3[:, c])) for c in range(3)],
                per_case_mean_logloss=[float(v) for v in rep_case_c3]),
            "shipped_C1": dict(
                role="frozen shipped checkpoint replay (exploratory comparator)",
                provenance="experiments/prospective_v2/checkpoints/C1.npz",
                bank=list(CONCEPTS), auroc=round(aurocs["shipped_C1_replay"], 6),
                per_case_proba=[float(v) for v in replays["shipped_C1"]],
                per_case_mean_logloss=[float(v) for v in ship_case_c1]),
            "repaired_C1": dict(
                role="exploratory repaired arm: extended concept-head lattice, seven concepts",
                provenance="fit; extended grid on validation; label head on shipped procedure",
                bank=list(CONCEPTS), selected_Concept_C=repaired_c1["selected_C"],
                label_C=repaired_c1["label_C"],
                auroc=round(_auc(y_test, repaired_c1["test_proba"]), 6),
                per_case_proba=[float(v) for v in repaired_c1["test_proba"]],
                per_case_mean_logloss=[float(v) for v in rep_case_c1]),
        },
        "y_test": [int(v) for v in y_test],
        "concept_levels_test": {
            "concepts": list(CONCEPTS),
            "C3_bank": C3_BANK,
            "levels": [[int(v) for v in row] for row in levels["test"]],
        },
        "paired_comparisons": comparisons,
        "secondary_per_concept": secondary,
        "checks": {
            "input_hashes_all_match": all(r["match"] for r in input_rows),
            "split_alignment_all_match": all(
                r["digest_in_cache_name"] and r["labels_aligned_in_order"]
                and r["concepts_aligned_in_order"] for r in split_rows),
            "replay_matrix_consistency": matrix_consistency,
            "gate_checks": gate_checks,
            "gates_all_passed": gates_ok,
            "logloss_sklearn_consistency": sklearn_checks,
            "logloss_sklearn_all_passed": sklearn_ok,
            "anchors": anchor_rows,
            "anchors_all_passed": anchors_ok,
            "status": status,
        },
        "limitations": [
            "the paired intervals capture test-sampling variance only; the lattice choice is "
            "data-dependent and no nested/CV scheme exists, so the interval conditions on the "
            "selected model",
            "a CI containing zero is not evidence of equivalence",
            "the Derm7pt dataset has no patient identifier; case-level resampling may understate "
            "uncertainty (lesion clustering, PD-07)",
            "the M11 prefix confound applies to every AUROC in every arm equally and is neither "
            "removed nor modelled here",
            "the repaired arm is a deployable method evaluated like any pipeline arm; it carries "
            "no ceiling interpretation, and 0.913806 remains Session 13's diagnostic oracle "
            "context only",
            "the exploratory C1 results never support confirmatory claims",
            "no clinician review of any concept exists (human_review not_performed, inherited)",
        ],
    }
    _write_results(payload)

    print(f"status: {status}")
    for row in anchor_rows:
        print(f"anchor {row['condition']:22s} {row['recomputed']:.6f} "
              f"(expected {row['expected']}) {'ok' if row['passed'] else 'OUT OF TOLERANCE'}")
    for gate in gate_checks:
        print(f"gate refit_{gate['condition']:3s} passed={gate['passed']} "
              f"max_diff={gate['identity']['max_abs_diff']:.2e} "
              f"proba_diff={gate['max_abs_test_proba_diff']:.2e}")
    lattice_c3 = payload["lattice"]["primary_repaired_C3"]
    print(f"lattice C3: shipped selects {gate_c3['selected_C']}; repaired selects "
          f"{lattice_c3['selected_C']} (rule_C={repaired_c3['rule_C']}, "
          f"tune={lattice_c3['models_tune_concept_c_returned']})")
    print(f"lattice C3 validation curve: "
          f"{dict(zip(map(str, EXTENDED_GRID), repaired_c3['validation_curve']))}")
    primary = comparisons["primary_downstream_auroc_repaired_C3_minus_shipped_C3"]
    print(f"primary downstream: repaired {primary['auroc_a']:.6f} vs shipped "
          f"{primary['auroc_b']:.6f} diff {primary['observed_diff']:+.6f} "
          f"95% CI [{primary['ci_low']:+.4f}, {primary['ci_high']:+.4f}]")
    primary_ll = comparisons["primary_concept_logloss_repaired_C3_minus_shipped_C3"]
    print(f"primary concept log-loss: repaired {primary_ll['mean_logloss_repaired']:.6f} vs "
          f"shipped {primary_ll['mean_logloss_shipped']:.6f} diff "
          f"{primary_ll['observed_diff']:+.6f} 95% CI "
          f"[{primary_ll['ci_low']:+.4f}, {primary_ll['ci_high']:+.4f}]")
    print(f"wrote {RESULTS.relative_to(ROOT)} and {EXPERIMENT_DIR.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
