"""Session 15: the repaired concept bottleneck and oracle-gap audit.

The experiment script is loaded by path, not imported, so these tests exercise the production
decisions the run actually makes rather than a copy of them:

1. the input-integrity gates -- every analytic input is pinned to the SHA-256 recorded in a
   Session 13/14 ledger (or explicitly marked as a first record), and the C3/refit-gate
   byte-identity claim is asserted in the table itself;

2. the per-case log-loss helper is numerically identical (<= 1e-12) to the aggregate
   ``sklearn.metrics.log_loss`` the analysis reports, including the PREREG-CLIP behaviour
   (clip at ``np.finfo(float64).eps``, no renormalisation) and the structural zero of a
   two-level concept in a three-column block;

3. ``_concept_matrix`` reproduces ``confirmatory.apply_checkpoint``'s concept block for
   multinomial and two-level (sigmoid, not one-row softmax) heads -- Session 8's PD-35 was
   exactly that confusion, and the run's ``replay_matrix_consistency`` check depends on it;

4. the frozen-head oracle is a pure forward pass of the stored shipped label head on true
   one-hot concepts, identical to ``apply_checkpoint(..., input_space="onehot_true_concepts")``
   and dependent on no fitting;

5. the refit-oracle reproduction follows Session 13's procedure exactly: one-hot true C3
   levels, label head fit on train only, C selected on validation only, and the guard that
   the grid scan and ``models.tune_c`` agree fires when they do not;

6. ``_fit_condition`` (the repaired-arm reconstruction) touches the test split only to
   predict: replacing the test features and levels leaves every fitted coefficient and
   selected hyperparameter unchanged, and the fitted arrays round-trip through the
   checkpoint API;

7. the paired endpoints are re-derived by an independent percentile-bootstrap
   implementation with the same seed, and the wrappers record the study conventions
   (case-level resampling, n=2000, seed 0, direction);

8. the anchor table is internally consistent: interval anchors bracket the point estimate,
   Session 13's 4-dp interval rows carry the wider tolerance, and the comparison names are
   exactly the four comparisons the protocol preregistered or reproduced;

9. the run artifact, once written, is internally consistent: status agrees with its own
   checks, anchors reproduce the script's table, every reported AUROC and paired interval
   recomputes bit-exactly from the stored per-case probabilities, split digests recompute
   from the manifest, and the hash ledger and per-case CSV agree with the files on disk.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confirmmod          # noqa: E402
from concept_cbm import metrics as metricsmod               # noqa: E402
from concept_cbm import models as modelsmod                 # noqa: E402

RESULTS = ROOT / "reports" / "session15_oracle_gap_results.json"
PROTOCOL = ROOT / "reports" / "session15_oracle_gap_protocol.md"
EXPERIMENT_DIR = ROOT / "experiments" / "session15_oracle_gap_audit"
LEDGER = EXPERIMENT_DIR / "hash_ledger.json"
PER_CASE = EXPERIMENT_DIR / "per_case_predictions.csv"

#: Which stored conditions each AUROC comparison contrasts (``a`` minus ``b``).
AUROC_COMPARISON_PAIRS = {
    "phase3a_downstream_auroc_repaired_minus_shipped": ("repaired_C3", "shipped_C3"),
    "oracle_refit_minus_shipped": ("oracle_C3_refit", "shipped_C3"),
    "oracle_frozen_minus_shipped": ("oracle_C3_frozen", "shipped_C3"),
    "oracle_refit_minus_frozen": ("oracle_C3_refit", "oracle_C3_frozen"),
    "oracle_refit_minus_repaired": ("oracle_C3_refit", "repaired_C3"),
    "oracle_frozen_minus_repaired": ("oracle_C3_frozen", "repaired_C3"),
    "secondary_oracle_all7_minus_predicted_C1": ("oracle_all7", "predicted_C1"),
}

CONDITION_NAMES = {
    "shipped_C3", "repaired_C3", "oracle_C3_refit", "oracle_C3_frozen",
    "predicted_C1", "oracle_all7",
}


def _load_script():
    spec = importlib.util.spec_from_file_location(
        "session15_oracle_gap_audit", ROOT / "scripts" / "session15_oracle_gap_audit.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def script():
    return _load_script()


def _synthetic_store(seed: int = 0):
    """Small linearly learnable problem with all three levels present per concept per split.

    Every concept has all three levels in every split, so no concept head is constant and the
    reconstructed arm exercises the multinomial path the stored checkpoints use.
    """
    rng = np.random.default_rng(seed)
    sizes = {"train": 90, "valid": 45, "test": 45}
    n_concepts = 3
    store = {}
    for split, n in sizes.items():
        levels = rng.integers(0, 3, size=(n, n_concepts))
        for j in range(n_concepts):
            levels[j, j], levels[j + 3, j], levels[j + 6, j] = 0, 1, 2
        informative = np.zeros((n, 3 * n_concepts))
        for j in range(n_concepts):
            informative[np.arange(n), 3 * j + levels[:, j]] = 1.0
        x = informative + rng.normal(scale=0.5, size=(n, 3 * n_concepts))
        y = ((levels[:, 0] >= 1) ^ (rng.random(n) < 0.15)).astype(int)
        y[:2] = np.array([0, 1])
        store[split] = {"X": x, "y": y, "c": levels}
    return store


@pytest.fixture(scope="module")
def store():
    return _synthetic_store()


def _fit_inputs(store):
    splits = ("train", "valid", "test")
    return (
        {s: store[s]["X"] for s in splits},
        {s: store[s]["c"] for s in splits},
        {s: store[s]["y"] for s in splits},
    )


def _independent_paired_auroc(y, a, b, n, seed):
    """Naive percentile bootstrap of ``AUROC(a) - AUROC(b)``, resampling cases only."""
    rng = np.random.default_rng(seed)
    diffs = []
    n_obs = len(y)
    for _ in range(n):
        idx = rng.integers(0, n_obs, n_obs)
        if len(np.unique(y[idx])) < 2:
            continue
        first = float(roc_auc_score(y[idx], a[idx]))
        second = float(roc_auc_score(y[idx], b[idx]))
        if not (np.isnan(first) or np.isnan(second)):
            diffs.append(first - second)
    return np.asarray(diffs)


# ------------------------------------------------------------------ 1. input-integrity gates


class TestInputHashGatingTable:
    def test_recorded_inputs_carry_full_digests_or_are_explicitly_unrecorded(self, script) -> None:
        for kind, split, path, expected in script.RECORDED_INPUTS:
            assert isinstance(path, Path)
            assert expected == "unrecorded" or (
                isinstance(expected, str) and len(expected) == 64
            ), "a recorded input is a hard gate and needs a full SHA-256"

    def test_c3_and_the_refit_gate_are_pinned_to_the_same_digest(self, script) -> None:
        pinned = {
            (row[0], row[1]): row[3] for row in script.RECORDED_INPUTS
        }
        assert pinned[("checkpoint", "C3")] == pinned[("checkpoint", "refit_gate_C3")], (
            "Session 14's refit gate claims the shipped C3 checkpoint byte-for-byte; if the "
            "two expected digests ever differ, one of them moved and the comparison baseline "
            "is no longer the shipped model"
        )

    def test_first_record_inputs_have_no_expected_digest(self, script) -> None:
        for kind, split, path in script.FIRST_RECORD_INPUTS:
            assert isinstance(path, Path) and path.is_file()
        assert all(len(row) == 3 for row in script.FIRST_RECORD_INPUTS)

    def test_sha256_helper_matches_hashlib(self, script, tmp_path) -> None:
        probe = tmp_path / "probe.bin"
        probe.write_bytes(b"session15-integrity-probe")
        assert script._sha256(probe) == hashlib.sha256(b"session15-integrity-probe").hexdigest()

    def test_output_paths_are_the_preregistered_names(self, script) -> None:
        assert script.PROTOCOL == ROOT / "reports" / "session15_oracle_gap_protocol.md"
        assert script.RESULTS == RESULTS
        assert script.LEDGER == EXPERIMENT_DIR / "hash_ledger.json"
        assert script.PER_CASE == EXPERIMENT_DIR / "per_case_predictions.csv"


class TestOutputsAreNeverOverwritten:
    def test_refuse_existing_raises_when_a_target_exists(self, script) -> None:
        with pytest.raises(SystemExit, match="refusing to overwrite"):
            script._refuse_existing([ROOT / "README.md"])

    def test_refuse_existing_passes_when_nothing_exists(self, script) -> None:
        probe = ROOT / "reports" / "s15_test_probe_never_created.json"
        assert not probe.exists()
        assert script._refuse_existing([probe]) is None


# ------------------------------------------------------------- 2. per-case log-loss == sklearn


class TestPerCaseLogLossMatchesSklearn:
    def test_clip_constant_is_the_installed_sklearns_clip(self, script) -> None:
        assert script.LOG_EPS == np.finfo(np.float64).eps, (
            "sklearn 1.9's log_loss clips at np.finfo(dtype).eps and does not renormalise "
            "(Session 14 deviation PREREG-CLIP); a helper that clips elsewhere diverges on "
            "the structural-zero cases and the <= 1e-12 mean-equality check cannot hold"
        )

    def test_mean_equals_sklearn_for_softmax_blocks(self, script) -> None:
        rng = np.random.default_rng(1)
        n = 40
        levels = rng.integers(0, 3, size=(n, 2))
        raw = rng.random((n, 2, 3)) + 0.05
        probabilities = (raw / raw.sum(axis=2, keepdims=True)).reshape(n, 6)
        per_case = script._per_case_log_loss(probabilities, levels, [0, 1])
        for col in range(2):
            block = probabilities[:, 3 * col:3 * col + 3]
            expected = float(log_loss(levels[:, col], block, labels=[0, 1, 2]))
            assert abs(float(per_case[:, col].mean()) - expected) <= 1e-12

    def test_structural_zero_of_a_two_level_concept_is_clipped_like_sklearn(self, script) -> None:
        rng = np.random.default_rng(2)
        n = 30
        q = rng.random(n)
        block = np.column_stack([1.0 - q, np.zeros(n), q])
        levels = rng.integers(0, 3, size=(n, 1))
        per_case = script._per_case_log_loss(block, levels, [0])
        expected = float(log_loss(levels[:, 0], block, labels=[0, 1, 2]))
        assert abs(float(per_case[:, 0].mean()) - expected) <= 1e-12, (
            "a naive -log(0) would be inf and the paired log-loss endpoint would silently be "
            "dominated by cases whose true level is the missing one"
        )

    def test_columns_follow_the_positional_index_list_not_absolute_concept_ids(self, script) -> None:
        rng = np.random.default_rng(6)
        n = 25
        levels = rng.integers(0, 3, size=(n, 3))
        raw = rng.random((n, 2, 3)) + 0.05
        probabilities = (raw / raw.sum(axis=2, keepdims=True)).reshape(n, 6)
        per_case = script._per_case_log_loss(probabilities, levels, [1, 2])
        for col, j in enumerate((1, 2)):
            block = probabilities[:, 3 * col:3 * col + 3]
            expected = float(log_loss(levels[:, j], block, labels=[0, 1, 2]))
            assert abs(float(per_case[:, col].mean()) - expected) <= 1e-12, (
                "the helper maps column k to levels[:, indices[k]]; reading levels by absolute "
                "position here would silently score the wrong concept"
            )

    def test_sklearn_consistency_reports_pass_on_consistent_blocks(self, script) -> None:
        rng = np.random.default_rng(5)
        n = 25
        levels = rng.integers(0, 3, size=(n, 3))
        raw = rng.random((n, 3, 3)) + 0.05
        probabilities = (raw / raw.sum(axis=2, keepdims=True)).reshape(n, 9)
        rows = script._sklearn_consistency(probabilities, levels, [0, 1, 2])
        assert len(rows) == 3 and all(row["passed"] for row in rows)


# ------------------------------------------------- 3. concept matrix == apply_checkpoint block


class TestConceptMatrixMatchesApplyCheckpoint:
    def test_probabilities_match_for_multinomial_and_binary_heads(self, script) -> None:
        rng = np.random.default_rng(3)
        n, dim = 25, 5
        x = rng.normal(size=(n, dim))
        arrays = {
            "concept_0_coef": rng.normal(size=(3, dim)),
            "concept_0_intercept": rng.normal(size=3),
            "concept_0_classes": np.array([0, 1, 2]),
            "concept_1_coef": rng.normal(size=(1, dim)),
            "concept_1_intercept": rng.normal(size=1),
            "concept_1_classes": np.array([0, 2]),
            "concept_2_coef": rng.normal(size=(1, dim)),
            "concept_2_intercept": rng.normal(size=1),
            "concept_2_classes": np.array([1, 2]),
            "label_coef": rng.normal(size=(1, 9)),
            "label_intercept": rng.normal(size=1),
        }
        matrix = script._concept_matrix(arrays, x)
        manual = script._frozen_head_proba(arrays, matrix)
        replay = confirmmod.apply_checkpoint(arrays, x, "concept_probabilities")
        assert np.max(np.abs(manual - replay)) <= 1e-12, (
            "the reimplemented concept block disagrees with apply_checkpoint; the run's "
            "replay_matrix_consistency check would fail, or worse, pass while both are wrong"
        )
        for j, classes in ((1, (0, 2)), (2, (1, 2))):
            block = matrix[:, 3 * j:3 * j + 3]
            missing = ({0, 1, 2} - set(classes)).pop()
            assert np.all(block[:, missing] == 0.0), (
                "a two-level sklearn head is a sigmoid over its two observed classes; the "
                "third level's probability is structurally zero, exactly as in apply_checkpoint"
            )

    def test_two_level_concept_places_zero_on_the_missing_level(self, script) -> None:
        rng = np.random.default_rng(4)
        x = rng.normal(size=(10, 4))
        arrays = {
            "concept_0_coef": rng.normal(size=(1, 4)),
            "concept_0_intercept": np.array([0.3]),
            "concept_0_classes": np.array([1, 2]),
            "label_coef": np.zeros((1, 3)),
            "label_intercept": np.zeros(1),
        }
        matrix = script._concept_matrix(arrays, x)
        assert np.all(matrix[:, 0] == 0.0)
        assert np.allclose(matrix[:, 1:3].sum(axis=1), 1.0)


# ------------------------------------------------------------- 4. the frozen-head oracle


class TestFrozenHeadOracle:
    def test_frozen_head_equals_the_production_onehot_forward_pass(self, script) -> None:
        rng = np.random.default_rng(8)
        n = 30
        levels = rng.integers(0, 3, size=(n, 3))
        onehot = modelsmod.onehot_levels(levels, script.LEVELS)
        arrays = {
            "label_coef": rng.normal(size=(1, 9)),
            "label_intercept": rng.normal(size=1),
        }
        frozen = script._frozen_head_proba(arrays, onehot)
        replay = confirmmod.apply_checkpoint(arrays, None, "onehot_true_concepts", levels=levels)
        assert np.array_equal(frozen, replay), (
            "the frozen-head oracle must be literally the stored label head applied to true "
            "one-hot concepts -- the same computation apply_checkpoint performs for the "
            "oracle checkpoint; any divergence makes it a different diagnostic"
        )
        assert np.all((frozen >= 0.0) & (frozen <= 1.0))

    def test_frozen_head_depends_on_no_fitting_and_no_test_labels(self, script) -> None:
        rng = np.random.default_rng(9)
        levels = rng.integers(0, 3, size=(20, 3))
        onehot = modelsmod.onehot_levels(levels, script.LEVELS)
        arrays = {"label_coef": rng.normal(size=(1, 9)), "label_intercept": rng.normal(size=1)}
        first = script._frozen_head_proba(arrays, onehot)
        second = script._frozen_head_proba(arrays, onehot.copy())
        assert np.array_equal(first, second)


# ------------------------------------------------------- 5. the refit-oracle reproduction


class TestTunedOracleProcedure:
    def test_selected_c_is_the_grid_argmin_and_the_head_is_the_manual_fit(self, script, store) -> None:
        indices = [0, 1, 2]
        result = script._tuned_oracle(store, indices)
        design = {
            s: modelsmod.onehot_levels(store[s]["c"][:, indices], script.LEVELS)
            for s in ("train", "valid", "test")
        }
        losses = []
        for c in script.SHIPPED_GRID:
            head = LogisticRegression(C=c, max_iter=5000).fit(design["train"], store["train"]["y"])
            losses.append(float(log_loss(
                store["valid"]["y"], head.predict_proba(design["valid"])[:, 1], labels=[0, 1])))
        argmin_c = script.SHIPPED_GRID[int(np.argmin(losses))]
        assert result["C_label"] == argmin_c, (
            "the oracle's label head is tuned on validation only, over the shipped grid; a "
            "different selection is a different ceiling"
        )
        assert result["valid_log_loss_by_C"] == [round(v, 8) for v in losses]
        head = LogisticRegression(C=argmin_c, max_iter=5000).fit(design["train"], store["train"]["y"])
        assert np.max(np.abs(result["proba"] - head.predict_proba(design["test"])[:, 1])) <= 1e-12
        assert np.array_equal(result["design_test"], design["test"])

    def test_test_labels_never_enter_the_fit(self, script, store) -> None:
        perturbed = {
            s: {"c": store[s]["c"], "y": store[s]["y"].copy()} for s in store
        }
        perturbed["test"]["y"] = 1 - perturbed["test"]["y"]
        baseline = script._tuned_oracle(store, [0, 1, 2])
        changed = script._tuned_oracle(perturbed, [0, 1, 2])
        assert baseline["C_label"] == changed["C_label"]
        assert np.array_equal(baseline["proba"], changed["proba"])

    def test_guard_fires_when_tune_c_disagrees_with_the_grid_scan(self, script, store, monkeypatch) -> None:
        monkeypatch.setattr(script.modelsmod, "tune_c", lambda *args, **kwargs: 42.0)
        with pytest.raises(AssertionError, match="disagree on C"):
            script._tuned_oracle(store, [0, 1, 2])


# ------------------------------------------- 6. reconstruction touches test only to predict


class TestFitConditionReconstruction:
    def test_rule_selection_path_uses_the_predeclared_rule(self, script, store) -> None:
        z, levels, y = _fit_inputs(store)
        grid = [0.01, 0.1, 1.0]
        fitted = script._fit_condition("recon", [0, 1, 2], z, levels, y, grid, "rule")
        curve = script._validation_curve(z, levels, [0, 1, 2], grid)
        expected_c, tied = script._select_c(curve, grid)
        assert fitted["selected_C"] == expected_c == fitted["rule_C"]
        assert fitted["rule_tie_break_applied"] == tied
        assert fitted["constant_heads"] == []

    def test_test_split_never_influences_the_fit(self, script, store) -> None:
        z, levels, y = _fit_inputs(store)
        grid = [0.01, 0.1, 1.0]
        baseline = script._fit_condition("recon", [0, 1, 2], z, levels, y, grid, "rule")

        z2 = {s: v.copy() for s, v in z.items()}
        levels2 = {s: v.copy() for s, v in levels.items()}
        rng = np.random.default_rng(99)
        z2["test"] = rng.normal(size=z["test"].shape)
        levels2["test"] = rng.integers(0, 3, size=levels["test"].shape)
        changed = script._fit_condition("recon", [0, 1, 2], z2, levels2, y, grid, "rule")

        assert changed["selected_C"] == baseline["selected_C"]
        assert changed["label_C"] == baseline["label_C"]
        assert changed["validation_curve"] == baseline["validation_curve"]
        for key in baseline["arrays"]:
            assert np.array_equal(baseline["arrays"][key], changed["arrays"][key]), (
                f"{key} changed when only the test split was replaced; the reconstruction "
                "would be using test data to fit, and its agreement with the stored repaired "
                "checkpoint would no longer verify a train/validation-only procedure"
            )

    def test_fitted_arrays_round_trip_through_the_checkpoint_api(self, script, store, tmp_path) -> None:
        z, levels, y = _fit_inputs(store)
        fitted = script._fit_condition("rt", [0, 1, 2], z, levels, y, [1.0], "rule")
        np.savez(tmp_path / "rt.npz", **fitted["arrays"])
        stored = confirmmod.load_checkpoint(tmp_path, "rt")
        replay = confirmmod.apply_checkpoint(stored, z["test"], "concept_probabilities")
        assert np.max(np.abs(replay - fitted["test_proba"])) <= 1e-9


# --------------------------------------------- 7. independent bootstrap and wrappers


class TestIndependentBootstrapReDerivation:
    @staticmethod
    def _dataset(seed=11):
        rng = np.random.default_rng(seed)
        n = 80
        y = rng.integers(0, 2, size=n)
        y[:4] = np.array([0, 0, 1, 1])
        a = rng.normal(size=n) + 0.9 * y
        b = rng.normal(size=n) + 0.4 * y
        return y, a, b

    def test_paired_auroc_bootstrap_matches_a_naive_reimplementation(self) -> None:
        y, a, b = self._dataset()
        reference = metricsmod.paired_difference(y, a, b, n=2000, seed=0)
        draws = _independent_paired_auroc(y, a, b, 2000, 0)
        assert reference.mean == float(draws.mean())
        assert reference.std_error == float(draws.std(ddof=1))
        assert reference.ci_low == float(np.percentile(draws, 2.5))
        assert reference.ci_high == float(np.percentile(draws, 97.5))
        assert reference.n_resamples == len(draws)
        assert reference.p_value == metricsmod.bootstrap_p_value(draws, float(draws.mean()))

    def test_paired_mean_bootstrap_matches_a_naive_reimplementation(self) -> None:
        rng = np.random.default_rng(12)
        n = 80
        control = rng.random(n) + 0.1
        treatment = control - 0.05 + rng.normal(scale=0.01, size=n)
        reference = metricsmod.paired_mean_difference(treatment, control, n=2000, seed=0)
        observed = treatment - control
        draws = observed[np.random.default_rng(0).integers(0, n, (2000, n))].mean(axis=1)
        assert reference.mean == float(observed.mean())
        assert reference.std_error == float(observed.std(ddof=1))
        assert reference.ci_low == float(np.percentile(draws, 2.5))
        assert reference.ci_high == float(np.percentile(draws, 97.5))

    def test_auroc_comparison_wrapper_records_the_conventions(self, script) -> None:
        y, a, b = self._dataset(13)
        out = script._auroc_comparison(y, a, b)
        assert set(out) == {
            "auroc_a", "auroc_b", "observed_diff", "mean_diff", "se", "ci_low", "ci_high",
            "n_resamples", "p_value_percentile_bootstrap", "resampling_unit", "bootstrap_seed",
            "direction",
        }
        assert out["auroc_a"] == round(metricsmod.auc(y, a), 6)
        assert out["auroc_b"] == round(metricsmod.auc(y, b), 6)
        assert out["observed_diff"] == round(metricsmod.auc(y, a) - metricsmod.auc(y, b), 6)
        assert out["bootstrap_seed"] == 0 and out["resampling_unit"] == "case"
        assert out["n_resamples"] == 2000
        reference = metricsmod.paired_difference(y, a, b, n=2000, seed=0)
        assert out["mean_diff"] == reference.mean
        assert out["se"] == reference.std_error
        assert out["ci_low"] == reference.ci_low
        assert out["ci_high"] == reference.ci_high
        assert out["direction"] == "positive favors the first-named arm"

    def test_logloss_comparison_wrapper_records_the_conventions(self, script) -> None:
        rng = np.random.default_rng(14)
        shipped = rng.random(80)
        repaired = shipped - 0.05 + rng.normal(scale=0.01, size=80)
        out = script._logloss_comparison(repaired, shipped)
        reference = metricsmod.paired_mean_difference(repaired, shipped, n=2000, seed=0)
        assert out["mean_logloss_repaired"] == float(repaired.mean())
        assert out["mean_logloss_shipped"] == float(shipped.mean())
        assert out["observed_diff"] == float(repaired.mean() - shipped.mean())
        assert out["mean_diff"] == reference.mean
        assert out["ci_low"] == reference.ci_low
        assert out["ci_high"] == reference.ci_high
        assert out["bootstrap_seed"] == 0 and out["n_resamples"] == 2000
        assert out["direction"].startswith("negative favors the repaired arm")


# ------------------------------------------------------------- 8. anchor table consistency


class TestAnchorTableConsistency:
    def test_tolerance_and_bootstrap_constants(self, script) -> None:
        assert script.TOL_EXACT == 5e-7
        assert script.TOL_INTERVAL == 1e-6
        assert script.TOL_S13_INTERVAL == 1e-3
        assert script.BOOT_N == 2000 and script.BOOT_SEED == 0

    def test_auroc_anchor_names_are_the_replayed_conditions(self, script) -> None:
        names = {name for kind, name, _, _ in script.ANCHORS if kind == "auroc"}
        assert names == {"shipped_C3", "repaired_C3", "predicted_C1", "oracle_all7",
                         "oracle_C3_refit"}

    def test_comparison_anchor_names_are_the_four_compared_contrasts(self, script) -> None:
        names = {name for kind, name, _, _ in script.ANCHORS if kind.startswith("comparison")}
        assert names == {
            "phase3a_downstream_auroc_repaired_minus_shipped",
            "phase3a_concept_logloss_repaired_minus_shipped",
            "oracle_refit_minus_shipped",
            "secondary_oracle_all7_minus_predicted_C1",
        }

    def test_interval_anchors_bracket_the_observed_difference(self, script) -> None:
        grouped: dict[str, dict[str, float]] = {}
        for kind, name, expected, _ in script.ANCHORS:
            grouped.setdefault(name, {})[kind] = expected
        for name, row in grouped.items():
            if "comparison_observed_diff" in row:
                assert row["comparison_interval_low"] < row["comparison_observed_diff"] < row[
                    "comparison_interval_high"], f"anchor interval for {name} excludes its point"

    def test_session13_interval_rows_carry_the_wider_tolerance(self, script) -> None:
        by_name = {}
        for kind, name, expected, tol in script.ANCHORS:
            by_name.setdefault(name, {})[kind] = tol
        for kind in ("comparison_interval_low", "comparison_interval_high"):
            assert by_name["phase3a_downstream_auroc_repaired_minus_shipped"][kind] == script.TOL_INTERVAL
            assert by_name["phase3a_concept_logloss_repaired_minus_shipped"][kind] == script.TOL_INTERVAL
            assert by_name["oracle_refit_minus_shipped"][kind] == script.TOL_S13_INTERVAL
            assert by_name["secondary_oracle_all7_minus_predicted_C1"][kind] == script.TOL_S13_INTERVAL


# ------------------------------------------------------------- 9. the run artifact, if present


@pytest.fixture(scope="module")
def run_payload() -> dict:
    return json.loads(RESULTS.read_text())


@pytest.mark.skipif(not RESULTS.is_file(), reason="the Session 15 run has not been executed yet")
class TestRunArtifact:
    def test_status_agrees_with_its_own_checks(self, run_payload) -> None:
        payload = run_payload
        assert payload["status"] in {"PASS", "PARTIAL", "BLOCKED"}
        if payload["status"] == "BLOCKED":
            assert payload.get("blocked_reason")
            return
        checks = payload["checks"]
        all_ok = (
            checks["input_hashes_all_match"]
            and checks["split_alignment_all_match"]
            and checks["cross_artifact_y_test_equal"]
            and all(row["passed"] for row in checks["bank_consistency"])
            and all(row["passed"] for row in checks["diagnostic_provenance"])
            and all(row["passed"] for row in checks["replay_matrix_consistency"])
            and checks["repaired_reconstruction"]["passed"]
            and checks["oracle_reconstruction"]["passed"]
            and all(row["passed"] for row in checks["logloss_sklearn_consistency"])
            and checks["anchors_all_passed"]
        )
        expected = "PASS" if all_ok else "PARTIAL"
        assert payload["status"] == expected, (
            f"status {payload['status']!r} disagrees with the recorded checks"
        )

    def test_written_artifact_implies_input_and_alignment_gates_passed(self, run_payload) -> None:
        checks = run_payload["checks"]
        assert checks["input_hashes_all_match"] is True, (
            "the script aborts before writing on a hash mismatch; an artifact implies a match")
        assert checks["split_alignment_all_match"] is True
        assert checks["cross_artifact_y_test_equal"] is True
        for row in run_payload["audit"]["inputs"]:
            if row["expected_source"] == "recorded":
                assert row["match"] is True and row["expected"] == row["sha256"]
            else:
                assert row["expected"] is None and row["match"] is None

    def test_reconstruction_checks_are_within_tolerance(self, run_payload, script) -> None:
        checks = run_payload["checks"]
        repaired = checks["repaired_reconstruction"]
        assert repaired["passed"] is True
        assert repaired["max_abs_test_proba_diff"] <= script.TOL_EXACT
        assert repaired["max_abs_validation_curve_diff"] <= 1e-9
        assert repaired["selected_Concept_C"] == 0.001
        assert repaired["label_C"] == 1.0
        assert repaired["rule_tie_break_applied"] is False
        assert repaired["constant_heads"] == []
        oracle = checks["oracle_reconstruction"]
        assert oracle["passed"] is True
        assert oracle["max_abs_per_case_proba_diff_vs_session13"] <= script.TOL_EXACT
        assert oracle["refit_C_label"] == 1.0

    def test_anchors_recorded_match_the_script_table(self, run_payload, script) -> None:
        recorded = run_payload["checks"]["anchors"]
        assert len(recorded) == len(script.ANCHORS)
        for kind, name, expected, tol in script.ANCHORS:
            matches = [row for row in recorded if row["kind"] == kind and row["name"] == name]
            assert len(matches) == 1, f"anchor {kind}/{name} missing or duplicated"
            row = matches[0]
            assert row["expected"] == expected and row["tolerance"] == tol
            assert row["passed"] is True, (
                f"anchor {kind}/{name} did not reproduce {expected}; the historical "
                "comparators moved or the recomputation is not the same computation"
            )
            assert row["abs_diff"] <= tol

    def test_reported_condition_aurocs_recompute_from_stored_probabilities(self, run_payload) -> None:
        y = np.asarray(run_payload["y_test"], dtype=int)
        assert set(run_payload["conditions"]) == CONDITION_NAMES
        for name, condition in run_payload["conditions"].items():
            proba = np.asarray(condition["per_case_proba"], dtype=float)
            assert len(proba) == len(y) == 80
            assert np.all((proba >= 0.0) & (proba <= 1.0))
            assert condition["auroc"] == round(metricsmod.auc(y, proba), 6), (
                f"{name}: the stored AUROC is not the stored per-case probabilities' AUROC"
            )

    def test_every_auroc_comparison_recomputes_exactly(self, run_payload, script) -> None:
        y = np.asarray(run_payload["y_test"], dtype=int)
        conditions = run_payload["conditions"]
        assert set(run_payload["paired_comparisons"]) == (
            set(AUROC_COMPARISON_PAIRS) | {"phase3a_concept_logloss_repaired_minus_shipped"}
        )
        for key, (a, b) in AUROC_COMPARISON_PAIRS.items():
            stored = run_payload["paired_comparisons"][key]
            a_proba = np.asarray(conditions[a]["per_case_proba"], dtype=float)
            b_proba = np.asarray(conditions[b]["per_case_proba"], dtype=float)
            result = metricsmod.paired_difference(
                y, a_proba, b_proba, n=script.BOOT_N, seed=script.BOOT_SEED)
            assert stored["mean_diff"] == result.mean, key
            assert stored["se"] == result.std_error, key
            assert stored["ci_low"] == result.ci_low, key
            assert stored["ci_high"] == result.ci_high, key
            assert stored["n_resamples"] == result.n_resamples, key
            assert stored["auroc_a"] == round(metricsmod.auc(y, a_proba), 6), key
            assert stored["observed_diff"] == round(
                metricsmod.auc(y, a_proba) - metricsmod.auc(y, b_proba), 6), key
            assert stored["p_value_percentile_bootstrap"] == (
                None if not np.isfinite(result.p_value) else float(result.p_value)), key

    def test_concept_logloss_comparison_recomputes_exactly(self, run_payload, script) -> None:
        stored = run_payload["paired_comparisons"]["phase3a_concept_logloss_repaired_minus_shipped"]
        repaired = np.asarray(
            run_payload["conditions"]["repaired_C3"]["per_case_mean_logloss"], dtype=float)
        shipped = np.asarray(
            run_payload["conditions"]["shipped_C3"]["per_case_mean_logloss"], dtype=float)
        assert len(repaired) == len(shipped) == 80
        result = metricsmod.paired_mean_difference(
            repaired, shipped, n=script.BOOT_N, seed=script.BOOT_SEED)
        assert stored["mean_logloss_repaired"] == float(repaired.mean())
        assert stored["mean_logloss_shipped"] == float(shipped.mean())
        assert stored["observed_diff"] == float(repaired.mean() - shipped.mean())
        assert stored["mean_diff"] == result.mean
        assert stored["se"] == result.std_error
        assert stored["ci_low"] == result.ci_low
        assert stored["ci_high"] == result.ci_high
        assert stored["n_resamples"] == result.n_resamples

    def test_exploratory_and_preregistered_comparisons_partition_exactly(self, run_payload) -> None:
        block = run_payload["audit"]["preregistered_vs_exploratory"]
        preregistered = set(block["preregistered_this_session"])
        exploratory = set(block["exploratory"])
        assert not (preregistered & exploratory)
        assert set(run_payload["paired_comparisons"]) <= preregistered | exploratory
        assert exploratory == {"oracle_frozen_minus_shipped", "oracle_refit_minus_frozen",
                               "oracle_refit_minus_repaired", "oracle_frozen_minus_repaired"}, (
            "everything that exists only because of Session 15's new frozen-head diagnostic "
            "must be labelled exploratory"
        )
        assert preregistered == {
            "phase3a_downstream_auroc_repaired_minus_shipped",
            "phase3a_concept_logloss_repaired_minus_shipped",
            "oracle_refit_minus_shipped",
            "secondary_oracle_all7_minus_predicted_C1",
            "repaired_reconstruction",
            "oracle_reconstruction",
        }

    def test_split_audit_rows_recompute_from_the_manifest(self, run_payload, script) -> None:
        frame = pd.read_csv(script.MANIFEST)
        for row in run_payload["audit"]["splits"]:
            cases = frame.loc[frame["split"] == row["split"], "case_num"].tolist()
            assert row["n"] == len(cases)
            digest_payload = f"{row['split']}:" + ",".join(
                str(c) for c in sorted(int(c) for c in cases))
            assert row["digest"] == hashlib.sha256(digest_payload.encode()).hexdigest()[:12]
            assert row["digest_in_cache_name"] is True
            assert row["digest"] in script.CACHE[row["split"]]
            case_order = ",".join(str(c) for c in cases)
            assert row["case_order_sha256"] == hashlib.sha256(case_order.encode()).hexdigest()
            assert row["labels_aligned_in_order"] is True
            assert row["concepts_aligned_in_order"] is True

    def test_protocol_digest_recorded_matches_the_protocol_file(self, run_payload, script) -> None:
        assert run_payload["audit"]["protocol_sha256"] == script._sha256(PROTOCOL)

    def test_condition_levels_and_labels_match_the_payload(self, run_payload, script) -> None:
        payload = run_payload
        levels = payload["concept_levels_test"]
        assert levels["concepts"] == list(script.CONCEPTS)
        assert levels["C3_bank"] == script.C3_BANK
        assert len(levels["levels"]) == len(payload["y_test"]) == 80


@pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 15 run has not been executed yet")
class TestHashLedger:
    def test_ledger_digests_match_the_files_on_disk(self, run_payload, script) -> None:
        ledger = json.loads(LEDGER.read_text())
        assert ledger["protocol_sha256"] == script._sha256(PROTOCOL)
        assert ledger["script_sha256"] == script._sha256(Path(script.__file__))
        assert ledger["script_sha256"] == run_payload["audit"]["script_sha256"]
        assert ledger["inputs"] == run_payload["audit"]["inputs"]
        for row in ledger["outputs"]:
            path = ROOT / row["path"]
            assert path.is_file()
            assert script._sha256(path) == row["sha256"], (
                f"output {row['path']} changed after the ledger recorded its digest"
            )


@pytest.mark.skipif(not PER_CASE.is_file(), reason="the Session 15 run has not been executed yet")
class TestPerCasePredictionsCsv:
    def _rows(self):
        with PER_CASE.open(newline="") as handle:
            reader = csv.DictReader(handle)
            return list(reader.fieldnames), list(reader)

    def test_header_and_case_order_match_the_manifest_test_split(self, run_payload, script) -> None:
        fieldnames, rows = self._rows()
        assert fieldnames == [
            "case_num", "y", *[f"{cid}_lvl" for cid in script.C3_BANK],
            "shipped_C3", "repaired_C3", "oracle_C3_refit", "oracle_C3_frozen",
            "predicted_C1", "oracle_all7",
        ]
        frame = pd.read_csv(script.MANIFEST)
        cases = frame.loc[frame["split"] == "test", "case_num"].tolist()
        assert [int(row["case_num"]) for row in rows] == cases
        assert len(rows) == len(run_payload["y_test"]) == 80

    def test_labels_and_levels_match_the_payload(self, run_payload, script) -> None:
        _, rows = self._rows()
        levels = run_payload["concept_levels_test"]["levels"]
        for i, row in enumerate(rows):
            assert int(row["y"]) == int(run_payload["y_test"][i])
            expected = [int(levels[i][j]) for j in script.C3_INDICES]
            observed = [int(row[f"{cid}_lvl"]) for cid in script.C3_BANK]
            assert observed == expected, (
                f"row {i}: CSV C3 levels {observed} differ from the payload's full concept "
                f"rows at C3 positions {script.C3_INDICES} ({expected})"
            )

    def test_probability_columns_equal_the_results_artifact(self, run_payload) -> None:
        _, rows = self._rows()
        for column in ("shipped_C3", "repaired_C3", "oracle_C3_refit", "oracle_C3_frozen",
                       "predicted_C1", "oracle_all7"):
            stored = run_payload["conditions"][column]["per_case_proba"]
            assert len(stored) == len(rows)
            for i, row in enumerate(rows):
                assert float(row[column]) == float(stored[i]), (
                    f"{column} row {i} differs between the CSV and the results artifact"
                )
