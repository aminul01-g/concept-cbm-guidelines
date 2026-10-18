"""Session 6 adjudication: verdict discipline, equivalence, non-inferiority, seed resolution.

The tests here are adversarial toward the reporting layer. Each one describes a way a verdict
could be over-stated -- an identity read as a null, a wide interval read as equivalence, a
precision failure read as a result -- and asserts the guard that prevents it.

Nothing here touches the model or the data path. Every quantity is synthetic or read from a
small fixture, so these run in under a second and stay meaningful if the pipeline changes.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from concept_cbm import adjudication as adj
from concept_cbm import config as cfgmod
from concept_cbm import metrics


class TestVerdictDiscipline:
    def test_every_verdict_category_is_accepted(self):
        for category in adj.VERDICT_CATEGORIES:
            adj.Verdict(name="X", verdict=category, estimand="e", analysis="a")

    def test_an_invented_verdict_is_rejected(self):
        with pytest.raises(adj.AdjudicationError, match="not one of"):
            adj.Verdict(name="X", verdict="probably_fine", estimand="e", analysis="a")

    def test_a_verdict_must_name_its_analysis(self):
        with pytest.raises(adj.AdjudicationError, match="name the analysis"):
            adj.Verdict(name="X", verdict="confirmed", estimand="e", analysis="")

    def test_an_effect_may_not_ride_on_an_unmeasured_verdict(self):
        """A verdict that says nothing was measured cannot carry an effect size."""
        verdict = adj.Verdict(
            name="H2", verdict="not_identifiable", estimand="e", analysis="a", effect=0.12,
        )
        with pytest.raises(adj.AdjudicationError, match="no effect was measured"):
            adj.validate_verdicts([verdict])

    def test_a_confirmed_verdict_with_a_zero_effect_is_an_identity(self):
        """The shape of `+0.0000` dressed as a result."""
        verdict = adj.Verdict(
            name="X", verdict="confirmed", estimand="e", analysis="a",
            effect=0.0, ci=(0.0, 0.0),
        )
        with pytest.raises(adj.AdjudicationError, match="identity"):
            adj.validate_verdicts([verdict])

    def test_a_zero_p_value_is_rejected_as_vacuous(self):
        verdict = adj.Verdict(
            name="X", verdict="confirmed", estimand="e", analysis="a",
            effect=0.2, ci=(0.1, 0.3), p_value=0.0,
        )
        with pytest.raises(adj.AdjudicationError, match="vacuous"):
            adj.validate_verdicts([verdict])

    def test_duplicate_verdicts_are_rejected(self):
        one = adj.Verdict(name="H1", verdict="confirmed", estimand="e", analysis="a")
        with pytest.raises(adj.AdjudicationError, match="duplicate"):
            adj.validate_verdicts([one, one])


class TestIdenticalBankGuard:
    """`+0.0000` is what this prevents (defect D2)."""

    def test_equal_sets_are_equivalent_regardless_of_order(self):
        assert adj.banks_are_equivalent(["a", "b", "c"], ["c", "a", "b"])

    def test_different_sets_are_not_equivalent(self):
        assert not adj.banks_are_equivalent(["a", "b"], ["a", "b", "c"])

    def test_an_empty_bank_is_never_equivalent_to_another(self):
        """C0 has no bank; that is not the same as two conditions sharing a bank."""
        assert not adj.banks_are_equivalent([], [])
        assert not adj.banks_are_equivalent(["a"], [])

    def test_the_guard_reports_identical_banks_as_unavailable(self):
        guard = adj.guard_contrast("X1 vs C3", ["a", "b"], ["b", "a"])
        assert guard["available"] is False
        assert guard["identical_banks"] is True
        assert "0.0000" in guard["reason"]

    def test_the_guard_allows_genuinely_distinct_banks(self):
        assert adj.guard_contrast("C3 vs C1", ["a", "b"], ["a", "b", "c"])["available"] is True


class TestEquivalence:
    def test_an_interval_inside_the_margin_supports_a_bounded_claim(self):
        result = adj.equivalence_assessment(
            0.0, -0.01, 0.01, 0.05, margin_source="fixed in advance"
        )
        assert result["outcome"] == "equivalent_within_margin"
        assert "not 'the methods are equivalent'" in result["statement"]

    def test_a_zero_spanning_interval_wider_than_the_margin_is_inconclusive(self):
        """H4's actual case: CI [-0.0489, +0.0377] against a 0.02 margin."""
        result = adj.equivalence_assessment(
            -0.0034, -0.0489, 0.0377, 0.02, margin_source="0.02 AUROC resolution"
        )
        assert result["outcome"] == "inconclusive_interval_too_wide"
        assert result["interval_half_width"] == pytest.approx(0.0489)

    def test_an_interval_outside_the_margin_excludes_it(self):
        assert adj.equivalence_assessment(
            0.30, 0.10, 0.50, 0.02, margin_source="fixed"
        )["outcome"] == "effect_excluded_excludes_margin"
        assert adj.equivalence_assessment(
            -0.30, -0.50, -0.10, 0.02, margin_source="fixed"
        )["outcome"] == "effect_excluded_excludes_margin"

    def test_overlap_is_never_evidence_of_equivalence(self):
        result = adj.equivalence_assessment(
            0.0, -0.10, 0.10, 0.01, margin_source="fixed"
        )
        assert result["outcome"] != "equivalent_within_margin"
        assert "not evidence that two" in result["not_an_equivalence_test"]

    def test_a_margin_must_be_sourced(self):
        with pytest.raises(adj.AdjudicationError, match="provenance string"):
            adj.equivalence_assessment(0.0, -0.01, 0.01, 0.05, margin_source="")

    def test_a_non_positive_margin_is_rejected(self):
        with pytest.raises(adj.AdjudicationError, match="must be positive"):
            adj.equivalence_assessment(0.0, -0.01, 0.01, 0.0, margin_source="fixed")


class TestNonInferiority:
    def test_a_refuted_margin_differs_from_an_inconclusive_one(self):
        """The distinction the whole module exists to preserve."""
        refuted = adj.non_inferiority(-0.0477, -0.119, 0.2959, 80, 0.02)
        inconclusive = adj.non_inferiority(-0.0477, -0.119, 0.2959, 80, 0.05)
        assert refuted["outcome"] == "refuted"
        assert inconclusive["outcome"] == "not_demonstrated_inconclusive"
        assert inconclusive["outcome"] != "refuted"

    def test_inconclusive_is_not_reported_as_inferiority(self):
        result = adj.non_inferiority(-0.0477, -0.119, 0.2959, 80, 0.05)
        assert "not evidence of inferiority" in result["statement"]
        assert "failure_to_demonstrate_is_not_inferiority" in result

    def test_demonstration_requires_the_lower_bound_to_clear_the_margin(self):
        result = adj.non_inferiority(0.0, -0.02, 0.05, 200, 0.10)
        assert result["outcome"] == "demonstrated"

    def test_the_sample_size_a_margin_would_have_required_is_reported(self):
        """0.02 AUROC was never attainable at n=80; that is the withdrawal's ground."""
        result = adj.non_inferiority(-0.0477, -0.119, 0.2959, 80, 0.02)
        assert result["n_required_for_80pct_power"] > 80
        assert result["margin_attainable_at_this_n"] is False
        attainable = adj.non_inferiority(-0.0477, -0.119, 0.2959, 80, 0.10)
        assert attainable["margin_attainable_at_this_n"] is True

    def test_a_non_positive_margin_is_rejected(self):
        with pytest.raises(adj.AdjudicationError, match="must be positive"):
            adj.non_inferiority(0.0, -0.01, 0.1, 80, -0.02)


class TestSeedResolution:
    def test_five_seeds_cannot_reach_alpha(self):
        """The floor is 2/2**n; at n=5 it is above alpha, so no 5-seed test can ever be
        declared significant whatever the effect."""
        result = adj.seed_resolution(5)
        assert result["min_attainable_two_sided_p"] == pytest.approx(0.0625)
        assert result["alpha_0_05_attainable"] is False
        assert "no seed-level test at this count can ever be declared significant" in result["note"]

    def test_ten_seeds_reach_alpha(self):
        result = adj.seed_resolution(10)
        assert result["min_attainable_two_sided_p"] == pytest.approx(0.001953, abs=1e-6)
        assert result["alpha_0_05_attainable"] is True

    def test_the_floor_halves_with_each_additional_seed(self):
        assert adj.seed_resolution(6)["min_attainable_two_sided_p"] == pytest.approx(0.03125)
        assert adj.seed_resolution(7)["min_attainable_two_sided_p"] == pytest.approx(0.015625)

    def test_a_seed_count_of_zero_is_rejected(self):
        with pytest.raises(adj.AdjudicationError, match="must be positive"):
            adj.seed_resolution(0)


class TestSeedLevelComparison:
    def test_disagreement_between_tests_is_reported_not_resolved(self):
        """The prospective C1_nn vs C3_nn case: Wilcoxon 0.0195, sign test 0.109.

        Choosing whichever is convenient would be a decision about presentation, not evidence.
        """
        a = [0.7475, 0.7094, 0.7231, 0.7551, 0.7391, 0.7231, 0.7338, 0.7429, 0.7368, 0.7254]
        b = [0.7330, 0.7048, 0.7338, 0.6842, 0.7521, 0.6812, 0.7132, 0.6499, 0.7071, 0.7063]
        result = adj.seed_level_comparison(a, b, "C1_nn vs C3_nn")
        assert result["n_seeds"] == 10
        assert result["n_positive"] == 8 and result["n_negative"] == 2
        assert result["p_signed_rank"] < 0.05
        assert result["p_sign_test"] > 0.05
        assert result["tests_agree_at_alpha_0_05"] is False
        assert "disagree" in result["interpretation"]

    def test_a_consistent_shift_is_significant_by_both_tests(self):
        a = [0.90 + 0.001 * i for i in range(10)]
        b = [0.60 + 0.001 * i for i in range(10)]
        result = adj.seed_level_comparison(a, b, "clean")
        assert result["tests_agree_at_alpha_0_05"] is True
        assert result["n_positive"] == 10

    def test_mismatched_lengths_are_rejected(self):
        with pytest.raises(adj.AdjudicationError, match="differ in length"):
            adj.seed_level_comparison([0.1, 0.2], [0.1], "x")

    def test_identical_samples_give_no_statistic_and_no_claim(self):
        a = [0.7, 0.8, 0.75, 0.72, 0.79]
        result = adj.seed_level_comparison(a, list(a), "identical")
        assert result["signed_rank_statistic"] is None
        assert result["n_positive"] == 0 and result["n_negative"] == 0


class TestStrictReading:
    def test_a_non_finite_token_is_refused(self, tmp_path: Path):
        path = tmp_path / "bad.json"
        path.write_text('{"statistic": NaN}')
        with pytest.raises(adj.AdjudicationError, match="not valid JSON"):
            adj._read(path)

    def test_the_repair_path_records_every_substitution(self, tmp_path: Path):
        path = tmp_path / "legacy.json"
        path.write_text('{"statistic": NaN, "other": 1}')
        payload = adj._read(path, repair_non_finite=True)
        assert payload["statistic"] is None
        assert payload["__repaired_non_finite__"]["n_substitutions"] == 1

    def test_strict_json_is_required_for_everything_else(self, tmp_path: Path):
        path = tmp_path / "good.json"
        path.write_text('{"a": null}')
        payload = adj._read(path)
        assert payload["a"] is None
        assert "__repaired_non_finite__" not in payload


class TestStrictWriters:
    def test_dump_json_refuses_a_non_finite_float(self):
        with pytest.raises(ValueError, match="non-strict JSON"):
            cfgmod.dump_json({"bad": float("nan")})

    def test_dump_json_writes_null_for_none(self):
        assert json.loads(cfgmod.dump_json({"a": None}))["a"] is None

    def test_the_p_value_floor_survives_serialisation(self):
        """round(1e-12, 6) is 0.0, which is the exact defect D1."""
        result = metrics.paired_mean_difference(
            np.full(50, 1.0), np.zeros(50), n=2000, seed=0
        )
        assert result.as_dict()["p_value"] > 0.0

    def test_the_floor_also_survives_verdict_serialisation(self):
        """The same defect reached the published bundle through a second path.

        ``PairedDifference.as_dict`` skipped rounding at the floor but ``Verdict.as_dict`` did
        not, so ``verdicts.csv`` carried ``1e-12`` while ``hypothesis_verdicts.json`` and
        ``rq_verdicts.json`` carried ``0.0`` for the same H3/RQ3 p-value. validate_verdicts
        could not catch it: it checks the in-memory value, and the rounding happened later, in
        the serialiser.
        """
        verdict = adj.Verdict(
            name="H3", verdict="confirmed", estimand="e",
            analysis="reports/hypothesis_adjudication.md#h3",
            effect=0.2816, ci=(0.1622, 0.4042),
            p_value=metrics.P_VALUE_FLOOR, n=55,
        )
        assert verdict.as_dict()["p_value"] == metrics.P_VALUE_FLOOR
        assert verdict.as_dict()["p_value"] > 0.0

    def test_ordinary_p_values_are_still_rounded(self):
        """The floor exemption must not make every p-value raw."""
        verdict = adj.Verdict(
            name="RQ1", verdict="inconclusive_due_to_insufficient_precision",
            estimand="e", analysis="reports/rq_adjudication.md#rq1",
            effect=-0.0477, ci=(-0.119, 0.0107), p_value=0.1261234567, n=80,
        )
        assert verdict.as_dict()["p_value"] == 0.126123


class TestPublishedArtifacts:
    """Guards on the artifacts themselves, so a defect cannot return unnoticed."""

    def test_every_emitted_json_artifact_is_strictly_parseable(self, project_root: Path):
        offenders = []
        for path in sorted((project_root / "reports").rglob("*.json")):
            def reject(token: str):
                raise ValueError(token)

            try:
                json.loads(path.read_text(), parse_constant=reject)
            except ValueError as error:
                # The two pre-strict-writer files are digest-protected historical artifacts and
                # are repaired at read time; they are listed rather than silently skipped.
                relative = path.relative_to(project_root).as_posix()
                if relative in {
                    "reports/prospective_v1/comparisons.json",
                }:
                    continue
                offenders.append(f"{relative}: {error}")
        assert not offenders, "non-strict JSON in:\n  " + "\n  ".join(offenders)

    def test_no_holm_family_has_a_constant_p_value(self, project_root: Path):
        """The D1 signature: a family whose p-values are all identical cannot discriminate."""
        manifest = json.loads(
            (project_root / "experiments" / "interventions_v2" / "manifest.json").read_text()
        )
        family = manifest["secondary_family_holm"]
        raw = {value["p_raw"] for value in family.values()}
        assert len(raw) > 1, (
            f"all {len(family)} raw p-values are identical ({raw}); the Holm correction "
            "is doing nothing, which is defect D1"
        )

    def test_the_holm_family_is_not_reported_as_wholly_significant(self, project_root: Path):
        manifest = json.loads(
            (project_root / "experiments" / "interventions_v2" / "manifest.json").read_text()
        )
        family = manifest["secondary_family_holm"]
        significant = sum(1 for value in family.values() if value["significant"])
        assert significant < len(family), (
            "every member of the secondary family is significant; that was the D1 defect and "
            "it must not be able to recur"
        )

    def test_the_verdict_table_covers_every_hypothesis_and_question(
        self, project_root: Path
    ):
        path = project_root / "reports" / "adjudication" / "verdicts.csv"
        assert path.is_file(), "run scripts/build_adjudication.py first"
        import pandas as pd

        frame = pd.read_csv(path)
        assert set(frame["name"]) == {
            "H1", "H2", "H3", "H4", "H5", "RQ1", "RQ2", "RQ3", "RQ4", "RQ5"
        }
        for verdict in frame["verdict"]:
            assert verdict in adj.VERDICT_CATEGORIES

    def test_the_guideline_effect_rests_on_a_complete_set_of_draws(
        self, project_root: Path
    ):
        """H2's verdict must not depend on an unverified or partial artifact."""
        path = project_root / "reports" / "adjudication" / "h2_analysis.json"
        assert path.is_file(), "run scripts/build_adjudication.py first"
        payload = json.loads(path.read_text())
        cross_check = payload["B1_guideline_effect"]
        assert cross_check["n_draws"] == 10
        assert cross_check["guideline_arm"]["mean"] > cross_check["no_guideline_arm"]["mean"]

    def test_the_adjudication_manifest_records_protected_namespaces(
        self, project_root: Path
    ):
        path = project_root / "experiments" / "adjudication" / "manifest.json"
        assert path.is_file(), "run scripts/build_adjudication.py first"
        manifest = json.loads(path.read_text())
        assert manifest["protected_namespaces_verified_unchanged"] is True
        assert manifest["no_retraining"] is True