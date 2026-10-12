"""Trace validation: adversarial, edge-case and mutation coverage for the explanation layer.

The pre-audit consistency harness passed a trace whose concept levels, confidences, guideline
reference content and per-concept contributions had all been altered, because it compared
scalars and key counts but never the displayed values themselves. These tests pin that
regression shut: every field a reader can see must be recomputed from the head, the concept
distribution or the schema, and each check must be capable of failing.

Coverage is organised by failure mode rather than by function:

* :class:`TestDisplayedFieldsAreValidated` -- a mutation per displayed field; each must fail.
* :class:`TestBinaryConceptVocabulary` -- the level-1 mislabelling that the audit found.
* :class:`TestMissingAndAbsentProvenance` -- absent criteria, missing guideline references.
* :class:`TestUncertainPredictions` -- near-tie argmax, saturated and collapsed confidence.
* :class:`TestInconsistentRecords` -- values outside the schema, reordered banks, wrong schema.
* :class:`TestNarrativeCannotInvent` -- narrative claims traced to no field.
* :class:`TestLocalizationRefusal` -- the lesion/attribute distinction.
"""

from __future__ import annotations

import copy

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from concept_cbm import explain, models
from concept_cbm.schema import load_schema

BANK = ["pigment_network", "streaks", "dots_and_globules"]


def make_head(seed: int = 0, n: int = 24):
    rng = np.random.default_rng(seed)
    p = rng.dirichlet(np.ones(9), size=n)
    fitted = LogisticRegression(C=1.0, max_iter=5000).fit(p, rng.integers(0, 2, n))
    return models.LinearHead(models.LinearCBM(1.0, 1.0, fitted)), p


def make_trace(head=None, p=None, bank=None, truth=None, case: int = 0, **kwargs):
    head = head or make_head()[0]
    p = p if p is not None else make_head()[1]
    bank = bank or BANK
    truth = truth if truth is not None else np.array([0, 1, 2])
    return explain.build_trace(case, 101 + case, head, p, bank, load_schema(), 1, truth, **kwargs)


class TestDisplayedFieldsAreValidated:
    """One mutation per field a reader can see. Each must be detected."""

    @pytest.fixture
    def parts(self):
        head, p = make_head()
        return head, p

    def mutate(self, parts, fn):
        head, p = parts
        trace = make_trace(head, p)
        fn(trace)
        return explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )

    @pytest.mark.parametrize("field,value,expected", [
        ("predicted_level", 2, "concept_levels_match_distribution"),
        ("confidence", 0.99, "concept_confidence_matches_distribution"),
        ("name", "Melanoma-specific ulceration", "concept_names_match_schema"),
        ("annotated_level", 2, "concept_annotated_levels_match_data"),
        ("agrees_with_annotation", True, "agreement_flags_consistent"),
        ("predicted_value", "definitely atypical", "concept_values_in_schema_vocabulary"),
        ("annotated_value", "not in the schema", "concept_values_in_schema_vocabulary"),
    ])
    def test_concept_field_mutation_is_caught(self, parts, field, value, expected):
        report = self.mutate(parts, lambda t: t["concepts"][0].__setitem__(field, value))
        assert not report["passed"], "a displayed concept field was altered without detection"
        assert expected in report["failures"]

    @pytest.mark.parametrize("field,value", [
        ("criterion_id", "invented_criterion"),
        ("criterion_name", "Blue nevus"),
        ("source_section", "minor criteria"),
        ("score_weight", 5),
        ("source_verified", False),
        ("guideline", "Some Other Checklist"),
        ("guideline_edition", "Unverified summary"),
    ])
    def test_guideline_reference_mutation_is_caught(self, parts, field, value):
        report = self.mutate(parts, lambda t: t["guideline_references"][0].__setitem__(field, value))
        assert not report["passed"], "a guideline reference was altered without detection"
        assert "guideline_refs_match_schema" in report["failures"]

    def test_swapped_contributions_are_caught(self, parts):
        """Key-presence is not value validation; equal key sets must still be checked."""

        def swap(t):
            per_concept = t["contribution_to_logit"]["per_concept"]
            per_concept[BANK[0]], per_concept[BANK[1]] = per_concept[BANK[1]], per_concept[BANK[0]]

        report = self.mutate(parts, swap)
        assert not report["passed"]
        assert "per_concept_contributions_recompute" in report["failures"]

    @pytest.mark.parametrize("field,value", [
        ("probability_after_correction", 0.99),
        ("class_after_correction", 1),
        ("n_concepts_corrected", 0),
    ])
    def test_correction_field_mutation_is_caught(self, parts, field, value):
        report = self.mutate(parts, lambda t: t["correction"].__setitem__(field, value))
        assert not report["passed"], "a correction field was altered without detection"

    def test_emptied_correction_list_is_caught(self, parts):
        report = self.mutate(parts, lambda t: t["correction"].__setitem__("corrections", []))
        assert not report["passed"]
        assert "correction_entries_match_mask" in report["failures"]

    def test_predicted_class_name_must_agree_with_its_index(self, parts):
        head, p = parts
        trace = make_trace(head, p)
        trace["prediction"]["class_name"] = (
            "benign_or_non_melanoma" if trace["prediction"]["class_index"] else "melanoma"
        )
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "class_name_matches_class" in report["failures"]

    def test_ground_truth_cannot_be_moved_into_the_prediction(self, parts):
        head, p = parts
        trace = make_trace(head, p)
        trace["prediction"]["true_label"] = 0
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "ground_truth_separate_from_prediction" in report["failures"]

    def test_reordering_the_concept_block_is_caught(self, parts):
        head, p = parts
        trace = make_trace(head, p)
        trace["concepts"] = list(reversed(trace["concepts"]))
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "concept_ids_match_bank_in_order" in report["failures"]

    def test_dropping_a_concept_is_caught(self, parts):
        head, p = parts
        trace = make_trace(head, p)
        trace["concepts"] = trace["concepts"][:-1]
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "concept_count_matches" in report["failures"]

    def test_every_displayed_field_is_bound_to_a_check(self, parts):
        """A field no check reads is a field that can be wrong in silence.

        This is the contract that failed before the audit: the old harness read
        ``prediction.probability_of_melanoma`` and compared key counts, and never once read a
        concept level, a confidence or a guideline reference body.
        """
        head, p = parts
        trace = make_trace(head, p)
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        coverage = {
            "concepts.predicted_level": "concept_levels_match_distribution",
            "concepts.predicted_value": "level_names_match_schema_vocabulary",
            "concepts.confidence": "concept_confidence_matches_distribution",
            "concepts.name": "concept_names_match_schema",
            "concepts.annotated_level": "concept_annotated_levels_match_data",
            "concepts.annotated_value": "level_names_match_schema_vocabulary",
            "concepts.agrees_with_annotation": "agreement_flags_consistent",
            "concepts.concept_id": "concept_ids_match_bank_in_order",
            "guideline_references.criterion_id": "guideline_refs_match_schema",
            "guideline_references.criterion_name": "guideline_refs_match_schema",
            "guideline_references.source_section": "guideline_refs_match_schema",
            "guideline_references.guideline": "guideline_refs_match_schema",
            "guideline_references.guideline_edition": "guideline_refs_match_schema",
            "guideline_references.score_weight": "guideline_refs_match_schema",
            "guideline_references.source_verified": "guideline_refs_match_schema",
            "guideline_references.concept_id": "guideline_refs_complete",
            "prediction.class_index": "class_matches_probability",
            "prediction.class_name": "class_name_matches_class",
            "prediction.probability_of_melanoma": "probability_recomputes",
            "prediction.target_class_logit": "logit_recomputes",
            "contribution_to_logit.total": "reported_total_matches",
            "contribution_to_logit.per_concept": "per_concept_contributions_recompute",
            "contribution_to_logit.method": "contribution_method_declares_intercept_convention",
            "correction.applied": "correction_applied_flag",
            "correction.n_concepts_corrected": "correction_count_matches_mask",
            "correction.corrections": "correction_entries_match_mask",
            "correction.probability_after_correction": "correction_probability_recomputes",
            "correction.class_after_correction": "correction_class_after_matches",
            "correction.note": "correction_distinguished",
            "ground_truth.label": "ground_truth_label_matches",
            "ground_truth.diagnosis": "ground_truth_diagnosis_matches",
            "ground_truth.note": "ground_truth_declares_provenance",
            "localization.lesion_level": "localization_lesion_level_not_claimed",
            "localization.attribute_level": "localization_attribute_level_not_claimed",
            "localization.distinction_note": "localization_levels_distinguished",
            "limitations": "limitations_present",
        }
        for block, fields in (("concepts", trace["concepts"]),
                              ("guideline_references", trace["guideline_references"])):
            for entry in fields:
                for field in entry:
                    path = f"{block}.{field}"
                    assert path in coverage, f"{path} is not covered by the contract"
        for field in trace["prediction"]:
            path = f"prediction.{field}"
            assert path in coverage, f"{path} is not covered by the contract"
        for path, check in coverage.items():
            assert check in report["checks"], f"{path} names check {check!r}, which does not exist"

    def test_the_contract_names_no_check_that_does_not_exist(self, parts):
        head, p = parts
        report = explain.check_trace_consistency(
            make_trace(head, p), head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert report["n_checks"] == len(report["checks"])
        assert all(report["checks"].values())


class TestBinaryConceptVocabulary:
    """The audit found binary concepts rendered with the ternary vocabulary.

    ``blue_whitish_veil`` and ``regression_structures`` are ``absent``/``present`` in the
    schema. Labeling their level 1 ``typical_or_regular`` displayed a value contradicting the
    concept's own definition.
    """

    def test_binary_concept_level_one_is_named_present(self):
        record = load_schema()["blue_whitish_veil"]
        assert record.allowed_values == ["absent", "present"]
        assert explain.level_name(record, 1) == "present"

    def test_ternary_concept_is_unaffected(self):
        record = load_schema()["pigment_network"]
        assert explain.level_name(record, 1) == "typical_or_regular"
        assert explain.level_name(record, 2) == "atypical_or_irregular"

    def test_regression_structures_is_also_binary(self):
        assert explain.level_name(load_schema()["regression_structures"], 1) == "present"

    def test_out_of_range_level_is_diagnosed_not_invented(self):
        """A level outside the schema must not be silently named with some other level."""
        record = load_schema()["blue_whitish_veil"]
        assert explain.level_name(record, 2) == "level_2"
        assert explain.level_name(record, -1) == "level_-1"

    def test_a_binary_concept_trace_uses_the_binary_vocabulary(self):
        head, p = make_head()
        bank = ["blue_whitish_veil", "pigment_network", "streaks"]
        trace = explain.build_trace(
            0, 101, head, p, bank, load_schema(), 1, np.array([1, 0, 2])
        )
        veil = trace["concepts"][0]
        assert veil["annotated_value"] == "present"
        assert veil["annotated_value"] in load_schema()["blue_whitish_veil"].allowed_values
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), np.array([1, 0, 2]), 1
        )
        assert report["passed"], report["failures"]

    def test_the_old_mislabelling_is_now_a_failure(self):
        """Regression test: the exact defect the audit found must now fail the checks."""
        head, p = make_head()
        bank = ["blue_whitish_veil", "pigment_network", "streaks"]
        trace = explain.build_trace(
            0, 101, head, p, bank, load_schema(), 1, np.array([1, 0, 2])
        )
        trace["concepts"][0]["annotated_value"] = "typical_or_regular"
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), np.array([1, 0, 2]), 1
        )
        assert not report["passed"]
        assert "concept_values_in_schema_vocabulary" in report["failures"]


class TestMissingAndAbsentProvenance:
    """Absent criteria, missing references and unannotated concepts."""

    def test_absent_criterion_id_is_caught(self):
        head, p = make_head()
        trace = make_trace(head, p)
        for reference in trace["guideline_references"]:
            reference["criterion_id"] = ""
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "guideline_refs_match_schema" in report["failures"]

    def test_a_dropped_guideline_reference_is_caught(self):
        head, p = make_head()
        trace = make_trace(head, p)
        trace["guideline_references"] = trace["guideline_references"][:-1]
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "guideline_refs_complete" in report["failures"]

    def test_a_duplicate_guideline_reference_is_caught(self):
        head, p = make_head()
        trace = make_trace(head, p)
        trace["guideline_references"][1] = copy.deepcopy(trace["guideline_references"][0])
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]

    def test_a_concept_absent_from_the_schema_is_rejected(self):
        """A bank naming an unknown concept cannot produce a validated trace."""
        head, p = make_head()
        records = load_schema()
        with pytest.raises(KeyError):
            explain.build_trace(
                0, 101, head, p, ["not_a_concept", "streaks", "dots_and_globules"],
                records, 1, np.array([0, 1, 2]),
            )

    def test_missing_ground_truth_block_is_caught(self):
        head, p = make_head()
        trace = make_trace(head, p)
        del trace["ground_truth"]
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "ground_truth_present" in report["failures"]

    def test_a_missing_diagnosis_is_recorded_as_absent_not_invented(self):
        head, p = make_head()
        trace = make_trace(head, p, diagnosis=None)
        assert trace["ground_truth"]["diagnosis"] is None

    def test_a_replaced_diagnosis_is_caught(self):
        """The displayed diagnosis is a dataset value and is checked against the dataset."""
        head, p = make_head()
        trace = make_trace(head, p, diagnosis="melanoma (in situ)")
        trace["ground_truth"]["diagnosis"] = "malignant melanoma"
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1,
            diagnosis="melanoma (in situ)",
        )
        assert not report["passed"]
        assert "ground_truth_diagnosis_matches" in report["failures"]

    def test_the_ground_truth_block_must_declare_its_provenance(self):
        head, p = make_head()
        trace = make_trace(head, p)
        trace["ground_truth"]["note"] = "label"
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]
        assert "ground_truth_declares_provenance" in report["failures"]


class TestUncertainPredictions:
    """An uncertain prediction must still render consistently, and must not be dressed up."""

    def test_a_near_tie_argmax_resolves_deterministically(self):
        """Two nearly equal levels must not make the trace internally inconsistent."""
        p = np.array([[0.5, 0.5, 1e-12] * 3])
        head = make_head()[0]
        trace = explain.build_trace(0, 101, head, p, BANK, load_schema(), 1, np.array([0, 1, 2]))
        report = explain.check_trace_consistency(
            trace, head, p, BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert report["passed"], report["failures"]

    def test_confidence_equals_the_stored_distribution_maximum(self):
        head, p = make_head()
        trace = make_trace(head, p)
        block = p[0].reshape(3, explain.LEVELS)
        for j, concept in enumerate(trace["concepts"]):
            assert concept["confidence"] == pytest.approx(float(block[j].max()))

    def test_saturated_confidence_is_reported_as_such_not_rounded_up(self):
        p = np.array([[1.0 - 1e-9, 1e-9, 1e-9] * 3])
        trace = explain.build_trace(0, 101, make_head()[0], p, BANK, load_schema(), 1,
                                   np.array([0, 1, 2]))
        assert trace["concepts"][0]["confidence"] < 1.0

    def test_collapsed_distribution_does_not_break_the_contribution_identity(self):
        """A near-uniform concept distribution still decomposes the logit exactly."""
        p = np.full((1, 9), 1.0 / 3.0)
        head = make_head()[0]
        trace = explain.build_trace(0, 101, head, p, BANK, load_schema(), 1, np.array([0, 1, 2]))
        total = trace["contribution_to_logit"]["total"]
        assert total == pytest.approx(trace["prediction"]["target_class_logit"], abs=1e-9)
        report = explain.check_trace_consistency(
            trace, head, p, BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert report["passed"], report["failures"]


class TestInconsistentRecords:
    """Structurally invalid records must fail rather than be reported as consistent."""

    def test_bank_reordering_with_mismatched_truth_is_caught(self):
        head, p = make_head()
        trace = make_trace(head, p)
        trace["concepts"][0], trace["concepts"][1] = trace["concepts"][1], trace["concepts"][0]
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]

    def test_true_levels_supplied_in_the_wrong_order_are_caught(self):
        """Truth passed for a different concept order must not validate."""
        head, p = make_head()
        trace = make_trace(head, p, truth=np.array([0, 1, 2]))
        wrong = np.array([2, 1, 0])
        report = explain.check_trace_consistency(
            trace, head, p[:1], BANK, load_schema(), wrong, 1
        )
        assert not report["passed"]
        assert "concept_annotated_levels_match_data" in report["failures"]

    def test_wrong_true_label_is_caught(self):
        head, p = make_head()
        report = explain.check_trace_consistency(
            make_trace(head, p), head, p[:1], BANK, load_schema(), np.array([0, 1, 2]), 0
        )
        assert not report["passed"]
        assert "ground_truth_label_matches" in report["failures"]

    def test_a_single_concept_bank_validates(self):
        """A one-concept bank is a legitimate configuration, not an edge case to reject."""
        rng = np.random.default_rng(7)
        p = rng.dirichlet(np.ones(3), size=24)
        fitted = LogisticRegression(C=1.0, max_iter=5000).fit(p, rng.integers(0, 2, 24))
        head = models.LinearHead(models.LinearCBM(1.0, 1.0, fitted))
        bank = ["pigment_network"]
        trace = explain.build_trace(0, 101, head, p, bank, load_schema(), 1, np.array([2]))
        report = explain.check_trace_consistency(
            trace, head, p[:1], bank, load_schema(), np.array([2]), 1
        )
        assert report["passed"], report["failures"]

    def test_a_trace_built_for_another_case_does_not_validate(self):
        """Cross-case contamination: trace from case 0 checked against case 1's outputs."""
        head, p = make_head()
        trace = make_trace(head, p, case=0)
        report = explain.check_trace_consistency(
            trace, head, p[1:2], BANK, load_schema(), np.array([0, 1, 2]), 1
        )
        assert not report["passed"]


class TestNarrativeCannotInvent:
    """The narrative must add no observation, quantity or conclusion of its own."""

    @pytest.fixture
    def narrated(self):
        trace = make_trace(diagnosis="melanoma (in situ)")
        trace["narrative"] = explain.render_narrative(trace)
        return trace

    def test_a_rendered_narrative_validates(self, narrated):
        report = explain.validate_narrative(narrated, narrated["narrative"])
        assert report["passed"], report["failures"]

    def test_every_sentence_names_the_fields_it_used(self, narrated):
        for sentence in narrated["narrative"]["sentences"]:
            assert sentence["fields"], sentence["text"]

    def test_an_invented_clinical_observation_is_rejected(self, narrated):
        bad = copy.deepcopy(narrated["narrative"])
        bad["sentences"].append(dict(text="The lesion shows ulceration and a ragged border.",
                                     fields=["concepts"]))
        report = explain.validate_narrative(narrated, bad)
        assert not report["passed"]
        assert "narrative_matches_renderer" in report["failures"]

    def test_an_invented_probability_is_rejected(self, narrated):
        bad = copy.deepcopy(narrated["narrative"])
        bad["sentences"].append(dict(text="The probability of melanoma was 0.913.",
                                     fields=["prediction"]))
        report = explain.validate_narrative(narrated, bad)
        assert not report["passed"]
        assert "narrative_invents_no_numbers" in report["failures"]

    def test_an_invented_conclusion_is_rejected(self, narrated):
        bad = copy.deepcopy(narrative_of(narrated))
        bad["sentences"].append(dict(
            text="This lesion is benign and no further investigation is required.",
            fields=["prediction"],
        ))
        assert not explain.validate_narrative(narrated, bad)["passed"]

    def test_a_demoted_correction_cannot_be_presented_as_a_prediction(self, narrated):
        """The intervention result must stay inside the correction block."""
        bad = copy.deepcopy(narrated)
        bad["prediction"]["probability_of_melanoma"] = \
            bad["correction"]["probability_after_correction"]
        report = explain.check_trace_consistency(
            bad, make_head()[0], make_head()[1][:1], BANK, load_schema(),
            np.array([0, 1, 2]), 1,
        )
        assert not report["passed"]
        assert "probability_recomputes" in report["failures"]

    def test_the_narrative_carries_the_scope_note(self, narrated):
        assert "not a clinical recommendation" in narrated["narrative"]["scope_note"]

    def test_every_limitation_reaches_the_narrative(self, narrated):
        texts = [s["text"] for s in narrated["narrative"]["sentences"]]
        for limitation in narrated["limitations"]:
            assert limitation in texts

    def test_the_localization_refusal_reaches_the_narrative(self, narrated):
        texts = " ".join(s["text"] for s in narrated["narrative"]["sentences"])
        assert "No lesion level evidence is available" in texts
        assert "No attribute level evidence is available" in texts
        assert "lesion localization and attribute localization are different claims" in texts

    def test_rendering_is_deterministic(self, narrated):
        assert explain.render_narrative(narrated) == narrated["narrative"]

    def test_a_narrative_from_another_trace_is_rejected(self, narrated):
        other = make_trace(case=1, diagnosis="basal cell carcinoma")
        report = explain.validate_narrative(narrated, explain.render_narrative(other))
        assert not report["passed"]

    def test_attach_narrative_refuses_an_unvalidatable_narrative(self, monkeypatch, narrated):
        monkeypatch.setattr(explain, "render_narrative",
                            lambda t: {"renderer": "liar", "sentences": [], "scope_note": ""})
        with pytest.raises(ValueError, match="failed validation"):
            explain.attach_narrative([narrated])


def narrative_of(trace):
    return explain.render_narrative(trace)


class TestLocalizationRefusal:
    """A lesion mask would establish lesion localization only (Sec. 6.6)."""

    @pytest.fixture
    def trace(self):
        return make_trace()

    @pytest.mark.parametrize("level", ["lesion_level", "attribute_level"])
    def test_neither_level_is_available(self, trace, level):
        assert trace["localization"][level]["available"] is False
        assert trace["localization"][level]["evidence"] is None

    def test_the_two_levels_are_recorded_separately(self, trace):
        localization = trace["localization"]
        assert localization["lesion_level"] is not localization["attribute_level"]
        assert localization["lesion_level"]["reason"] != localization["attribute_level"]["reason"]

    def test_the_attribute_reason_states_a_mask_would_not_suffice(self, trace):
        assert "mask" in trace["localization"]["attribute_level"]["reason"]

    def test_claiming_lesion_localization_is_rejected(self, trace):
        trace["localization"]["lesion_level"]["available"] = True
        report = explain.check_trace_consistency(
            trace, make_head()[0], make_head()[1][:1], BANK, load_schema(),
            np.array([0, 1, 2]), 1,
        )
        assert not report["passed"]
        assert "localization_lesion_level_not_claimed" in report["failures"]

    def test_claiming_attribute_localization_is_rejected(self, trace):
        trace["localization"]["attribute_level"]["available"] = True
        report = explain.check_trace_consistency(
            trace, make_head()[0], make_head()[1][:1], BANK, load_schema(),
            np.array([0, 1, 2]), 1,
        )
        assert not report["passed"]
        assert "localization_attribute_level_not_claimed" in report["failures"]

    def test_fabricated_evidence_is_rejected(self, trace):
        trace["localization"]["attribute_level"]["evidence"] = "a stored saliency map"
        report = explain.check_trace_consistency(
            trace, make_head()[0], make_head()[1][:1], BANK, load_schema(),
            np.array([0, 1, 2]), 1,
        )
        assert not report["passed"]
        assert "localization_attribute_level_no_evidence" in report["failures"]

    def test_dropping_the_distinction_note_is_rejected(self, trace):
        del trace["localization"]["distinction_note"]
        report = explain.check_trace_consistency(
            trace, make_head()[0], make_head()[1][:1], BANK, load_schema(),
            np.array([0, 1, 2]), 1,
        )
        assert not report["passed"]
        assert "localization_levels_distinguished" in report["failures"]

    def test_the_stale_flat_schema_is_rejected(self, trace):
        """The pre-audit single ``available`` flag can no longer pass."""
        trace["localization"] = dict(
            available=False, evidence=None,
            reason="Derm7pt provides no lesion masks and no attribute-level region annotations.",
        )
        report = explain.check_trace_consistency(
            trace, make_head()[0], make_head()[1][:1], BANK, load_schema(),
            np.array([0, 1, 2]), 1,
        )
        assert not report["passed"]
        assert "localization_lesion_level_not_claimed" in report["failures"]


class TestAuditScope:
    """The audit must state what a pass rate does and does not establish."""

    @pytest.fixture
    def traces(self):
        head, p = make_head(seed=1, n=16)
        truth = np.random.default_rng(4).integers(0, 3, size=(16, 3))
        y = np.random.default_rng(5).integers(0, 2, 16)
        built = [make_trace(head, p, truth=truth[i], case=i, y=y[i]) if False else
                 explain.build_trace(i, 100 + i, head, p, BANK, load_schema(),
                                     int(y[i]), truth[i])
                 for i in range(16)]
        return explain.attach_narrative(built), head, p, truth, y

    def test_audit_reports_structure_and_narrative_separately(self, traces):
        built, head, p, truth, y = traces
        audit = explain.audit_traces(built, head, p, BANK, load_schema(), truth, y,
                                      sample_size=8, seed=0)
        assert audit["n_audited"] == 8
        assert 0.0 <= audit["pass_rate"] <= 1.0
        assert 0.0 <= audit["narrative"]["pass_rate"] <= 1.0
        assert audit["n_checks_per_trace"] > 0
        assert audit["narrative"]["n_checks_per_trace"] > 0

    def test_the_audit_states_its_own_limits(self, traces):
        built, head, p, truth, y = traces
        audit = explain.audit_traces(built, head, p, BANK, load_schema(), truth, y,
                                      sample_size=8, seed=0)
        assert "does not establish" in audit["scope"]
        assert "clinically correct" in audit["scope"]

    def test_one_doctored_trace_lowers_the_pass_rate(self, traces):
        built, head, p, truth, y = traces
        built[0]["concepts"][0]["confidence"] = 0.42
        audit = explain.audit_traces(built, head, p, BANK, load_schema(), truth, y,
                                      sample_size=16, seed=0)
        assert audit["n_passed"] < 16
        assert "concept_confidence_matches_distribution" in audit["failure_kinds"]