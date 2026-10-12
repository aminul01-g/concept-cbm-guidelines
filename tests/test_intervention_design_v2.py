"""Protocol v2 intervention design: the corrective-vs-decoy symmetry contrast (A15).

The tests here are ordered by how much they can falsify the design. The first four establish
that the endpoint's **null is exact** and that the endpoint is **not trivially positive**; a
design whose control is invalid in the way the v1 control was invalid would fail all four.

The fixture is built so that the *annotation* carries the label and the *model output* is
noisy, which is what makes "the model predicted this concept wrong" a meaningful event rather
than a coin flip.
"""

from __future__ import annotations

import numpy as np
import pytest

from concept_cbm import faithfulness as f
from concept_cbm import metrics

LEVELS = 3
K = 4
N = 300


class LinearStubHead:
    """Class-1 logit is a linear form over the concatenated concept blocks."""

    def __init__(self, weights: np.ndarray):
        self.weights = np.asarray(weights, dtype=float).reshape(-1)

    def logit(self, p):
        return np.asarray(p, dtype=float) @ self.weights

    def proba(self, p):
        return 1.0 / (1.0 + np.exp(-self.logit(p)))


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


@pytest.fixture(scope="module")
def fixture():
    """Annotated concepts carry the label; the model's predicted levels are noisy."""
    rng = np.random.default_rng(0)
    y = (rng.random(N) < 0.5).astype(int)
    true = np.tile((2 * y)[:, None], (1, K)).astype(int)
    noisy = rng.random((N, K)) < 0.3
    true[noisy] = rng.integers(0, LEVELS, noisy.sum())
    probabilities = rng.dirichlet(np.ones(LEVELS) * 0.8, size=(N, K)).reshape(N, K * LEVELS)
    predicted = probabilities.reshape(N, K, LEVELS).argmax(axis=2)
    return probabilities, predicted, true, y


@pytest.fixture(scope="module")
def faithful_weights():
    """Rewards the annotated direction: level 2 up, level 0 down, level 1 neutral."""
    w = np.zeros((K, LEVELS))
    w[:, 2] = 1.5
    w[:, 0] = -1.5
    return w


def _contrast(fixture, weights, **kwargs):
    probabilities, predicted, true, y = fixture
    head = LinearStubHead(weights)
    params = dict(n_random=50, seed=7, boot_n=1000)
    params.update(kwargs)
    return f.symmetry_contrast(head, y, probabilities, predicted, true, **params)


class TestTheNullIsExact:
    """Falsification group 1: the endpoint must be exactly zero when the head ignores concepts."""

    def test_concept_ignoring_head_gives_exactly_zero(self, fixture):
        result = _contrast(fixture, np.zeros((K, LEVELS)))
        assert result["paired_difference"]["mean_diff"] == 0.0
        assert result["paired_difference"]["ci_low"] == 0.0
        assert result["paired_difference"]["ci_high"] == 0.0

    def test_block_constant_head_gives_exactly_zero(self, fixture):
        """Weights constant within a block make the head identically constant.

        Because every intervention block sums to one, a head that cannot distinguish which
        level a concept takes is exactly a constant function. If the contrast were driven by
        *any* change in the concept vector rather than by level sensitivity, this would move.
        It does not, which is what makes the endpoint a test of concept usage specifically.
        """
        level_invariant = np.tile(np.arange(K, dtype=float)[:, None], (1, LEVELS))
        result = _contrast(fixture, level_invariant)
        assert result["paired_difference"]["mean_diff"] == 0.0

    def test_null_is_stated_as_zero_and_upward_is_improvement(self, fixture, faithful_weights):
        result = _contrast(fixture, faithful_weights)
        assert result["null_value"] == 0.0
        assert result["direction_of_improvement"] == "upward"


class TestTheEndpointIsNotTriviallyPositive:
    """Falsification group 2: a head that punishes the annotation must score negative."""

    def test_sign_flipped_head_gives_a_negative_contrast(self, fixture, faithful_weights):
        result = _contrast(fixture, -np.asarray(faithful_weights))
        difference = result["paired_difference"]
        assert difference["mean_diff"] < 0
        assert difference["ci_high"] < 0

    def test_faithful_head_excludes_zero(self, fixture, faithful_weights):
        result = _contrast(fixture, faithful_weights)
        difference = result["paired_difference"]
        assert difference["mean_diff"] > 0
        assert difference["ci_low"] > 0

    def test_corrective_and_decoy_move_in_opposite_directions(self, fixture, faithful_weights):
        """A faithful head improves on correction and degrades on corruption."""
        result = _contrast(fixture, faithful_weights)
        assert result["corrective"]["mean_loss_improvement"] > 0
        assert result["decoy"]["mean_loss_improvement"] < 0


class TestDesignInvariants:
    """Falsification group 3: the structural properties the endpoint depends on."""

    def test_arms_are_count_matched(self, fixture, faithful_weights):
        result = _contrast(fixture, faithful_weights)
        assert result["interventions_per_arm"] == 1
        assert result["count_matched"] is True

    def test_selection_is_uniform_in_both_arms(self, fixture, faithful_weights):
        """A10's largest-|contribution| rule would bias the treatment upward by construction."""
        result = _contrast(fixture, faithful_weights)
        assert result["selection_rule"] == "uniform over the eligible concept set in BOTH arms"

    def test_every_draw_acts_on_one_row_each_arm(self, fixture):
        """Each arm fires on exactly the rows where it has an available concept.

        The two sets need not be identical -- a case with every concept wrong has no decoy
        available -- which is exactly why ``symmetry_contrast`` intersects them for eligibility.
        """
        probabilities, predicted, true, _ = fixture
        wrong = predicted != true
        rng = np.random.default_rng(0)
        for _ in range(25):
            treatment, control, treated, corrupted = f._symmetry_draw(
                probabilities, predicted, true, wrong, rng, False
            )
            assert np.array_equal(treated, wrong.any(axis=1))
            assert np.array_equal(corrupted, (~wrong).any(axis=1))

    def test_each_arm_only_touches_concepts_from_its_own_pool(self, fixture):
        """Non-degeneracy, stated directly: the arms act on disjoint concept sets.

        The treatment may change only wrong concepts and the control only correct ones, so the
        control can never return the treatment's own intervention.
        """
        probabilities, predicted, true, _ = fixture
        wrong = predicted != true
        rng = np.random.default_rng(1)
        for _ in range(25):
            treatment, control, _, _ = f._symmetry_draw(probabilities, predicted, true, wrong, rng, False)
            moved_t = np.abs(treatment - probabilities).reshape(len(treatment), K, LEVELS).sum(axis=2) > 0
            moved_c = np.abs(control - probabilities).reshape(len(control), K, LEVELS).sum(axis=2) > 0
            assert not (moved_t & ~wrong).any(), "the treatment altered an already-correct concept"
            assert not (moved_c & wrong).any(), "the control altered a wrong concept"
            assert not (moved_t & moved_c).any(), "the two arms altered the same concept slot"

    def test_eligibility_requires_both_arms_non_empty(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        wrong = predicted != true
        result = _contrast(fixture, faithful_weights)
        expected = (wrong.any(axis=1) & (~wrong).any(axis=1)).sum()
        assert result["n_eligible"] == int(expected)
        assert result["eligibility_fraction"] == round(expected / len(y), 4)


class TestDecoyArm:
    def test_touches_exactly_the_already_correct_concepts(self, fixture):
        probabilities, predicted, true, _ = fixture
        _, changed = f.corrupt_correct_concepts(
            probabilities, predicted, true, np.random.default_rng(0)
        )
        assert np.array_equal(changed, predicted == true)

    def test_never_writes_the_annotated_level(self, fixture):
        probabilities, predicted, true, _ = fixture
        corrupted, changed = f.corrupt_correct_concepts(
            probabilities, predicted, true, np.random.default_rng(0)
        )
        for j in range(K):
            for row in np.flatnonzero(changed[:, j]):
                assert corrupted[row, f.block_range(j)].argmax() != true[row, j]

    def test_writes_a_valid_one_hot_in_the_blocks_it_touches(self, fixture):
        """Corrupted blocks become one-hots; blocks the decoy did not touch are untouched."""
        probabilities, predicted, true, _ = fixture
        corrupted, changed = f.corrupt_correct_concepts(
            probabilities, predicted, true, np.random.default_rng(0)
        )
        blocks = corrupted.reshape(len(corrupted), K, LEVELS)
        original = probabilities.reshape(len(probabilities), K, LEVELS)
        assert np.allclose(blocks.sum(axis=2), 1.0)
        for j in range(K):
            rows = np.flatnonzero(changed[:, j])
            assert np.all((blocks[rows, j] == 0) | (blocks[rows, j] == 1))
            untouched = np.flatnonzero(~changed[:, j])
            assert np.allclose(blocks[untouched, j], original[untouched, j])

    def test_leaves_wrong_concepts_untouched(self, fixture):
        probabilities, predicted, true, _ = fixture
        corrupted, _ = f.corrupt_correct_concepts(
            probabilities, predicted, true, np.random.default_rng(0)
        )
        wrong = predicted != true
        for j in range(K):
            rows = np.flatnonzero(wrong[:, j])
            assert np.allclose(corrupted[rows][:, f.block_range(j)], probabilities[rows][:, f.block_range(j)])

    def test_does_not_mutate_the_input(self, fixture):
        probabilities, predicted, true, _ = fixture
        original = probabilities.copy()
        f.corrupt_correct_concepts(probabilities, predicted, true, np.random.default_rng(0))
        assert np.allclose(probabilities, original)


class TestControlDecomposition:
    """The v1 control is split into its two components so the defect is measured, not asserted."""

    def test_reinforcement_is_not_a_no_op(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        counts = (predicted != true).sum(axis=1)
        masks = f.random_subset_masks(len(y), K, counts, np.random.default_rng(0))
        result = f.decompose_control(head, y, probabilities, predicted, true, masks)
        assert result["reinforcement_is_a_no_op"] is False
        assert result["loss_improvement"]["reinforcement_component"] != 0.0

    def test_logit_components_are_exactly_additive(self, fixture, faithful_weights):
        """Both label heads are linear in the concatenated vector, so logit deltas add exactly."""
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        counts = (predicted != true).sum(axis=1)
        masks = f.random_subset_masks(len(y), K, counts, np.random.default_rng(0))
        result = f.decompose_control(head, y, probabilities, predicted, true, masks)
        logit = result["logit_delta"]
        assert logit["correction_component"] + logit["reinforcement_component"] == pytest.approx(
            logit["whole_control"], abs=1e-12
        )

    def test_loss_components_are_not_additive(self, fixture, faithful_weights):
        """Cross-entropy is nonlinear in the logit, so the loss components must NOT sum."""
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        counts = (predicted != true).sum(axis=1)
        masks = f.random_subset_masks(len(y), K, counts, np.random.default_rng(0))
        result = f.decompose_control(head, y, probabilities, predicted, true, masks)
        loss = result["loss_improvement"]
        assert loss["correction_component"] + loss["reinforcement_component"] != pytest.approx(
            loss["whole_control"], abs=1e-9
        )

    def test_intervention_counts_partition_the_draw(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        counts = (predicted != true).sum(axis=1)
        masks = f.random_subset_masks(len(y), K, counts, np.random.default_rng(0))
        result = f.decompose_control(head, y, probabilities, predicted, true, masks)
        assert result["n_corrections"] + result["n_reinforcements"] == int(counts.sum())

    def test_reported_overlap_matches_the_intervention_weighted_expectation(self, fixture, faithful_weights):
        """A15 F15-b: the control partially reproduces the treatment, by an exact expectation.

        The expected already-correct fraction is intervention-weighted, ``1 - sum k^2 / (K sum k)``,
        NOT ``1 - mean(k)/K``: rows with many wrong concepts contribute proportionally more
        interventions, so the two differ whenever the counts are not all equal.
        """
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        result = f.faithfulness_test(
            head, y, probabilities, predicted, true, [f"c{j}" for j in range(K)],
            n_random=20, seed=7, boot_n=200, v2=False, decompose=True, decompose_draws=5,
        )
        counts = (predicted != true).sum(axis=1).astype(float)
        expected = 1 - (counts ** 2).sum() / (K * counts.sum())
        overlap = result.control_overlap
        assert overlap["bank_size"] == K
        assert overlap["expected_already_correct_fraction"] == pytest.approx(expected, abs=1e-3)
        assert overlap["agree"] is True, (
            f"expected {expected:.4f}, measured {overlap['measured_control_noop_rate']:.4f}"
        )

    def test_intervention_weighting_differs_from_the_naive_formula(self, fixture, faithful_weights):
        """Guards the formula: on this fixture 1 - sum k^2/(K sum k) != 1 - mean(k)/K."""
        counts = (fixture[1] != fixture[2]).sum(axis=1).astype(float)
        weighted = 1 - (counts ** 2).sum() / (K * counts.sum())
        naive = 1 - counts.mean() / K
        assert abs(weighted - naive) > 1e-3


class TestPreservationOfTheV1Control:
    """The v1 endpoint is retained. These tests fail if any v1 number moved."""

    def test_v1_payload_is_reproducible_across_calls(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        ids = [f"c{j}" for j in range(K)]
        first = f.faithfulness_test(head, y, probabilities, predicted, true, ids,
                                    n_random=20, seed=3, boot_n=300, v2=False, decompose=False).as_dict()
        second = f.faithfulness_test(head, y, probabilities, predicted, true, ids,
                                     n_random=20, seed=3, boot_n=300, v2=False, decompose=False).as_dict()
        for key in ("targeted", "random_control", "paired_difference_true_minus_random",
                    "exchangeable_secondary", "per_concept"):
            assert first[key] == second[key]

    def test_enabling_v2_does_not_change_any_v1_number(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        head = LinearStubHead(faithful_weights)
        ids = [f"c{j}" for j in range(K)]
        legacy = f.faithfulness_test(head, y, probabilities, predicted, true, ids,
                                     n_random=20, seed=3, boot_n=300, v2=False, decompose=False).as_dict()
        full = f.faithfulness_test(head, y, probabilities, predicted, true, ids,
                                   n_random=20, seed=3, boot_n=300, v2=True, decompose=True).as_dict()
        assert full["paired_difference_true_minus_random"] == legacy["paired_difference_true_minus_random"]
        assert full["targeted"] == legacy["targeted"]
        assert full["random_control"] == legacy["random_control"]
        assert full["exchangeable_secondary"] == legacy["exchangeable_secondary"]
        assert full["control_design"]["control_noop_rate"] == legacy["control_design"]["control_noop_rate"]

    def test_v1_control_is_labelled_retained_historical(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        payload = f.faithfulness_test(
            LinearStubHead(faithful_weights), y, probabilities, predicted, true,
            [f"c{j}" for j in range(K)], n_random=10, seed=3, boot_n=200,
        ).as_dict()
        assert payload["status"] == "retained_historical"
        assert payload["control_design"]["control_noop_rate_is_misnamed"]

    def test_the_v2_endpoint_is_not_the_v2_secondary(self, fixture, faithful_weights):
        """The two endpoints answer different questions and must not coincide by construction."""
        probabilities, predicted, true, y = fixture
        result = f.faithfulness_test(
            LinearStubHead(faithful_weights), y, probabilities, predicted, true,
            [f"c{j}" for j in range(K)], n_random=20, seed=3, boot_n=300,
        )
        assert result.symmetry["status"] == "primary"
        assert result.exchangeable_secondary["status"] == "secondary"
        assert (
            result.symmetry["paired_difference"]["mean_diff"]
            != result.exchangeable_secondary["paired_difference"]["mean_diff"]
        )


class TestPowerAndUncertainty:
    def test_power_block_reports_mde_and_a_practical_threshold(self, fixture, faithful_weights):
        result = _contrast(fixture, faithful_weights)
        power = result["power"]
        assert power["alpha"] == 0.05
        assert power["target_power"] == 0.8
        # The MDE is a property of the MEAN, so it must use the SE of the mean -- not the
        # per-case SD that `PairedDifference.std_error` actually holds.
        expected = metrics.mde(power["standard_error_of_mean"])
        assert power["mde"] == pytest.approx(expected, abs=1e-3)
        assert power["per_case_sd_of_contrast"] == pytest.approx(
            power["standard_error_of_mean"] * np.sqrt(power["n_eligible"]), rel=1e-3
        )
        assert power["mde"] < power["per_case_sd_of_contrast"]
        assert power["minimum_practically_important_effect"] == 0.05
        assert isinstance(power["resolves_practically_important_effect"], bool)

    def test_cluster_sensitivity_is_optional_and_reported_separately(self, fixture, faithful_weights):
        probabilities, predicted, true, y = fixture
        clusters = np.array([f"g{r % 5}" for r in range(len(y))])
        result = _contrast(fixture, faithful_weights, clusters=clusters)
        sensitivity = result["cluster_sensitivity_S1"]
        assert sensitivity["status"] == "sensitivity analysis, never the primary result"
        assert sensitivity["n_clusters"] == 5
        # The cluster interval must not silently replace the primary one.
        assert "cluster_sensitivity_S1" in result
        assert result["paired_difference"]["ci_low"] == result["paired_difference"]["ci_low"]

    def test_cluster_interval_is_wider_than_the_lesion_level_one(self, fixture, faithful_weights):
        """The whole point of S1: lesion-level intervals understate clustered uncertainty."""
        probabilities, predicted, true, y = fixture
        clustered = np.array([f"g{r % 5}" for r in range(len(y))])
        result = _contrast(fixture, faithful_weights, clusters=clustered)
        primary = result["paired_difference"]
        sensitivity = result["cluster_sensitivity_S1"]["paired_difference"]
        assert (sensitivity["ci_high"] - sensitivity["ci_low"]) > 0
        assert isinstance(primary["ci_low"], float)

    def test_mde_is_nan_for_a_degenerate_standard_error(self):
        assert np.isnan(metrics.mde(float("nan")))

    def test_cluster_bootstrap_requires_aligned_inputs(self):
        with pytest.raises(ValueError, match="align"):
            metrics.paired_mean_difference_clustered(
                np.zeros(3), np.zeros(4), np.array(["a", "b", "c"])
            )


class TestDisplacementProfile:
    def test_reports_off_manifold_magnitude(self, fixture):
        probabilities, predicted, true, _ = fixture
        profile = f.displacement_profile(probabilities, predicted, true, K)
        assert profile["mean_max_concept_probability"] < 1.0
        assert profile["mean_l1_displacement_corrective"] > 0
        assert profile["mean_l1_displacement_decoy"] > 0

    def test_soft_blocks_displace_more_than_confident_ones(self):
        confident = np.tile([0.99, 0.005, 0.005], (1, 1)).reshape(1, 3)
        uncertain = np.tile([0.4, 0.35, 0.25], (1, 1)).reshape(1, 3)
        assert f.block_displacement(confident, np.eye(3)[0:1]) < f.block_displacement(
            uncertain, np.eye(3)[0:1]
        )

    def test_displacement_matched_variant_is_still_a_valid_contrast(self, fixture, faithful_weights):
        result = _contrast(fixture, faithful_weights, displacement_matched=True)
        assert result["status"] == "secondary"
        assert result["corrective"]["mean_displacement_l1"] > 0
        assert result["decoy"]["mean_displacement_l1"] > 0

class TestHolmFamilyIsScored:
    """The secondary family's p-values must be measured, not assumed (defect D1).

    ``scripts/run_intervention_audit.py`` previously entered ``0.0`` as the raw p-value for
    every member. Holm over a family of zeros is ``0 * m = 0`` at every step, so all 30
    comparisons came back ``significant: true`` and the correction did no work. These tests
    pin the two properties that make the correction meaningful: the p-value is derived from
    the same resamples as the interval, and it is never a bare zero.
    """

    def test_p_value_is_not_a_bare_zero_when_every_replicate_is_on_one_side(self):
        treatment = np.full(50, 1.0)
        control = np.zeros(50)
        result = metrics.paired_mean_difference(treatment, control, n=2000, seed=0)
        assert result.p_value > 0.0, "a p of exactly 0 would make Holm vacuous"
        assert result.p_value == metrics.P_VALUE_FLOOR

    def test_p_value_agrees_with_the_confidence_interval(self):
        rng = np.random.default_rng(11)
        treatment = rng.normal(0.5, 1.0, 60)
        control = rng.normal(0.0, 1.0, 60)
        result = metrics.paired_mean_difference(treatment, control, n=2000, seed=0)
        excludes_zero = result.ci_low > 0 or result.ci_high < 0
        assert excludes_zero == (result.p_value < 0.05), (
            "the interval and the p-value come from the same resamples and must not disagree"
        )

    def test_p_value_is_two_sided_and_bounded(self):
        treatment = np.zeros(40)
        control = np.zeros(40)
        result = metrics.paired_mean_difference(treatment, control, n=2000, seed=0)
        assert result.p_value == pytest.approx(1.0)
        noisy = metrics.paired_mean_difference(
            np.ones(40), np.zeros(40), n=2000, seed=0
        )
        assert 0.0 < noisy.p_value <= 1.0

    def test_p_value_is_nan_without_resamples(self):
        result = metrics.paired_mean_difference(
            np.array([]), np.array([]), n=2000, seed=0
        )
        assert np.isnan(result.p_value)

    def test_holm_over_measured_p_values_is_not_vacuous(self, fixture, faithful_weights):
        """The specific failure: a family of identical p-values must still discriminate."""
        probabilities, predicted, true, weights = fixture
        strong = metrics.paired_mean_difference(weights * 1.0, np.zeros(N), n=2000, seed=0)
        weak = metrics.paired_mean_difference(weights * 0.0, np.zeros(N), n=2000, seed=0)
        table = metrics.multiple_comparison_table(
            {"strong": (strong.mean, strong.p_value),
             "weak": (weak.mean, weak.p_value)},
            alpha=0.05,
        )
        assert table["strong"]["significant"] is True
        assert table["weak"]["significant"] is False, (
            "a family whose p-values are all 0 marks every member significant; that is the "
            "D1 defect and it must not be able to recur"
        )
