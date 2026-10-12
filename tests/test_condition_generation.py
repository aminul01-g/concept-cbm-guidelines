"""Condition procedures, schema validity, decision transitions and bank provenance.

No live model is used. ``_scripted_backend`` replaces the network call with a queue of canned
responses, so the tests pin down what the pipeline does with a model's output -- including when
that output is malformed -- without depending on a backend being available or deterministic.
The nondeterminism the real backend shows is characterised separately, in
``test_agent_provenance.py`` and in ``reports/bank_generation_v2.json``.
"""

from __future__ import annotations

import json

import pytest

from concept_cbm import agent as agentmod
from concept_cbm import conditions as condmod
from concept_cbm import provenance as provmod
from concept_cbm.schema import concept_ids, load_schema

IDS = list(load_schema())
GUIDELINE = "Seven-point checklist.\n- Atypical pigment network\n- Blue-whitish veil\n"


# --------------------------------------------------------------------------- backend stub


class _scripted_backend:
    """Serve canned responses in order; repeat the last one forever."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.prompts: list[str] = []
        self.calls = 0

    def __call__(self, _backend: str, prompt: str, _model: str | None = None) -> str:
        self.prompts.append(prompt)
        index = min(self.calls, len(self.responses) - 1)
        self.calls += 1
        return self.responses[index]


@pytest.fixture
def scripted(monkeypatch):
    def install(responses):
        backend = _scripted_backend(responses)
        monkeypatch.setattr(agentmod, "call_backend", backend)
        monkeypatch.setattr(agentmod, "backend_model_identity",
                            lambda b, m: {"model_id": m, "model_version": "test",
                                          "model_digest": "deadbeef"})
        monkeypatch.setattr(agentmod, "ollama_ready", lambda m, url=None: True)
        return backend
    return install


def _edit_response(**overrides) -> str:
    decisions = []
    for cid in IDS:
        entry = {"id": cid, "action": "accept", "reason": "fine"}
        entry.update(overrides.get(cid, {}))
        decisions.append(entry)
    return json.dumps({"decisions": decisions})


def _author_response(*names: str) -> str:
    return json.dumps({"concepts": [
        {"name": name, "description": f"d {name}", "levels": ["absent", "present"],
         "rationale": f"r {name}"} for name in names
    ]})


def _neutral_pruning(records) -> dict:
    return {cid: {"modal_share": 0.30, "validation_accuracy_gain": 0.50,
                  "max_correlation": 0.10, "max_correlation_with": None}
            for cid in concept_ids(records)}


# --------------------------------------------------------------------------- schemas


class TestAuthoringSchema:
    def test_a_valid_bank_parses(self):
        concepts, _, status = agentmod.parse_authoring(
            _author_response("asymmetry", "border irregularity", "surface ulceration"))
        assert status == "ok" and len(concepts) == 3

    @pytest.mark.parametrize("raw,expected", [
        ("not json", "json_decode_error"),
        ('{"concepts": "x"}', "bad_structure"),
        ('{"concepts": []}', "bad_structure"),
        ('{"concepts": [{"description": "no name"}]}', "missing_name"),
        ('{"concepts": [{"name": ""}]}', "missing_name"),
        ('{"concepts": [{"name": "a"}, {"name": "a"}]}', "duplicates"),
        ('{"concepts": [{"name": "a"}, {"name": "b"}]}', "count_out_of_range"),
    ])
    def test_malformed_output_is_rejected_not_repaired(self, raw, expected):
        assert agentmod.parse_authoring(raw, (3, 9))[2] == expected

    def test_the_count_constraint_cannot_be_evaded_by_duplication(self):
        raw = json.dumps({"concepts": [{"name": "a"}, {"name": "A."}, {"name": "a"}]})
        assert agentmod.parse_authoring(raw, (3, 9))[2] == "duplicates"

    def test_the_prompt_carries_no_guideline_vocabulary(self, records):
        """C2's whole evidential value rests on the prompt not leaking the guideline."""
        prompt = agentmod.build_author_prompt().lower()
        for term in ("checklist", "criterion", "criteria", "score", "seven-point",
                     "pigment network", "streaks", "globules", "veil", "vascular",
                     "regression", "guideline"):
            assert term not in prompt, f"the unconstrained prompt leaks {term!r}"

    def test_the_prompt_names_no_schema_concept(self, records):
        prompt = agentmod.build_author_prompt().lower()
        for cid in concept_ids(records):
            assert cid.replace("_", " ") not in prompt
            assert records[cid].name.lower() not in prompt

    def test_the_guideline_conditioned_prompt_does_carry_the_guideline(self):
        prompt = agentmod.build_author_prompt(guideline=GUIDELINE)
        assert "blue-whitish veil" in prompt.lower()


class TestEditSchema:
    def test_a_valid_partition_parses(self):
        edits, _, status = agentmod.parse_edits(_edit_response(), IDS)
        assert status == "ok" and len(edits) == len(IDS)

    @pytest.mark.parametrize("mutate,expected", [
        (lambda d: {"decisions": d["decisions"][:-1]}, "not_a_partition"),
        (lambda d: {**d, "decisions": d["decisions"] + [d["decisions"][0]]}, "duplicates"),
        (lambda d: {**d, "decisions": [{**x, "id": "invented"} if x["id"] == IDS[0] else x
                                       for x in d["decisions"]]}, "not_a_partition"),
        (lambda d: {**d, "decisions": [{**x, "action": "delete"} for x in d["decisions"]]},
         "bad_action"),
        (lambda d: {"decisions": [{"id": IDS[0], "action": "revise", "reason": "vague"}]},
         "not_a_partition"),
        (lambda d: {**d, "decisions": [({**x, "action": "revise", "definition": ""}
                                       if x["id"] == IDS[0] else x)
                                      for x in d["decisions"]]}, "missing_definition"),
    ])
    def test_malformed_edits_are_rejected(self, mutate, expected):
        payload = json.loads(_edit_response())
        assert agentmod.parse_edits(json.dumps(mutate(payload)), IDS)[2] == expected

    def test_a_revise_must_carry_replacement_text(self):
        edits, _, status = agentmod.parse_edits(
            _edit_response(**{IDS[0]: {"action": "revise", "reason": "vague",
                                       "definition": "A sharper definition."}}), IDS)
        assert status == "ok"
        assert edits[0]["action"] == "revise" and edits[0]["definition"]

    def test_the_unguided_prompt_never_asks_for_guideline_coverage(self):
        prompt = agentmod.build_edit_prompt(load_schema(), IDS, guideline=None)
        assert "No clinical guideline is supplied" in prompt
        assert "guideline coverage" not in prompt.lower()


class TestEditedBankValidation:
    def test_a_schema_failure_removes_the_concept(self, records):
        """A record that no longer satisfies the schema cannot enter the bank."""
        import dataclasses

        tampered = dict(records)
        tampered[IDS[0]] = dataclasses.replace(records[IDS[0]], visual_evidence="")
        edits = [{"id": cid, "action": "accept", "reason": "r", "definition": ""} for cid in IDS]
        out = agentmod.validate_edited_bank(tampered, IDS, edits)
        assert out.bank == IDS[1:]
        assert "schema_validation_failed" in out.invalid[IDS[0]]

    def test_a_duplicate_definition_is_caught(self, records):
        """Two concepts revised to the same wording are a redundancy the schema cannot see."""
        edits = [{"id": cid, "action": "accept", "reason": "r", "definition": ""} for cid in IDS]
        edits[0].update(action="revise", definition="Shared wording.")
        edits[1].update(action="revise", definition="Shared wording.")
        out = agentmod.validate_edited_bank(records, IDS, edits)
        assert len(out.bank) == len(IDS) - 1
        assert "duplicate_definition_check_failed" in " ".join(out.invalid.values())

    def test_an_unverified_criterion_is_caught(self, records):
        import dataclasses

        tampered = dict(records)
        tampered[IDS[0]] = dataclasses.replace(
            records[IDS[0]],
            guideline_source=dataclasses.replace(records[IDS[0]].guideline_source, verified=False),
        )
        edits = [{"id": cid, "action": "accept", "reason": "r", "definition": ""} for cid in IDS]
        out = agentmod.validate_edited_bank(tampered, IDS, edits)
        assert "source_reference_check_failed" in out.invalid[IDS[0]]

    def test_a_reject_removes_the_concept(self, records):
        edits = [{"id": cid, "action": "accept", "reason": "r", "definition": ""} for cid in IDS]
        edits[2]["action"] = "reject"
        assert agentmod.validate_edited_bank(records, IDS, edits).bank == [i for i in IDS if i != IDS[2]]

    def test_a_revision_that_changes_nothing_is_not_recorded_as_a_revision(self, records):
        """Audit F4 recurring through a new door: a `revise` row must mean a change."""
        same_text = records[IDS[0]].definition
        edits = [{"id": cid, "action": "accept", "reason": "r", "definition": ""} for cid in IDS]
        edits[0].update(action="revise", definition=same_text)
        out = agentmod.validate_edited_bank(records, IDS, edits)
        assert out.no_op_revisions == {IDS[0]: same_text}
        assert out.revisions == {}
        assert out.actions[IDS[0]] == "accept"
        assert IDS[0] in out.bank

    def test_a_no_op_revision_is_still_logged_as_a_proposal(self, records, scripted):
        same_text = records[IDS[0]].definition
        scripted([_edit_response(**{IDS[0]: {"action": "revise", "reason": "vague",
                                            "definition": same_text}})])
        gen = condmod.generate([_spec(draws=1)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert not [d for d in gen.decisions if d.action == "revise"]
        proposals = [d for d in gen.decisions
                     if d.action == "propose" and d.concept_id == IDS[0]]
        assert proposals and "identical" in proposals[0].reason


# --------------------------------------------------------------------------- matching


class TestAnnotationProjection:
    def test_a_guideline_term_is_matched(self, records):
        matches = agentmod.match_authored_to_annotations(
            [{"name": "atypical pigment network"}], records)
        assert matches[0]["matched_concept_id"] == "pigment_network"

    def test_an_invented_concept_is_left_unmatched(self, records):
        matches = agentmod.match_authored_to_annotations(
            [{"name": "ulceration of the lesion surface"}], records)
        assert matches[0]["matched_concept_id"] is None
        assert matches[0]["match_method"] == "unmatched"

    def test_an_unmatched_concept_is_never_force_matched(self, records):
        """Loosening the matcher until everything matches would be inserting concepts by hand."""
        matches = agentmod.match_authored_to_annotations(
            [{"name": "surface ulceration"}, {"name": "scales and crusts"},
             {"name": "polymorphic vessels on magnification"}], records)
        assert [m["matched_concept_id"] for m in matches] == [None, None, None]

    def test_a_concept_is_claimed_at_most_once(self, records):
        matches = agentmod.match_authored_to_annotations(
            [{"name": "blue white veil"}, {"name": "veil"}], records)
        claimed = [m["matched_concept_id"] for m in matches if m["matched_concept_id"]]
        assert claimed == ["blue_whitish_veil"]

    def test_the_matcher_is_deterministic(self, records):
        rows = [{"name": "asymmetry"}, {"name": "irregular dots and globules"},
                {"name": "regression"}]
        first = agentmod.match_authored_to_annotations(rows, records)
        second = agentmod.match_authored_to_annotations(rows, records)
        assert first == second

    def test_every_matched_row_carries_its_criterion_reference(self, records):
        matches = agentmod.match_authored_to_annotations([{"name": "streaks"}], records)
        assert matches[0]["criterion_id"] and matches[0]["source_section"]


# --------------------------------------------------------------------------- log schema


class TestAuditLogV2:
    def _row(self, **overrides):
        from concept_cbm.provenance import CallRecord

        call = CallRecord.build(
            condition="C3", stage="edit", draw_index=0, backend="ollama", model_id="m",
            prompt="P", config={"temperature": 0.0}, input_bank_version="seed:1",
            response="{}", validation_status="ok", validation_error=None)
        row = dict(
            timestamp="2026-10-11T00:00:00+00:00", condition="C3", decision_id="d1",
            action="accept", decided_by="agent", concept_id=IDS[0], concept_name="X",
            before=None, after="def", reason="r", criterion_id="c", source_section="s",
            rule_id=None, input_bank_version="seed:1", output_bank_version="C3:abc",
            model_id="m", model_version="v", prompt_hash="p", config_hash="c", seed=None,
            proposal_call_id=call.call_id, is_research_artifact=True,
        )
        row.update(overrides)
        return row

    def test_every_declared_field_is_present(self):
        assert set(self._row()) == set(agentmod.EDIT_LOG_FIELDS_V2)

    def test_all_five_required_actions_are_declared(self):
        for action in ("propose", "accept", "revise", "reject", "prune"):
            assert action in agentmod.ACTIONS_V2

    def test_a_field_outside_the_schema_is_refused(self):
        log = agentmod.AuditLogV2(rows=[])
        with pytest.raises(ValueError, match="outside the schema"):
            log.add(**{**self._row(), "api_key": "leak"})

    def test_an_agent_row_without_a_call_reference_is_refused(self):
        log = agentmod.AuditLogV2(rows=[])
        with pytest.raises(ValueError, match="name the call"):
            log.add(**self._row(proposal_call_id=None))

    def test_a_human_row_without_a_reviewer_is_refused(self):
        log = agentmod.AuditLogV2(rows=[])
        with pytest.raises(ValueError, match="reviewer"):
            log.add(**self._row(decided_by="human", action="accept",
                                proposal_call_id=None, reason="looks good"))

    def test_a_revise_that_changes_nothing_is_refused(self):
        log = agentmod.AuditLogV2(rows=[])
        with pytest.raises(ValueError, match="real change"):
            log.add(**self._row(action="revise", before="same", after="same"))

    def test_an_unknown_authority_is_refused(self):
        log = agentmod.AuditLogV2(rows=[])
        with pytest.raises(ValueError, match="agent/rule/human"):
            log.add(**self._row(decided_by="the_model_thinks"))

    def test_a_secret_in_a_reason_is_redacted_on_write(self):
        log = agentmod.AuditLogV2(rows=[])
        log.add(**self._row(reason="tried key hf_abcdefgh12345678 and failed"))
        assert "hf_abcdefgh12345678" not in log.to_jsonl()

    def test_rows_are_jsonl_with_schema_order(self):
        log = agentmod.AuditLogV2(rows=[])
        log.add(**self._row())
        log.add(**self._row(decision_id="d2"))
        lines = log.to_jsonl().strip().splitlines()
        assert len(lines) == 2
        assert list(json.loads(lines[0])) == list(agentmod.EDIT_LOG_FIELDS_V2)


# --------------------------------------------------------------------------- conditions


def _spec(**overrides) -> condmod.ConditionSpec:
    payload = dict(
        condition_id="C3", version="2.0.0", label="l", generation_mode="edit",
        guideline_supplied=True, seed_bank="all_annotated", prune=True, arm_group="G",
        draws=3, backend="ollama", model_id="local/qwen2.5:3b", temperature=0.0, seed=None,
        attempts=1, target_range=(3, 9), procedure="p",
    )
    payload.update(overrides)
    return condmod.ConditionSpec(**payload)


class TestConditionSpec:
    def test_c3_and_c4_differ_on_pruning_alone(self):
        """The pruning contrast must be single-factor or it measures two things."""
        result = condmod.contrast(_spec(condition_id="C3"), _spec(condition_id="C4", prune=False))
        assert result["differing_factors"] == ["prune"]
        assert result["single_factor"] is True
        assert result["isolates"] == "prune"

    def test_c3_and_c2_differ_on_two_factors(self):
        """The headline contrast is NOT single-factor, and must be reported as such."""
        result = condmod.contrast(
            _spec(condition_id="C3"),
            _spec(condition_id="C2", generation_mode="author", guideline_supplied=False,
                  seed_bank="none"),
        )
        assert set(result["differing_factors"]) == {"guideline_supplied", "seed_bank",
                                                    "generation_mode"}
        assert result["single_factor"] is False
        assert result["isolates"] is None

    def test_the_attribution_arms_isolate_the_guideline(self):
        assert condmod.contrast(
            _spec(condition_id="X1", guideline_supplied=False),
            _spec(condition_id="C3"))["differing_factors"] == ["guideline_supplied"]
        assert condmod.contrast(
            _spec(condition_id="X2", generation_mode="author", guideline_supplied=True,
                  seed_bank="none"),
            _spec(condition_id="C2", generation_mode="author", guideline_supplied=False,
                  seed_bank="none"))["differing_factors"] == ["guideline_supplied"]

    def test_conditions_with_identical_factors_are_behaviourally_identical(self):
        """Two conditions that set every factor the same are interchangeable, whatever they
        are called. Only the factor settings, not the label, define the procedure."""
        result = condmod.contrast(_spec(condition_id="C3"), _spec(condition_id="ZZZ"))
        assert result["differing_factors"] == []
        assert result["single_factor"] is False

    def test_a_different_pruning_setting_changes_the_hash(self):
        assert _spec().config_sha256 != _spec(prune=False).config_sha256

    def test_a_fixed_condition_may_not_be_pruned(self):
        with pytest.raises(ValueError, match="pruning it"):
            _spec(generation_mode="fixed", prune=True, draws=1)

    def test_a_fixed_condition_may_not_claim_agent_inputs(self):
        with pytest.raises(ValueError, match="no inputs"):
            _spec(generation_mode="fixed", prune=False, draws=1, seed_bank="all_annotated")

    def test_round_trips_through_json(self):
        spec = _spec()
        assert condmod.ConditionSpec.from_dict(spec.as_dict()).config_sha256 == spec.config_sha256

    def test_the_agent_input_description_follows_the_declared_factors(self, records):
        unguided = _spec(generation_mode="author", guideline_supplied=False, seed_bank="none")
        assert unguided.agent_inputs(None)["guideline_text_shown"] is False
        assert unguided.agent_inputs(None)["candidate_list_shown"] is False
        assert unguided.agent_inputs(None)["criteria_names_shown"] is False
        guided = _spec()
        assert guided.agent_inputs(GUIDELINE)["guideline_text_shown"] is True
        assert guided.agent_inputs(GUIDELINE)["candidate_list_shown"] is True


# --------------------------------------------------------------------------- generation


class TestGeneration:
    def test_a_fixed_condition_records_no_agent_calls(self, records):
        spec = _spec(condition_id="C1", generation_mode="fixed", prune=False, draws=1,
                     seed_bank="none", guideline_supplied=False, backend="none", model_id="none",
                     attempts=0, target_range=(0, 0))
        gen = condmod.generate([spec], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))[ "C1"]
        assert gen.bank == tuple(IDS)
        assert gen.calls == []
        assert all(d.decided_by == "human" for d in gen.decisions)
        assert all("reviewer" in d.reason for d in gen.decisions)

    def test_the_edit_arm_records_a_call_per_decision_row_that_cites_it(self, records, scripted):
        scripted([_edit_response()])
        spec = _spec(draws=1)
        gen = condmod.generate([spec], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert gen.calls, "no call was recorded"
        agent_rows = [d for d in gen.decisions if d.decided_by == "agent"]
        assert agent_rows
        call_ids = {c.call_id for c in gen.calls}
        assert all(d.proposal_call_id in call_ids for d in agent_rows)

    def test_pruning_is_shared_between_c3_and_c4_so_they_differ_only_by_it(self, records, scripted):
        scripted([_edit_response()])
        specs = [_spec(condition_id="C3", draws=3), _spec(condition_id="C4", prune=False, draws=3)]
        out = condmod.generate(specs, records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))
        assert out["C4"].unpruned_bank == out["C3"].unpruned_bank, (
            "C3 and C4 must be generated from the same draws"
        )
        assert set(out["C4"].bank) == set(out["C3"].unpruned_bank)

    def test_every_condition_logs_its_own_decisions(self, records, scripted):
        """v1's unconstrained arm logged nothing (PD-26). A shared draw must not cause that."""
        scripted([_edit_response(**{IDS[1]: {"action": "reject", "reason": "no"}})])
        specs = [_spec(condition_id="C3", draws=1), _spec(condition_id="C4", prune=False, draws=1)]
        out = condmod.generate(specs, records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))
        for cid, gen in out.items():
            assert gen.decisions, f"{cid} recorded no decisions"
            assert {d.condition for d in gen.decisions} == {cid}
            assert all(d.output_bank_version.startswith(f"{cid}:") for d in gen.decisions)

    def test_prune_rows_appear_only_for_a_pruned_condition(self, records, scripted):
        hot = {cid: {"modal_share": 0.999, "validation_accuracy_gain": -0.5,
                     "max_correlation": 0.1, "max_correlation_with": None} for cid in IDS}
        scripted([_edit_response()])
        specs = [_spec(condition_id="C3", draws=1), _spec(condition_id="C4", prune=False, draws=1)]
        out = condmod.generate(specs, records, GUIDELINE, pruning_inputs=hot)
        assert any(d.action == "prune" for d in out["C3"].decisions)
        assert not any(d.action == "prune" for d in out["C4"].decisions)

    def test_pruning_actually_removes_concepts_when_a_rule_fires(self, records, scripted):
        scripted([_edit_response()])
        hot = {cid: {"modal_share": 0.999, "validation_accuracy_gain": -0.5,
                     "max_correlation": 0.1, "max_correlation_with": None} for cid in IDS}
        gen = condmod.generate([_spec(draws=1)], records, GUIDELINE, pruning_inputs=hot)["C3"]
        assert gen.bank == ()
        prunes = [d for d in gen.decisions if d.action == "prune"]
        assert {d.concept_id for d in prunes} == set(IDS)
        assert all(d.decided_by == "rule" and d.rule_id == "prune" for d in prunes)

    def test_a_stage_that_fails_fails_the_condition_rather_than_substituting_a_bank(self, records,
                                                                                   scripted):
        scripted(["not json at all"])
        gen = condmod.generate([_spec(draws=2)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert gen.status == "failed"
        assert gen.bank == ()
        assert not gen.usable
        assert all(d.status != "ok" for d in gen.draws)

    def test_unmatched_authored_concepts_are_rejected_with_a_reason(self, records, scripted):
        scripted([_author_response("surface ulceration", "asymmetry of colour",
                                   "irregular pigment network")])
        spec = _spec(condition_id="C2", generation_mode="author", guideline_supplied=False,
                     seed_bank="none", draws=1)
        gen = condmod.generate([spec], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C2"]
        gen = condmod.generate([spec], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C2"]
        rejects = [d for d in gen.decisions if d.action == "reject"]
        assert len(rejects) == 2, "both unmatched authored concepts must be rejected"
        assert all("Sec. 6.2" in d.reason for d in rejects)
        assert all(d.is_research_artifact is False for d in rejects)
        assert gen.bank == ("pigment_network",)

    def test_the_reported_draw_follows_the_declared_rule(self, records, scripted):
        scripted([_edit_response(**{IDS[1]: {"action": "reject", "reason": "no"}})])
        gen = condmod.generate([_spec(draws=3)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert gen.bank_version.selection_detail["rule"] == condmod.SELECTION_RULE
        assert gen.bank_version.selection_detail["selected_draw"] == 0
        assert gen.bank_version.selection_detail["n_draws"] == 3

    def test_nondeterminism_is_reported_per_condition(self, records, scripted):
        scripted([_edit_response(**{IDS[1]: {"action": "reject", "reason": "no"}}),
                  _edit_response(),
                  _edit_response()])
        gen = condmod.generate([_spec(draws=3)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert gen.nondeterminism["n_repeats"] == 3
        assert gen.nondeterminism["n_distinct_outcomes"] == 2
        assert gen.nondeterminism["verdict"] == "NONDETERMINISTIC"

    def test_both_draws_of_a_condition_are_recorded_independently(self, records, scripted):
        backend = scripted([_edit_response(), _edit_response(**{IDS[2]: {"action": "reject",
                                                                        "reason": "no"}})])
        gen = condmod.generate([_spec(draws=2)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert len(gen.calls) == 2
        assert {c.draw_index for c in gen.calls} == {0, 1}
        assert len(backend.prompts) == 2

    def test_identical_repeats_are_not_called_deterministic_too_early(self, records, scripted):
        scripted([_edit_response()])
        gen = condmod.generate([_spec(draws=3)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert gen.nondeterminism["verdict"] == "REPRODUCIBLE_AT_THIS_SAMPLE_SIZE"
        assert gen.nondeterminism["determinism_claim_permitted"] is False

    def test_the_human_review_record_states_that_none_happened(self, records, scripted):
        scripted([_edit_response()])
        gen = condmod.generate([_spec(draws=1)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        assert gen.human_review["available"] is False
        assert gen.human_review["status"] == "not_performed"
        assert gen.human_review["agent_review_is_not_clinical_validation"] is True

    def test_provenance_audit_passes_on_a_generated_run(self, records, scripted):
        scripted([_edit_response(**{IDS[1]: {"action": "revise", "reason": "vague",
                                            "definition": "A sharper definition."}})])
        specs = [_spec(draws=1),
                 _spec(condition_id="C4", prune=False, draws=1),
                 _spec(condition_id="C1", generation_mode="fixed", prune=False, draws=1,
                       seed_bank="none", guideline_supplied=False, backend="none",
                       model_id="none", attempts=0, target_range=(0, 0))]
        out = condmod.generate(specs, records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))
        report = provmod.audit_provenance(
            [d for g in out.values() for d in g.decisions],
            [c for g in out.values() for c in g.calls],
            [g.bank_version for g in out.values()],
        )
        assert report["passed"] is True, report["violations"]

    def test_a_revised_concept_is_recorded_as_a_real_revision(self, records, scripted):
        scripted([_edit_response(**{IDS[1]: {"action": "revise", "reason": "vague",
                                            "definition": "A sharper definition."}})])
        gen = condmod.generate([_spec(draws=1)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        revisions = [d for d in gen.decisions if d.action == "revise"]
        assert len(revisions) == 1
        assert revisions[0].before != revisions[0].after
        assert revisions[0].decided_by == "agent"

    def test_agent_proposals_are_separated_from_accepted_artifacts(self, records, scripted):
        """A proposal is something an agent said; an artifact is something the study evaluates."""
        scripted([_edit_response(**{IDS[1]: {"action": "reject", "reason": "no"}})])
        gen = condmod.generate([_spec(draws=1)], records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))["C3"]
        labelled = condmod.mark_research_artifacts(gen.decisions, {"C3": gen.bank})
        artifacts = {d.concept_id for d in labelled if d.is_research_artifact}
        assert artifacts == set(gen.bank)
        rejected = [d for d in labelled if d.concept_id == IDS[1]]
        assert rejected and not any(d.is_research_artifact for d in rejected)

    def test_a_pruned_concept_is_not_an_artifact(self, records, scripted):
        """The flag comes from the FINISHED bank, so an accept that pruning later removes must
        not be recorded as a research artifact."""
        hot = {cid: {"modal_share": 0.30, "max_correlation": 0.10,
                     "max_correlation_with": None,
                     "validation_accuracy_gain": -0.5 if cid == IDS[2] else 0.50}
               for cid in IDS}
        scripted([_edit_response()])
        gen = condmod.generate([_spec(draws=1)], records, GUIDELINE, pruning_inputs=hot)["C3"]
        assert IDS[2] not in gen.bank
        labelled = condmod.mark_research_artifacts(gen.decisions, {"C3": gen.bank})
        assert not any(d.is_research_artifact and d.concept_id == IDS[2] for d in labelled)
        assert any(d.action == "accept" and d.concept_id == IDS[2] for d in labelled)


# --------------------------------------------------------------------------- artifacts


class TestArtifacts:
    def _run(self, records, scripted, tmp_path):
        scripted([_edit_response()])
        specs = [_spec(draws=1), _spec(condition_id="C4", prune=False, draws=1)]
        out = condmod.generate(specs, records, GUIDELINE,
                               pruning_inputs=_neutral_pruning(records))
        return condmod.write_condition_artifacts(
            out, banks_path=tmp_path / "bank_v2.json", calls_path=tmp_path / "calls.jsonl",
            audit_path=tmp_path / "edits_v2.jsonl", report_path=tmp_path / "report.json")

    def test_the_bank_file_records_a_version_and_lineage_per_condition(self, records, scripted,
                                                                       tmp_path):
        self._run(records, scripted, tmp_path)
        payload = json.loads((tmp_path / "bank_v2.json").read_text())
        assert set(payload["banks"]) == {"C3", "C4"}
        for cid in ("C3", "C4"):
            version = payload["conditions"][cid]
            assert version["bank_id"] and version["input_bank_version"]
            assert version["selection_rule"] == condmod.SELECTION_RULE
            assert version["human_review"]["available"] is False

    def test_every_call_is_written_with_its_raw_response(self, records, scripted, tmp_path):
        self._run(records, scripted, tmp_path)
        calls = [json.loads(line) for line in
                 (tmp_path / "calls.jsonl").read_text().strip().splitlines()]
        assert calls
        for call in calls:
            assert call["response"] and call["prompt_sha256"] and call["config_sha256"]
            assert call["validation_status"] and call["model_id"]
            assert call["input_bank_version"]

    def test_the_audit_log_is_jsonl_in_schema_order(self, records, scripted, tmp_path):
        self._run(records, scripted, tmp_path)
        rows = [json.loads(line) for line in
                (tmp_path / "edits_v2.jsonl").read_text().strip().splitlines()]
        assert rows
        for row in rows:
            assert list(row) == list(agentmod.EDIT_LOG_FIELDS_V2)

    def test_the_report_carries_the_contrasts_and_the_provenance_audit(self, records, scripted,
                                                                       tmp_path):
        payload = self._run(records, scripted, tmp_path)
        pruning = [c for c in payload["contrasts"] if c["isolates"] == "prune"]
        assert len(pruning) == 1 and {pruning[0]["left"], pruning[0]["right"]} == {"C3", "C4"}
        assert payload["provenance_audit"]["passed"] is True
