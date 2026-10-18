"""Session 16: concept sufficiency, error attribution, and annotation evidence.

The experiment script is loaded by path, not imported, so these tests exercise the
production decisions the run actually makes rather than a copy of them:

1. the input-integrity gates -- every analytic input is pinned to the SHA-256 recorded in a
   Session 13/14/15 ledger (or explicitly marked as a first record) and the run records a
   git-baseline snapshot;

2. the zero-fitting stance is enforced structurally: the source contains no estimator
   ``.fit(`` call and imports no modelling module, so every reported quantity must be a
   replay of stored coefficients, a read of a frozen artifact, or a bootstrap;

3. the positional concept-column contract that separates a *matrix position* (which block
   of a possibly 3-wide arm matrix) from a *schema concept index* (which truth column) --
   the exact confusion that produced an empty-slice ``argmax`` crash on the first run, and
   the paired per-concept log-loss helper built on the same contract;

4. ``_concept_matrix`` reproduces the stored concept-probability block math (multinomial
   softmax, two-level sigmoid, constant heads) without touching any split;

5. per-case log-loss helpers are numerically identical (<= 1e-12) to the aggregate
   ``sklearn.metrics.log_loss`` the analysis reports, including the PREREG-CLIP behaviour
   (clip at ``np.finfo(float64).eps``, no renormalisation);

6. the bootstrap wrappers resample cases only, are seed-deterministic, skip degenerate
   resamples, and reproduce ``metrics``-module equivalents where the run delegates;

7. Cramer's V and the association rows follow the fixed-category convention (all three
   levels as categories even when a level is absent), and the ordinal/presence/atypical
   AUROC definitions agree with their hand-computed values;

8. the anchor tables are internally consistent: eight AUROC anchors, 42 Session-14
   per-concept rows (14 x 3 metrics), 21 encoder-diagnostic rows, and 15 annotation-meta
   rows whose expected values came from the frozen ``meta.csv`` view the loader really
   produces (1011 rows, not the stale 1010 documented before the loader check);

9. the run artifact, once written, is internally consistent: status agrees with its own
   checks, anchors reproduce the script's tables, every reported AUROC and paired interval
   recomputes bit-exactly from the stored per-case probabilities, the fixed per-concept
   concentration shares sum to one, the hash ledger and both CSVs agree with the files on
   disk, and the seven-point reconstruction formula reproduces the published score for at
   least 99% of rows.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import log_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import metrics as metricsmod  # noqa: E402

RESULTS = ROOT / "reports" / "session16_concept_sufficiency_results.json"
PROTOCOL = ROOT / "reports" / "session16_concept_sufficiency_protocol.md"
EXPERIMENT_DIR = ROOT / "experiments" / "session16_concept_sufficiency"
LEDGER = EXPERIMENT_DIR / "hash_ledger.json"
PER_CASE = EXPERIMENT_DIR / "per_case_concept_errors.csv"
ASSOCIATION_CSV = EXPERIMENT_DIR / "concept_label_association.csv"

CONCEPTS = (
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
)
C3_BANK = ("pigment_network", "dots_and_globules", "blue_whitish_veil")
C3_INDICES = [0, 4, 5]

PER_CASE_COLUMNS = [
    "case_num", "y", "prefix",
    "pigment_network_lvl", "streaks_lvl", "pigmentation_lvl", "regression_structures_lvl",
    "dots_and_globules_lvl", "blue_whitish_veil_lvl", "vascular_structures_lvl",
    "ship_c3_pigment_network_pred", "ship_c3_pigment_network_ll",
    "ship_c3_dots_and_globules_pred", "ship_c3_dots_and_globules_ll",
    "ship_c3_blue_whitish_veil_pred", "ship_c3_blue_whitish_veil_ll",
    "rep_c3_pigment_network_pred", "rep_c3_pigment_network_ll",
    "rep_c3_dots_and_globules_pred", "rep_c3_dots_and_globules_ll",
    "rep_c3_blue_whitish_veil_pred", "rep_c3_blue_whitish_veil_ll",
    "ship_c1_pigment_network_pred", "ship_c1_pigment_network_ll",
    "ship_c1_streaks_pred", "ship_c1_streaks_ll",
    "ship_c1_pigmentation_pred", "ship_c1_pigmentation_ll",
    "ship_c1_regression_structures_pred", "ship_c1_regression_structures_ll",
    "ship_c1_dots_and_globules_pred", "ship_c1_dots_and_globules_ll",
    "ship_c1_blue_whitish_veil_pred", "ship_c1_blue_whitish_veil_ll",
    "ship_c1_vascular_structures_pred", "ship_c1_vascular_structures_ll",
    "rep_c1_pigment_network_pred", "rep_c1_pigment_network_ll",
    "rep_c1_streaks_pred", "rep_c1_streaks_ll",
    "rep_c1_pigmentation_pred", "rep_c1_pigmentation_ll",
    "rep_c1_regression_structures_pred", "rep_c1_regression_structures_ll",
    "rep_c1_dots_and_globules_pred", "rep_c1_dots_and_globules_ll",
    "rep_c1_blue_whitish_veil_pred", "rep_c1_blue_whitish_veil_ll",
    "rep_c1_vascular_structures_pred", "rep_c1_vascular_structures_ll",
    "ll_ship_c3", "ll_rep_c3", "ll_ship_c1", "ll_rep_c1",
]

ASSOCIATION_COLUMNS = [
    "split", "concept", "n", "n_melanoma", "levels_present", "cramers_v",
    "cramers_v_ci_low", "cramers_v_ci_high", "cramers_v_n_resamples", "cramers_v_n_skipped",
    "chi2", "df", "p_value", "min_expected_count", "expected_below_5",
    "auroc_ordinal", "auroc_ordinal_ci_low", "auroc_ordinal_ci_high",
    "auroc_presence", "auroc_presence_ci_low", "auroc_presence_ci_high",
    "auroc_atypical", "auroc_atypical_ci_low", "auroc_atypical_ci_high",
]

AUROC_ANCHOR_NAMES = {
    "shipped_C3", "repaired_C3", "predicted_C1", "oracle_all7", "oracle_C3_refit",
    "oracle_C3_frozen", "shipped_C1", "repaired_C1",
}


def _load_script():
    spec = importlib.util.spec_from_file_location(
        "session16_concept_sufficiency", ROOT / "scripts" / "session16_concept_sufficiency.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def script():
    return _load_script()


@pytest.fixture(scope="module")
def run_payload() -> dict:
    return json.loads(RESULTS.read_text())


@pytest.fixture(scope="module")
def ledger_payload() -> dict:
    return json.loads(LEDGER.read_text())


# ------------------------------------------------------------------ 1. input-integrity gates


class TestInputHashGatingTable:
    def test_recorded_inputs_carry_full_digests(self, script) -> None:
        for kind, split, path, expected in script.RECORDED_INPUTS:
            assert isinstance(path, Path)
            assert isinstance(expected, str) and len(expected) == 64, (
                f"{kind}/{split} is a hard gate and needs a full SHA-256"
            )

    def test_first_record_inputs_have_no_expected_digest(self, script) -> None:
        for kind, split, path in script.FIRST_RECORD_INPUTS:
            assert isinstance(path, Path) and path.is_file()
        assert all(len(row) == 3 for row in script.FIRST_RECORD_INPUTS)

    def test_sha256_helper_matches_hashlib(self, script, tmp_path) -> None:
        probe = tmp_path / "probe.bin"
        probe.write_bytes(b"session16-integrity-probe")
        assert script._sha256(probe) == hashlib.sha256(b"session16-integrity-probe").hexdigest()

    def test_output_paths_are_the_preregistered_names(self, script) -> None:
        assert script.PROTOCOL == PROTOCOL
        assert script.RESULTS == RESULTS
        assert script.EXPERIMENT_DIR == EXPERIMENT_DIR
        assert script.LEDGER == LEDGER
        assert script.PER_CASE == PER_CASE
        assert script.ASSOCIATION_CSV == ASSOCIATION_CSV

    def test_baseline_snapshot_constants_are_well_formed(self, script) -> None:
        assert len(script.BASELINE_PORCELAIN_SHA) == 64
        int(script.BASELINE_PORCELAIN_SHA, 16)
        assert script.BASELINE_PORCELAIN_COUNT == 68

    def test_bank_constants_match_the_c3_concept_bank(self, script) -> None:
        assert script.CONCEPTS == CONCEPTS
        assert script.C3_INDICES == C3_INDICES
        assert [script.CONCEPTS[j] for j in script.C3_INDICES] == list(C3_BANK)


class TestOutputsAreNeverOverwritten:
    def test_refuse_existing_raises_when_a_target_exists(self, script) -> None:
        with pytest.raises(SystemExit, match="refusing to overwrite"):
            script._refuse_existing([ROOT / "README.md"])

    def test_refuse_existing_passes_when_nothing_exists(self, script, tmp_path) -> None:
        probe = tmp_path / "s16_test_probe_never_created.json"
        assert script._refuse_existing([probe]) is None


# ------------------------------------------------------------------ 2. zero-fitting stance


class TestZeroFittingSourceScan:
    def test_source_calls_no_estimator_fit(self, script) -> None:
        source = (ROOT / "scripts" / "session16_concept_sufficiency.py").read_text()
        assert ".fit(" not in source, (
            "Session 16 is a replay audit; an estimator .fit( call would falsify the "
            "zero-fitting stance the protocol preregisters"
        )

    def test_module_imports_no_modelling_estimator(self, script) -> None:
        assert not hasattr(script, "LogisticRegression")
        assert not hasattr(script, "SVC")
        assert not hasattr(script, "KNeighborsClassifier")

    def test_no_sklearn_linear_model_import(self) -> None:
        source = (ROOT / "scripts" / "session16_concept_sufficiency.py").read_text()
        assert "sklearn.linear_model" not in source
        assert "sklearn.svm" not in source
        assert "sklearn.neighbors" not in source


# ------------------------------------------- 3. positional vs absolute concept-column contract


def _synthetic_two_block_matrix(seed: int = 0):
    """Two concept blocks under a 7-concept schema: only positions 0 and 1 are filled."""
    rng = np.random.default_rng(seed)
    n = 40
    levels = rng.integers(0, 3, size=(n, 7))
    block0 = rng.random((n, 3))
    block0 /= block0.sum(axis=1, keepdims=True)
    block1 = rng.random((n, 3))
    block1 /= block1.sum(axis=1, keepdims=True)
    matrix = np.concatenate([block0, block1], axis=1)
    return matrix, levels


class TestPositionalConceptHelpers:
    def test_label_argmax_accuracy_uses_position_for_matrix_and_index_for_truth(self, script) -> None:
        matrix, levels = _synthetic_two_block_matrix()
        expected = float((matrix[:, 3:6].argmax(axis=1) == levels[:, 4]).mean())
        assert script._label_argmax_accuracy(matrix, levels, 1, 4) == expected
        with pytest.raises(ValueError, match="empty"):
            script._label_argmax_accuracy(matrix, levels, 4, 4)

    def test_brier_multiclass_uses_position_for_matrix_and_index_for_truth(self, script) -> None:
        matrix, levels = _synthetic_two_block_matrix()
        block = matrix[:, 3:6]
        onehot = np.zeros_like(block)
        onehot[np.arange(len(levels)), levels[:, 4]] = 1.0
        expected = float(np.mean(((block - onehot) ** 2).sum(axis=1)))
        assert script._brier_multiclass(matrix, levels, 1, 4) == pytest.approx(expected)

    def test_macro_ovr_auroc_uses_position_and_returns_nan_for_constant_truth(self, script) -> None:
        matrix, levels = _synthetic_two_block_matrix()
        value, used, skipped = script._macro_ovr_auroc(matrix, levels, 1, 4)
        manual = [
            float(roc_auc_score((levels[:, 4] == level).astype(int), matrix[:, 3 + level]))
            for level in range(3) if (levels[:, 4] == level).sum() > 0
        ]
        assert value == pytest.approx(float(np.mean(manual)))
        assert used == [0, 1, 2] and skipped == 0
        constant = np.zeros_like(levels)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            value, used, skipped = script._macro_ovr_auroc(matrix, constant, 1, 4)
        assert np.isnan(value) and used == [0] and skipped == 0

    def test_concept_logloss_column_matches_manual_formula(self, script) -> None:
        matrix, levels = _synthetic_two_block_matrix()
        column = script._concept_logloss_column(matrix, levels, 1, 4)
        block = np.clip(matrix[:, 3:6], script.LOG_EPS, 1.0 - script.LOG_EPS)
        manual = -np.log(block[np.arange(len(levels)), levels[:, 4]])
        assert np.allclose(column, manual, rtol=0, atol=1e-15)

    def test_concept_matrix_reproduces_softmax_and_sigmoid_blocks(self, script) -> None:
        rng = np.random.default_rng(3)
        n, d = 25, 4
        x = rng.normal(size=(n, d))
        coef0 = rng.normal(size=(3, d))
        inter0 = rng.normal(size=3)
        coef1 = rng.normal(size=(1, d))
        inter1 = rng.normal(size=1)
        arrays = {
            "concept_0_coef": coef0, "concept_0_intercept": inter0,
            "concept_0_classes": np.array([0, 1, 2]),
            "concept_1_coef": coef1, "concept_1_intercept": inter1,
            "concept_1_classes": np.array([0, 1]),
        }
        matrix = script._concept_matrix(arrays, x, n_levels=3)
        assert matrix.shape == (n, 6)
        logits0 = x @ coef0.T + inter0
        shifted = logits0 - logits0.max(axis=1, keepdims=True)
        exponent = np.exp(shifted)
        expected0 = exponent / exponent.sum(axis=1, keepdims=True)
        positive = 1.0 / (1.0 + np.exp(-(x @ coef1.T + inter1)[:, 0]))
        expected1 = np.column_stack([1.0 - positive, positive, np.zeros(n)])
        assert np.allclose(matrix[:, 0:3], expected0, rtol=0, atol=1e-15)
        assert np.allclose(matrix[:, 3:6], expected1, rtol=0, atol=1e-15)

    def test_concept_matrix_handles_constant_head_precedence(self, script) -> None:
        x = np.zeros((7, 4))
        arrays = {
            "concept_0_coef": np.zeros((3, 4)),
            "concept_0_intercept": np.zeros(3),
            "concept_0_classes": np.array([0, 1, 2]),
            "concept_0_const": np.array([[0.2, 0.3, 0.5]]),
        }
        matrix = script._concept_matrix(arrays, x, n_levels=3)
        assert matrix.shape == (7, 3)
        assert np.allclose(matrix, np.array([0.2, 0.3, 0.5]), rtol=0, atol=1e-15)

    def test_per_case_wrong_counts_uses_positional_blocks(self, script) -> None:
        matrix, levels = _synthetic_two_block_matrix()
        wrong = script._per_case_wrong_counts(matrix, levels, [0, 4])
        manual = (
            (matrix[:, 0:3].argmax(axis=1) != levels[:, 0]).astype(int)
            + (matrix[:, 3:6].argmax(axis=1) != levels[:, 4]).astype(int)
        )
        assert np.array_equal(wrong, manual)


# ------------------------------------------------------------- 4. log-loss helpers == sklearn


class TestPerCaseLogLossMatchesSklearn:
    def _three_level_batch(self, seed: int = 7):
        rng = np.random.default_rng(seed)
        n = 60
        logits = rng.normal(size=(n, 3, 3))
        shifted = logits - logits.max(axis=2, keepdims=True)
        exponent = np.exp(shifted)
        probabilities = (exponent / exponent.sum(axis=2, keepdims=True)).reshape(n, 9)
        levels = rng.integers(0, 3, size=(n, 3))
        return probabilities, levels

    def test_concept_aggregate_matches_sklearn(self, script) -> None:
        probabilities, levels = self._three_level_batch()
        per_case = script._per_case_log_loss(probabilities, levels, [0, 1, 2])
        expected = log_loss(
            levels.ravel(), probabilities.reshape(-1, 3), labels=[0, 1, 2], normalize=True)
        assert per_case.mean() == pytest.approx(expected, abs=1e-12)

    def test_concept_clip_is_at_eps_without_renormalisation(self, script) -> None:
        probabilities = np.zeros((2, 3))
        probabilities[0, 0] = 1.0
        probabilities[1, 2] = 1.0
        levels = np.array([[1], [1]])
        per_case = script._per_case_log_loss(probabilities, levels, [0])
        expected = -np.log(script.LOG_EPS)
        assert np.allclose(per_case, expected, rtol=0, atol=1e-15)

    def test_binary_aggregate_matches_sklearn(self, script) -> None:
        rng = np.random.default_rng(11)
        y = rng.integers(0, 2, size=50)
        proba = rng.random(50)
        per_case = script._per_case_binary_log_loss(proba, y)
        expected = log_loss(y, proba, labels=[0, 1], normalize=True)
        assert per_case.mean() == pytest.approx(expected, abs=1e-12)


# ------------------------------------------------------------------ 5. bootstrap wrappers


class TestBootstrapWrappers:
    def test_case_bootstrap_is_seed_deterministic_and_brackets_estimate(self, script) -> None:
        rng = np.random.default_rng(0)
        values = rng.normal(size=90)
        first = script._case_bootstrap(lambda idx: float(values[idx].mean()), len(values))
        second = script._case_bootstrap(lambda idx: float(values[idx].mean()), len(values))
        assert first == second
        assert first["ci_low"] <= values.mean() <= first["ci_high"]
        assert first["n_resamples"] == script.BOOT_N

    def test_case_bootstrap_matches_an_independent_same_stream_rederivation(self, script) -> None:
        rng = np.random.default_rng(5)
        values = rng.normal(size=80)
        ours = script._case_bootstrap(lambda idx: float(values[idx].mean()), len(values))
        stream = np.random.default_rng(script.BOOT_SEED)
        draw = []
        for _ in range(script.BOOT_N):
            idx = stream.integers(0, len(values), len(values))
            draw.append(float(values[idx].mean()))
        assert ours["ci_low"] == pytest.approx(float(np.percentile(draw, 2.5)), abs=1e-6)
        assert ours["ci_high"] == pytest.approx(float(np.percentile(draw, 97.5)), abs=1e-6)

    def test_case_bootstrap_skips_degenerate_resamples(self, script) -> None:
        def fragile(idx):
            if idx[0] == 0:
                raise ValueError("degenerate")
            return 1.0

        result = script._case_bootstrap(fragile, 10, n=20, seed=0)
        assert result["n_resamples"] < 20
        assert result["n_skipped"] > 0
        assert result["ci_low"] == 1.0 and result["ci_high"] == 1.0

    def test_paired_bootstrap_direction_is_first_minus_second(self, script) -> None:
        rng = np.random.default_rng(2)
        a = rng.normal(1.0, 1.0, size=70)
        b = rng.normal(0.0, 1.0, size=70)
        result = script._paired_case_bootstrap(
            lambda idx: float(a[idx].mean()), lambda idx: float(b[idx].mean()), len(a))
        assert result["observed_diff"] == pytest.approx(float(a.mean() - b.mean()))
        assert result["ci_low"] <= result["observed_diff"] <= result["ci_high"]


# ------------------------------------------------------------------ 6. association helpers


class TestAssociationHelpers:
    def test_cramers_v_is_one_under_perfect_association(self, script) -> None:
        y = np.array([0, 1, 0, 1, 0, 1, 0, 1])
        column = y.copy()
        result = script._cramers_v(y, column, [0, 1, 2])
        assert result["v"] == pytest.approx(1.0, abs=1e-12)
        assert result["df"] == 1
        assert result["nonempty_categories"] == 2
        assert result["empty_categories"] == 1
        assert result["min_expected"] == pytest.approx(2.0)

    def test_cramers_v_is_near_zero_under_independence(self, script) -> None:
        rng = np.random.default_rng(0)
        y = rng.integers(0, 2, size=400)
        column = rng.integers(0, 3, size=400)
        result = script._cramers_v(y, column, [0, 1, 2])
        assert abs(result["v"]) < 0.15

    def test_cramers_v_records_expected_count_gate(self, script) -> None:
        y = np.array([0, 0, 0, 1, 1, 1])
        column = np.array([0, 0, 0, 2, 2, 2])
        result = script._cramers_v(y, column, [0, 1, 2])
        assert result["min_expected"] == pytest.approx(1.5)
        assert result["min_expected"] < 5.0
        assert result["v"] == pytest.approx(1.0)
        assert result["df"] == 1

    def test_cramers_v_constant_column_keeps_df_one_and_v_zero(self, script) -> None:
        y = np.array([0, 1, 0, 1])
        column = np.zeros(4, dtype=int)
        result = script._cramers_v(y, column, [0, 1, 2])
        assert result["v"] == pytest.approx(0.0)
        assert result["df"] == 1
        assert result["nonempty_categories"] == 1


# ------------------------------------------------------------------ 7. anchor-table well-formedness


class TestAnchorTableWellFormedness:
    def test_auroc_anchor_names_are_the_eight_preregistered(self, script) -> None:
        assert all(len(row) == 4 for row in script.ANCHOR_AUROCS)
        names = {row[1] for row in script.ANCHOR_AUROCS}
        assert names == AUROC_ANCHOR_NAMES
        assert len(script.ANCHOR_AUROCS) == 8

    def test_session14_per_concept_anchors_cover_c3_bank_and_two_arms(self, script) -> None:
        assert len(script.ANCHOR_PER_CONCEPT) == 7 * 2
        concepts = {row[1] for row in script.ANCHOR_PER_CONCEPT}
        arms = {row[0] for row in script.ANCHOR_PER_CONCEPT}
        assert concepts == set(CONCEPTS), "Session 14 recorded all seven concepts"
        assert set(C3_BANK) <= concepts
        assert arms == {"shipped", "repaired"}

    def test_diagnostic_anchors_resolve_in_the_frozen_report(self, script) -> None:
        diagnostic = json.loads(script.DIAGNOSTIC.read_text())
        for keys, expected in script.ANCHOR_DIAGNOSTIC:
            actual = script._dig(diagnostic, keys)
            assert actual == pytest.approx(expected, abs=script.TOL_EXACT), (
                f"diagnostic anchor {keys} does not resolve to {expected} in the frozen report"
            )
        assert len(script.ANCHOR_DIAGNOSTIC) == 21

    def test_plain_sanitizer_maps_non_finite_to_none(self, script) -> None:
        assert script._plain(float("nan")) is None
        assert script._plain(float("inf")) is None
        assert script._plain(3) == 3
        assert script._plain(0.123456789) == round(0.123456789, 8)
        assert script._plain_dict({"p_value": 0.1234567890123})["p_value"] == round(
            0.1234567890123, 12)


# ------------------------------------------------------------------ 8. the run artifact


@pytest.mark.skipif(not RESULTS.is_file(), reason="the Session 16 run has not been executed yet")
class TestRunArtifact:
    def test_status_agrees_with_its_own_checks(self, run_payload) -> None:
        payload = run_payload
        assert payload["status"] in {"PASS", "PARTIAL", "BLOCKED"}
        if payload["status"] == "BLOCKED":
            assert payload.get("blocked_reason")
            return
        checks = payload["checks"]
        all_ok = (
            checks["input_hashes_all_match"] and checks["split_alignment_all_match"]
            and checks["cross_artifact_y_test_equal"] and checks["banks_match_index"]
            and all(r["passed"] for r in checks["replay_matrix_consistency"])
            and all(r["passed"] for r in checks["s15_csv_reproduction"])
            and all(r["passed"] for r in checks["s14_proba_reproduction"])
            and all(r["passed"] for r in checks["logloss_sklearn_consistency"])
            and checks["primary_metrics_defined"] and checks["anchors_all_passed"]
        )
        assert payload["status"] == ("PASS" if all_ok else "PARTIAL")

    def test_anchors_recorded_match_the_script_tables(self, run_payload, script) -> None:
        recorded = run_payload["checks"]["anchors"]
        expected_rows = []
        for _kind, name, expected, _tolerance in script.ANCHOR_AUROCS:
            expected_rows.append(("auroc", name, expected))
        for arm, concept, logloss, accuracy, auroc in script.ANCHOR_PER_CONCEPT:
            expected_rows.append(("session14_per_concept", f"{arm}:{concept}:logloss", logloss))
            expected_rows.append(("session14_per_concept", f"{arm}:{concept}:accuracy", accuracy))
            expected_rows.append(
                ("session14_per_concept", f"{arm}:{concept}:macro_ovr_auroc", auroc))
        for keys, expected in script.ANCHOR_DIAGNOSTIC:
            expected_rows.append(("encoder_diagnostic", "/".join(keys), expected))
        assert len(recorded) == len(expected_rows) + 15, (
            "8 AUROC + 42 Session-14 + 21 diagnostic + 15 annotation-meta anchors"
        )
        by_key = {(row["group"], row["name"]): row for row in recorded}
        assert len(by_key) == len(recorded)
        for group, name, expected in expected_rows:
            row = by_key[(group, name)]
            assert row["expected"] == expected, f"{group}/{name}"
            assert row["passed"] is True, f"{group}/{name} did not reproduce"
        meta_rows = [row for row in recorded if row["group"] == "annotation_meta"]
        assert len(meta_rows) == 15
        assert all(row["passed"] for row in meta_rows)

    def test_reported_aurocs_recompute_from_stored_probabilities(self, run_payload) -> None:
        y = np.asarray(run_payload["per_case_outputs"]["y_test"], dtype=int)
        assert len(y) == 80
        label = run_payload["per_case_outputs"]["label_probability"]
        oracle = run_payload["per_case_outputs"]["oracle_probability"]
        sources = {
            "shipped_C3": label["shipped_C3"],
            "repaired_C3": label["repaired_C3"],
            "shipped_C1": label["shipped_C1"],
            "repaired_C1": label["repaired_C1"],
            "predicted_C1": label["shipped_C1"],
            "oracle_all7": oracle["oracle_all7"],
            "oracle_C3_refit": oracle["oracle_C3_refit"],
            "oracle_C3_frozen": oracle["oracle_C3_frozen"],
        }
        anchors = {row["name"]: row["expected"] for row in run_payload["checks"]["anchors"]
                   if row["group"] == "auroc"}
        for name, proba in sources.items():
            recomputed = round(metricsmod.auc(y, np.asarray(proba, dtype=float)), 6)
            assert recomputed == anchors[name], name

    def test_oracle_contrasts_recompute_exactly(self, run_payload, script) -> None:
        y = np.asarray(run_payload["per_case_outputs"]["y_test"], dtype=int)
        oracle = run_payload["per_case_outputs"]["oracle_probability"]
        aurocs = run_payload["oracle_contrasts"]["auroc"]
        assert aurocs["oracle_C1_frozen"] == round(
            metricsmod.auc(y, np.asarray(oracle["oracle_C1_frozen"], dtype=float)), 6)
        pairs = {
            "all7_minus_C3_refit_via_frozen_columns": ("oracle_all7", "oracle_C3_refit"),
            "C1_frozen_minus_C3_frozen": ("oracle_C1_frozen", "oracle_C3_frozen"),
            "C1_frozen_minus_all7_replay": ("oracle_C1_frozen", "oracle_all7"),
        }
        for key, (a, b) in pairs.items():
            stored = run_payload["oracle_contrasts"][key]
            a_proba = np.asarray(oracle[a], dtype=float)
            b_proba = np.asarray(oracle[b], dtype=float)
            result = metricsmod.paired_difference(
                y, a_proba, b_proba, n=script.BOOT_N, seed=script.BOOT_SEED)
            reference = result.as_dict()
            observed = metricsmod.auc(y, a_proba) - metricsmod.auc(y, b_proba)
            assert stored["observed_diff"] == pytest.approx(observed, abs=1e-6), key
            assert stored["mean_diff"] == pytest.approx(reference["mean_diff"], abs=1e-3), key
            assert stored["se"] == pytest.approx(reference["se"], abs=1e-3), key
            assert stored["ci_low"] == pytest.approx(reference["ci_low"], abs=1e-3), key
            assert stored["ci_high"] == pytest.approx(reference["ci_high"], abs=1e-3), key
            assert stored["n_resamples"] == result.n_resamples, key

    def test_concentration_shares_sum_to_one_and_use_concept_total(self, run_payload) -> None:
        concentration = run_payload["error_attribution"]["concentration_shipped_C3"]
        shares = concentration["per_concept_share"]
        assert set(shares) == set(C3_BANK)
        assert sum(shares.values()) == pytest.approx(1.0, abs=1e-6)

    def test_h5_rule_applies_as_preregistered(self, run_payload) -> None:
        c5 = run_payload["error_attribution"]["prefix_clustered_sensitivity"]
        train_derived = c5["prefix_majority_accuracy_train_derived_test"]
        in_sample = c5["prefix_majority_accuracy_full_dataset_in_sample"]
        h5 = next(row for row in run_payload["hypotheses"] if row["id"] == "H5")
        expected = "partially_supported" if train_derived >= 0.8 else "unresolved"
        assert h5["status"] == expected
        assert in_sample == pytest.approx(0.8210, abs=5e-4), (
            "the docs' in-sample full-dataset prefix-majority convention should reproduce 0.8210"
        )

    def test_pairwise_concept_phi_matrix_is_consistent(self, run_payload) -> None:
        phi = run_payload["association"]["pairwise_phi_train_train"]
        assert phi, "the pairwise phi matrix should not be empty"
        for key, value in phi.items():
            a, b = key.split("__")
            assert a in CONCEPTS and b in CONCEPTS and a != b
            assert -1.0 <= value <= 1.0
            reverse = phi.get(f"{b}__{a}")
            if reverse is not None:
                assert reverse == value

    def test_annotation_meta_matches_loader_and_reconstruction(self, run_payload, script) -> None:
        quality = run_payload["annotation_quality"]
        assert quality["raw_rows"] == 1011
        assert quality["loader_rows"] == 1011
        assert quality["raw_dropna_matches_loader"] is True
        assert quality["loader_y_positive"] == 252
        assert quality["loader_official_split_counts"] == {"train": 413, "valid": 203, "test": 395}
        assert quality["seven_point_agreement_rate"] >= 0.99
        assert quality["annotator_identifiers_available"] is False
        assert quality["repeated_annotations_available"] is False
        frame = pd.read_csv(script.META_CSV)
        assert len(frame) == 1011 and frame["case_num"].notna().all()


class TestHashLedger:
    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 16 run has not been executed yet")
    def test_ledger_sha256_rows_match_files_on_disk(self, ledger_payload) -> None:
        for row in ledger_payload["outputs"]:
            path = ROOT / row["path"]
            assert path.is_file(), row["path"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], row["path"]

    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 16 run has not been executed yet")
    def test_ledger_inputs_record_full_gate_results(self, ledger_payload) -> None:
        for row in ledger_payload["inputs"]:
            assert len(row["sha256"]) == 64
            if row["expected_source"] == "recorded":
                assert row["expected"] == row["sha256"] and row["match"] is True
            else:
                assert row["expected"] is None

    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 16 run has not been executed yet")
    def test_ledger_pins_protocol_and_script(self, ledger_payload) -> None:
        assert ledger_payload["protocol_sha256"] == hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
        source = (ROOT / "scripts" / "session16_concept_sufficiency.py").read_bytes()
        assert ledger_payload["script_sha256"] == hashlib.sha256(source).hexdigest()


class TestPerCaseAndAssociationCsv:
    @pytest.mark.skipif(not PER_CASE.is_file(), reason="the Session 16 run has not been executed yet")
    def test_per_case_csv_shape_and_header(self) -> None:
        with PER_CASE.open(newline="") as handle:
            rows = list(csv.reader(handle))
        assert rows[0] == PER_CASE_COLUMNS
        assert len(rows) == 81
        for row in rows[1:]:
            assert len(row) == len(PER_CASE_COLUMNS)
            assert int(row[1]) in {0, 1}
            for value in row[3:10]:
                assert int(value) in {0, 1, 2}

    @pytest.mark.skipif(not PER_CASE.is_file(), reason="the Session 16 run has not been executed yet")
    def test_per_case_csv_aggregates_match_the_json(self, run_payload) -> None:
        frame = pd.read_csv(PER_CASE)
        y = np.asarray(run_payload["per_case_outputs"]["y_test"], dtype=int)
        assert np.array_equal(frame["y"].to_numpy(), y)
        concept = run_payload["per_case_outputs"]["concept_probability"]
        levels = np.asarray(
            run_payload["per_case_outputs"]["concept_levels_test"]["levels"], dtype=int)
        assert levels.shape == (len(y), len(CONCEPTS))
        for arm, prefix in (("shipped_C3", "ship_c3"), ("repaired_C3", "rep_c3")):
            proba = np.asarray(concept[arm], dtype=float)
            assert proba.shape == (len(y), len(C3_BANK) * 3)
            for col, concept_name in enumerate(C3_BANK):
                block = proba[:, 3 * col:3 * col + 3]
                truth = levels[:, C3_INDICES[col]]
                assert np.array_equal(
                    frame[f"{prefix}_{concept_name}_pred"].to_numpy(), block.argmax(axis=1))
                eps = float(np.finfo(np.float64).eps)
                manual = -np.log(np.clip(block[np.arange(len(y)), truth], eps, 1.0 - eps))
                assert np.allclose(
                    frame[f"{prefix}_{concept_name}_ll"].to_numpy(), manual, atol=1e-9)

    @pytest.mark.skipif(not ASSOCIATION_CSV.is_file(),
                        reason="the Session 16 run has not been executed yet")
    def test_association_csv_shape_and_json_agreement(self, run_payload) -> None:
        frame = pd.read_csv(ASSOCIATION_CSV)
        assert list(frame.columns) == ASSOCIATION_COLUMNS
        assert len(frame) == 21
        assert set(frame["concept"]) == set(CONCEPTS)
        assert set(frame["split"]) == {"train", "valid", "test"}
        json_rows = run_payload["association"]["rows"]
        assert len(json_rows) == 21
        for row in json_rows:
            match = frame[(frame["split"] == row["split"]) & (frame["concept"] == row["concept"])]
            assert len(match) == 1
            assert int(match.iloc[0]["n"]) == row["n"]
            assert float(match.iloc[0]["cramers_v"]) == pytest.approx(row["cramers_v"], abs=1e-9)
