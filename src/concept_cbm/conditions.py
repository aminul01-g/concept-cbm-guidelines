"""Versioned, auditable generation procedures for conditions C1-C4.

A condition is not a bank. It is a **procedure** plus the bank that procedure produced. This
module makes the procedure explicit and machine-checkable, because the v1 failure was not a
coding bug: ``C2`` was labelled "unconstrained" while its procedure supplied the guideline's
own criteria as a closed candidate list and asked the model to cover them. Deleting the label
would not have changed what the agent saw.

Three things are therefore enforced here rather than documented.

1. **A condition declares its factors.** ``guideline_supplied``, ``generation_mode``,
   ``seed_bank`` and ``prune`` are fields, not conventions, and :func:`contrast` reports which
   of them differ between two conditions. ``C3`` vs ``C4`` must differ on ``prune`` alone;
   ``C3`` vs ``C2`` differs on two factors and is reported as *not* isolating the guideline.
2. **The reported bank is chosen by a declared rule, not by the author.** With a
   nondeterministic backend, K draws produce K different banks and somebody has to pick the one
   that gets reported. :data:`SELECTION_RULE` fixes that choice in advance
   (modal bank over valid draws, ties to the lowest draw index) so it cannot be made
   post hoc.
3. **A failed generation fails the condition.** v1 substituted ``concept_ids`` whenever a bank
   came back empty, which is how an offline agent silently produced a full seven-concept bank.
   Here an empty bank is recorded as a failure and the condition is marked unusable.

**On RQ2 identifiability.** ``C2`` (author, no guideline) and ``C3`` (edit, with guideline) differ
in the guideline *and* in whether the agent was handed a bank to edit. Their contrast therefore
estimates the effect of the whole treatment, not of the guideline. :func:`contrast` says so, and
the registry carries two auxiliary arms whose sole purpose is to separate those factors:
``X2`` (author, guideline supplied) isolates the guideline within the authoring arm, and ``X1``
(edit, no guideline) isolates it within the editing arm. Whether those auxiliary arms are run
is a protocol decision recorded in ``configs/conditions/index.json``; they are declared either
way, because a contrast that cannot be attributed should be visible in the design rather than
discovered in the results.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Mapping, Sequence

from . import agent as agentmod
from . import config as cfgmod
from .provenance import (
    BankVersion,
    CallRecord,
    DecisionRecord,
    audit_provenance,
    characterise_nondeterminism,
    content_hash,
)
from .schema import ConceptRecord, concept_ids, load_schema

__all__ = [
    "ConditionSpec",
    "ConditionGeneration",
    "SELECTION_RULE",
    "contrast",
    "generate",
    "generate_arm",
    "load_spec",
    "write_condition_artifacts",
]

#: The pre-declared rule for choosing which of K draws becomes the reported bank.
#:
#: Declared before generation, applied identically to every condition, never tuned. A different
#: rule may be substituted, but then it must be substituted in ``configs/conditions/`` before
#: the run and recorded as a protocol amendment -- not chosen afterwards because it gave a
#: better-looking arm.
#:
#: The rule selects on the **agent's own output**, before pruning. Two reasons. First, the
#: reported bank is meant to characterise the agent's decision, and letting the pruning rules
#: participate in the selection would let a deterministic stage choose which of the agent's
#: draws is reported. Second, on this dataset the pruning rules are aggressive enough to empty
#: a small bank outright, so selecting on the pruned output would silently discard exactly the
#: conditions whose curation was most aggressive.
SELECTION_RULE = "modal_agent_output_bank_over_valid_draws_ties_to_lowest_draw_index"

GENERATION_MODES = ("fixed", "author", "edit")
SEED_BANKS = ("all_annotated", "none")


@dataclass(frozen=True)
class ConditionSpec:
    """One experimental condition, declared before it is run."""

    condition_id: str
    version: str
    label: str
    generation_mode: str
    guideline_supplied: bool
    seed_bank: str
    prune: bool
    arm_group: str
    draws: int
    backend: str
    model_id: str
    temperature: float
    seed: int | None
    attempts: int
    target_range: tuple[int, int]
    selection_rule: str = SELECTION_RULE
    role: str = "primary"
    estimand: str = ""
    procedure: str = ""
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.generation_mode not in GENERATION_MODES:
            raise ValueError(f"unknown generation_mode {self.generation_mode!r}")
        if self.seed_bank not in SEED_BANKS:
            raise ValueError(f"unknown seed_bank {self.seed_bank!r}")
        if self.generation_mode == "fixed":
            if self.draws != 1:
                raise ValueError("a fixed condition runs no draws; draws must be 1")
            if self.prune:
                raise ValueError(
                    "a fixed condition is its own artifact; pruning it would make C1 a function "
                    "of the same rules whose effect C3-vs-C4 is testing"
                )
            if self.guideline_supplied or self.seed_bank != "none":
                raise ValueError("a fixed condition is not agent-produced; it has no inputs")
        if self.draws < 1:
            raise ValueError("draws must be at least 1")

    # --- factors ---------------------------------------------------------------

    @property
    def factors(self) -> dict[str, Any]:
        """The experimental factors this condition sets. Two conditions are compared by these."""
        return {
            "guideline_supplied": self.guideline_supplied,
            "generation_mode": self.generation_mode,
            "seed_bank": self.seed_bank,
            "prune": self.prune,
        }

    @property
    def config_sha256(self) -> str:
        return content_hash(self._hashable())

    def _hashable(self) -> dict[str, Any]:
        """The declared procedure, without the derived hash that identifies it.

        Hashing ``as_dict`` would be circular, because ``as_dict`` carries ``config_sha256``.
        The hash therefore covers exactly the fields that determine what the agent does and
        what is done to its output -- which is what makes two conditions with the same hash
        interchangeable and two with different hashes non-interchangeable.
        """
        payload = asdict(self)
        payload["target_range"] = list(self.target_range)
        payload["limitations"] = list(self.limitations)
        return payload

    def as_dict(self) -> dict[str, Any]:
        payload = self._hashable()
        payload["factors"] = self.factors
        payload["config_sha256"] = self.config_sha256
        return payload

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> ConditionSpec:
        fields = {k: v for k, v in payload.items()
                  if k not in {"factors", "config_sha256", "target_range", "limitations"}}
        fields["target_range"] = tuple(payload.get("target_range", (3, 9)))
        fields["limitations"] = tuple(payload.get("limitations", ()))
        return cls(**fields)

    # --- what the agent is shown ----------------------------------------------

    def agent_inputs(self, guideline_text: str | None) -> dict[str, Any]:
        """An explicit description of the agent's input, derived from the declared factors.

        This is the record that answers "what did each arm actually see?". It is derived from
        the spec rather than written by hand, so the description cannot drift away from the
        procedure that produced it.
        """
        if self.generation_mode == "fixed":
            shown: list[str] = []
        elif self.generation_mode == "author":
            shown = [agentmod.UNCONSTRAINED_TASK_DESCRIPTION]
        else:
            shown = [f"Clinical guideline:\n{guideline_text}"] if guideline_text else []
        return {
            "task_description": agentmod.UNCONSTRAINED_TASK_DESCRIPTION,
            "guideline_text_shown": bool(self.guideline_supplied),
            "guideline_sha256": (
                content_hash(guideline_text)[:16] if (self.guideline_supplied and guideline_text) else None
            ),
            "candidate_list_shown": self.seed_bank == "all_annotated" and self.generation_mode == "edit",
            "criteria_names_shown": self.generation_mode == "edit",
            "prompt_sections": shown,
            "output_contract": {
                "fixed": "no agent call; the verified guideline-written bank is the artifact",
                "author": f"free-form concepts, {self.target_range[0]}-{self.target_range[1]} of them",
                "edit": "one accept/revise/reject decision per seeded concept",
            }[self.generation_mode],
            "post_processing": (
                "none" if self.generation_mode == "fixed"
                else ("deterministic pruning (R1/R2/R3)" if self.prune
                      else "annotation projection only, no pruning")
            ),
        }


def contrast(left: ConditionSpec, right: ConditionSpec) -> dict[str, Any]:
    """Which declared factors differ between two conditions, and what that identifies.

    A contrast that differs on one factor estimates that factor's effect. A contrast that
    differs on two estimates the *package*, and naming it after either one of them is a
    misdescription. This function is what makes that distinction checkable rather than a
    matter of how the result is later described.
    """
    differing = sorted(
        factor for factor in left.factors
        if left.factors[factor] != right.factors[factor]
    )
    return {
        "left": left.condition_id,
        "right": right.condition_id,
        "differing_factors": differing,
        "n_differing_factors": len(differing),
        "isolates": differing[0] if len(differing) == 1 else None,
        "identifiable_as": (
            f"the effect of {differing[0]}" if len(differing) == 1
            else f"the joint effect of {', '.join(differing)}"
        ),
        "single_factor": len(differing) == 1,
    }


# --------------------------------------------------------------------------- generation


@dataclass
class DrawResult:
    """One independent draw of a generation arm."""

    draw_index: int
    status: str
    bank: tuple[str, ...]
    unpruned: tuple[str, ...]
    detail: dict[str, Any] = field(default_factory=dict)
    calls: list[CallRecord] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)

    def canonical(self) -> str:
        """The agent's own output for this draw, which is what :data:`SELECTION_RULE` ranks."""
        return ",".join(sorted(self.unpruned))


@dataclass
class ConditionGeneration:
    """Everything one condition produced: its bank, its draws, its calls and its decisions."""

    spec: ConditionSpec
    bank: tuple[str, ...]
    unpruned_bank: tuple[str, ...]
    bank_version: BankVersion
    draws: list[DrawResult]
    calls: list[CallRecord]
    decisions: list[DecisionRecord]
    nondeterminism: dict[str, Any]
    human_review: dict[str, Any]
    status: str
    #: What the agent was actually shown, derived from the spec's declared factors.
    agent_inputs: dict[str, Any] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    @property
    def usable(self) -> bool:
        return self.status == "ok" and bool(self.bank)


def _bank_version_id(bank: Sequence[str]) -> str:
    return content_hash(list(bank))[:16]


def _seed_bank_version(bank: Sequence[str]) -> str:
    return f"seed:{_bank_version_id(bank)}"


def _human_review(records: Mapping[str, ConceptRecord], bank: Sequence[str],
                  reviewer: str | None) -> dict[str, Any]:
    """Human review state, recorded whether or not it happened.

    No clinician or domain reviewer is available in this environment. Sec. 6.4 Step 6 forbids
    presenting LLM review as clinical validation, so the absence is recorded as a fact and no
    ``decided_by='human'`` row may be written without naming a reviewer.
    """
    payload = agentmod.audit_sample(records, sample_size=min(20, len(bank)), reviewer=reviewer)
    payload["agent_review_is_not_clinical_validation"] = True
    return payload


def _decision(
    spec: ConditionSpec,
    action: str,
    *,
    decided_by: str,
    concept_id: str,
    concept_name: str,
    reason: str,
    criterion_id: str | None,
    source_section: str | None,
    input_bank_version: str,
    output_bank_version: str,
    model_id: str | None = None,
    model_version: str | None = None,
    prompt_hash: str | None = None,
    config_hash: str | None = None,
    seed: int | None = None,
    proposal_call_id: str | None = None,
    before: str | None = None,
    after: str | None = None,
    is_research_artifact: bool = False,
) -> DecisionRecord:
    return DecisionRecord(
        decision_id=content_hash([spec.condition_id, action, decided_by, concept_id, reason])[:16],
        condition=spec.condition_id,
        action=action,
        decided_by=decided_by,
        concept_id=concept_id,
        concept_name=concept_name,
        reason=reason,
        criterion_id=criterion_id,
        source_section=source_section,
        rule_id=action if decided_by == "rule" else None,
        input_bank_version=input_bank_version,
        output_bank_version=output_bank_version,
        model_id=model_id,
        model_version=model_version,
        prompt_hash=prompt_hash,
        config_hash=config_hash,
        seed=seed,
        proposal_call_id=proposal_call_id,
        before=before,
        after=after,
        is_research_artifact=is_research_artifact,
    )


def _prune(
    spec: ConditionSpec,
    bank: Sequence[str],
    pruning_inputs: Mapping[str, Mapping[str, float]] | None,
) -> tuple[tuple[str, ...], dict[str, str]]:
    """Apply the predeclared rules. Train/valid statistics only; never delegated to the model."""
    if not spec.prune:
        return tuple(bank), {}
    if pruning_inputs is None:
        raise ValueError(
            "pruning_inputs are required for a pruned condition; they must come from "
            "train/valid statistics only"
        )
    pruned = agentmod.apply_pruning_rules({cid: pruning_inputs[cid] for cid in bank
                                           if cid in pruning_inputs})
    return tuple(cid for cid in bank if cid not in pruned), pruned


def _prune_decisions(
    spec: ConditionSpec,
    records: Mapping[str, ConceptRecord],
    pruned: Mapping[str, str],
    *,
    input_bank_version: str,
    output_bank_version: str,
) -> list[DecisionRecord]:
    return [
        _decision(
            spec, "prune", decided_by="rule", concept_id=cid,
            concept_name=records[cid].name, reason=reason,
            criterion_id=records[cid].guideline_source.criterion_id,
            source_section=records[cid].guideline_source.source_section,
            input_bank_version=input_bank_version, output_bank_version=output_bank_version,
        )
        for cid, reason in pruned.items()
    ]


def _fixed_draw(spec: ConditionSpec, records: Mapping[str, ConceptRecord]) -> DrawResult:
    """C1: the verified guideline-written bank, with no agent involved at all."""
    bank = tuple(record.concept_id for record in records.values())
    decisions = [
        _decision(
            spec, "accept", decided_by="human", concept_id=record.concept_id,
            concept_name=record.name,
            reason=(
                "reviewer: study authors. The concept schema is written from the dermoscopic "
                "(ELM) seven-point checklist, Argenziano et al. 1998 (DOI "
                "10.1001/archderm.134.12.1563), and every record's criterion provenance was "
                "verified against the dataset's own seven_point_score field. No LLM was called "
                "in this condition, and no agent decision is recorded against it."
            ),
            criterion_id=record.guideline_source.criterion_id,
            source_section=record.guideline_source.source_section,
            input_bank_version="schema:1.0.0",
            output_bank_version=f"{spec.condition_id}:{_bank_version_id(bank)}",
        )
        for record in records.values()
    ]
    return DrawResult(draw_index=0, status="ok", bank=bank, unpruned=bank,
                      detail={"procedure": "no agent call"}, decisions=decisions)


def _author_draw(
    spec: ConditionSpec,
    records: Mapping[str, ConceptRecord],
    guideline: str | None,
    *,
    draw_index: int,
    input_bank_version: str,
    cache: dict[str, str] | None,
    cache_path: Path | None,
) -> DrawResult:
    """One independent draw of the authoring stage.

    The stage returns the **unpruned** bank. Pruning is applied later by
    :func:`_reproject_draw`, identically for every member of the arm group, so that the
    pruned and unpruned members of an arm differ by pruning and by nothing else.
    """
    matches, outcome = agentmod.author_concepts(
        records, guideline, condition=spec.condition_id, backend=spec.backend,
        model_override=spec.model_id, input_bank_version=input_bank_version,
        draw_index=draw_index, attempts=spec.attempts, target_range=spec.target_range,
        cache=cache, cache_path=cache_path,
    )
    call = outcome.call
    prompt_hash, config_hash = call.prompt_sha256[:16], call.config_sha256[:16]

    if not outcome.ok:
        return DrawResult(
            draw_index=draw_index, status=outcome.status, bank=(), unpruned=(),
            detail={"reason": f"authoring stage failed: {outcome.status}",
                    "validation_error": call.validation_error},
            calls=list(outcome.attempts),
        )

    matched_ids = tuple(row["matched_concept_id"] for row in matches if row["matched_concept_id"])
    output_bank_version = f"{spec.condition_id}:draw{draw_index}:{_bank_version_id(matched_ids)}"
    decisions: list[DecisionRecord] = []
    for row in matches:
        name = row["authored_name"]
        if row["matched_concept_id"] is None:
            decisions.append(_decision(
                spec, "reject", decided_by="rule", concept_id=name, concept_name=name,
                reason=(
                    f"annotation_projection: no annotated concept matched this authored concept "
                    f"(best Jaccard {row['match_score']}, threshold {agentmod.MATCH_THRESHOLD}). "
                    f"Sec. 6.2 forbids supervised evaluation of a concept with no ground-truth "
                    f"labels, so it cannot enter an evaluated bank. This is a property of the "
                    f"annotation resource, not a judgement about the concept."
                ),
                criterion_id=None, source_section=None,
                input_bank_version=input_bank_version, output_bank_version=output_bank_version,
                proposal_call_id=call.call_id, model_id=call.model_id,
                model_version=call.model_version, prompt_hash=prompt_hash,
                config_hash=config_hash, seed=spec.seed,
                before=row["authored_description"], after=None,
            ))
            continue
        record = records[row["matched_concept_id"]]
        decisions.append(_decision(
            spec, "propose", decided_by="agent", concept_id=record.concept_id,
            concept_name=name,
            reason=(
                f"authored without guideline text; proposed levels "
                f"{row['authored_levels'] or 'not stated'}; agent rationale: "
                f"{row['rationale'] or 'not stated'}"
            ),
            criterion_id=None, source_section=None,
            input_bank_version=input_bank_version, output_bank_version=output_bank_version,
            proposal_call_id=call.call_id, model_id=call.model_id,
            model_version=call.model_version, prompt_hash=prompt_hash,
            config_hash=config_hash, seed=spec.seed,
            before=row["authored_description"], after=record.definition,
        ))
        decisions.append(_decision(
            spec, "accept", decided_by="rule", concept_id=record.concept_id,
            concept_name=name,
            reason=(
                f"annotation_projection ({row['match_method']}, score {row['match_score']}): the "
                f"authored concept resolved to the annotated concept "
                f"{record.concept_id!r}."
            ),
            criterion_id=record.guideline_source.criterion_id,
            source_section=record.guideline_source.source_section,
            input_bank_version=input_bank_version, output_bank_version=output_bank_version,
            proposal_call_id=call.call_id, model_id=call.model_id,
            model_version=call.model_version, prompt_hash=prompt_hash,
            config_hash=config_hash, seed=spec.seed,
            before=row["authored_description"], after=record.definition,
        ))
    return DrawResult(
        draw_index=draw_index, status="ok", bank=matched_ids, unpruned=matched_ids,
        detail={"matches": matches, "n_authored": len(matches),
                "n_unmatched": sum(1 for m in matches if m["matched_concept_id"] is None)},
        calls=list(outcome.attempts), decisions=decisions,
    )


def _edit_draw(
    spec: ConditionSpec,
    records: Mapping[str, ConceptRecord],
    guideline: str,
    seed_bank: Sequence[str],
    *,
    draw_index: int,
    input_bank_version: str,
    cache: dict[str, str] | None,
    cache_path: Path | None,
) -> DrawResult:
    """One independent draw of the editing stage. Returns the **unpruned** edited bank."""
    edited = agentmod.edit_bank(
        records, guideline, condition=spec.condition_id, bank=seed_bank, backend=spec.backend,
        model_override=spec.model_id, input_bank_version=input_bank_version,
        draw_index=draw_index, attempts=spec.attempts, cache=cache, cache_path=cache_path,
    )
    outcome = edited.outcome
    call = outcome.call
    prompt_hash, config_hash = call.prompt_sha256[:16], call.config_sha256[:16]

    if not outcome.ok:
        return DrawResult(
            draw_index=draw_index, status=outcome.status, bank=(), unpruned=(),
            detail={"reason": f"edit stage failed: {outcome.status}",
                    "validation_error": call.validation_error},
            calls=list(outcome.attempts),
        )

    edited_bank = tuple(edited.bank)
    edited_version = f"{spec.condition_id}:draw{draw_index}:edited:{_bank_version_id(edited_bank)}"
    decisions: list[DecisionRecord] = []
    for cid in seed_bank:
        record = records[cid]
        action = edited.actions.get(cid, "accept")
        before, after = record.definition, edited.revisions.get(cid, record.definition)
        common = dict(
            decided_by="agent", concept_id=cid, concept_name=record.name,
            reason=edited.reasons.get(cid, ""), criterion_id=record.guideline_source.criterion_id,
            source_section=record.guideline_source.source_section,
            input_bank_version=input_bank_version, output_bank_version=edited_version,
            model_id=call.model_id, model_version=call.model_version, prompt_hash=prompt_hash,
            config_hash=config_hash, seed=spec.seed, proposal_call_id=call.call_id,
            before=before, after=after,
        )
        if action == "reject":
            decisions.append(_decision(spec, "reject", **common))
            continue
        if cid in edited.no_op_revisions:
            # The model asked to revise and supplied the text already in force. The proposal
            # is recorded; the outcome is an accept, because nothing changed. Logging a revise
            # here would be audit F4 recurring through a different door.
            decisions.append(_decision(
                spec, "propose", decided_by="agent", concept_id=cid, concept_name=record.name,
                reason=(
                    f"revision proposed but the replacement text is identical to the definition "
                    f"already in force; recorded as a proposal, applied as no change"
                ),
                criterion_id=record.guideline_source.criterion_id,
                source_section=record.guideline_source.source_section,
                input_bank_version=input_bank_version, output_bank_version=edited_version,
                model_id=call.model_id, model_version=call.model_version,
                prompt_hash=prompt_hash, config_hash=config_hash, seed=spec.seed,
                proposal_call_id=call.call_id, before=before, after=after,
            ))
            decisions.append(_decision(
                spec, "accept", **{**common, "reason": edited.reasons.get(cid, "accepted")},
            ))
            continue
        if action == "revise":
            decisions.append(_decision(spec, "revise", **common))
        else:
            decisions.append(_decision(spec, "accept", **common))
        decisions.append(_decision(
            spec, "accept", decided_by="rule", concept_id=cid, concept_name=record.name,
            reason=(
                f"schema, source-reference and duplicate checks passed "
                f"({'after the agent revision' if action == 'revise' else 'unchanged'})"
            ),
            criterion_id=record.guideline_source.criterion_id,
            source_section=record.guideline_source.source_section,
            input_bank_version=input_bank_version, output_bank_version=edited_version,
            before=before, after=after,
        ))
        if cid in edited.invalid:
            decisions.append(_decision(
                spec, "reject", decided_by="rule", concept_id=cid, concept_name=record.name,
                reason=edited.invalid[cid], criterion_id=record.guideline_source.criterion_id,
                source_section=record.guideline_source.source_section,
                input_bank_version=input_bank_version, output_bank_version=edited_version,
                before=before, after=after,
            ))
    return DrawResult(
        draw_index=draw_index, status="ok", bank=edited_bank, unpruned=edited_bank,
        detail={"actions": edited.actions, "revisions": edited.revisions,
                "invalid": edited.invalid},
        calls=list(outcome.attempts), decisions=decisions,
    )


def _select(draws: Sequence[DrawResult]) -> tuple[DrawResult | None, dict[str, Any]]:
    """Apply :data:`SELECTION_RULE`. Recorded in full, because it decides the reported bank.

    A draw counts as valid when its agent stage succeeded and produced a non-empty **agent
    output** bank. Whether pruning then empties that bank is a result about the pruning rules,
    not a reason to discard the agent's decision, so it does not disqualify the draw.
    """
    valid = [d for d in draws if d.status == "ok" and d.unpruned]
    if not valid:
        return None, {"rule": SELECTION_RULE, "n_draws": len(draws), "n_valid": 0,
                      "selected": None, "reason": "no draw produced a valid non-empty agent output"}
    counts: dict[str, int] = {}
    first_index: dict[str, int] = {}
    for draw in valid:
        key = draw.canonical()
        counts[key] = counts.get(key, 0) + 1
        first_index.setdefault(key, draw.draw_index)
    best = max(counts, key=lambda key: (counts[key], -first_index[key]))
    chosen = min((d for d in valid if d.canonical() == best), key=lambda d: d.draw_index)
    return chosen, {
        "rule": SELECTION_RULE,
        "n_draws": len(draws),
        "n_valid": len(valid),
        "n_failed": len(draws) - len(valid),
        "agent_output_bank_counts": counts,
        "selected_draw": chosen.draw_index,
        "selected_agent_output_bank": list(chosen.unpruned),
        "selected_bank_after_pruning": list(chosen.bank),
        "modal_share": round(counts[best] / len(draws), 4),
        "note": (
            "The backend is not deterministic at temperature 0, so the reported draw is chosen "
            "by the rule above, not by the model. The full distribution is reported alongside it."
        ),
    }


def generate(
    specs: Sequence[ConditionSpec],
    records: Mapping[str, ConceptRecord] | None = None,
    guideline: str | None = None,
    *,
    pruning_inputs: Mapping[str, Mapping[str, float]] | None = None,
    reviewer: str | None = None,
    cache_dir: Path | None = None,
) -> dict[str, ConditionGeneration]:
    """Run every declared condition and return its generation record.

    Specs sharing an ``arm_group`` are produced from **one** set of draws. ``C3`` and ``C4``
    differ only in whether pruning ran, so giving them separate draws would confound the
    pruning contrast with sampling noise; sharing them removes that confound by construction.
    """
    records = records or load_schema()
    if any(spec.guideline_supplied for spec in specs) and not guideline:
        raise ValueError(
            "a guideline-conditioned condition was declared but no guideline text was supplied"
        )

    generations: dict[str, ConditionGeneration] = {}
    for arm_group in dict.fromkeys(spec.arm_group for spec in specs):
        members = [s for s in specs if s.arm_group == arm_group]
        head = members[0]
        seed_bank: tuple[str, ...] = ()
        if head.seed_bank == "all_annotated":
            seed_bank = tuple(concept_ids(records))
        input_bank_version = _seed_bank_version(seed_bank) if seed_bank else "none"
        cache = None
        cache_path = cache_dir / f"cache_{arm_group}.json" if cache_dir else None
        if cache_path is not None and cache_path.exists():
            cache = json.loads(cache_path.read_text())
        arm_guideline = guideline if head.guideline_supplied else None

        draws: list[DrawResult] = []
        if head.generation_mode == "fixed":
            draws = [_fixed_draw(head, records)]
        else:
            for index in range(head.draws):
                if head.generation_mode == "author":
                    draw = _author_draw(head, records, arm_guideline, draw_index=index,
                                        input_bank_version=input_bank_version,
                                        cache=cache, cache_path=cache_path)
                else:
                    draw = _edit_draw(head, records, arm_guideline, seed_bank, draw_index=index,
                                      input_bank_version=input_bank_version,
                                      cache=cache, cache_path=cache_path)
                draws.append(draw)
                print(f"[gen] {head.condition_id} draw {index + 1}/{head.draws}: "
                      f"{draw.status} bank={list(draw.bank)}", flush=True)
            if cache is not None and cache_path is not None:
                cache_path.write_text(json.dumps(cache, indent=1))

        for spec in members:
            spec_draws = [_reproject_draw(draw, records, spec, pruning_inputs) for draw in draws]
            chosen, selection = _select(spec_draws)
            bank = tuple(chosen.bank) if chosen else ()
            unpruned = tuple(chosen.unpruned) if chosen else ()
            status = "ok" if chosen else "failed"
            calls = [c for d in spec_draws for c in d.calls]
            decisions = [x for d in spec_draws for x in d.decisions]
            version = BankVersion.make(
                condition=spec.condition_id,
                version=f"{spec.condition_id}.{spec.version}",
                bank=bank,
                input_bank_version=input_bank_version,
                input_call_ids=sorted({c.call_id for d in spec_draws for c in d.calls}),
                config_sha256=spec.config_sha256,
                procedure=spec.procedure or spec.label,
                selection_rule=spec.selection_rule,
                selection_detail=selection,
                human_review=_human_review(records, bank, reviewer),
            )
            generations[spec.condition_id] = ConditionGeneration(
                spec=spec,
                bank=bank,
                unpruned_bank=unpruned,
                bank_version=version,
                draws=spec_draws,
                calls=calls,
                decisions=decisions,
                nondeterminism=characterise_nondeterminism(
                    [d.canonical() for d in spec_draws],
                    temperature=spec.temperature, seed=spec.seed),
                human_review=version.human_review,
                status=status,
                agent_inputs=spec.agent_inputs(arm_guideline),
                notes=list(spec.limitations),
            )
            print(f"[gen] {spec.condition_id}: {status} "
                  f"agent_output={list(unpruned)} pruned={list(bank)} "
                  f"(modal share {selection.get('modal_share')})", flush=True)
    return generations


def _retag(decisions: Sequence[DecisionRecord], spec: ConditionSpec) -> list[DecisionRecord]:
    """Re-stamp shared decisions with the condition they are being logged under.

    Specs in one arm group share their draws, and a decision carried over from the arm head
    would otherwise keep the head's ``condition`` and bank-version prefix. The result is an
    audit log in which a condition has no rows of its own -- which is exactly the v1 defect
    (PD-26: the unconstrained arm logged nothing) recurring through new code.
    """
    out: list[DecisionRecord] = []
    for decision in decisions:
        prefix = decision.output_bank_version.split(":")[0]
        version = decision.output_bank_version
        if prefix and prefix[0] in "CX" and ":" in version:
            version = f"{spec.condition_id}:" + version.split(":", 1)[1]
        out.append(replace(
            decision,
            condition=spec.condition_id,
            output_bank_version=version,
            decision_id=content_hash([spec.condition_id, decision.action, decision.decided_by,
                                      decision.concept_id, decision.reason])[:16],
        ))
    return out


def _reproject_draw(
    draw: DrawResult,
    records: Mapping[str, ConceptRecord],
    spec: ConditionSpec,
    pruning_inputs: Mapping[str, Mapping[str, float]] | None,
) -> DrawResult:
    """Apply a member spec's pruning to a shared draw.

    ``C3`` and ``C4`` are one arm: identical agent calls, identical proposals, and the only
    difference is whether the predeclared rules run. Reprojecting here guarantees they differ by
    exactly that, whatever the model returned -- and guarantees they do not additionally differ
    by sampling noise, which giving them separate draws would have introduced.
    """
    if not spec.prune:
        return replace(draw, bank=draw.unpruned,
                       decisions=_retag(draw.decisions, spec))
    bank, pruned = _prune(spec, draw.unpruned, pruning_inputs)
    version = f"{spec.condition_id}:draw{draw.draw_index}:{_bank_version_id(bank)}"
    edited_version = f"{spec.condition_id}:draw{draw.draw_index}:{_bank_version_id(draw.unpruned)}"
    decisions = _retag([d for d in draw.decisions if d.action != "prune"], spec)
    decisions += _prune_decisions(spec, records, pruned,
                                  input_bank_version=edited_version, output_bank_version=version)
    return replace(draw, bank=bank, unpruned=draw.unpruned,
                   detail={**draw.detail, "pruned": pruned}, decisions=decisions)


def mark_research_artifacts(
    decisions: Sequence[DecisionRecord],
    banks: Mapping[str, Sequence[str]],
) -> list[DecisionRecord]:
    """Flag the decisions whose concept actually entered the condition's reported bank.

    ``is_research_artifact`` cannot be decided when a decision is made: an ``accept`` row is
    written before pruning runs, and the pruning rules may yet remove the concept. It is
    therefore a property of the decision *and* the finished bank, and it is applied once at
    write time.

    The separation matters because the two are different kinds of claim. A ``propose`` row is
    something an agent said; a research artifact is something the study will evaluate. A log
    that conflates them makes every rejected suggestion look like a study output.
    """
    out: list[DecisionRecord] = []
    for decision in decisions:
        bank = banks.get(decision.condition, ())
        out.append(replace(decision, is_research_artifact=decision.concept_id in set(bank)))
    return out


# --------------------------------------------------------------------------- artifacts


def write_condition_artifacts(
    generations: Mapping[str, ConditionGeneration],
    *,
    banks_path: Path,
    calls_path: Path,
    audit_path: Path,
    report_path: Path | None = None,
) -> dict[str, Any]:
    """Write banks, call records, the v2 audit log and a machine-readable summary.

    Banks and call records are written **first**. The audit log applies the field-level checks
    that can legitimately reject a row, and a run that spent twenty minutes at the model should
    not lose the responses it paid for because a log invariant fired afterwards.
    """
    banks_path.parent.mkdir(parents=True, exist_ok=True)
    banks = {cid: list(gen.bank) for cid, gen in generations.items()}
    banks_path.write_text(cfgmod.dump_json({
        "schema": "bank_set/v2",
        "conditions": {cid: gen.bank_version.as_dict() for cid, gen in generations.items()},
        "banks": banks,
        "unpruned_banks": {cid: list(gen.unpruned_bank) for cid, gen in generations.items()},
    }, indent=2) + "\n")

    calls_path.parent.mkdir(parents=True, exist_ok=True)
    calls_path.write_text("".join(
        json.dumps(call.as_dict(), ensure_ascii=False) + "\n"
        for gen in generations.values() for call in gen.calls
    ))

    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit = agentmod.AuditLogV2(rows=[])
    for gen in generations.values():
        labelled = mark_research_artifacts(gen.decisions, banks)
        gen.decisions = labelled
        for decision in labelled:
            audit.add(**decision.as_dict())
    agentmod.write_audit_log(audit, audit_path)

    provenance_audit = audit_provenance(
        [d for gen in generations.values() for d in gen.decisions],
        [c for gen in generations.values() for c in gen.calls],
        [g.bank_version for g in generations.values()],
    )
    payload = {
        "conditions": {
            cid: {
                "spec": gen.spec.as_dict(),
                "status": gen.status,
                "bank": list(gen.bank),
                "unpruned_bank": list(gen.unpruned_bank),
                "bank_version": gen.bank_version.as_dict(),
                "agent_inputs": gen.agent_inputs,
                "nondeterminism": gen.nondeterminism,
                "human_review": gen.human_review,
                "draws": [
                    {"draw": d.draw_index, "status": d.status, "bank": list(d.bank),
                     "unpruned_bank": list(d.unpruned), "detail": d.detail}
                    for d in gen.draws
                ],
                "notes": gen.notes,
            }
            for cid, gen in generations.items()
        },
        "contrasts": [
            contrast(generations[a].spec, generations[b].spec)
            for a, b in (("C3", "C2"), ("C3", "C4"), ("C3", "C1"), ("X2", "C2"), ("X1", "C3"))
            if a in generations and b in generations
        ],
        "provenance_audit": provenance_audit,
    }
    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(cfgmod.dump_json(payload) + "\n")
    return payload
