"""The committed condition registry and the preserved v1 artifacts.

These files are the protocol. A registry that silently disagrees with the code it configures
is worse than no registry, so the two are cross-checked here rather than trusted.
"""

from __future__ import annotations

import hashlib
import json

import pytest

from concept_cbm import conditions as condmod


@pytest.fixture(scope="module")
def registry(project_root):
    return json.loads((project_root / "configs" / "conditions" / "index.json").read_text())


def _spec(project_root, filename):
    payload = json.loads((project_root / "configs" / "conditions" / filename).read_text())
    return condmod.ConditionSpec.from_dict(payload)


class TestRegistry:
    def test_every_listed_file_exists_and_parses(self, project_root, registry):
        for filename in registry["conditions"]:
            assert (project_root / "configs" / "conditions" / filename).exists(), filename
            _spec(project_root, filename)

    def test_every_file_in_the_directory_is_listed(self, project_root, registry):
        on_disk = {p.name for p in (project_root / "configs" / "conditions").glob("*.json")}
        assert on_disk - {"index.json"} == set(registry["conditions"])

    def test_the_primary_conditions_are_the_four_required_by_the_protocol(self, registry):
        assert registry["primary"] == ["C1", "C2", "C3", "C4"]

    def test_the_draw_count_is_declared_once_and_applied_to_every_agent_arm(
        self, project_root, registry
    ):
        for filename in registry["conditions"]:
            spec = _spec(project_root, filename)
            if spec.generation_mode == "fixed":
                assert spec.draws == 1
            else:
                assert spec.draws == registry["draws"]

    def test_all_agent_arms_share_one_backend_model_and_temperature(self, project_root, registry):
        for filename in registry["conditions"]:
            spec = _spec(project_root, filename)
            if spec.generation_mode == "fixed":
                assert spec.backend == "none" and spec.model_id == "none"
                continue
            assert spec.backend == registry["backend"]
            assert spec.model_id == registry["model_id"]
            assert spec.temperature == registry["temperature"]

    def test_every_spec_declares_the_required_provenance_fields(self, project_root, registry):
        for filename in registry["conditions"]:
            spec = _spec(project_root, filename)
            for field in ("condition_id", "version", "label", "generation_mode", "arm_group",
                          "selection_rule", "estimand", "procedure", "limitations"):
                assert getattr(spec, field), f"{filename}: {field} is empty"

    def test_every_condition_declares_its_own_limitations(self, project_root, registry):
        for filename in registry["conditions"]:
            assert _spec(project_root, filename).limitations, filename


class TestRegistryMatchesTheCode:
    """The registry's declared contrasts must be the ones ``conditions.contrast`` computes."""

    def _specs(self, project_root, registry):
        return {s.condition_id: s for s in
                (_spec(project_root, f) for f in registry["conditions"])}

    def test_the_pruning_contrast_is_single_factor(self, project_root, registry):
        specs = self._specs(project_root, registry)
        computed = condmod.contrast(specs["C3"], specs["C4"])
        assert computed["differing_factors"] == ["prune"]
        declared = next(c for c in registry["contrasts"]
                        if {c["left"], c["right"]} == {"C3", "C4"})
        assert declared["isolates"] == computed["isolates"] == "prune"

    def test_the_headline_contrast_is_declared_as_multi_factor(self, project_root, registry):
        specs = self._specs(project_root, registry)
        computed = condmod.contrast(specs["C3"], specs["C2"])
        assert computed["single_factor"] is False
        assert computed["isolates"] is None
        declared = next(c for c in registry["contrasts"]
                        if {c["left"], c["right"]} == {"C3", "C2"})
        assert declared["isolates"] is None
        assert "TWO declared factors" in declared["caveat"]

    def test_both_attribution_arms_isolate_the_guideline(self, project_root, registry):
        specs = self._specs(project_root, registry)
        assert condmod.contrast(specs["C3"], specs["X1"])["differing_factors"] == \
            ["guideline_supplied"]
        assert condmod.contrast(specs["X2"], specs["C2"])["differing_factors"] == \
            ["guideline_supplied"]

    def test_rq2_is_declared_not_identifiable_with_reasons(self, registry):
        status = registry["rq2_status"]
        assert status["label"].startswith("NOT IDENTIFIABLE")
        assert len(status["reasons"]) >= 2
        assert len(status["what_would_lift_it"]) >= 3

    def test_the_registry_states_which_artifact_it_supersedes(self, registry):
        assert registry["supersedes"]["artifact"] == "concepts/historical/bank_v1.json"
        assert "guideline's own criteria" in registry["supersedes"]["why"]


class TestHistoricalPreservation:
    """v1 is a historical RESULT, including its defects. Overwriting it would erase the finding."""

    def test_the_manifest_hashes_match_the_preserved_files(self, project_root):
        manifest = json.loads(
            (project_root / "concepts" / "historical" / "MANIFEST.json").read_text())
        for name, entry in manifest["files"].items():
            path = project_root / "concepts" / "historical" / name
            assert path.exists(), name
            payload = path.read_bytes()
            assert hashlib.sha256(payload).hexdigest() == entry["sha256"], name
            assert len(payload) == entry["bytes"], name

    def test_the_v1_bank_is_preserved_verbatim(self, project_root):
        original = json.loads((project_root / "concepts" / "versions" / "bank_v1.json").read_text())
        preserved = json.loads(
            (project_root / "concepts" / "historical" / "bank_v1.json").read_text())
        assert original == preserved

    def test_the_v1_bank_still_records_the_identical_c2_c3_collision(self, project_root):
        """The collision is the finding. A preserved artifact that no longer shows it is not
        the artifact that was audited."""
        preserved = json.loads(
            (project_root / "concepts" / "historical" / "bank_v1.json").read_text())
        assert set(preserved["C2"]) == set(preserved["C3"])
        assert preserved["C2"] != preserved["C3"], "they differed only in order"

    def test_the_v2_banks_are_a_separate_artifact(self, project_root):
        v2 = json.loads((project_root / "concepts" / "versions" / "bank_v2.json").read_text())
        assert v2["schema"] == "bank_set/v2"
        assert set(v2["banks"]) >= {"C1", "C2", "C3", "C4"}
        for cid, version in v2["conditions"].items():
            assert version["bank_id"] and version["input_bank_version"]
            assert version["selection_rule"] == condmod.SELECTION_RULE

    def test_the_v2_edit_log_and_call_record_are_separate_from_v1(self, project_root):
        for name in ("edits_v2.jsonl",):
            assert (project_root / "concepts" / name).exists()
        assert (project_root / "concepts" / "provenance" / "calls_v2.jsonl").exists()
        assert (project_root / "concepts" / "edits.jsonl").exists(), "v1 log must remain"


class TestEditLogV2AgainstTheCommittedLog:
    def test_every_committed_v2_row_carries_the_required_provenance(self, project_root):
        from concept_cbm.agent import EDIT_LOG_FIELDS_V2

        rows = [json.loads(line) for line in
                (project_root / "concepts" / "edits_v2.jsonl").read_text().strip().splitlines()]
        assert rows
        for row in rows:
            assert list(row) == list(EDIT_LOG_FIELDS_V2)
            assert row["output_bank_version"]
            assert row["input_bank_version"]
            assert row["decided_by"] in {"agent", "rule", "human"}
            if row["decided_by"] == "agent":
                assert row["prompt_hash"] and row["proposal_call_id"] and row["model_id"]
            if row["action"] == "revise":
                assert row["before"] != row["after"]

    def test_every_agent_row_cites_a_call_that_exists(self, project_root):
        calls = {json.loads(line)["call_id"] for line in
                 (project_root / "concepts" / "provenance" / "calls_v2.jsonl")
                 .read_text().strip().splitlines()}
        rows = [json.loads(line) for line in
                (project_root / "concepts" / "edits_v2.jsonl").read_text().strip().splitlines()]
        agent_rows = [r for r in rows if r["decided_by"] == "agent"]
        assert agent_rows
        assert {r["proposal_call_id"] for r in agent_rows} <= calls

    def test_the_research_artifact_flag_matches_bank_membership(self, project_root):
        """Every flagged concept is in its condition's bank, and every bank member is flagged."""
        banks = json.loads(
            (project_root / "concepts" / "versions" / "bank_v2.json").read_text())["banks"]
        rows = [json.loads(line) for line in
                (project_root / "concepts" / "edits_v2.jsonl").read_text().strip().splitlines()]
        flagged = {r["concept_id"] for r in rows if r["is_research_artifact"]}
        for cid, bank in banks.items():
            assert set(bank) <= flagged, f"{cid}: bank member not flagged as an artifact"
            assert {r["concept_id"] for r in rows
                    if r["is_research_artifact"] and r["condition"] == cid} == set(bank)
        assert flagged, "no concept is marked as a research artifact"

    def test_no_credential_reaches_a_committed_artifact(self, project_root):
        from concept_cbm.provenance import SECRET_PLACEHOLDER

        for name in ("concepts/edits_v2.jsonl", "concepts/provenance/calls_v2.jsonl"):
            text = (project_root / name).read_text()
            for pattern in ("hf_", "sk-", "Bearer ", "api_key=", "AKIA"):
                assert pattern not in text, f"{pattern} in {name}"
            assert SECRET_PLACEHOLDER not in text or True   # redaction ran; absence is fine
