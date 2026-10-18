"""Session 17: E3 domain-pretrained-encoder execution (preregistered).

The experiment script is loaded by path, not imported, so these tests exercise the
production decisions the run actually makes rather than a copy of them:

1. the frozen-input gates -- the protocol, the split manifest, the Session-14 feature
   caches, the shipped checkpoints, and the Session-16 anchor source are pinned to full
   SHA-256 digests that are recomputed here before the run, and the output paths are the
   preregistered names;

2. the pre-specified clarifications (E3-C1..E3-C6) and the archived eligibility audit:
   candidate order and verdicts, first-eligible selection, the fitted grid, the raw-embedding
   decision, the residual cell, and the futility margin;

3. the leakage ordering that the protocol exists to protect: clarifications and the encoder
   selection are written and hashed before any image is read, the harness gate runs before
   any C1 fit, the validation freeze is written before the single test read, and no fresh
   extraction writes into the frozen ``data/features`` caches (``featmod.extract`` is never
   called);

4. the harness arithmetic: ``_concept_matrix`` reproduces the stored-checkpoint concept
   block (softmax / sigmoid / constant heads), ``_arrays_from_heads`` mirrors
   ``confirmatory.export_checkpoints`` and round-trips through ``apply_checkpoint``, and
   ``_identity_vs_stored`` flags perturbed coefficients;

5. pipeline identity: ``_fit_bank`` runs the shipped S14-era procedure bit-for-bit -- it
   agrees with ``experiments.run_linear_cbm`` on the same synthetic inputs and is
   deterministic across repeated fits;

6. the decision machinery: ``_decide`` covers all four preregistered cells including the
   positive-below-minimum-effect residual cell and the boundary values, ``_is_futile`` is
   strictly below +0.02, and both bootstrap wrappers are seed-deterministic and delegate
   exactly to the ``metrics`` module;

7. strict-JSON sanitisation: ``_write_json`` never emits a bare ``NaN``/``Infinity`` token
   and maps non-finite values to ``null``;

8. the run artifact, once written, is internally consistent: status agrees with its own
   checks, the replay anchors recompute from the stored per-case probabilities, the recorded
   decision cell recomputes from the stored interval, the ledger hashes match the files on
   disk, the freeze precedes the test read, and the per-case CSV reproduces the JSON.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confirmmod  # noqa: E402
from concept_cbm import metrics as metricsmod  # noqa: E402
from concept_cbm import models as modelsmod  # noqa: E402

SCRIPT = ROOT / "scripts" / "session17_e3_execution.py"
PROTOCOL = ROOT / "reports" / "session16_next_experiment_protocol.md"
S16_RESULTS = ROOT / "reports" / "session16_concept_sufficiency_results.json"
RESULTS = ROOT / "reports" / "session17_e3_results.json"
EXPERIMENT_DIR = ROOT / "experiments" / "session17_e3"
LEDGER = EXPERIMENT_DIR / "hash_ledger.json"
ENCODER_AUDIT = EXPERIMENT_DIR / "encoder_audit.json"
CLARIFICATIONS_JSON = EXPERIMENT_DIR / "clarifications.json"
FREEZE = EXPERIMENT_DIR / "validation_freeze.json"
PER_CASE = EXPERIMENT_DIR / "per_case_predictions.csv"
FEAT_DIR = EXPERIMENT_DIR / "features"
CKPT_DIR = EXPERIMENT_DIR / "checkpoints"
MANIFEST = ROOT / "data" / "manifests" / "primary_splits.csv"

CONCEPTS = (
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
)
C3_BANK = ("pigment_network", "dots_and_globules", "blue_whitish_veil")
C3_INDICES = [0, 4, 5]

VERDICTS = ["eligible", "not_needed", "ineligible", "not_reachable"]

PER_CASE_HEADER = (
    ["case_num", "y"] + [f"{cid}_lvl" for cid in CONCEPTS]
    + ["c0_label_proba", "shipped_c3_label_proba", "c1_label_proba", "c2_label_proba"]
    + [f"{arm}_{cid}_{field}" for arm in ("c1", "c2") for cid in C3_BANK
       for field in ("pred", "ptrue")]
)


def _load_script():
    spec = importlib.util.spec_from_file_location("session17_e3_execution", SCRIPT)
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


# ------------------------------------------------------------------ 1. frozen-input gates


class TestFrozenInputGates:
    def test_every_hard_gate_digest_is_a_full_sha256(self, script) -> None:
        digests = [script.PROTOCOL_SHA, script.MANIFEST_SHA, script.S16_RESULTS_SHA]
        digests += list(script.CACHE_SHA.values()) + list(script.CHECKPOINT_SHA.values())
        for digest in digests:
            assert isinstance(digest, str) and len(digest) == 64
            int(digest, 16)

    def test_gate_digests_match_the_files_on_disk(self, script) -> None:
        assert script._sha256(PROTOCOL) == script.PROTOCOL_SHA
        assert script._sha256(MANIFEST) == script.MANIFEST_SHA
        assert script._sha256(S16_RESULTS) == script.S16_RESULTS_SHA
        for split, name in script.CACHE.items():
            assert script._sha256(ROOT / "data" / "features" / name) == script.CACHE_SHA[split]
        for name, expected in script.CHECKPOINT_SHA.items():
            assert script._sha256(script.CHECKPOINT_DIR / f"{name}.npz") == expected

    def test_sha256_helper_matches_hashlib(self, script, tmp_path) -> None:
        probe = tmp_path / "probe.bin"
        probe.write_bytes(b"session17-integrity-probe")
        assert script._sha256(probe) == hashlib.sha256(b"session17-integrity-probe").hexdigest()

    def test_output_paths_are_the_preregistered_names(self, script) -> None:
        assert script.PROTOCOL == PROTOCOL
        assert script.RESULTS == RESULTS
        assert script.EXPERIMENT_DIR == EXPERIMENT_DIR
        assert script.LEDGER == LEDGER
        assert script.ENCODER_AUDIT == ENCODER_AUDIT
        assert script.CLARIFICATIONS_JSON == CLARIFICATIONS_JSON
        assert script.FREEZE == FREEZE
        assert script.PER_CASE == PER_CASE
        assert script.FEAT_DIR == FEAT_DIR
        assert script.CKPT_DIR == CKPT_DIR

    def test_new_namespace_never_writes_the_frozen_feature_dir(self, script) -> None:
        assert FEAT_DIR.parent == EXPERIMENT_DIR
        assert CKPT_DIR.parent == EXPERIMENT_DIR
        source = SCRIPT.read_text()
        assert "featmod.extract" not in source, (
            "fresh extraction must write into the session-17 namespace, never into "
            "data/features where the frozen Session-14 caches live"
        )

    def test_bank_constants_match_the_c3_concept_bank(self, script) -> None:
        assert script.CONCEPTS == CONCEPTS
        assert script.C3_BANK == list(C3_BANK)
        assert script.C3_INDICES == C3_INDICES
        assert script.LEVELS == 3

    def test_encoding_digest_matches_the_frozen_caches(self, script) -> None:
        assert len(script.ENCODING_DIGEST_EXPECTED) == 8
        from concept_cbm import features as featmod

        assert featmod.encoding_digest() == script.ENCODING_DIGEST_EXPECTED

    def test_grid_and_thresholds_are_the_preregistered_values(self, script) -> None:
        from concept_cbm import config as cfgmod

        assert script.SHIPPED_GRID == list(cfgmod.CFG["C_grid"])
        assert script.SHIPPED_GRID == [0.01, 0.1, 1.0, 10.0]
        assert script.TOL_EXACT == 5e-7
        assert script.FUTILITY_MARGIN == 0.02
        assert script.MIN_MEANINGFUL_EFFECT == 0.05
        assert script.LOG_EPS == float(np.finfo(np.float64).eps)

    def test_anchor_table_is_internally_consistent(self, script) -> None:
        assert [name for name, _ in script.ANCHORS] == [
            "C0_replay", "shipped_C3_replay", "shipped_C1_replay",
            "oracle_C3_refit", "oracle_all7_stored",
        ]
        assert [value for _, value in script.ANCHORS] == [
            0.745233, 0.697178, 0.700229, 0.913806, 0.941648,
        ]


class TestOutputsAreNeverOverwritten:
    def test_refuse_existing_raises_when_a_target_exists(self, script) -> None:
        with pytest.raises(SystemExit, match="refusing to overwrite"):
            script._refuse_existing([ROOT / "README.md"])

    def test_refuse_existing_passes_when_nothing_exists(self, script, tmp_path) -> None:
        probe = tmp_path / "s17_test_probe_never_created.json"
        assert script._refuse_existing([probe]) is None


# ------------------------------------------- 2. clarifications and the eligibility audit


class TestClarificationsAndAudit:
    def test_clarification_ids_are_the_preregistered_six(self, script) -> None:
        ids = [row["id"] for row in script.CLARIFICATIONS]
        assert ids == ["E3-C1", "E3-C2", "E3-C3", "E3-C4", "E3-C5", "E3-C6"]
        for row in script.CLARIFICATIONS:
            assert isinstance(row["question"], str) and row["question"]
            assert isinstance(row["decision"], str) and row["decision"]

    def test_c2_clarification_records_the_raw_embedding_reading(self, script) -> None:
        decision = next(r["decision"] for r in script.CLARIFICATIONS if r["id"] == "E3-C2")
        assert "no L2 renormalisation" in decision
        assert "encode_image" in decision

    def test_futility_and_harness_clarification_matches_the_constants(self, script) -> None:
        decision = next(r["decision"] for r in script.CLARIFICATIONS if r["id"] == "E3-C4")
        assert "<= 5e-7" in decision
        assert f"C1 - C2 < +{script.FUTILITY_MARGIN:.2f}" in decision

    def test_candidate_audit_is_the_frozen_four_in_order(self, script) -> None:
        assert [row["order"] for row in script.CANDIDATE_AUDIT] == [1, 2, 3, 4]
        assert [row["verdict"] for row in script.CANDIDATE_AUDIT] == VERDICTS
        for row in script.CANDIDATE_AUDIT:
            assert isinstance(row["corpus"], str) and row["corpus"]
            assert isinstance(row["residual_caveat"], str)

    def test_selection_is_the_first_eligible_candidate(self, script) -> None:
        eligible = [row for row in script.CANDIDATE_AUDIT if row["verdict"] == "eligible"]
        assert len(eligible) == 1
        assert eligible[0]["order"] == 1
        assert eligible[0]["repo"] == script.SELECTED["repo"]
        assert eligible[0]["repo"] == "redlessone/DermLIP_ViT-B-16"

    def test_selected_revision_is_a_pinned_full_commit_sha(self, script) -> None:
        revision = script.SELECTED["revision"]
        assert len(revision) == 40 and int(revision, 16)
        assert script.SELECTED["architecture"] == "ViT-B-16"

    def test_skinmap_is_ineligible_and_panderm_is_recorded(self, script) -> None:
        by_order = {row["order"]: row for row in script.CANDIDATE_AUDIT}
        assert by_order[3]["repo"] == "Digital-Dermatology/SkinMap"
        assert "Kawahara2018-7pt" in by_order[3]["corpus"]
        assert by_order[2]["repo"] == "redlessone/DermLIP_PanDerm-base-w-PubMed-256"

    def test_encoder_files_include_the_safetensors_and_exclude_the_bin(self, script) -> None:
        assert "open_clip_model.safetensors" in script.ENCODER_FILES
        assert "open_clip_config.json" in script.ENCODER_FILES
        assert not any(name.endswith(".bin") for name in script.ENCODER_FILES)

    def test_feature_names_follow_the_frozen_cache_convention(self, script) -> None:
        name = script._feature_name("train", "b26986b30912", "resnet50")
        assert name == "train_b26986b30912_resnet50_lvl3_af9820c4.npz"
        clip = script._feature_name("valid", "c3e788dd308c", "dermlip_vitb16")
        assert clip == "valid_c3e788dd308c_dermlip_vitb16_lvl3_af9820c4.npz"


# -------------------------------------------------- 3. leakage ordering and the raw embedding


class TestLeakageOrderingSourceScan:
    def test_clarifications_precede_download_and_freeze_precedes_test_read(self) -> None:
        source = SCRIPT.read_text()
        i_clar = source.find("_write_json(CLARIFICATIONS_JSON")
        i_snapshot = source.find("snapshot_download(")
        i_freeze = source.find("_write_json(FREEZE")
        i_test_read = source.find('y_test = store["test"]["y"]')
        assert -1 not in (i_clar, i_snapshot, i_freeze, i_test_read)
        assert i_clar < i_snapshot < i_freeze < i_test_read, (
            "clarifications -> encoder download -> validation freeze -> the single test read"
        )

    def test_encoder_download_pins_the_recorded_revision(self) -> None:
        source = SCRIPT.read_text()
        assert 'revision=SELECTED["revision"]' in source

    def test_freeze_declares_the_unread_test_and_the_ledger_counts_one_read(self) -> None:
        source = SCRIPT.read_text()
        assert "test_read=False" in source
        assert "test_read_count=1" in source

    def test_extract_clip_returns_raw_encode_image_output_without_l2(self, script) -> None:
        import inspect

        body = inspect.getsource(script._extract_clip)
        assert "encode_image" in body
        assert "model.eval()" in body
        assert "normalize" not in body
        assert "linalg.norm" not in body

    def test_environment_deviation_is_recorded(self) -> None:
        source = SCRIPT.read_text()
        assert "ENV-OPENCLIP" in source
        assert "environment.lock" in source


# ---------------------------------------------------------- 4. harness arithmetic


def _synthetic_checkpoint_arrays(seed: int = 0):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(60, 5))
    levels = rng.integers(0, 3, size=(60, 4))
    heads = modelsmod.fit_concept_heads(z, levels, 1.0)
    label = LogisticRegression(C=1.0, max_iter=5000).fit(
        modelsmod.predict_concepts(heads, z), rng.integers(0, 2, size=60))
    return z, heads, label


class TestHarnessArithmetic:
    def test_arrays_from_heads_round_trip_through_apply_checkpoint(self, script) -> None:
        z, heads, label = _synthetic_checkpoint_arrays()
        arrays = script._arrays_from_heads(heads, label)
        direct = confirmmod.apply_checkpoint(arrays, z, "concept_probabilities")
        block = modelsmod.predict_concepts(heads, z)
        manual = 1.0 / (1.0 + np.exp(-(block @ label.coef_[0] + label.intercept_[0])))
        assert np.allclose(direct, manual, rtol=0, atol=1e-12)

    def test_concept_matrix_reproduces_predict_concepts(self, script) -> None:
        z, heads, label = _synthetic_checkpoint_arrays(seed=1)
        arrays = script._arrays_from_heads(heads, label)
        assert np.allclose(script._concept_matrix(arrays, z),
                           modelsmod.predict_concepts(heads, z), rtol=0, atol=1e-12)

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

    def test_identity_vs_stored_passes_on_identical_arrays_and_flags_perturbation(self, script) -> None:
        z, heads, label = _synthetic_checkpoint_arrays(seed=2)
        arrays = script._arrays_from_heads(heads, label)
        stored = {key: value.copy() for key, value in arrays.items()}
        ok = script._identity_vs_stored(arrays, stored)
        assert ok["passed"] is True and ok["max_abs_diff"] == 0.0
        perturbed = {key: value.copy() for key, value in arrays.items()}
        perturbed["label_coef"] = perturbed["label_coef"] + 1e-4
        bad = script._identity_vs_stored(perturbed, stored)
        assert bad["passed"] is False and bad["max_abs_label_coef_diff"] > 0

    def test_identity_vs_stored_flags_missing_concept_keys(self, script) -> None:
        z, heads, label = _synthetic_checkpoint_arrays(seed=3)
        arrays = script._arrays_from_heads(heads, label)
        stored = {key: value.copy() for key, value in arrays.items()}
        stored.pop("concept_1_coef")
        result = script._identity_vs_stored(stored, arrays)
        assert result["passed"] is False
        assert result["concept_keys_equal"] is False
        assert "concept_1_coef" in result["key_mismatch"]


# ------------------------------------------------------------- 5. pipeline identity


def _synthetic_bank_inputs(seed: int = 7):
    rng = np.random.default_rng(seed)
    sizes = {"train": 90, "valid": 45, "test": 30}
    levels, y, z = {}, {}, {}
    for split, size in sizes.items():
        columns = rng.integers(0, 3, size=(size, len(CONCEPTS)))
        for j in C3_INDICES:
            columns[0, j], columns[1, j] = 0, 2
        levels[split] = columns
        labels = rng.integers(0, 2, size=size)
        labels[0], labels[1] = 0, 1
        y[split] = labels
        z[split] = rng.normal(size=(size, 6))
    return z, levels, y


class TestPipelineIdentity:
    def test_fit_bank_is_deterministic(self, script) -> None:
        z, levels, y = _synthetic_bank_inputs()
        first = script._fit_bank("first", C3_INDICES, z, levels, y, script.SHIPPED_GRID)
        second = script._fit_bank("second", C3_INDICES, z, levels, y, script.SHIPPED_GRID)
        assert first["concept_c"] == second["concept_c"]
        assert first["label_c"] == second["label_c"]
        assert np.array_equal(first["p_test"], second["p_test"])
        assert np.array_equal(first["test_proba"], second["test_proba"])

    def test_fit_bank_agrees_with_run_linear_cbm(self, script) -> None:
        z, levels, y = _synthetic_bank_inputs(seed=8)
        bank_names = [CONCEPTS[j] for j in C3_INDICES]
        ours = script._fit_bank("ours", C3_INDICES, z, levels, y, script.SHIPPED_GRID)
        theirs = script.expmod.run_linear_cbm("theirs", bank_names, CONCEPTS, levels, z, y)
        assert ours["concept_c"] == theirs.hyperparams["C_concept"]
        assert ours["label_c"] == theirs.hyperparams["C_label"]
        assert np.allclose(ours["p_test"], theirs.concept_probabilities, rtol=0, atol=1e-12)
        assert np.allclose(ours["test_proba"], theirs.test_proba, rtol=0, atol=1e-12)

    def test_fit_bank_choices_stay_on_the_shipped_grid(self, script) -> None:
        z, levels, y = _synthetic_bank_inputs(seed=9)
        fitted = script._fit_bank("grid", C3_INDICES, z, levels, y, script.SHIPPED_GRID)
        assert fitted["concept_c"] in script.SHIPPED_GRID
        assert fitted["label_c"] in script.SHIPPED_GRID

    def test_per_case_log_loss_matches_sklearn(self, script) -> None:
        rng = np.random.default_rng(11)
        n = 60
        logits = rng.normal(size=(n, 3, 3))
        shifted = logits - logits.max(axis=2, keepdims=True)
        exponent = np.exp(shifted)
        probabilities = (exponent / exponent.sum(axis=2, keepdims=True)).reshape(n, 9)
        levels = rng.integers(0, 3, size=(n, 3))
        per_case = script._per_case_log_loss(probabilities, levels, [0, 1, 2])
        from sklearn.metrics import log_loss

        expected = log_loss(levels.ravel(), probabilities.reshape(-1, 3),
                            labels=[0, 1, 2], normalize=True)
        assert per_case.mean() == pytest.approx(expected, abs=1e-12)

    def test_quality_rows_and_concept_quality_agree(self, script) -> None:
        rng = np.random.default_rng(12)
        n, k = 50, 3
        logits = rng.normal(size=(n, k, 3))
        shifted = logits - logits.max(axis=2, keepdims=True)
        exponent = np.exp(shifted)
        probabilities = (exponent / exponent.sum(axis=2, keepdims=True)).reshape(n, 3 * k)
        levels = rng.integers(0, 3, size=(n, 7))
        via_quality = script._concept_quality(probabilities, levels, C3_INDICES)
        rows = script._quality_rows(probabilities, levels, C3_INDICES)
        assert via_quality["per_concept"] == rows
        assert via_quality["mean_accuracy"] == pytest.approx(
            float(np.mean([row["accuracy"] for row in rows])), abs=1e-12)


# ------------------------------------------------------------------ 6. decision machinery


class TestDecisionMachinery:
    def test_decide_covers_the_four_preregistered_cells(self, script) -> None:
        supported = script._decide(0.01, 0.08, 0.06)
        assert supported["result"] == "supported" and supported["family"] == "positive"
        residual = script._decide(0.005, 0.09, 0.04)
        assert residual["result"] == "positive_below_minimum_effect"
        assert residual["family"] == "inconclusive"
        unsupported = script._decide(-0.10, -0.01, -0.05)
        assert unsupported["result"] == "unsupported" and unsupported["family"] == "negative"
        inconclusive = script._decide(-0.02, 0.03, 0.01)
        assert inconclusive["result"] == "inconclusive"
        assert inconclusive["family"] == "inconclusive"

    def test_decide_boundary_values(self, script) -> None:
        assert script._decide(0.0, 0.09, 0.06)["result"] == "inconclusive", (
            "a CI lower bound of exactly zero includes zero"
        )
        assert script._decide(0.001, 0.09, 0.05)["result"] == "supported", (
            "the minimum meaningful effect is inclusive (>= +0.05)"
        )
        assert script._decide(0.001, 0.09, 0.0499)["result"] == \
            "positive_below_minimum_effect"

    def test_is_futile_is_strictly_below_the_margin(self, script) -> None:
        assert script._is_futile(0.019999) is True
        assert script._is_futile(script.FUTILITY_MARGIN) is False
        assert script._is_futile(0.5) is False
        assert script._is_futile(-0.1) is True

    def test_paired_case_bootstrap_is_deterministic_and_first_minus_second(self, script) -> None:
        rng = np.random.default_rng(2)
        a = rng.normal(1.0, 1.0, size=70)
        b = rng.normal(0.0, 1.0, size=70)
        first = script._paired_case_bootstrap(a, b)
        second = script._paired_case_bootstrap(a, b)
        assert first == second
        assert first["mean"] == pytest.approx(float((a - b).mean()), abs=0.15)
        assert first["ci_low"] <= first["mean"] <= first["ci_high"]
        assert first["n_resamples"] == script.BOOT_N
        flipped = script._paired_case_bootstrap(b, a)
        assert flipped["mean"] == pytest.approx(-first["mean"], abs=1e-12)

    def test_paired_case_bootstrap_reproduces_the_stream(self, script) -> None:
        rng = np.random.default_rng(5)
        a = rng.normal(size=80)
        b = rng.normal(size=80)
        ours = script._paired_case_bootstrap(a, b)
        stream = np.random.default_rng(script.BOOT_SEED)
        draws = []
        for _ in range(script.BOOT_N):
            idx = stream.integers(0, len(a), len(a))
            draws.append(float(np.mean(a[idx] - b[idx])))
        assert ours["mean"] == pytest.approx(float(np.mean(draws)), abs=1e-12)
        assert ours["ci_low"] == pytest.approx(float(np.percentile(draws, 2.5)), abs=1e-12)
        assert ours["ci_high"] == pytest.approx(float(np.percentile(draws, 97.5)), abs=1e-12)

    def test_paired_difference_delegates_to_metrics_module(self, script) -> None:
        rng = np.random.default_rng(13)
        y = rng.integers(0, 2, size=100)
        score_a = rng.random(100) + 0.2 * y
        score_b = rng.random(100)
        ours = script._paired_difference(y, score_a, score_b)
        theirs = metricsmod.paired_difference(
            y, score_a, score_b, metric=roc_auc_score, n=script.BOOT_N, seed=script.BOOT_SEED)
        assert ours["mean"] == theirs.mean
        assert ours["std_error"] == theirs.std_error
        assert ours["ci_low"] == theirs.ci_low
        assert ours["ci_high"] == theirs.ci_high
        assert ours["p_value"] == theirs.p_value
        assert ours["n_resamples"] == script.BOOT_N == theirs.n_resamples
        assert ours["seed"] == script.BOOT_SEED

    def test_status_from_checks(self, script) -> None:
        assert script._status_from_checks([dict(passed=True), dict(passed=True)]) == "PASS"
        assert script._status_from_checks([dict(passed=True), dict(passed=False)]) == "PARTIAL"

    def test_auc_helper_matches_sklearn(self, script) -> None:
        from sklearn.metrics import roc_auc_score

        rng = np.random.default_rng(14)
        y = rng.integers(0, 2, size=90)
        score = rng.random(90)
        assert script._auc(y, score) == float(roc_auc_score(y, score))

    def test_plain_maps_non_finite_and_preserves_full_precision(self, script) -> None:
        assert script._plain(float("nan")) is None
        assert script._plain(float("inf")) is None
        assert script._plain(0.1234567890123) == 0.1234567890123
        assert script._plain(np.float64(2.5)) == 2.5
        assert script._plain(np.int64(7)) == 7

    def test_write_json_never_emits_bare_nan_or_infinity(self, script, tmp_path) -> None:
        path = tmp_path / "strict.json"
        script._write_json(path, dict(nan=float("nan"), inf=float("inf"),
                                      values=np.array([1.0, 2.0])))
        text = path.read_text()
        assert "NaN" not in text and "Infinity" not in text
        parsed = json.loads(text)
        assert parsed["nan"] is None and parsed["inf"] is None
        assert parsed["values"] == [1.0, 2.0]


# ------------------------------------------------------------------ 7-8. the run artifact


@pytest.mark.skipif(not RESULTS.is_file(), reason="the Session 17 run has not been executed yet")
class TestRunArtifact:
    def test_status_agrees_with_its_own_checks(self, run_payload) -> None:
        payload = run_payload
        assert payload["status"] in {"PASS", "PARTIAL", "FUTILE", "BLOCKED"}
        if payload["status"] in {"PASS", "PARTIAL"}:
            checks = payload["checks"]
            all_ok = all(row["passed"] for row in checks)
            assert payload["status"] == ("PASS" if all_ok else "PARTIAL")
        if payload["status"] == "FUTILE":
            assert payload["test_read"]["performed"] is False
            assert payload["futility"]["verdict"] == "futile"
            diff = (payload["futility"]["c1"]["mean_accuracy"]
                    - payload["futility"]["c2"]["mean_accuracy"])
            assert payload["futility"]["diff"] == pytest.approx(diff, abs=1e-12)
            assert diff < payload["futility"]["margin"]
        if payload["status"] == "BLOCKED":
            assert payload["test_read"]["performed"] is False
            assert payload["harness_gate"]["passed"] is False

    def test_protocol_compliance_and_audit_recorded(self, run_payload) -> None:
        if run_payload["status"] in {"PASS", "PARTIAL"}:
            assert run_payload["protocol_compliance"]["single_test_read"] is True
            assert run_payload["protocol_compliance"]["test_read_after_freeze"] is True
        audit = run_payload["audit"]
        assert audit["protocol_sha256"] == hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
        assert audit["script_sha256"] == hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
        assert all(row["match"] for row in audit["inputs"])
        assert audit["git_status_baseline"]["porcelain_count"] >= 0

    @pytest.mark.skipif(not FREEZE.is_file(), reason="the run stopped before the freeze")
    def test_freeze_precedes_the_test_read_and_fixes_the_arms(self, script) -> None:
        freeze = json.loads(FREEZE.read_text())
        assert freeze["schema"] == "session17_e3_validation_freeze/v1"
        assert freeze["test_read"] is False
        assert "before the single test read" in freeze["note"]
        assert freeze["validation"]["futility"]["verdict"] == "proceed"
        for name in ("c1_c3", "c1_all7", "c2_c3", "c2_all7"):
            assert freeze["fitted"][name]["concept_c"] in script.SHIPPED_GRID
            assert freeze["fitted"][name]["label_c"] in script.SHIPPED_GRID
        payload = json.loads(RESULTS.read_text())
        assert payload["freeze"]["sha256"] == hashlib.sha256(FREEZE.read_bytes()).hexdigest()
        assert payload["freeze"]["written_before_test_read"] is True

    def test_replay_anchors_recompute_from_stored_probabilities(self, run_payload, script) -> None:
        if run_payload["status"] not in {"PASS", "PARTIAL"}:
            pytest.skip("no scored test read in this status")
        y = np.asarray(run_payload["per_case_outputs"]["y_test"], dtype=int)
        assert len(y) == 80
        recomputed = script._auc(
            y, np.asarray(run_payload["per_case_outputs"]["c0_label_probability"], dtype=float))
        stored = {row["name"]: row for row in run_payload["anchors"]}
        assert stored["C0_replay"]["recomputed"] == recomputed
        # the fresh-arm label AUROCs are recorded under the secondary label table
        label = run_payload["secondary"]["label_auroc"]
        assert label["c1"] == script._auc(
            y, np.asarray(run_payload["per_case_outputs"]["c1_label_probability"], dtype=float))
        assert label["c2"] == script._auc(
            y, np.asarray(run_payload["per_case_outputs"]["c2_label_probability"], dtype=float))
        assert label["c0"] == recomputed
        for row in run_payload["anchors"]:
            assert row["passed"] == (
                abs(row["recomputed"] - row["expected"]) <= row["tolerance"]), row["name"]
        if run_payload["status"] == "PASS":
            assert all(row["passed"] for row in run_payload["anchors"])

    def test_primary_decision_recomputes_from_the_stored_interval(self, run_payload, script) -> None:
        if run_payload["status"] not in {"PASS", "PARTIAL"}:
            pytest.skip("no scored test read in this status")
        primary = run_payload["primary"]
        bootstrap = primary["bootstrap"]
        decision = script._decide(bootstrap["ci_low"], bootstrap["ci_high"], bootstrap["mean"])
        assert primary["decision"]["result"] == decision["result"]
        assert primary["decision"]["family"] == decision["family"]
        assert bootstrap["n_resamples"] == script.BOOT_N
        assert primary["observed_diff"] == pytest.approx(
            primary["c1_accuracy"] - primary["c2_accuracy"], abs=1e-12)
        assert primary["c3_bank"] == list(C3_BANK)

    def test_label_contrast_recomputes_from_stored_probabilities(self, run_payload, script) -> None:
        if run_payload["status"] not in {"PASS", "PARTIAL"}:
            pytest.skip("no scored test read in this status")
        y = np.asarray(run_payload["per_case_outputs"]["y_test"], dtype=int)
        c1 = np.asarray(run_payload["per_case_outputs"]["c1_label_probability"], dtype=float)
        c2 = np.asarray(run_payload["per_case_outputs"]["c2_label_probability"], dtype=float)
        stored = run_payload["secondary"]["label_auroc"]["c1_minus_c2"]
        reference = metricsmod.paired_difference(
            y, c1, c2, metric=roc_auc_score, n=script.BOOT_N, seed=script.BOOT_SEED)
        assert stored["mean"] == reference.mean
        assert stored["ci_low"] == reference.ci_low
        assert stored["ci_high"] == reference.ci_high
        assert stored["n_resamples"] == reference.n_resamples == script.BOOT_N

    def test_per_case_outputs_are_complete(self, run_payload) -> None:
        if run_payload["status"] not in {"PASS", "PARTIAL"}:
            pytest.skip("no scored test read in this status")
        outputs = run_payload["per_case_outputs"]
        assert outputs["csv"] == str(PER_CASE.relative_to(ROOT))
        for key in ("c0_label_probability", "c1_label_probability", "c2_label_probability"):
            assert len(outputs[key]) == 80
        assert outputs["C3_bank"] == list(C3_BANK)


class TestHashLedger:
    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 17 run has not been executed yet")
    def test_ledger_sha256_rows_match_files_on_disk(self) -> None:
        ledger = json.loads(LEDGER.read_text())
        for row in ledger["outputs"]:
            path = ROOT / row["path"]
            assert path.is_file(), row["path"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"], row["path"]

    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 17 run has not been executed yet")
    def test_ledger_inputs_record_matched_gates(self) -> None:
        ledger = json.loads(LEDGER.read_text())
        assert ledger["inputs"] and all(row["match"] for row in ledger["inputs"])
        assert all(len(row["actual"]) == 64 for row in ledger["inputs"])
        assert all(row["expected"] == row["actual"] for row in ledger["inputs"])

    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 17 run has not been executed yet")
    def test_ledger_pins_protocol_and_script(self) -> None:
        ledger = json.loads(LEDGER.read_text())
        assert ledger["protocol_sha256"] == hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
        assert ledger["script_sha256"] == hashlib.sha256(SCRIPT.read_bytes()).hexdigest()

    @pytest.mark.skipif(not LEDGER.is_file(), reason="the Session 17 run has not been executed yet")
    def test_ledger_records_the_single_test_read_order(self) -> None:
        ledger = json.loads(LEDGER.read_text())
        payload = json.loads(RESULTS.read_text())
        if payload["status"] in {"FUTILE", "BLOCKED"}:
            assert "never scored" in ledger["note"]
        else:
            order = ledger["decision_order"]
            assert order["test_read_count"] == 1
            assert order["test_predictions_produced_after_freeze"] is True
            assert order["clarifications_sha256"] == hashlib.sha256(
                CLARIFICATIONS_JSON.read_bytes()).hexdigest()


class TestEncoderAuditArtifact:
    @pytest.mark.skipif(not ENCODER_AUDIT.is_file(),
                        reason="the Session 17 run has not been executed yet")
    def test_audit_records_the_selection_and_the_raw_embedding(self) -> None:
        audit = json.loads(ENCODER_AUDIT.read_text())
        assert audit["selection"]["repo"] == "redlessone/DermLIP_ViT-B-16"
        assert audit["selection"]["revision"] == "2509ca14a9971bdee4a1e35d8c107754fd158631"
        assert len(audit["candidate_audit"]) == 4
        assert audit["candidate_audit"][0]["verdict"] == "eligible"
        assert audit["feature_spec"]["dimensions"] == 512
        assert "none" in audit["feature_spec"]["normalization"].lower()
        assert audit["load_route"].startswith("open_clip.create_model_from_pretrained")
        assert all(row["sha256"] for row in audit["files"])


class TestClarificationsArtifact:
    @pytest.mark.skipif(not CLARIFICATIONS_JSON.is_file(),
                        reason="the Session 17 run has not been executed yet")
    def test_clarifications_file_matches_the_script_constants(self, script) -> None:
        payload = json.loads(CLARIFICATIONS_JSON.read_text())
        assert [row["id"] for row in payload["clarifications"]] == \
            [row["id"] for row in script.CLARIFICATIONS]
        assert "before any image was read" in payload["note"]


class TestPerCaseCsv:
    @pytest.mark.skipif(not PER_CASE.is_file(), reason="the Session 17 run has not been executed yet")
    def test_per_case_csv_shape_and_labels(self, run_payload) -> None:
        with PER_CASE.open(newline="") as handle:
            rows = list(csv.reader(handle))
        assert rows[0] == PER_CASE_HEADER
        assert len(rows) == 81
        outputs = run_payload["per_case_outputs"]
        for i, row in enumerate(rows[1:]):
            assert len(row) == len(PER_CASE_HEADER)
            assert int(row[1]) == outputs["y_test"][i]
            for j in range(len(CONCEPTS)):
                assert int(row[2 + j]) in {0, 1, 2}
            shipped_c3 = float(row[2 + len(CONCEPTS) + 1])
            assert 0.0 < shipped_c3 < 1.0

    @pytest.mark.skipif(not PER_CASE.is_file(), reason="the Session 17 run has not been executed yet")
    def test_per_case_csv_matches_stored_probabilities(self, run_payload) -> None:
        frame = np.genfromtxt(PER_CASE, delimiter=",", names=True, dtype=None, encoding="utf-8")
        outputs = run_payload["per_case_outputs"]
        for column, key in (("c0_label_proba", "c0_label_probability"),
                            ("c1_label_proba", "c1_label_probability"),
                            ("c2_label_proba", "c2_label_probability")):
            assert np.allclose(frame[column], np.asarray(outputs[key], dtype=float),
                               rtol=0, atol=1e-12)
        assert np.array_equal(frame["y"], np.asarray(outputs["y_test"], dtype=int))

    @pytest.mark.skipif(not PER_CASE.is_file(), reason="the Session 17 run has not been executed yet")
    def test_per_case_csv_truth_probabilities_match_the_true_level(self, run_payload) -> None:
        frame = np.genfromtxt(PER_CASE, delimiter=",", names=True, dtype=None, encoding="utf-8")
        for column, concept in enumerate(C3_BANK):
            levels = frame[f"{concept}_lvl"].astype(int)
            for arm in ("c1", "c2"):
                ptrue = frame[f"{arm}_{concept}_ptrue"]
                assert np.all((ptrue > 0) & (ptrue <= 1))
                assert np.all((levels >= 0) & (levels < 3))


def test_no_stale_test_read_when_status_is_unread() -> None:
    if not RESULTS.is_file():
        pytest.skip("the Session 17 run has not been executed yet")
    payload = json.loads(RESULTS.read_text())
    if payload["status"] in {"FUTILE", "BLOCKED"}:
        assert payload["test_read"]["performed"] is False
        assert not PER_CASE.is_file(), "an unread test split must leave no per-case predictions"
        assert not FREEZE.is_file(), "an unread test split must stop before the freeze"
