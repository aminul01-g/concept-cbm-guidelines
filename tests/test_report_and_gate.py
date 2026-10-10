"""The feasibility gate and the measured-tolerance rule (Sec. 7.2, decisions D2/D3)."""

from __future__ import annotations

import numpy as np
import pytest

from concept_cbm import report
from concept_cbm.experiments import ConditionResult
from concept_cbm.report import evaluate_gate, measure_noise_floor


def _decision(**overrides):
    base = dict(
        oracle_auroc=0.90, rule_auroc=0.92, label_only_auroc=0.78,
        best_bottleneck_auroc=0.78, best_bottleneck_name="C1", tolerance=0.03,
    )
    base.update(overrides)
    return evaluate_gate(**base)


class TestGateOrder:
    def test_rule_branch_fires_when_the_bottleneck_trails_the_rule(self):
        decision = _decision()
        assert decision.branch == "BOTTLENECK UNDERPERFORMS PUBLISHED RULE"
        assert "seven-point rule" in decision.detail

    def test_oracle_branch_has_priority_over_the_bottleneck_branch(self):
        """If even a perfect bottleneck loses to the rule, that is the deeper finding."""
        decision = _decision(oracle_auroc=0.70)
        assert decision.branch == "CONCEPTS INSUFFICIENT vs GUIDELINE"

    def test_sufficiency_branch_when_oracle_trails_the_probe(self):
        decision = _decision(oracle_auroc=0.70, rule_auroc=0.70)
        assert decision.branch == "CONCEPTS INSUFFICIENT"

    def test_improve_concept_prediction_branch(self):
        # branch order: oracle >= rule-tol, best >= rule-tol, oracle >= label_only-tol, best < label_only-tol
        decision = _decision(oracle_auroc=0.90, rule_auroc=0.70,
                             label_only_auroc=0.90, best_bottleneck_auroc=0.70)
        assert decision.branch == "IMPROVE CONCEPT PREDICTION"

    def test_proceed_branch_requires_every_comparison_to_hold(self):
        decision = _decision(oracle_auroc=0.95, rule_auroc=0.78,
                             label_only_auroc=0.80, best_bottleneck_auroc=0.80)
        assert decision.branch == "PROCEED"

    def test_tolerance_is_respected_on_both_sides(self):
        """A bottleneck exactly at the boundary must not be called underperforming."""
        tolerance = 0.05
        below = _decision(rule_auroc=0.90, best_bottleneck_auroc=0.90 - tolerance - 0.001,
                          tolerance=tolerance)
        at = _decision(rule_auroc=0.90, best_bottleneck_auroc=0.90 - tolerance,
                       tolerance=tolerance)
        assert below.branch == "BOTTLENECK UNDERPERFORMS PUBLISHED RULE"
        assert at.branch != "BOTTLENECK UNDERPERFORMS PUBLISHED RULE"

    def test_branches_are_ordered(self):
        assert report.GATE_BRANCHES[0] == "CONCEPTS INSUFFICIENT vs GUIDELINE"
        assert report.GATE_BRANCHES[-1] == "PROCEED"


class TestMeasuredTolerance:
    def test_tolerance_is_the_paired_standard_error(self):
        rng = np.random.default_rng(0)
        y = rng.integers(0, 2, 300)
        strong = np.clip(0.5 + 0.3 * (y - 0.5) + rng.normal(0, 0.25, 300), 0.01, 0.99)
        weak = np.clip(0.5 + 0.05 * (y - 0.5) + rng.normal(0, 0.25, 300), 0.01, 0.99)
        measured = measure_noise_floor(y, strong, weak, boot_n=200)
        assert measured["se"] > 0
        assert "paired-bootstrap standard error" in measured["rationale"]

    def test_identical_models_give_a_zero_floor(self):
        rng = np.random.default_rng(1)
        y = rng.integers(0, 2, 200)
        p = np.clip(rng.random(200), 0.01, 0.99)
        assert measure_noise_floor(y, p, p, boot_n=100)["se"] < 1e-9

    def test_retired_margin_is_not_used_as_the_default(self):
        """Decision D2: the 0.02 non-inferiority margin must not creep back in."""
        from concept_cbm import config as cfgmod

        assert cfgmod.CFG["gate_tolerance"] is None, "tolerance is measured, not configured"
        assert not hasattr(cfgmod.CFG, "non_inferiority_margin")


class TestResultsTable:
    def test_missing_metrics_become_nan_not_a_crash(self):
        conditions = {"C0": ConditionResult(name="C0", bank=[], is_concept_based=False,
                                           test_proba=np.array([0.1, 0.9]))}
        conditions["C0"].classification = {"auroc": 0.8}
        table = report.results_table(conditions, {})
        assert table.loc[0, "condition"] == "C0"
        assert np.isnan(table.loc[0, "concept_accuracy"])

    def test_seed_sd_only_for_seeded_conditions(self):
        conditions = {
            "C1": ConditionResult(name="C1", bank=["a"], is_concept_based=True, n_seeds=3,
                                  test_proba=np.array([0.1, 0.9]), seed_auroc=[0.7, 0.8, 0.75],
                                  classification={"auroc": 0.75}),
        }
        table = report.results_table(conditions, {})
        assert table.loc[0, "seed_sd"] == pytest.approx(0.05, abs=1e-3)

    def test_ordering_puts_the_rule_first(self):
        names = ["C4", "C0", "C-Rule", "C3"]
        conditions = {
            n: ConditionResult(name=n, bank=[], is_concept_based=False,
                               test_proba=np.array([0.1, 0.9]), classification={"auroc": 0.7})
            for n in names
        }
        table = report.results_table(conditions, {})
        assert table["condition"].tolist() == ["C-Rule", "C0", "C3", "C4"]
