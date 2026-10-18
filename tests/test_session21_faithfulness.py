"""Session 21: faithfulness of the committed C3 explanations (sidecar).

The session audited the shipped trace artifact against a rebuilt model. These tests pin the
audit's own integrity, in decreasing order of what they can falsify:

1. the read-only verifier re-derives every endpoint from the committed artifacts and exits 0;
2. the refit gate is bit-level: the reproduced model equals the checkpoint exactly;
3. the falsification fixtures all fail loudly, so the harness is able to fail;
4. the P1 closure identity holds in all three families and algebraically for a synthetic head;
5. the P2 flip counts and S1/S2 aggregates recompute from the raw CSVs;
6. the S3 decomposition identity closes and the shared blocks are bit-identical;
7. access discipline: zero test-label and zero test-annotation reads are recorded.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "session21_faithfulness"
ENDPOINTS = OUT / "endpoints.json"
RESULTS_JSON = ROOT / "reports" / "session21_faithfulness_results.json"
VERIFIER = ROOT / "scripts" / "session21_faithfulness_verify.py"
PREREG_SHA = "3cb26bbf716dcddcbc75e209e7a723bd08c6ad5e119396efceb318c01776de82"
TOL = 1e-12
FIXTURE_FLOOR = 1e-3


def _load_script():
    spec = importlib.util.spec_from_file_location(
        "session21_faithfulness", ROOT / "scripts" / "session21_faithfulness.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCRIPT = _load_script()


@pytest.fixture(scope="module")
def endpoints() -> dict:
    return json.loads(ENDPOINTS.read_text())


def _read_csv(name: str) -> list[dict[str, str]]:
    with (OUT / name).open() as handle:
        return list(csv.DictReader(handle))


def test_verifier_re_derives_every_endpoint():
    result = subprocess.run([sys.executable, str(VERIFIER)], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "60/60 checks passed" in result.stdout


def test_preregistration_hash_is_frozen_and_self_recorded(endpoints):
    on_disk = hashlib.sha256((OUT / "preregistration.md").read_bytes()).hexdigest()
    assert on_disk == PREREG_SHA
    assert endpoints["preregistration"]["sha256"] == on_disk


def test_gate_reproduction_is_bit_level(endpoints):
    gate = endpoints["gate"]
    assert gate["passed"] is True
    rep = gate["reproduction"]
    assert rep["levels_exact"] and rep["class_matches"]
    assert max(rep["max_abs_logit"], rep["max_abs_probability"],
               rep["max_abs_correction"] if "max_abs_correction" in rep
               else rep["max_abs_corrected_probability"]) <= TOL
    for diffs in gate["checkpoint_diffs"].values():
        assert max(diffs.values()) == 0.0


def test_falsification_fixtures_fail_loudly(endpoints):
    fixtures = endpoints["gate"]["fixtures"]
    values = {k: v for k, v in fixtures.items() if k != "fixture_floor"}
    assert values and all(v > FIXTURE_FLOOR for v in values.values())
    assert endpoints["gate"]["fixtures_passed"] is True


def test_p1_closure_identity_in_all_families(endpoints):
    p1 = endpoints["p1_mechanism_closure"]
    assert p1["closure"]["n_pairs"] == 640 and p1["closure"]["n_over_tolerance"] == 0
    assert p1["mask_to_neutral"]["n_pairs"] == 240
    assert p1["correction_counterfactual"]["n_pairs"] == 80
    assert p1["closure"]["max_residual"] <= TOL
    assert p1["mask_to_neutral"]["max_residual"] <= TOL
    assert p1["correction_counterfactual"]["max_residual"] <= TOL
    assert p1["verdict"] == {"stored_claims_close_under_intervention": True,
                             "correction_claims_close": True}


def test_p1_claim_formula_is_the_head_algebra():
    rng = np.random.default_rng(0)
    k, levels = 3, 3

    class StubHead:
        def __init__(self, weights, intercept):
            self.weights = np.asarray(weights, dtype=float)
            self.intercept = float(intercept)

        def logit(self, p):
            return np.asarray(p, dtype=float) @ self.weights.reshape(-1) + self.intercept

    weights = rng.normal(size=(k, levels))
    intercept = float(rng.normal())
    head = StubHead(weights, intercept)
    row = rng.dirichlet(np.ones(levels), size=k).reshape(1, -1)
    logit0 = float(head.logit(row)[0])
    contribution = np.array([row[0, SCRIPT.faithfulness.block_range(j)] @ weights[j] + intercept / k
                             for j in range(k)])
    for j in range(k):
        for level in range(levels):
            measured = SCRIPT.measured_delta(head, row, logit0, j,
                                             np.atleast_2d(SCRIPT.one_hot(level)))
            claimed = SCRIPT.claimed_delta(weights, intercept, k, j, level, contribution[j])
            assert measured == pytest.approx(claimed, abs=1e-12)


def test_kendall_tau3_known_values():
    increasing = np.array([0.1, 0.5, 0.9])
    assert SCRIPT.kendall_tau3(increasing, increasing) == 1.0
    assert SCRIPT.kendall_tau3(increasing, increasing[::-1]) == -1.0
    assert SCRIPT.kendall_tau3(increasing, np.array([0.5, 0.1, 0.9])) == pytest.approx(1 / 3)
    # one tied pair contributes to neither count: 2 concordant of 3 pairs
    assert SCRIPT.kendall_tau3(increasing, np.array([0.1, 0.1, 0.9])) == pytest.approx(2 / 3)


def test_p2_flip_counts_and_display_loss_recompute(endpoints):
    rows = _read_csv("display_reconstruction.csv")
    p2 = endpoints["p2_display_sufficiency"]
    assert p2["rule_r1"]["class_flips"] == sum(int(r["flip_r1"]) for r in rows)
    assert p2["rule_r2"]["class_flips"] == sum(int(r["flip_r2"]) for r in rows)
    for index, concept in enumerate(("pigment_network", "dots_and_globules", "blue_whitish_veil")):
        recomputed = float(np.mean([float(r[f"display_loss_{index}"]) for r in rows]))
        assert recomputed == pytest.approx(p2["display_loss_per_concept"][concept], abs=1e-9)


def test_s2_permutation_shape_and_structural_no_leakage(endpoints):
    rows = _read_csv("necessity.csv")
    permutation = [r for r in rows if r["family"] == "cross_case_permutation"]
    neutral = [r for r in rows if r["family"] == "all_neutral"]
    assert len(permutation) == 100 * 80 and len(neutral) == 80
    s2 = endpoints["s2_necessity"]
    assert s2["structural_no_leakage"]["label_head_input_width"] == 3 * 3
    assert s2["structural_no_leakage"]["label_head_consumes_concept_tensor_only"] is True
    per_case = {}
    for row in permutation:
        per_case.setdefault(row["case_id"], []).append(int(row["flipped"]))
    recomputed = float(np.mean([np.mean(v) for v in per_case.values()]))
    assert recomputed == pytest.approx(s2["per_case_flip_rate_mean"], abs=1e-12)


def test_s3_decomposition_identity_and_shared_blocks(endpoints):
    rows = _read_csv("c4_comparison.csv")
    s3 = endpoints["s3_c4_arm"]
    for row in rows:
        recomposed = float(row["shared_head_divergence"]) + float(row["pruned_block_contribution"])
        assert abs(float(row["logit_divergence"]) - recomposed) <= 1e-12
    assert s3["shared_concept_max_prob_diff"] == 0.0
    assert all(value == 1.0 for value in s3["shared_concept_level_agreement"].values())
    assert s3["class_flips"] == sum(int(r["class_flip"]) for r in rows) == 1
    assert "out of scope" in s3["scope_note"]


def test_access_discipline_and_results_copy(endpoints):
    counters = endpoints["access_counters"]
    assert counters == {"test_feature_reads": 1, "test_label_reads": 0,
                        "test_concept_reads": 0, "meta_or_split_manifest_reads": 0}
    assert RESULTS_JSON.read_bytes() == ENDPOINTS.read_bytes()
