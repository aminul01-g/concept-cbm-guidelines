"""Concept schema validity and the agent's constrained workflow (Sec. 6.2, 6.4, App. B)."""

from __future__ import annotations

import json

import numpy as np
import pytest

from concept_cbm import agent
from concept_cbm.agent import (
    EDIT_LOG_FIELDS,
    EditLog,
    apply_pruning_rules,
    audit_sample,
    parse_proposal,
    parse_review,
    validate_candidates,
)
from concept_cbm.schema import concept_ids, guideline_coverage, load_schema_file, validate_schema, write_schema


class TestSchema:
    def test_every_record_is_valid(self, records):
        validate_schema(records)

    def test_all_ten_fields_present(self, records):
        required = {
            "concept_id", "name", "definition", "allowed_values", "guideline_source",
            "visual_evidence", "annotation_source", "evaluation_method", "status", "decision_record",
        }
        for record in records.values():
            payload = record.to_dict()
            assert required <= set(payload), f"{record.concept_id} missing {required - set(payload)}"

    def test_every_concept_maps_to_a_criterion(self, records):
        for record in records.values():
            assert record.guideline_source.criterion_id
            assert record.guideline_source.source_section

    def test_criteria_are_unique(self, records):
        criteria = [r.guideline_source.criterion_id for r in records.values()]
        assert len(criteria) == len(set(criteria))

    def test_all_concepts_are_annotated(self, records):
        for record in records.values():
            assert record.is_annotated

    def test_unannotated_concept_may_not_claim_supervised_accuracy(self, records):
        """Sec. 6.2: no concept without labels may enter concept-accuracy calculations."""
        record = records["pigment_network"]
        record.annotation_source = None
        record.evaluation_method = "per-concept accuracy against the annotated level"
        with pytest.raises(ValueError, match="unannotated concepts"):
            record.validate()
        record.annotation_source = "restored"
        record.evaluation_method = "per-concept accuracy and macro F1 against the annotated level"

    def test_empty_required_field_rejected(self, records):
        record = records["streaks"]
        record.visual_evidence = ""
        with pytest.raises(ValueError, match="empty required field"):
            record.validate()
        record.visual_evidence = "Radial linear structures at the lesion edge."

    def test_score_weights_match_checklist(self, records):
        """Argenziano et al. (1998): 2 points major, 1 point minor. Citation UNVERIFIED."""
        major = {"pigment_network", "blue_whitish_veil", "vascular_structures"}
        for cid, record in records.items():
            assert record.score_weight == (2 if cid in major else 1)

    def test_roundtrip_through_disk(self, records, tmp_path):
        path = write_schema(records, tmp_path)
        reloaded = load_schema_file(path)
        assert set(reloaded) == set(records)
        for cid, record in records.items():
            assert reloaded[cid].guideline_source.criterion_id == record.guideline_source.criterion_id
            assert reloaded[cid].allowed_values == record.allowed_values

    def test_coverage(self, records):
        criteria = [r.guideline_source.criterion_id for r in records.values()]
        coverage = guideline_coverage(records, list(dict.fromkeys(criteria)))
        assert coverage["coverage"] == 1.0
        assert coverage["missing"] == []


class TestProposeParsing:
    """Sec. 6.4 Step 3 requires strict schema validation of candidate generation."""

    def test_valid_partition_accepted(self):
        raw = '{"select":["a","b"],"reject":[{"name":"c","reason":"x"}]}'
        assert parse_proposal(raw, ["a", "b", "c"]) == (["a", "b"], {"c": "x"}, "ok")

    def test_json_decode_error(self):
        assert parse_proposal("not json", ["a"])[2] == "json_decode_error"

    def test_fenced_json_accepted(self):
        assert parse_proposal('```json\n{"select":["a"],"reject":[]}\n```', ["a"])[2] == "ok"

    def test_overlap_is_rejected(self):
        raw = '{"select":["a"],"reject":[{"name":"a","reason":"x"}]}'
        assert parse_proposal(raw, ["a"])[2] == "duplicates"

    def test_missing_name_is_rejected(self):
        assert parse_proposal('{"select":["a"],"reject":[]}', ["a", "b"])[2] == "not_a_partition"

    def test_invented_concept_is_rejected(self):
        raw = '{"select":["a","z"],"reject":[]}'
        assert parse_proposal(raw, ["a", "b"])[2] == "not_a_partition"

    def test_bad_structure_rejected(self):
        assert parse_proposal('{"select":"a","reject":[]}', ["a"])[2] == "bad_structure"


class TestReviewParsing:
    """Stage 4 is an annotation, not a partition: overlap carries real meaning."""

    def test_keep_and_flag_overlap_is_valid(self):
        raw = '{"keep":["a","b","c"],"flag":[{"name":"b","reason":"redundant"}]}'
        keep, flagged, status = parse_review(raw, ["a", "b", "c"])
        assert status == "ok"
        assert keep == ["a", "b", "c"]
        assert flagged == {"b": "redundant"}

    def test_duplicate_within_keep_rejected(self):
        assert parse_review('{"keep":["a","a"],"flag":[]}', ["a"])[2] == "duplicates"

    def test_unknown_concept_rejected(self):
        assert parse_review('{"keep":["z"],"flag":[]}', ["a"])[2] == "unknown_concept"

    def test_flagged_outside_proposal_rejected(self):
        raw = '{"keep":["a"],"flag":[{"name":"b","reason":"x"}]}'
        assert parse_review(raw, ["a"])[2] == "unknown_concept"


class TestSchemaValidationStage:
    def test_unknown_concepts_rejected(self, records):
        accepted, rejected = validate_candidates(["pigment_network", "not_a_concept"], records)
        assert accepted == ["pigment_network"]
        assert rejected == ["not_a_concept"]


class TestPruningRules:
    def _inputs(self, **overrides):
        base = {
            "modal_share": 0.30,
            "validation_accuracy_gain": 0.10,
            "max_correlation": 0.20,
        }
        base.update(overrides)
        return base

    def test_nothing_pruned_when_all_signals_are_healthy(self):
        assert apply_pruning_rules({"a": self._inputs()}) == {}

    def test_r1_fires_on_near_zero_variance(self):
        pruned = apply_pruning_rules({"a": self._inputs(modal_share=0.995)})
        assert "a" in pruned and "R1_near_zero_variance" in pruned["a"]

    def test_r2_fires_on_no_validation_contribution(self):
        pruned = apply_pruning_rules({"a": self._inputs(validation_accuracy_gain=0.001)})
        assert "a" in pruned and "R2_no_validation_contribution" in pruned["a"]

    def test_r3_fires_on_duplicate_definition(self):
        pruned = apply_pruning_rules({"a": self._inputs(max_correlation=0.95)})
        assert "a" in pruned and "R3_duplicate_definition" in pruned["a"]

    def test_every_pruned_concept_names_its_rule(self):
        pruned = apply_pruning_rules({"a": self._inputs(modal_share=0.999)})
        for reason in pruned.values():
            assert reason.split(":")[0] in {"R1_near_zero_variance",
                                           "R2_no_validation_contribution",
                                           "R3_duplicate_definition"}

    def test_rules_are_predeclared_constants(self):
        assert set(agent.PRUNING_RULES) == {
            "R1_near_zero_variance", "R2_no_validation_contribution", "R3_duplicate_definition"
        }


class TestEditLog:
    def test_row_requires_every_schema_field(self):
        log = EditLog(rows=[])
        with pytest.raises(ValueError, match="missing"):
            log.add(timestamp="t", action="prune", concept_id="a")

    def test_row_rejects_fields_outside_the_schema(self):
        log = EditLog(rows=[])
        row = {field: "v" for field in EDIT_LOG_FIELDS}
        row["secret"] = "do not store credentials"
        with pytest.raises(ValueError, match="outside the schema"):
            log.add(**row)

    def test_row_is_written_in_schema_order(self, records):
        result = agent.CurationResult(
            proposed=["pigment_network"], kept=["pigment_network"], pruned={},
            bank_version="v1", model_version="m", backend="ollama", source="ollama",
            propose_status="ok", review_status="ok", rejection_reasons={}, flagged={},
            guideline_used=True,
        )
        guideline_path = agent.load_guideline()[1]
        log = agent.build_edit_log(result, records, guideline_path)
        for line in log.to_jsonl().strip().splitlines():
            assert list(json.loads(line)) == list(EDIT_LOG_FIELDS)

    def test_no_credentials_in_schema(self):
        joined = " ".join(EDIT_LOG_FIELDS).lower()
        for banned in ("key", "token", "secret", "password", "credential"):
            assert banned not in joined


class TestHumanAudit:
    def test_absent_reviewer_is_recorded_explicitly(self):
        result = agent.audit_sample({}, sample_size=20, reviewer=None)
        assert result["available"] is False
        assert result["status"] == "not_performed"
        assert "not clinical validation" in result["limitation"]
