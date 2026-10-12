"""Bottleneck architecture, the concept-only pathway, and explanation traces (Sec. 6.3, 6.7)."""

from __future__ import annotations

import numpy as np
import pytest
import torch
from sklearn.linear_model import LogisticRegression

from concept_cbm import explain, models
from concept_cbm.schema import load_schema

LEVELS = 3


class TestConceptOnlyPathway:
    def test_sec_6_3_forbids_an_image_bypass(self):
        """The task head must consume only the concept vector."""
        model = models.SoftmaxBottleneckModel(16, 3)
        assert model.to_classes.in_features == 3 * LEVELS
        assert model.to_classes.in_features != 16

    def test_bottleneck_is_a_distribution(self):
        model = models.SoftmaxBottleneckModel(16, 3)
        _, probabilities = model(torch.randn(5, 16))
        assert probabilities.shape == (5, 3, LEVELS)
        assert torch.allclose(probabilities.sum(-1), torch.ones(5, 3), atol=1e-5)

    def test_label_head_reads_the_flattened_bottleneck(self):
        model = models.SoftmaxBottleneckModel(16, 3)
        logits, probabilities = model(torch.randn(5, 16))
        assert logits.shape == (5, 2)
        manual = model.to_classes(probabilities.reshape(5, -1))
        assert torch.allclose(logits, manual, atol=1e-6)


class TestNormalisation:
    def test_blocks_are_renormalised(self):
        rng = np.random.default_rng(0)
        raw = rng.random((10, 9)) * 1e-6      # rows nowhere near summing to one
        out = models.normalize_concepts(raw, 10)
        assert np.allclose(out.reshape(10, 3, 3).sum(axis=2), 1.0)

    def test_already_normalised_input_is_unchanged(self):
        rng = np.random.default_rng(1)
        blocks = rng.dirichlet(np.ones(3), size=(10, 3))
        flat = blocks.reshape(10, 9)
        assert np.allclose(models.normalize_concepts(flat, 10), flat)


class TestContributions:
    def test_linear_contributions_sum_to_the_logit(self):
        """Sec. 6.7 item 5: the contribution must come from the actual trained head."""
        rng = np.random.default_rng(0)
        p = rng.dirichlet(np.ones(9), size=20)
        head = LogisticRegression(C=1.0, max_iter=5000).fit(p, rng.integers(0, 2, 20))
        cbm = models.LinearCBM(1.0, 1.0, head)
        wrapper = models.LinearHead(cbm)
        contributions = wrapper.contributions(p).sum(axis=1)
        assert np.allclose(contributions, wrapper.logit(p), atol=1e-6)

    def test_neural_contributions_sum_to_the_logit(self):
        torch.manual_seed(0)
        model = models.SoftmaxBottleneckModel(8, 3)
        p = np.random.default_rng(0).dirichlet(np.ones(9), size=6)
        head = models.NeuralHead(model, torch.device("cpu"))
        contributions = head.contributions(p).sum(axis=1)
        assert np.allclose(contributions, head.logit(p), atol=1e-4)


class TestExplanationTrace:
    @pytest.fixture
    def setup(self):
        rng = np.random.default_rng(0)
        p = rng.dirichlet(np.ones(9), size=12)
        head = LogisticRegression(C=1.0, max_iter=5000).fit(p, rng.integers(0, 2, 12))
        wrapper = models.LinearHead(models.LinearCBM(1.0, 1.0, head))
        return wrapper, p, ["pigment_network", "streaks", "dots_and_globules"]

    @pytest.fixture
    def truth(self):
        return np.array([0, 1, 2])

    def build(self, setup, truth, **kwargs):
        head, p, bank = setup
        return explain.build_trace(
            0, 101, head, p, bank, load_schema(), 1, truth, **kwargs
        )

    def test_trace_has_all_seven_sec_6_7_elements(self, setup, truth):
        trace = self.build(setup, truth)
        assert set(trace) >= {
            "prediction", "concepts", "guideline_references", "localization",
            "contribution_to_logit", "correction", "limitations",
        }

    def test_localization_is_refused_rather_than_faked(self, setup, truth):
        """Neither lesion nor attribute localization may be claimed (Sec. 6.6)."""
        trace = self.build(setup, truth)
        for level in ("lesion_level", "attribute_level"):
            assert trace["localization"][level]["available"] is False
            assert trace["localization"][level]["evidence"] is None
            assert trace["localization"][level]["reason"]
        assert "Sec. 6.6" not in trace["localization"]["lesion_level"]["reason"]
        assert trace["localization"]["distinction_note"]

    def test_every_concept_carries_a_criterion_id(self, setup, truth):
        trace = self.build(setup, truth)
        assert {r["concept_id"] for r in trace["guideline_references"]} == set(setup[2])
        assert all(r["criterion_id"] for r in trace["guideline_references"])

    def test_correction_is_labelled_as_an_intervention(self, setup, truth):
        trace = self.build(setup, truth)
        assert "not the model's original output" in trace["correction"]["note"]

    def test_ground_truth_is_not_shown_as_a_model_output(self, setup, truth):
        """The dataset annotation is a property of the data, not of the model (Sec. 6.7)."""
        trace = self.build(setup, truth, diagnosis="melanoma (in situ)")
        assert "true_label" not in trace["prediction"]
        assert "diagnosis_text" not in trace["prediction"]
        assert trace["ground_truth"]["label"] == 1
        assert trace["ground_truth"]["diagnosis"] == "melanoma (in situ)"

    def test_no_vacuous_field_is_stored(self, setup, truth):
        """A check that cannot fail is evidence of nothing and is not carried."""
        trace = self.build(setup, truth)
        for entry in trace["correction"]["corrections"]:
            assert "annotated_value_is_correct" not in entry
        assert "residual" not in trace["contribution_to_logit"]

    def test_consistency_check_passes_on_a_faithful_trace(self, setup, truth):
        head, p, bank = setup
        report = explain.check_trace_consistency(
            self.build(setup, truth), head, p[:1], bank, load_schema(), truth, 1
        )
        assert report["passed"], report["failures"]

    def test_consistency_check_detects_a_doctored_probability(self, setup, truth):
        head, p, bank = setup
        trace = self.build(setup, truth)
        trace["prediction"]["probability_of_melanoma"] += 0.5
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), truth, 1
        )
        assert not report["passed"]
        assert "probability_recomputes" in report["failures"]

    def test_consistency_check_detects_a_missing_criterion(self, setup, truth):
        head, p, bank = setup
        trace = self.build(setup, truth)
        trace["guideline_references"][0]["criterion_id"] = ""
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), truth, 1
        )
        assert not report["passed"]
        assert "guideline_refs_match_schema" in report["failures"]

    def test_consistency_check_detects_a_concept_level_change(self, setup, truth):
        head, p, bank = setup
        trace = self.build(setup, truth)
        trace["concepts"][0]["predicted_level"] = 2
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), truth, 1
        )
        assert not report["passed"]
        assert "concept_levels_match_distribution" in report["failures"]

    def test_consistency_check_detects_a_doctored_contribution(self, setup, truth):
        """Swapping two per-concept contributions must fail; key-presence is not enough."""
        head, p, bank = setup
        trace = self.build(setup, truth)
        per_concept = trace["contribution_to_logit"]["per_concept"]
        per_concept[bank[0]], per_concept[bank[1]] = per_concept[bank[1]], per_concept[bank[0]]
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), truth, 1
        )
        assert not report["passed"]
        assert "per_concept_contributions_recompute" in report["failures"]

    def test_audit_reports_a_pass_rate(self, setup):
        head, p, bank = setup
        records = load_schema()
        y = np.random.default_rng(2).integers(0, 2, 12)
        truth = np.random.default_rng(3).integers(0, 3, size=(12, 3))
        traces = [
            explain.build_trace(i, i, head, p, bank, records, int(y[i]), truth[i])
            for i in range(12)
        ]
        audit = explain.audit_traces(traces, head, p, bank, records, truth, y,
                                      sample_size=6, seed=0)
        assert audit["n_audited"] == 6
        assert 0.0 <= audit["pass_rate"] <= 1.0
        assert audit["n_checks_per_trace"] > 0
