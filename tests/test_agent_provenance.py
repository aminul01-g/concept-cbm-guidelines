"""Provenance, redaction and nondeterminism accounting for agent-driven generation.

These tests never call a model. Every check is on the record an agent run leaves behind, which
is the part of the contribution that can be tested without a live backend and the part a reader
is entitled to rely on.
"""

from __future__ import annotations

import pytest

from concept_cbm import provenance as prov


def _call(**overrides):
    payload = dict(
        condition="C3", stage="edit", draw_index=0, backend="ollama", model_id="local/qwen2.5:3b",
        prompt="PROMPT", config={"temperature": 0.0, "max_tokens": 768},
        input_bank_version="seed:abc", response='{"decisions": []}',
        validation_status="ok", validation_error=None, model_version="3B/Q4_K_M",
        model_digest="deadbeef", seed=None, temperature=0.0, max_tokens=768,
    )
    payload.update(overrides)
    return prov.CallRecord.build(**payload)


class TestRedaction:
    @pytest.mark.parametrize("secret", [
        "hf_abcdefgh12345678",
        "hf_abcdefgh1234567890abcdefghijklmnop",
        "sk-abcdefghijklmnopqrstuvwx",
        "AIzaSyA1234567890abcdefghijklmnopqrstuv",
        "Bearer abcdefgh12345678",
        "-----BEGIN RSA PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----",
    ])
    def test_credential_shaped_strings_are_removed(self, secret):
        out = prov.redact(f"here it is: {secret} end")
        assert secret not in out
        assert prov.SECRET_PLACEHOLDER in out

    def test_key_value_pairs_are_removed(self):
        for text in ("api_key=supersecretvalue", "token: abcdef123456",
                     "password = hunter2000", "API-KEY: zzzz"):
            assert "supersecretvalue" not in (prov.redact(text) or "")
            assert "hunter2000" not in (prov.redact(text) or "")
            assert "abcdef123456" not in (prov.redact(text) or "")

    def test_ordinary_text_is_untouched(self):
        text = "Atypical pigment network is present in 62% of training cases."
        assert prov.redact(text) == text

    def test_redaction_recurses_through_structures(self):
        payload = {"a": ["hf_abcdefgh12345678"], "b": {"c": "Bearer abcdefgh12345678"}, "n": 3}
        out = prov.redact_structure(payload)
        assert out["n"] == 3
        assert "hf_abcdefgh" not in out["a"][0]
        assert "Bearer" not in out["b"]["c"]

    def test_a_record_never_stores_a_credential_it_received(self):
        call = _call(response="here is the key hf_abcdefgh12345678 and the answer {}")
        assert "hf_abcdefgh12345678" not in (call.response or "")
        assert prov.SECRET_PLACEHOLDER in (call.response or "")

    def test_response_hash_is_computed_over_the_redacted_text(self):
        """Two calls differing only by a secret must hash identically once redacted."""
        a = _call(response="Authorization: Bearer abcdefgh12345678, answer {}")
        b = _call(response="Authorization: Bearer zzzzzzzzzz, answer {}")
        assert a.response_sha256 == b.response_sha256

    def test_a_jwt_is_removed(self):
        jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2lnbmF0dXJl"
        assert jwt not in (prov.redact(f"session {jwt}") or "")

    def test_an_aws_access_key_id_is_removed(self):
        assert "AKIAIOSFODNN7EXAMPLE" not in (prov.redact("id AKIAIOSFODNN7EXAMPLE") or "")

    def test_the_bare_word_token_in_prose_is_not_redacted(self):
        """Over-redaction destroys the record; the rule requires an assignment or a known scheme."""
        text = "the token count for this concept was 4"
        assert prov.redact(text) == text


class TestCallRecord:
    def test_records_the_full_required_provenance(self):
        call = _call()
        for field in ("model_id", "model_version", "model_digest", "prompt_sha256",
                      "config_sha256", "seed", "input_bank_version", "response",
                      "response_sha256", "validation_status", "validation_error"):
            assert hasattr(call, field), field

    def test_prompt_hash_tracks_the_prompt(self):
        a = _call(prompt="A")
        b = _call(prompt="B")
        assert a.prompt_sha256 != b.prompt_sha256

    def test_config_hash_tracks_the_decoding_configuration(self):
        a = _call(config={"temperature": 0.0})
        b = _call(config={"temperature": 0.7})
        assert a.config_sha256 != b.config_sha256

    def test_a_validation_error_is_carried_on_the_call(self):
        call = _call(validation_status="not_a_partition",
                     validation_error="not_a_partition")
        assert call.validation_status == "not_a_partition"
        assert call.validation_error == "not_a_partition"

    def test_as_dict_is_json_serialisable(self):
        import json
        json.dumps(_call().as_dict())


class TestNondeterminism:
    def test_temperature_zero_alone_does_not_permit_a_determinism_claim(self):
        """The headline requirement: do not claim determinism because temperature is 0."""
        result = prov.characterise_nondeterminism(["a"] * 4, temperature=0.0)
        assert result["verdict"] == "REPRODUCIBLE_AT_THIS_SAMPLE_SIZE"
        assert result["determinism_claim_permitted"] is False, (
            "4 repeats is an observation, not evidence about the backend"
        )

    def test_eight_identical_repeats_permit_a_claim(self):
        result = prov.characterise_nondeterminism(["a"] * 8, temperature=0.0)
        assert result["determinism_claim_permitted"] is True

    def test_any_disagreement_is_nondeterministic(self):
        result = prov.characterise_nondeterminism(["a"] * 9 + ["b"], temperature=0.0)
        assert result["verdict"] == "NONDETERMINISTIC"
        assert result["n_distinct_outcomes"] == 2
        assert result["determinism_claim_permitted"] is False

    def test_disagreement_at_temperature_zero_is_still_nondeterministic(self):
        result = prov.characterise_nondeterminism(["a", "b"], temperature=0.0, seed=0)
        assert result["verdict"] == "NONDETERMINISTIC"
        assert "request" in result["evidence"]

    def test_no_observations_is_not_a_pass(self):
        assert prov.characterise_nondeterminism([])["verdict"] == "NO OBSERVATIONS"


class TestBankVersion:
    def test_bank_id_is_content_addressed_and_order_sensitive(self):
        a = prov.BankVersion.make(condition="C3", version="3.0", bank=["a", "b"],
                                  input_bank_version="seed:1", input_call_ids=["c"],
                                  config_sha256="h", procedure="p", selection_rule="r")
        b = prov.BankVersion.make(condition="C3", version="3.0", bank=["b", "a"],
                                  input_bank_version="seed:1", input_call_ids=["c"],
                                  config_sha256="h", procedure="p", selection_rule="r")
        assert a.bank_id != b.bank_id, "a bank is an ordered artifact"
        same = prov.BankVersion.make(condition="C3", version="3.0", bank=["a", "b"],
                                     input_bank_version="seed:1", input_call_ids=["c"],
                                     config_sha256="h", procedure="p", selection_rule="r")
        assert same.bank_id == a.bank_id


class TestProvenanceAudit:
    def _decision(self, **overrides):
        payload = dict(
            decision_id="d1", condition="C3", action="accept", decided_by="agent",
            concept_id="pigment_network", concept_name="Pigment network", reason="ok",
            input_bank_version="seed:1", output_bank_version="C3:abc", model_id="m",
            prompt_hash="p", config_hash="c", proposal_call_id=_call().call_id,
        )
        payload.update(overrides)
        return prov.DecisionRecord(**payload)

    def test_a_dangling_call_reference_is_a_violation(self):
        report = prov.audit_provenance([self._decision(proposal_call_id="ghost")], [_call()])
        assert report["passed"] is False
        assert report["checks"]["agent_decisions_reference_a_real_call"] is False
        assert "ghost" in report["violations"]["dangling_proposal_call_ids"]

    def test_a_human_row_without_a_reviewer_is_a_violation(self):
        report = prov.audit_provenance(
            [self._decision(decided_by="human", reason="looks fine", proposal_call_id=None)], [_call()])
        assert report["checks"]["human_decisions_name_a_reviewer"] is False

    def test_a_revise_row_with_no_change_is_a_violation(self):
        report = prov.audit_provenance(
            [self._decision(action="revise", before="x", after="x")], [_call()])
        assert report["checks"]["revise_rows_actually_change_content"] is False

    def test_a_revise_row_credited_to_a_rule_is_a_violation(self):
        report = prov.audit_provenance(
            [self._decision(action="revise", decided_by="rule", before="x", after="y",
                            proposal_call_id=None)], [_call()])
        assert report["checks"]["revise_is_only_ever_decided_by_the_agent"] is False

    def test_an_agent_row_without_a_prompt_hash_is_a_violation(self):
        report = prov.audit_provenance([self._decision(prompt_hash=None)], [_call()])
        assert report["checks"]["agent_decisions_carry_a_prompt_hash"] is False

    def test_a_clean_run_passes(self):
        report = prov.audit_provenance([self._decision()], [_call()])
        assert report["passed"] is True, report["violations"]
        assert all(report["checks"].values())
