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

    def test_schema_coverage_is_total(self, records):
        """The schema-level figure is 1.0 because all seven seed records are accepted.

        This is a property of the schema, not of any bank -- which is exactly why it must
        not be used as a condition metric (audit F3). ``bank_coverage`` is the metric that
        describes a condition.
        """
        criteria = [r.guideline_source.criterion_id for r in records.values()]
        coverage = guideline_coverage(records, list(dict.fromkeys(criteria)))
        assert coverage["coverage"] == 1.0
        assert coverage["missing"] == []


class TestBankCoverage:
    """Audit F3: coverage must be computed per bank, not against the whole schema."""

    def test_coverage_is_bank_dependent(self, records):
        from concept_cbm.report import bank_coverage

        banks = {
            "C1": list(records),
            "C3": ["pigment_network", "dots_and_globules"],
        }
        coverage = bank_coverage(records, banks)
        assert coverage["C1"]["coverage"] == 1.0
        assert coverage["C3"]["coverage"] < 1.0
        assert coverage["C3"]["bank_size"] == 2
        assert coverage["C3"]["criteria_covered"] == 2

    def test_coverage_reports_what_is_missing(self, records):
        from concept_cbm.report import bank_coverage

        coverage = bank_coverage(records, {"C3": ["pigment_network", "dots_and_globules"]})
        assert set(coverage["C3"]["covered"]) == {"atypical_pigment_network",
                                                 "irregular_dots_and_globules"}
        assert len(coverage["C3"]["missing"]) == 5

    def test_an_empty_bank_covers_nothing(self, records):
        from concept_cbm.report import bank_coverage

        coverage = bank_coverage(records, {"C-empty": []})
        assert coverage["C-empty"]["coverage"] == 0.0
        assert coverage["C-empty"]["bank_size"] == 0

    def test_coverage_and_redundancy_keeps_the_schema_figure_labelled(self, records, meta):
        import numpy as np

        from concept_cbm.report import coverage_and_redundancy

        ids = list(records)
        levels = meta[[c + "_lvl" for c in ids]].to_numpy(int)
        payload = coverage_and_redundancy(
            records, levels, ids, {"C1": ids, "C3": ["pigment_network"]}
        )
        # The schema figure is retained but cannot be mistaken for a condition's coverage.
        assert payload["schema_coverage"]["coverage"] == 1.0
        assert "schema_coverage" in payload["coverage_note"]
        assert payload["coverage_by_bank"]["C3"]["coverage"] < 1.0
        assert any("bank_size" in caveat for caveat in payload["caveats"])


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
        """R3 needs a *pair*: one concept cannot be a duplicate of nothing."""
        pruned = apply_pruning_rules({
            "a": self._inputs(max_correlation=0.95, max_correlation_with="b"),
            "b": self._inputs(max_correlation=0.95, max_correlation_with="a"),
        })
        assert len(pruned) == 1
        assert next(iter(pruned.values())).startswith("R3_duplicate_definition")

    def test_r3_ignores_a_concept_with_no_partner(self):
        pruned = apply_pruning_rules({"a": self._inputs(max_correlation=0.95)})
        assert "a" not in pruned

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


class TestEditLogFidelity:
    """Audit F4: the edit log must record only what actually happened.

    `concepts/historical/edits_v1.jsonl` is the sole evidence for Contribution 2 (auditable agent
    editing). A row saying `action: revise` told a reader the concept's content was revised. In
    the committed baseline run, two such rows were emitted with no LLM call and no content
    change, so `revise` was removed from the declared actions.

    It is now declared again, because `agent.edit_bank` gives the model a real revision path:
    a `revise` returns replacement definition text which is applied to the record and logged
    with its before/after pair. The guard against the original failure is no longer the absence
    of the action but a check that a `revise` row changed something. Both the before and the
    after of that check are asserted below.
    """

    def test_revise_is_declared_again_because_a_real_revision_path_exists(self):
        assert "revise" in agent.ACTIONS
        assert all(action in agent.ACTIONS
                   for action in ("propose", "accept", "revise", "reject", "prune"))

    def test_a_revise_row_whose_content_did_not_change_is_refused(self, records):
        """The original F4 failure, now caught at write time rather than prevented by omission."""
        log = agent.AuditLogV2(rows=[])
        call = agent.CallRecord.build(
            condition="C3", stage="edit", draw_index=0, backend="ollama", model_id="m",
            prompt="P", config={"temperature": 0.0}, input_bank_version="seed:1",
            response="{}", validation_status="ok", validation_error=None)
        with pytest.raises(ValueError, match="real change"):
            log.add(**{field: None for field in agent.EDIT_LOG_FIELDS_V2} | {
                "timestamp": "t", "condition": "C3", "decision_id": "d", "action": "revise",
                "decided_by": "agent", "concept_id": "pigment_network",
                "concept_name": "Pigment network", "before": "same", "after": "same",
                "reason": "the model said revise", "criterion_id": "c", "source_section": "s",
                "input_bank_version": "seed:1", "output_bank_version": "C3:x",
                "model_id": "m", "model_version": "v", "prompt_hash": "p", "config_hash": "c",
                "seed": None, "proposal_call_id": call.call_id, "is_research_artifact": True,
            })

    def test_the_v1_log_is_preserved_unchanged_as_the_evidence_for_f4(self, project_root):
        """F4 is a finding about a committed artifact. Overwriting it would erase the finding."""
        path = project_root / "concepts" / "historical" / "edits_v1.jsonl"
        assert path.exists()
        rows = [json.loads(line) for line in path.read_text().strip().splitlines()]
        assert rows and all(r["action"] in agent.ACTIONS for r in rows)

    def test_a_flagged_but_retained_concept_is_logged_as_flag(self, records):
        result = agent.CurationResult(
            proposed=["pigment_network"], kept=["pigment_network"], pruned={},
            bank_version="v1", model_version="m", backend="ollama", source="ollama",
            propose_status="ok", review_status="ok", rejection_reasons={},
            flagged={"pigment_network": "looks redundant with dots_and_globules"},
            guideline_used=True,
        )
        log = agent.build_edit_log(result, records, agent.load_guideline()[1])
        actions = [row["action"] for row in log.rows]
        assert "flag" in actions
        assert "revise" not in actions

    def test_flag_reason_states_the_stage_that_raised_it(self, records):
        result = agent.CurationResult(
            proposed=["pigment_network"], kept=["pigment_network"], pruned={},
            bank_version="v1", model_version="m", backend="ollama", source="ollama",
            propose_status="ok", review_status="ok", rejection_reasons={},
            flagged={"pigment_network": "looks redundant"}, guideline_used=True,
        )
        log = agent.build_edit_log(result, records, agent.load_guideline()[1])
        flag_rows = [r for r in log.rows if r["action"] == "flag"]
        assert len(flag_rows) == 1
        assert "stage 4" in flag_rows[0]["reason"]
        assert "looks redundant" in flag_rows[0]["reason"]

    def test_every_emitted_action_is_declared(self, records):
        """No row may carry an action outside ACTIONS, whatever the code path."""
        result = agent.CurationResult(
            proposed=["pigment_network", "streaks"],
            kept=["pigment_network"], pruned={"streaks": "R2_no_validation_contribution: ..."},
            bank_version="v1", model_version="m", backend="ollama", source="ollama",
            propose_status="ok", review_status="ok", rejection_reasons={"pigmentation": "no"},
            flagged={"pigment_network": "redundant"}, guideline_used=True,
        )
        log = agent.build_edit_log(result, records, agent.load_guideline()[1])
        assert {row["action"] for row in log.rows} <= set(agent.ACTIONS)
        assert "prune" in {row["action"] for row in log.rows}

    def test_pruned_concepts_are_not_also_logged_as_flag(self, records):
        """A pruned concept was removed by a rule, not merely flagged."""
        result = agent.CurationResult(
            proposed=["pigment_network"], kept=[], pruned={"pigment_network": "R1: ..."},
            bank_version="v1", model_version="m", backend="ollama", source="ollama",
            propose_status="ok", review_status="ok", rejection_reasons={},
            flagged={"pigment_network": "low variance"}, guideline_used=True,
        )
        log = agent.build_edit_log(result, records, agent.load_guideline()[1])
        concept_rows = [r for r in log.rows if r["concept_id"] == "pigment_network"]
        assert {r["action"] for r in concept_rows} == {"propose", "prune"}


class TestR3PrunesOneOfEachPair:
    """Audit F7: R3 pruned BOTH members of a duplicate pair.

    Correlation is symmetric, so if a and c are near-duplicates both satisfy
    max_correlation >= 0.90 and both were pruned -- deleting the whole pair instead of the
    redundancy. Reproduced from the audit: correlation(a,c) = 1.000 gave pruned == ['a','c'].
    """

    @staticmethod
    def _inputs(**overrides):
        base = {"modal_share": 0.30, "validation_accuracy_gain": 0.10, "max_correlation": 0.20}
        base.update(overrides)
        return base

    def test_a_duplicate_pair_yields_exactly_one_prune(self):
        pruned = apply_pruning_rules({
            "pigment_network": self._inputs(max_correlation=1.0, max_correlation_with="dots_and_globules"),
            "dots_and_globules": self._inputs(max_correlation=1.0, max_correlation_with="pigment_network"),
        })
        assert len(pruned) == 1, "a duplicate pair must yield one prune, not two"

    def test_the_survivor_is_the_earlier_schema_concept(self):
        pruned = apply_pruning_rules({
            "pigment_network": self._inputs(max_correlation=1.0, max_correlation_with="dots_and_globules"),
            "dots_and_globules": self._inputs(max_correlation=1.0, max_correlation_with="pigment_network"),
        })
        assert "pigment_network" not in pruned
        assert "dots_and_globules" in pruned

    def test_two_disjoint_pairs_yield_two_prunes(self):
        pruned = apply_pruning_rules({
            "pigment_network": self._inputs(max_correlation=1.0, max_correlation_with="dots_and_globules"),
            "dots_and_globules": self._inputs(max_correlation=1.0, max_correlation_with="pigment_network"),
            "streaks": self._inputs(max_correlation=0.95, max_correlation_with="pigmentation"),
            "pigmentation": self._inputs(max_correlation=0.95, max_correlation_with="streaks"),
        })
        assert set(pruned) == {"dots_and_globules", "pigmentation"}

    def test_below_threshold_nothing_is_pruned(self):
        pruned = apply_pruning_rules({
            "pigment_network": self._inputs(max_correlation=0.5, max_correlation_with="dots_and_globules"),
            "dots_and_globules": self._inputs(max_correlation=0.5, max_correlation_with="pigment_network"),
        })
        assert pruned == {}

    def test_a_concept_already_pruned_by_r2_is_not_resurrected_as_a_survivor(self):
        """R3 resolves a pair only if both members are still alive."""
        pruned = apply_pruning_rules({
            "pigment_network": self._inputs(validation_accuracy_gain=-0.5,
                                            max_correlation=1.0,
                                            max_correlation_with="dots_and_globules"),
            "dots_and_globules": self._inputs(max_correlation=1.0,
                                              max_correlation_with="pigment_network"),
        })
        assert "pigment_network" in pruned and "R2_no_validation_contribution" in pruned["pigment_network"]
        assert "dots_and_globules" not in pruned

    def test_real_duplicate_levels_prune_only_one_member(self):
        """End-to-end through compute_pruning_inputs, as the audit reproduced it."""
        levels = np.random.default_rng(0).integers(0, 3, size=(200, 3))
        levels[:, 2] = levels[:, 0]
        inputs = agent.compute_pruning_inputs(levels, levels, ["a", "b", "c"],
                                              validation_accuracy_gain={"a": .5, "b": .5, "c": .5})
        pruned = apply_pruning_rules(inputs, {
            "R1_near_zero_variance": .02, "R2_no_validation_contribution": .01,
            "R3_duplicate_definition": .90,
        })
        assert len(pruned) == 1
        assert "R3_duplicate_definition" in next(iter(pruned.values()))
