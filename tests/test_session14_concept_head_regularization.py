"""Session 14: the concept-head regularization-lattice repair.

The experiment script is loaded by path, not imported, so these tests exercise the production
decisions the run actually makes rather than a copy of them:

1. the preregistered lattice rule -- strict argmin, larger-C break only on a float tie below
   1e-12 -- because the repaired arm's ``C`` and the entire analysis depend on it;
2. the per-case log-loss helper is numerically identical (<= 1e-12) to the aggregate
   ``sklearn.metrics.log_loss`` criterion the tuning procedure minimises, so the paired
   endpoint and the lattice curve describe the same quantity. This includes the structural
   zero of a two-level concept stored in a three-column block: the pinned sklearn (1.9.x)
   clips at ``np.finfo(float64).eps`` and does *not* renormalise, and the preregistration's
   ``1e-15`` parenthetical was corrected to match -- a genuine deviation recorded in the
   run's audit rather than silently implemented;
3. ``_concept_matrix`` reproduces ``confirmatory.apply_checkpoint``'s concept block for
   multinomial, binary (sigmoid, not a one-row softmax) and constant heads. Session 8's PD-35
   was exactly a sigmoid/softmax confusion in this block, and it made the third level's
   probability 0 for every case while looking otherwise plausible;
4. ``_fit_condition(selection="tune")`` on the shipped grid is *exactly*
   ``experiments.run_linear_cbm``: the refit gate must reproduce the shipped pipeline, not a
   variant of it. If the two ever diverge, every "repair" claim compares against the wrong
   baseline;
5. the artefact layout round-trips through ``load_checkpoint``/``apply_checkpoint``, so the
   stored coefficients -- not the in-memory models -- are what the reported probabilities mean;
6. outputs are never overwritten (the script refuses, and this asserts it);
7. the shipped grid is the pipeline's configured grid, and the extended lattice only adds
   finer values below the old edge -- nothing else moves.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.metrics import log_loss

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confirmmod          # noqa: E402
from concept_cbm import experiments as experimentsmod       # noqa: E402

RESULTS = ROOT / "reports" / "session14_concept_head_regularization_results.json"


def _load_script():
    spec = importlib.util.spec_from_file_location(
        "session14_concept_head_regularization",
        ROOT / "scripts" / "session14_concept_head_regularization.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def script():
    return _load_script()


def _synthetic(seed: int = 0):
    """Small linearly learnable problem with all three levels present per concept per split."""
    rng = np.random.default_rng(seed)
    sizes = {"train": 90, "valid": 45, "test": 45}
    n_concepts = 3
    z: dict[str, np.ndarray] = {}
    levels: dict[str, np.ndarray] = {}
    y: dict[str, np.ndarray] = {}
    for split, n in sizes.items():
        lv = rng.integers(0, 3, size=(n, n_concepts))
        for j in range(n_concepts):
            lv[j, j], lv[j + 3, j], lv[j + 6, j] = 0, 1, 2
        informative = np.zeros((n, 3 * n_concepts))
        for j in range(n_concepts):
            informative[np.arange(n), 3 * j + lv[:, j]] = 1.0
        z[split] = informative + rng.normal(scale=0.5, size=(n, 3 * n_concepts))
        levels[split] = lv
        y[split] = ((lv[:, 0] >= 1) ^ (rng.random(n) < 0.15)).astype(int)
        y[split][:2] = np.array([0, 1])
    return z, levels, y


# --------------------------------------------------------------------------- 1. the lattice rule


class TestLatticeRule:
    def test_shipped_grid_is_the_configured_grid(self, script) -> None:
        from concept_cbm import config as cfgmod

        assert script.SHIPPED_GRID == list(cfgmod.CFG["C_grid"]), (
            "the refit gate must tune on the same grid the shipped pipeline used "
            "(CFG['C_grid']); otherwise it reproduces a variant, not the pipeline"
        )

    def test_extended_grid_only_adds_finer_values_below_the_old_edge(self, script) -> None:
        assert set(script.SHIPPED_GRID) <= set(script.EXTENDED_GRID)
        assert min(script.EXTENDED_GRID) < min(script.SHIPPED_GRID)
        assert max(script.EXTENDED_GRID) == max(script.SHIPPED_GRID), (
            "the repair extends the lattice downward at the binding edge only; moving the "
            "upper end would change the procedure in a second way"
        )

    def test_c3_bank_indices_match_the_deployed_bank(self, script) -> None:
        assert [script.CONCEPTS[i] for i in script.C3_INDICES] == script.C3_BANK

    def test_unique_argmin_is_returned(self, script) -> None:
        c, tied = script._select_c([0.5, 0.4, 0.6], [0.01, 0.1, 1.0])
        assert c == 0.1 and tied is False

    def test_float_tie_within_tolerance_prefers_the_larger_c(self, script) -> None:
        grid = [0.01, 0.1, 1.0]
        c, tied = script._select_c([0.4000000000001, 0.4, 0.5], grid)
        assert c == 0.1 and tied is True
        c, tied = script._select_c([0.4, 0.4, 0.6], grid)
        assert c == 0.1 and tied is True

    def test_gap_wider_than_tolerance_is_not_a_tie(self, script) -> None:
        c, tied = script._select_c([0.4, 0.4 + 2e-12, 0.6], [0.01, 0.1, 1.0])
        assert c == 0.01 and tied is False


# ------------------------------------------------------------- 2. per-case log-loss == sklearn


class TestPerCaseLogLossMatchesSklearn:
    def test_clip_constant_is_the_installed_sklearns_clip(self, script) -> None:
        assert script.LOG_EPS == np.finfo(np.float64).eps, (
            "sklearn 1.9's log_loss clips at np.finfo(dtype).eps; a helper that clips "
            "elsewhere diverges on cases whose true level is a structural zero of a "
            "two-level concept, and the <= 1e-12 mean-equality check can no longer hold"
        )

    def test_mean_equals_sklearn_for_softmax_blocks(self, script) -> None:
        rng = np.random.default_rng(1)
        n = 40
        levels = rng.integers(0, 3, size=(n, 2))
        raw = (rng.random((n, 2, 3)) + 0.05)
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
            "a naive -log(0) would be inf and the paired log-loss endpoint would silently "
            "be dominated by cases whose true level is the missing one; sklearn clips at "
            "np.finfo(float64).eps and averages, and the helper must do the same"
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
        manual = 1.0 / (1.0 + np.exp(-(matrix @ arrays["label_coef"][0]
                                        + arrays["label_intercept"][0])))
        replay = confirmmod.apply_checkpoint(arrays, x, "concept_probabilities")
        assert np.max(np.abs(manual - replay)) <= 1e-12, (
            "the reimplemented concept block disagrees with apply_checkpoint; the matrix "
            "consistency check in the run would fail, or worse, pass while both are wrong"
        )
        for j, classes in ((1, (0, 2)), (2, (1, 2))):
            block = matrix[:, 3 * j:3 * j + 3]
            missing = ({0, 1, 2} - set(classes)).pop()
            assert np.all(block[:, missing] == 0.0), (
                "a two-level sklearn head is a sigmoid over its two observed classes; the "
                "third level's probability is structurally zero, exactly as in "
                "apply_checkpoint (a one-row softmax would instead be identically 1)"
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


# ------------------------------------------- 4. the refit gate is the shipped pipeline exactly


class TestRefitGateReproducesTheShippedPipeline:
    def test_shipped_grid_fit_matches_run_linear_cbm(self, script) -> None:
        z, levels, y = _synthetic()
        concept_ids = ["c0", "c1", "c2"]
        fitted = script._fit_condition(
            "gate", list(range(3)), z, levels, y, script.SHIPPED_GRID, "tune")
        reference = experimentsmod.run_linear_cbm(
            "reference", concept_ids, concept_ids, levels, z, y)

        assert fitted["selected_C"] == reference.hyperparams["C_concept"]
        assert fitted["label_C"] == reference.hyperparams["C_label"]
        assert np.max(np.abs(fitted["p_test"] - reference.concept_probabilities)) <= 1e-10
        assert np.max(np.abs(fitted["test_proba"] - reference.test_proba)) <= 1e-10
        for (kind_new, head_new), (kind_ref, head_ref) in zip(
                fitted["heads"], reference.concept_heads):
            assert kind_new == kind_ref
            if kind_new == "lr":
                assert np.max(np.abs(head_new.coef_ - head_ref.coef_)) <= 1e-10
                assert np.max(np.abs(head_new.intercept_ - head_ref.intercept_)) <= 1e-10
            else:
                assert np.allclose(head_new, head_ref)

    def test_rule_selection_path_uses_the_predeclared_rule(self, script) -> None:
        z, levels, y = _synthetic()
        fitted = script._fit_condition(
            "repaired", list(range(3)), z, levels, y, script.EXTENDED_GRID, "rule")
        curve = script._validation_curve(z, levels, list(range(3)), script.EXTENDED_GRID)
        expected_c, expected_tied = script._select_c(curve, script.EXTENDED_GRID)
        assert fitted["selected_C"] == expected_c
        assert fitted["selected_C"] == fitted["rule_C"]
        assert fitted["rule_tie_break_applied"] == expected_tied
        assert fitted["models_tune_concept_c_returned"] in script.EXTENDED_GRID


# --------------------------------------------------------------- 5. artefacts round-trip


class TestFittedArtifactsRoundTrip:
    def test_stored_arrays_reproduce_probabilities_via_load_and_apply(self, script, tmp_path) -> None:
        z, levels, y = _synthetic()
        fitted = script._fit_condition("rt", list(range(3)), z, levels, y, [1.0], "rule")
        np.savez(tmp_path / "rt.npz", **fitted["arrays"])
        stored = confirmmod.load_checkpoint(tmp_path, "rt")
        replay = confirmmod.apply_checkpoint(stored, z["test"], "concept_probabilities")
        assert np.max(np.abs(replay - fitted["test_proba"])) <= 1e-9


# --------------------------------------------------------------------------- 6. no overwrites


class TestOutputsAreNeverOverwritten:
    def test_refuse_existing_raises_when_a_target_exists(self, script) -> None:
        with pytest.raises(SystemExit, match="refusing to overwrite"):
            script._refuse_existing([ROOT / "README.md"])

    def test_refuse_existing_passes_when_nothing_exists(self, script) -> None:
        probe = ROOT / "reports" / "s14_test_probe_never_created.json"
        assert not probe.exists()
        assert script._refuse_existing([probe]) is None


# ------------------------------------------------------------- 7. the run artifact, if present


@pytest.fixture(scope="module")
def run_payload() -> dict:
    return json.loads(RESULTS.read_text())


@pytest.mark.skipif(not RESULTS.is_file(), reason="the Session 14 run has not been executed yet")
class TestRunArtifact:
    def test_status_agrees_with_its_own_checks(self, run_payload, script) -> None:
        payload = run_payload
        assert payload["status"] in {"PASS", "PARTIAL", "BLOCKED"}
        if payload["status"] == "BLOCKED":
            assert payload.get("blocked_reason"), "a blocked run must say why"
            assert "paired_comparisons" not in payload, (
                "a blocked run must not report the repaired arm's comparisons")
            return
        checks = payload["checks"]
        families = [
            checks["anchors_all_passed"],
            checks["gates_all_passed"],
            checks["logloss_sklearn_all_passed"],
            all(row["passed"] for row in checks["replay_matrix_consistency"]),
        ]
        expected = "PASS" if all(families) else "PARTIAL"
        assert payload["status"] == expected, (
            f"status {payload['status']!r} disagrees with the recorded checks {families}")

    def test_a_written_artifact_means_inputs_and_splits_matched(self, run_payload) -> None:
        payload = run_payload
        checks = payload["checks"]
        assert checks["input_hashes_all_match"] is True, (
            "the script aborts before writing on a hash mismatch; an artifact implies match")
        assert checks["split_alignment_all_match"] is True

    def test_alignment_flags_are_the_only_reason_a_run_is_trusted(self, run_payload) -> None:
        payload = run_payload
        for row in payload["audit"]["inputs"]:
            assert row["expected"] == row["actual"] and row["match"] is True

    def test_anchors_are_the_session13_audited_values(self, run_payload, script) -> None:
        payload = run_payload
        anchors = {row["condition"]: row for row in payload["checks"]["anchors"]}
        for name, expected, tol in script.ANCHORS:
            assert name in anchors
            assert anchors[name]["expected"] == expected
            assert anchors[name]["tolerance"] == tol
            assert anchors[name]["passed"] is True, (
                f"{name} did not reproduce the Session 13 audited AUROC {expected}; the "
                "comparators moved or the recomputation is not the same computation"
            )
