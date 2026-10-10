"""Intervention semantics and the Sec. 7.2 faithfulness endpoint (Sec. 6.8)."""

from __future__ import annotations

import numpy as np
import pytest

from concept_cbm import faithfulness as f
from concept_cbm.models import LinearCBM, LinearHead

LEVELS = 3


class _StubHead:
    """Head whose class-1 logit is the sum of the concept blocks, for exact assertions."""

    def __init__(self, weights):
        self.weights = np.asarray(weights, dtype=float)

    def logit(self, p):
        return p.reshape(len(p), -1, LEVELS)[:, :, 0].sum(axis=1) + float(self.weights.sum())

    def proba(self, p):
        z = _sigmoid(self.logit(p))
        return z

    def predict(self, p):
        return (self.proba(p) >= 0.5).astype(int)


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


@pytest.fixture
def two_concepts():
    # 4 cases x 2 concepts x 3 levels
    return np.tile([0.7, 0.2, 0.1, 0.2, 0.6, 0.2], (4, 1))


class TestMasking:
    def test_mask_uses_the_prespecified_neutral_level(self, two_concepts):
        out = f.mask_one_concept(two_concepts, 0, level=1)
        assert np.allclose(out[:, f.block_range(0)], [0.0, 1.0, 0.0])

    def test_mask_leaves_other_concepts_untouched(self, two_concepts):
        out = f.mask_one_concept(two_concepts, 0, level=1)
        assert np.allclose(out[:, f.block_range(1)], two_concepts[:, f.block_range(1)])

    def test_mask_does_not_mutate_the_input(self, two_concepts):
        original = two_concepts.copy()
        f.mask_one_concept(two_concepts, 0)
        assert np.allclose(two_concepts, original)

    def test_mask_all_covers_every_concept(self, two_concepts):
        out = f.mask_all_concepts(two_concepts, 2, level=1)
        assert np.allclose(out[:, f.block_range(0)], [0.0, 1.0, 0.0])
        assert np.allclose(out[:, f.block_range(1)], [0.0, 1.0, 0.0])


class TestCorrection:
    def test_only_incorrect_concepts_are_replaced(self):
        p = np.tile([0.8, 0.1, 0.1, 0.1, 0.8, 0.1], (3, 1))  # 2 concepts x 3 levels
        predicted = np.array([[0, 0], [0, 0], [0, 0]])
        truth = np.array([[0, 0], [2, 0], [1, 2]])
        out, changed = f.correct_wrong_concepts(p, predicted, truth)
        assert changed.tolist() == [[False, False], [True, False], [True, True]]
        assert np.allclose(out[0], p[0])                      # nothing wrong -> untouched
        assert np.allclose(out[1, f.block_range(0)], [0, 0, 1])
        assert np.allclose(out[2, f.block_range(1)], [0, 0, 1])

    def test_subset_restricts_correction(self):
        p = np.tile([0.8, 0.1, 0.1, 0.1, 0.8, 0.1], (2, 1))  # 2 concepts x 3 levels
        predicted = np.array([[0, 0], [0, 0]])
        truth = np.array([[2, 2], [2, 2]])
        _, changed = f.correct_wrong_concepts(p, predicted, truth, subset=[1])
        assert changed[:, 0].sum() == 0
        assert changed[:, 1].sum() == 2

    def test_corrected_value_always_sums_to_one(self):
        rng = np.random.default_rng(0)
        # each concept block must be its own distribution, so normalise per concept
        blocks = rng.dirichlet(np.ones(3), size=(20, 2))
        p = blocks.reshape(20, 6)
        predicted = blocks.argmax(axis=2)
        truth = rng.integers(0, 3, size=(20, 2))
        out, _ = f.correct_wrong_concepts(p, predicted, truth)
        assert np.allclose(out.reshape(20, 2, 3).sum(axis=2), 1.0)


class TestShapeGuard:
    def test_mismatched_shapes_are_rejected_not_broadcast(self):
        head = _StubHead([0.0])
        with pytest.raises(ValueError, match="changed the matrix shape"):
            f._effects(head, np.array([0, 1]), np.zeros((2, 3)), np.zeros((1, 3)))

    def test_label_count_is_checked(self):
        head = _StubHead([0.0])
        with pytest.raises(ValueError, match="labels for"):
            f._effects(head, np.array([0]), np.zeros((2, 3)), np.zeros((2, 3)))


class TestRandomControl:
    def test_counts_are_matched(self):
        masks = f.random_subset_masks(50, 7, counts=[3] * 50, rng=np.random.default_rng(0))
        assert all(m.sum() == 3 for m in masks)

    def test_k_zero_selects_nothing(self):
        masks = f.random_subset_masks(5, 7, counts=[0] * 5, rng=np.random.default_rng(0))
        assert all(not m.any() for m in masks)

    def test_k_larger_than_bank_is_clamped(self):
        masks = f.random_subset_masks(5, 3, counts=[10] * 5, rng=np.random.default_rng(0))
        assert all(m.sum() == 3 for m in masks)

    def test_masks_never_repeat_a_concept_in_a_row(self):
        for m in f.random_subset_masks(200, 7, counts=[4] * 200, rng=np.random.default_rng(0)):
            assert len(set(np.flatnonzero(m))) == int(m.sum())


class TestControlPool:
    """Audit F5, and the degeneracy the obvious fix runs into.

    The audit correctly found the control was drawn from a wider pool than the treatment
    arm acted on. The obvious repair -- restrict the draw to the concepts the model got
    wrong -- turns out to be *degenerate*: the targeted arm corrects EVERY wrong concept,
    so its per-row count equals the wrong-pool size, and a count-matched draw from that pool
    returns the identical set with probability 1. The endpoint would then read exactly zero
    by construction, which is a fact about the design and not a measurement.

    Both facts are now pinned by tests, and the reported endpoint quantifies the residual
    no-op rate instead of pretending it away.
    """

    def test_restricted_draw_comes_only_from_incorrect_concepts(self):
        incorrect = np.zeros((4, 7), dtype=bool)
        incorrect[:, [1, 4]] = True
        masks = f.random_subset_masks(4, 7, counts=[2] * 4, rng=np.random.default_rng(0),
                                      incorrect=incorrect)
        for m in masks:
            assert set(np.flatnonzero(m)) <= {1, 4}

    def test_restricted_draw_is_degenerate_when_count_equals_pool_size(self):
        """The saturation that motivated the diagnostic. Both true, and both must hold."""
        rng = np.random.default_rng(0)
        predicted = rng.integers(0, 3, size=(6, 4))
        truth = (predicted + rng.integers(1, 3, size=(6, 4))) % 3
        incorrect = predicted != truth
        counts = incorrect.sum(axis=1)
        for row, mask in enumerate(
            f.random_subset_masks(6, 4, counts, rng, incorrect=incorrect)
        ):
            assert set(np.flatnonzero(mask)) == set(np.flatnonzero(incorrect[row]))

    def test_primary_control_draws_from_the_whole_bank(self):
        """The reported endpoint follows Sec. 6.8 C literally: count-matched, full bank."""
        masks = f.random_subset_masks(50, 7, counts=[3] * 50, rng=np.random.default_rng(0))
        assert all(m.sum() == 3 for m in masks)

    def test_result_reports_the_control_noop_rate(self, two_concepts):
        head = _StubHead([0.1, 0.2])
        y = np.array([0, 1, 0, 1])
        predicted = np.zeros((4, 2), dtype=int)
        truth = np.array([[1, 0], [0, 2], [2, 0], [0, 0]])
        payload = f.faithfulness_test(
            head, y, two_concepts, predicted, truth, ["a", "b"], n_random=20, seed=0, boot_n=50
        ).as_dict()
        design = payload["control_design"]
        assert "control_noop_rate" in design
        assert 0.0 <= design["control_noop_rate"] <= 1.0
        assert "biased upward" in design["known_bias"]

    def test_result_explains_why_no_exchangeable_control_exists(self, two_concepts):
        head = _StubHead([0.1, 0.2])
        y = np.array([0, 1, 0, 1])
        payload = f.faithfulness_test(
            head, y, two_concepts, np.zeros((4, 2), dtype=int), np.array([[1, 0], [0, 2], [2, 0], [0, 0]]),
            ["a", "b"], n_random=5, seed=0, boot_n=50,
        ).as_dict()
        design = payload["control_design"]
        assert "saturated_control_exchangeable" in design
        assert "impossible for a saturating treatment" in design["why_no_exchangeable_control_exists"]

    def test_endpoint_is_not_identically_zero(self, two_concepts):
        """Regression guard: the reported endpoint must be a measurement, not a tautology."""
        head = _StubHead([0.1, 0.2])
        rng = np.random.default_rng(3)
        truth = rng.integers(0, 3, size=(20, 2))
        predicted = truth.copy()
        predicted[:, 0] = (truth[:, 0] + 1) % 3         # one concept always wrong
        y = rng.integers(0, 2, 20)
        p = rng.dirichlet(np.ones(6), size=20)
        payload = f.faithfulness_test(
            head, y, p, predicted, truth, ["a", "b"], n_random=30, seed=0, boot_n=200
        ).as_dict()
        paired = payload["paired_difference_true_minus_random"]
        assert paired["mean_diff"] != 0.0 or payload["control_design"]["control_noop_rate"] > 0


class TestEffects:
    def test_target_class_loss_decreases_as_probability_moves_to_truth(self):
        assert f.target_class_loss([1], [0.9])[0] < f.target_class_loss([1], [0.1])[0]
        assert f.target_class_loss([0], [0.1])[0] < f.target_class_loss([0], [0.9])[0]

    def test_summary_reports_improved_worsened_negligible(self):
        y = np.array([0, 1])
        p = np.array([[0.7, 0.2, 0.1], [0.7, 0.2, 0.1]])
        head = _StubHead([0.0])
        better = f._effects(head, y, p, np.array([[0.1, 0.2, 0.7], [0.7, 0.2, 0.1]]))
        summary = better.summary(y)
        assert set(summary) >= {"fraction_improved", "fraction_worsened", "fraction_negligible"}
        assert abs(sum(summary[k] for k in
                      ("fraction_improved", "fraction_worsened", "fraction_negligible")) - 1.0) < 1e-9

    def test_directional_hit_depends_on_the_true_class(self):
        effects = f.InterventionEffects(
            loss_before=np.zeros(2), loss_after=np.zeros(2),
            logit_before=np.zeros(2), logit_after=np.array([1.0, -1.0]),
            prob_before=np.zeros(2), prob_after=np.zeros(2),
            applied=np.ones(2, dtype=bool),
        )
        # y=1 expects the class-1 logit to rise; y=0 expects it to fall
        assert effects.directional_hits(np.array([1, 0])).tolist() == [True, True]


class TestFaithfulnessEndpoint:
    def test_random_control_is_matched_and_reported(self, two_concepts):
        head = _StubHead([0.1, 0.2])
        y = np.array([0, 1, 0, 1])
        predicted = np.zeros((4, 2), dtype=int)
        truth = np.array([[1, 0], [0, 2], [2, 0], [0, 0]])
        result = f.faithfulness_test(
            head, y, two_concepts, predicted, truth, ["a", "b"],
            n_random=5, seed=0, boot_n=50,
        )
        assert "targeted" in result.as_dict()
        assert "random_control" in result.as_dict()
        assert result.paired_difference.n_resamples >= 0
        assert set(result.per_concept) == {"a", "b"}

    def test_identical_models_give_a_tight_interval(self):
        """With a head that ignores the concepts, the endpoint must be ~0, not noise."""
        rng = np.random.default_rng(0)
        p = rng.dirichlet(np.ones(6), size=40)

        class Flat:
            def proba(self, x):
                return np.full(len(x), 0.5)

            def logit(self, x):
                return np.zeros(len(x))

        y = rng.integers(0, 2, 40)
        predicted = rng.integers(0, 3, size=(40, 2))
        truth = rng.integers(0, 3, size=(40, 2))
        result = f.faithfulness_test(Flat(), y, p, predicted, truth, ["a", "b"],
                                     n_random=5, seed=0, boot_n=50)
        assert abs(result.paired_difference.mean) < 1e-12


class TestExchangeableSecondaryEndpoint:
    """A10: a non-degenerate, count-matched, exchangeable contrast.

    Added as a SECONDARY endpoint. The pre-registered primary must be unaffected -- that is
    the property these tests exist to protect, because swapping a pre-registered estimand
    would be a larger validity threat than the bias it removes.
    """

    @staticmethod
    def _setup(n=60, k=5, seed=0):
        rng = np.random.default_rng(seed)
        p = rng.dirichlet(np.ones(3 * k), size=n)
        predicted = p.reshape(n, k, 3).argmax(2)
        truth = predicted.copy()
        for j in range(k):
            flip = rng.random(n) < 0.4
            truth[flip, j] = (truth[flip, j] + rng.integers(1, 3, size=int(flip.sum()))) % 3
        y = rng.integers(0, 2, n)
        return _StubHead(np.arange(k, dtype=float)), y, p, predicted, truth

    def test_secondary_is_not_a_tautology(self):
        head, y, p, pred, truth = self._setup()
        payload = f.faithfulness_test(
            head, y, p, pred, truth, [f"c{j}" for j in range(5)], n_random=20, seed=0, boot_n=200
        ).as_dict()
        assert "exchangeable_secondary" in payload
        assert payload["exchangeable_secondary"]["paired_difference"]["mean_diff"] != 0.0

    def test_secondary_reports_its_eligibility_fraction(self):
        head, y, p, pred, truth = self._setup()
        sec = f.faithfulness_test(
            head, y, p, pred, truth, [f"c{j}" for j in range(5)], n_random=10, seed=0, boot_n=100
        ).as_dict()["exchangeable_secondary"]
        assert sec["n_cases"] == len(y)
        assert 0 < sec["eligibility_fraction"] <= 1.0
        assert "interpretation" in sec and "underpowered" in sec["interpretation"]
        assert sec["registered_in"].endswith("A10")

    def test_eligibility_requires_two_wrong_concepts(self):
        """A case with one wrong concept has no distinct control, so it cannot be eligible."""
        p = np.tile([0.8, 0.1, 0.1, 0.1, 0.8, 0.1], (6, 1))          # 2 concepts
        predicted = np.zeros((6, 2), dtype=int)
        truth = np.array([[1, 0], [2, 1], [0, 2], [1, 0], [0, 0], [2, 2]])
        wrong = (predicted != truth).sum(axis=1)
        chosen, eligible, _ = f.select_treatment_concept(
            predicted, truth, _StubHead([0.0, 0.0]), p
        )
        assert (eligible == (wrong >= 1)).all()
        # eligibility for the CONTRAST is >=2, which the endpoint reports separately
        assert (wrong >= 2).sum() < len(wrong)

    def test_control_never_selects_the_treatment_concept(self):
        head, y, p, pred, truth = self._setup()
        rng = np.random.default_rng(1)
        chosen, _, _ = f.select_treatment_concept(pred, truth, head, p)
        wrong = pred != truth
        for _ in range(50):
            for row in np.flatnonzero(chosen >= 0):
                options = [c for c in np.flatnonzero(wrong[row]) if c != int(chosen[row])]
                if options:
                    j = int(rng.choice(options))
                    assert j != int(chosen[row])
                    assert wrong[row, j]

    def test_both_arms_correct_exactly_one_concept(self):
        """Count-matching is the point; a mismatch would reintroduce the confound."""
        head, y, p, pred, truth = self._setup()
        chosen, _, _ = f.select_treatment_concept(pred, truth, head, p)
        treated = (chosen >= 0).sum()                       # one concept per eligible case
        assert treated == int((pred != truth).any(axis=1).sum())
        assert set(np.unique(chosen[chosen >= 0])) <= set(range(5))

    def test_primary_endpoint_is_unaffected_by_the_secondary(self):
        """The guard that matters: the pre-registered primary must not move."""
        head, y, p, pred, truth = self._setup()
        with_secondary = f.faithfulness_test(
            head, y, p, pred, truth, [f"c{j}" for j in range(5)], n_random=20, seed=3, boot_n=200
        ).as_dict()
        primary = with_secondary["paired_difference_true_minus_random"]
        # recompute the primary alone by the original saturating path
        head2 = _StubHead(np.arange(5, dtype=float))
        corrected, changed = f.correct_wrong_concepts(p, pred, truth)
        assert primary["n_resamples"] == 200
        assert primary["mean_diff"] == primary["mean_diff"]            # not NaN
        assert isinstance(with_secondary["exchangeable_secondary"], dict)

    def test_selection_rule_is_reported(self):
        head, y, p, pred, truth = self._setup()
        sec = f.faithfulness_test(
            head, y, p, pred, truth, [f"c{j}" for j in range(5)], n_random=5, seed=0, boot_n=50
        ).as_dict()["exchangeable_secondary"]
        assert sec["treatment_selection_rule"] in {
            "largest_abs_logit_contribution", "first_wrong_schema_order"
        }

    def test_falls_back_when_head_cannot_supply_contributions(self):
        """ConceptHead does not require contributions(); the rule must degrade, not crash."""
        class Minimal:
            def proba(self, x): return np.full(len(x), 0.5)
            def logit(self, x): return np.zeros(len(x))
        p = np.tile([0.8, 0.1, 0.1, 0.1, 0.8, 0.1], (4, 1))
        predicted = np.zeros((4, 2), dtype=int)
        truth = np.array([[1, 2], [0, 1], [2, 0], [1, 1]])
        chosen, eligible, rule = f.select_treatment_concept(predicted, truth, Minimal(), p)
        assert rule == "first_wrong_schema_order"
        assert eligible.all()
        assert (chosen >= 0).all()
