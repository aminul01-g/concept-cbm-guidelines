"""Metric correctness and the statistical plan (Sec. 7, 7.1, 12)."""

from __future__ import annotations

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from concept_cbm import metrics


class TestHolm:
    def test_known_example(self):
        # sorted p = .005 .01 .03 .04 ; adjusted = .02 .03 .06 .06
        assert metrics.holm_correction([0.01, 0.04, 0.03, 0.005]) == [0.03, 0.06, 0.06, 0.02]

    def test_is_monotone_and_never_below_raw(self):
        raw = [0.001, 0.008, 0.02, 0.04, 0.9]
        adjusted = metrics.holm_correction(raw)
        assert all(a >= r for a, r in zip(adjusted, raw))
        ordered = [adjusted[i] for i in np.argsort(raw)]
        assert ordered == sorted(ordered)

    def test_capped_at_one(self):
        assert max(metrics.holm_correction([0.6, 0.7, 0.8])) <= 1.0

    def test_empty(self):
        assert metrics.holm_correction([]) == []

    def test_single_comparison_is_unchanged(self):
        assert metrics.holm_correction([0.03]) == [0.03]

    def test_holm_is_stricter_than_bonferroni_for_the_smallest(self):
        raw = [0.01, 0.04]
        adjusted = metrics.holm_correction(raw)
        smallest = adjusted[int(np.argmin(raw))]
        assert smallest <= min(1.0, len(raw) * min(raw))


class TestClassificationMetrics:
    def test_known_confusion_matrix(self):
        y = np.array([0, 0, 0, 1, 1, 1])
        p = np.array([0.1, 0.2, 0.4, 0.6, 0.8, 0.9])
        out = metrics.classification_metrics(y, p)
        assert (out["tp"], out["fp"], out["tn"], out["fn"]) == (3, 0, 3, 0)
        assert out["sensitivity"] == 1.0
        assert out["specificity"] == 1.0
        assert out["balanced_accuracy"] == 1.0

    def test_sensitivity_and_specificity_are_independent(self):
        y = np.array([0, 0, 0, 0, 1, 1, 1, 1])
        p = np.full(8, 0.4)  # every case predicted negative
        out = metrics.classification_metrics(y, p)
        assert out["sensitivity"] == 0.0
        assert out["specificity"] == 1.0
        assert out["balanced_accuracy"] == 0.5
        assert (out["tp"], out["fp"], out["tn"], out["fn"]) == (0, 0, 4, 4)

    def test_auroc_matches_sklearn(self):
        rng = np.random.default_rng(0)
        y = rng.integers(0, 2, 200)
        p = rng.random(200)
        assert metrics.auc(y, p) == pytest.approx(roc_auc_score(y, p))

    def test_auroc_accepts_a_non_probability_score(self):
        """The seven-point score is monotone but does not sum to one; AUROC must still work."""
        y = np.array([0, 0, 1, 1])
        score = np.array([0.0, 1 / 7, 3 / 7, 6 / 7])
        assert metrics.auc(y, score) == 1.0


class TestBootstrap:
    def test_ci_brackets_the_point_estimate(self):
        rng = np.random.default_rng(1)
        y = rng.integers(0, 2, 300)
        # overlapping, not separable: a separable score gives a degenerate CI of width zero
        p = np.clip(0.5 + 0.25 * (y - 0.5) + rng.normal(0, 0.35, 300), 0.01, 0.99)
        point = metrics.auc(y, p)
        low, high = metrics.bootstrap_ci(y, p, n=400)
        assert low < point < high
        assert high - low > 0.01

    def test_paired_difference_is_zero_for_identical_models(self):
        rng = np.random.default_rng(2)
        y = rng.integers(0, 2, 200)
        p = rng.random(200)
        out = metrics.paired_difference(y, p, p, n=200)
        assert abs(out.mean) < 1e-12
        assert out.std_error < 1e-9

    def test_paired_difference_recovers_a_known_shift(self):
        y = np.array([0] * 50 + [1] * 50)
        good = np.concatenate([np.full(50, 0.1), np.full(50, 0.9)])
        bad = np.full(100, 0.5)
        out = metrics.paired_difference(y, good, bad, n=50)
        assert out.mean > 0.4
        assert out.ci_low > 0

    def test_pairing_helps_when_models_are_correlated(self):
        """Sec. 7.1 requires paired comparisons, and pairing pays off when the two models
        make largely the same errors: the shared covariance cancels in the difference."""
        rng = np.random.default_rng(3)
        y = rng.integers(0, 2, 400)
        signal = np.clip(0.5 + 0.2 * (y - 0.5) + rng.normal(0, 0.30, 400), 0.01, 0.99)
        assert 0.5 < metrics.auc(y, signal) < 0.95, "scores must overlap to mean anything"
        a = signal
        b = np.clip(signal + rng.normal(0, 0.02, 400), 0.01, 0.99)  # highly correlated
        paired = metrics.paired_difference(y, a, b, n=400).std_error
        low, high = metrics.bootstrap_ci(y, a, n=400, seed=0)
        unpaired = (high - low) / (2 * 1.96)
        assert paired < unpaired / 2

    def test_pairing_does_not_help_when_models_are_independent(self):
        """Regression on the C-Rule vs C0 finding: two models whose ranking errors are
        uncorrelated gain nothing from pairing, and the difference SE approaches sqrt(2)
        times the single-model SE because the variances add while covariance is ~0.

        This is why the gate tolerance is measured from a paired bootstrap rather than
        assumed: whether pairing helps depends on the model pair, not on the sample size.
        """
        rng = np.random.default_rng(4)
        y = rng.integers(0, 2, 600)
        a = np.clip(0.5 + 0.2 * (y - 0.5) + rng.normal(0, 0.30, 600), 0.01, 0.99)
        b = np.clip(0.5 + 0.2 * (y - 0.5) + rng.normal(0, 0.30, 600), 0.01, 0.99)
        paired = metrics.paired_difference(y, a, b, n=400).std_error
        low, high = metrics.bootstrap_ci(y, a, n=400, seed=0)
        unpaired = (high - low) / (2 * 1.96)
        assert paired > unpaired * 0.9, "independent models should not gain from pairing"
        assert paired < unpaired * 2.0, "independent models should stay within sqrt(2) of unpaired"

    def test_paired_mean_difference_respects_eligibility(self):
        treatment = np.array([1.0, 5.0, 9.0])
        control = np.zeros(3)
        eligible = np.array([True, False, True])
        out = metrics.paired_mean_difference(treatment, control, eligible, n=100)
        assert out.mean == pytest.approx(5.0)

    def test_n_resamples_reports_replicates_not_eligible_cases(self, ):
        """Audit F6: the field previously carried the eligible-case count.

        A 2000-resample bootstrap over 20 eligible cases reported n_resamples = 20, which
        makes the provenance metadata contradict the plan it is meant to document.
        """
        rng = np.random.default_rng(0)
        eligible = np.zeros(20, dtype=bool)
        eligible[:5] = True
        treatment = rng.normal(size=20)
        control = rng.normal(size=20)
        out = metrics.paired_mean_difference(treatment, control, eligible, n=2000)
        assert out.n_resamples == 2000
        assert out.n_resamples != int(eligible.sum())

    def test_eligibility_restricted_mean_is_unaffected_by_ineligible_rows(self):
        eligible = np.array([True, True, False, False])
        a = np.array([1.0, 3.0, 100.0, -100.0])
        b = np.zeros(4)
        out = metrics.paired_mean_difference(a, b, eligible, n=200)
        assert out.mean == pytest.approx(2.0)


class TestConceptMetrics:
    def test_perfect_prediction(self):
        truth = np.array([[0, 1], [2, 0], [1, 1]])
        out = metrics.concept_metrics(truth, truth, ["a", "b"])
        assert out["concept_accuracy"] == 1.0
        assert out["concept_f1_macro"] == 1.0

    def test_majority_baseline_is_reported(self):
        truth = np.array([[0, 1], [0, 1], [0, 1]])
        majority = np.array([0, 1])
        out = metrics.concept_metrics(truth, truth, ["a", "b"], majority)
        assert out["per_concept"][0]["majority_accuracy"] == 1.0

    def test_ordinal_accuracy_penalises_off_by_one(self):
        truth = np.array([[0, 1, 2]])
        off = np.array([[1, 1, 2]])
        assert metrics.concept_metrics(off, truth, ["a", "b", "c"])["concept_accuracy"] < 1.0


class TestWilcoxon:
    def test_identical_samples_are_not_significant(self):
        _, p = metrics.wilcoxon_paired([0.1, 0.2, 0.3], [0.1, 0.2, 0.3])
        assert p == 1.0

    def test_consistent_shift_is_significant(self):
        # n=5 all-positive gives two-sided p = 0.0625; n=6 is needed to clear alpha = 0.05
        assert metrics.wilcoxon_paired([0.5, 0.6, 0.7, 0.8, 0.9], [0.1, 0.2, 0.3, 0.4, 0.5])[1] > 0.05
        _, p = metrics.wilcoxon_paired(
            [0.6, 0.7, 0.8, 0.9, 1.0, 1.1], [0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
        assert p < 0.05

    def test_length_mismatch_rejected(self):
        with pytest.raises(ValueError):
            metrics.wilcoxon_paired([1.0], [1.0, 2.0])

    def test_holm_applied_across_comparisons(self):
        table = metrics.multiple_comparison_table({
            "H1 C3 vs C0": (1.0, 0.02),
            "H2 C3 vs C2": (2.0, 0.03),
            "H4 C3 vs C4": (3.0, 0.90),
        })
        assert table["H1 C3 vs C0"]["p_holm"] > 0.02
        assert table["H4 C3 vs C4"]["significant"] is False


class TestPairedConceptAccuracy:
    """H2's actual estimand (Sec. 2.4; audit F3).

    The previous run tested a classification-AUROC proxy, which answers a different question.
    """

    def test_identical_predictions_give_zero(self):
        rng = np.random.default_rng(0)
        truth = rng.integers(0, 3, size=(60, 3))
        out = metrics.paired_concept_accuracy(truth, truth, truth, n=200)
        assert abs(out.mean) < 1e-12
        assert out.std_error < 1e-9

    def test_recovers_a_known_accuracy_gap(self):
        rng = np.random.default_rng(1)
        truth = rng.integers(0, 3, size=(80, 2))
        good = truth.copy()
        bad = (truth + 1) % 3                       # always wrong
        out = metrics.paired_concept_accuracy(good, bad, truth, n=200)
        assert out.mean == pytest.approx(1.0, abs=1e-9)
        assert out.ci_low > 0

    def test_compares_only_shared_concepts(self):
        """C3 and C2 do not cover the same criteria; the estimand is the overlap."""
        truth = np.array([[0, 1], [2, 0], [1, 1]])
        out = metrics.paired_concept_accuracy(
            truth[:, :1], truth[:, 1:], truth[:, :1],
            concepts_a=["a"], concepts_b=["b"], n=100,
        )
        # no shared concept -> no common estimand
        assert np.isnan(out.mean)

    def test_uses_the_overlap_when_banks_differ(self):
        rng = np.random.default_rng(2)
        truth = rng.integers(0, 3, size=(50, 3))
        out = metrics.paired_concept_accuracy(
            truth[:, [0, 2]], truth[:, [1, 2]], truth[:, [0, 2]],
            concepts_a=["a", "c"], concepts_b=["b", "c"], n=100,
        )
        assert abs(out.mean) < 1e-12                  # identical on the shared concept

    def test_shape_mismatch_is_rejected(self):
        with pytest.raises(ValueError, match="share a shape"):
            metrics.paired_concept_accuracy(np.zeros((3, 2)), np.zeros((3, 2)), np.zeros((4, 2)))

    def test_reports_the_replicate_count(self):
        rng = np.random.default_rng(3)
        truth = rng.integers(0, 3, size=(30, 2))
        out = metrics.paired_concept_accuracy(truth, truth, truth, n=250)
        assert out.n_resamples == 250


class TestSeedwiseWilcoxon:
    """Sec. 7.1 required this and the pipeline never called it (audit F6)."""

    class _Result:
        def __init__(self, aurocs):
            self.seed_auroc = aurocs

    def test_identical_seed_results_are_reported_unavailable(self):
        """Two conditions identical on every seed are the same model, not a null result.

        Reporting ``available: True`` with ``p = 1.0`` reads as a test that was run and found
        nothing. It was not run: there is no signed-rank statistic to compute. The contrast
        is uninformative and is marked as such (defect D3).
        """
        conditions = {"A": self._Result([0.7, 0.8, 0.75, 0.72, 0.79]),
                      "B": self._Result([0.7, 0.8, 0.75, 0.72, 0.79])}
        out = metrics.seedwise_wilcoxon(conditions, [("A vs B", "A", "B")])
        assert out["A vs B"]["available"] is False
        assert out["A vs B"]["identical_across_seeds"] is True
        assert out["A vs B"]["statistic"] is None
        assert out["A vs B"]["p_raw"] == 1.0
        assert "reason" in out["A vs B"]

    def test_a_consistent_shift_gives_the_smallest_attainable_p(self):
        """A perfect five-seed separation yields exactly p = 0.0625, not below it.

        This is the floor, and it is why the result is reported as a consistency check
        rather than a significance test.
        """
        conditions = {"A": self._Result([0.90, 0.91, 0.89, 0.92, 0.90]),
                      "B": self._Result([0.60, 0.61, 0.59, 0.62, 0.60])}
        out = metrics.seedwise_wilcoxon(conditions, [("A vs B", "A", "B")])
        assert out["A vs B"]["p_raw"] == pytest.approx(0.0625)
        assert out["A vs B"]["available"] is True
        assert out["A vs B"]["n_seeds"] == 5

    def test_five_seeds_cannot_reach_alpha(self):
        """Stated, not hidden: min attainable two-sided p with n=5 is 0.0625."""
        conditions = {"A": self._Result([0.9, 0.9, 0.9, 0.9, 0.9]),
                      "B": self._Result([0.1, 0.1, 0.1, 0.1, 0.1])}
        out = metrics.seedwise_wilcoxon(conditions, [("A vs B", "A", "B")])
        assert out["A vs B"]["p_raw"] >= 0.0625
        assert "above alpha" in out["A vs B"]["note"]

    def test_the_resolution_note_tracks_the_actual_seed_count(self):
        """The note must describe the run in front of it, not a hard-coded five seeds.

        v1 ran five seeds (floor 0.0625, alpha unattainable). The prospective run runs ten
        (floor 0.00195, alpha attainable). Reporting the five-seed floor on a ten-seed run
        would understate what the test could resolve.
        """
        def note_for(n):
            a = [0.7 + 0.001 * i for i in range(n)]
            b = [0.1 + 0.001 * i for i in range(n)]
            out = metrics.seedwise_wilcoxon(
                {"A": self._Result(a), "B": self._Result(b)}, [("A vs B", "A", "B")]
            )
            return out["A vs B"]["note"]

        five, ten = note_for(5), note_for(10)
        assert "above alpha" in five
        assert "attainable" in ten
        assert five != ten

    def test_a_deterministic_condition_is_skipped_with_a_reason(self):
        conditions = {"A": self._Result([]), "B": self._Result([0.7, 0.8])}
        out = metrics.seedwise_wilcoxon(conditions, [("A vs B", "A", "B")])
        assert out["A vs B"]["available"] is False
        assert "reason" in out["A vs B"]

    def test_mismatched_seed_counts_are_rejected(self):
        conditions = {"A": self._Result([0.7, 0.8]), "B": self._Result([0.7, 0.8, 0.9])}
        out = metrics.seedwise_wilcoxon(conditions, [("A vs B", "A", "B")])
        assert out["A vs B"]["available"] is False

    def test_absent_condition_is_reported_not_crashed(self):
        out = metrics.seedwise_wilcoxon({}, [("A vs B", "A", "B")])
        assert out["A vs B"]["available"] is False
        assert "absent" in out["A vs B"]["reason"]

    def test_holm_is_applied_to_the_seedwise_tests(self):
        conditions = {
            "A": self._Result([0.90, 0.91, 0.89, 0.92, 0.90]),
            "B": self._Result([0.60, 0.61, 0.59, 0.62, 0.60]),
            "C": self._Result([0.70, 0.71, 0.69, 0.72, 0.70]),
            "D": self._Result([0.71, 0.70, 0.72, 0.69, 0.71]),
        }
        wilcoxon = metrics.seedwise_wilcoxon(conditions, [("A vs B", "A", "B"), ("C vs D", "C", "D")])
        secondary = {k: v for k, v in wilcoxon.items() if v["available"]}
        table = metrics.multiple_comparison_table(
            {k: (v["statistic"], v["p_raw"]) for k, v in secondary.items()}
        )
        assert set(table) == {"A vs B", "C vs D"}
        assert all("p_holm" in row for row in table.values())
        assert table["A vs B"]["p_holm"] >= table["A vs B"]["p_raw"]
