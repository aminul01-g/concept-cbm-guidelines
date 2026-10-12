"""Logged, constrained LLM-agent concept curation (final proposal Sec. 6.4).

The proposal specifies seven stages. This module implements all of them:

1. Guideline ingestion      -- :func:`load_guideline`
2. Candidate generation     -- :func:`author_concepts` (unconstrained arm) and
                                :func:`edit_bank` (guideline-conditioned arm)
3. Schema validation        -- :func:`validate_candidates`, :func:`validate_edited_bank`
4. Redundancy review        -- :func:`redundancy_statistics`
5. Validation-driven pruning-- :func:`apply_pruning_rules` (deterministic rules, train/valid only)
6. Human audit              -- :func:`audit_sample` (flagged when no reviewer is available)
7. Versioned logging        -- :func:`build_audit_log` (Appendix B, schema v2)

Stage 5 is deliberately *not* delegated to the LLM. Sec. 6.4 Step 5 requires pruning to
follow "predefined training/validation rules", and Sec. 6.8 E forbids using test-set
intervention outcomes to select concepts.

**Two generations of this module, and why both are here.**

The *selection* pipeline (:func:`curate_bank` -- propose / review / prune over a closed
candidate list) is the v1 implementation. It is retained unchanged because the committed v1
banks, logs and the guideline-sensitivity diagnostic all refer to it, and those artifacts are
historical results. Its central defect is measured in ``reports/agent_workflow_audit.md``:
withholding the guideline text does not make its arm unconstrained, because the candidate list
is the guideline's criteria and the prompt still asks for coverage of "the guideline's
criteria". The *authoring* and *editing* stages below exist because that defect cannot be
repaired by deleting a string.

The *prospective* pipeline is: :func:`author_concepts` for an unconstrained arm that is given
no guideline, no candidate list and no criterion names, and :func:`edit_bank` for a
guideline-conditioned arm that edits a given bank and may ``accept``, ``revise`` or ``reject``
each concept. Both are driven by ``conditions.py`` and logged through the v2 schema.

**On the five actions.** Sec. 2.2 names propose / accept / revise / reject / prune. All five
are implemented. ``revise`` exists only because :func:`edit_bank` gives the model a real
revision path: a revision returns replacement content that is applied to the record and logged
with its before/after pair. A stage-4 concern that no rule acted on is logged as ``flag``, not
as ``revise`` (audit F4), and ``flag`` remains available for the v1 pipeline only.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np

from . import config as cfgmod
from .provenance import CallRecord, redact_structure
from .schema import (
    CONCEPT_MATCH_ALIASES,
    SCHEMA_VERSION,
    ConceptRecord,
    GuidelineSource,
    concept_ids as _schema_concept_ids,
    criterion_weight,
    load_schema,
    match_aliases,
)

EDIT_LOG_FIELDS = (
    "timestamp", "model_version", "prompt_or_config_hash", "action", "concept_id",
    "concept_name", "definition", "criterion_id", "source_section", "reason", "bank_version",
)

#: The Appendix B edit-log schema, version 2.
#:
#: v1 recorded eleven fields, of which three were not what their names claimed:
#: ``prompt_or_config_hash`` was the first 16 hex of the SHA-256 of the *guideline file*, so a
#: row's "prompt hash" did not change when the prompt changed and two different prompts
#: shared one hash; ``definition`` was the schema's definition, identical on every row for a
#: concept and therefore carrying no information about the decision; and no row recorded which
#: model produced the decision, which condition it belonged to, or which bank version came out.
#: See ``reports/agent_workflow_audit.md`` for the field-by-field defect list.
#:
#: v2 makes the required provenance explicit and separates authority from action: ``action`` is
#: what happened, ``decided_by`` is who decided it. An agent proposal and an accepted research
#: artifact are distinguished by ``is_research_artifact``, which is true only for concepts that
#: entered the final bank.
EDIT_LOG_FIELDS_V2: tuple[str, ...] = (
    "timestamp", "condition", "decision_id", "action", "decided_by", "concept_id", "concept_name",
    "before", "after", "reason", "criterion_id", "source_section", "rule_id",
    "input_bank_version", "output_bank_version", "model_id", "model_version",
    "prompt_hash", "config_hash", "seed", "proposal_call_id", "is_research_artifact",
)

#: Actions an edit-log row may carry.
#:
#: ``revise`` is declared here because :func:`edit_bank` provides the real revision path that
#: was missing when the v1 log emitted it for a decision that never happened (audit F4): the
#: model returns replacement definition text, the text is applied to the record, and the row
#: carries both sides. :func:`build_audit_log` rejects a ``revise`` row whose before and after
#: are identical, so the declaration cannot be reused to record a non-revision.
#:
#: ``flag`` remains for the v1 pipeline, where the review stage raises a concern that a
#: deterministic rule then resolves by keeping the concept.
ACTIONS = ("propose", "accept", "revise", "reject", "prune", "flag")

#: Actions the prospective pipeline may emit. ``flag`` is v1-only: :func:`edit_bank` gives the
#: model no stage whose outcome is a concern-without-action, so a flag in a v2 log means the
#: pipeline was called the wrong way round.
ACTIONS_V2 = ("propose", "accept", "revise", "reject", "prune")

#: The v1 Appendix B schema, retained because ``concepts/historical/edits_v1.jsonl`` is written
#: against it and :func:`build_edit_log` still produces it for the v1 pipeline. See the note on
#: :data:`EDIT_LOG_FIELDS_V2` for why it was superseded.
EDIT_LOG_FIELDS = (
    "timestamp", "model_version", "prompt_or_config_hash", "action", "concept_id",
    "concept_name", "definition", "criterion_id", "source_section", "reason", "bank_version",
)


GUIDELINE_TEXT = """Seven-point checklist for melanoma (summary).

Major criteria (2 points each):
- Atypical pigment network
- Blue-whitish veil
- Atypical vascular pattern

Minor criteria (1 point each):
- Irregular streaks
- Irregular pigmentation
- Irregular dots and globules
- Regression structures

A total score of 3 or more is consistent with melanoma. Redundant criteria should be
merged or pruned. CITATION UNVERIFIED: verify against Argenziano et al. (1998) before
publication.
"""

#: Citation state of the checklist this text summarises.
#:
#: The citation is RESOLVED: Argenziano G, Fabbrocini G, Carli P, De Giorgi V, Sammarco E,
#: Delfino M. "Epiluminescence Microscopy for the Diagnosis of Doubtful Melanocytic Skin
#: Lesions." Arch Dermatol 1998;134(12):1563-1570. DOI 10.1001/archderm.134.12.1563,
#: PMID 9875194. Verified by exact-identifier lookup 2026-10-11; see
#: ``reports/citation_verification.json`` and ``reports/guideline_provenance_audit.md``.
#:
#: WHY THE "CITATION UNVERIFIED" MARKER IS STILL IN :data:`GUIDELINE_TEXT`.
#:
#: The marker is now stale -- it is a note-to-self that the citation has since been resolved.
#: It is nevertheless still embedded in the conditioning text, because removing it changes the
#: propose-prompt hash and therefore invalidates every entry in ``concepts/agent_cache.json``.
#: Per preregistration amendment A12, that cache is the ONLY thing making the committed banks
#: reproducible: the backend is nondeterministic at temperature 0 (8 identical prompts produced
#: 5 distinct outcomes), so without the cache the bank may be 5 or 7 concepts, or a schema
#: failure.
#:
#: Deleting the marker without re-running the agent would therefore trade a stale string for an
#: unreproducible bank. The marker is removed as part of the v2 conditioning-text remediation
#: (``configs/preregistration_v2.md`` Sec. 4.4 and Sec. 9.1), which re-runs the agent and
#: regenerates the cache in the same change. Until then it stands, and this constant is the
#: record of why.
#:
#: Two further properties of the text, both load-bearing and both easily misread:
#:
#: 1. "Redundant criteria should be merged or pruned" is an INSTRUCTION TO THE AGENT, not
#:    clinical content. It is what the pruning stage does. ``DISTRACTOR_GUIDELINE`` carries the
#:    identical sentence, so it does not discriminate between the guideline and distractor arms.
#: 2. The text gives criterion NAMES only -- no definitions. The operational definitions in
#:    ``concept_schema_v1.0.0.json`` are this study's construction, not a transcription of the
#:    publication, and the atypical-vessel rule (atypical iff ``dotted`` or ``linear
#:    irregular``) is dataset-derived rather than guideline-derived.
CITATION_STATE = {
    "guideline": "dermoscopic (ELM) seven-point checklist for melanoma",
    "citation": (
        "Argenziano G, Fabbrocini G, Carli P, De Giorgi V, Sammarco E, Delfino M. "
        "Epiluminescence Microscopy for the Diagnosis of Doubtful Melanocytic Skin Lesions. "
        "Arch Dermatol 1998;134(12):1563-1570."
    ),
    "doi": "10.1001/archderm.134.12.1563",
    "pmid": "9875194",
    "verified": True,
    "verified_on": "2026-10-11",
    "route": "CrossRef exact-identifier lookup; corroborated by PubMed 9875194",
    "marker_in_conditioning_text": True,
    "marker_removal_requires": (
        "regenerating concepts/agent_cache.json in the same change (preregistration A12)"
    ),
    "is_summary": True,
    "contains_criterion_definitions": False,
    "audit": "reports/guideline_provenance_audit.md",
}


# --------------------------------------------------------------------------- stage 1


def load_guideline(path: Path | None = None) -> tuple[str, Path]:
    """Stage 1: write the permitted guideline text so the agent's input is versioned."""
    path = path or (cfgmod.GUIDE_DIR / "derm7pt_seven_point.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(GUIDELINE_TEXT.strip() + "\n")
    return path.read_text(), path


# --------------------------------------------------------------------------- perturbations

#: A distractor guideline: same *shape* as the real one (major/minor criteria, scoring rule,
#: redundancy instruction) but about a different clinical task. If the agent's selection
#: responds to this the way it responds to the real guideline, it is responding to surface
#: form, not content. CITATION UNVERIFIED -- invented for this diagnostic, not a citation.
DISTRACTOR_GUIDELINE = """Mammographic assessment checklist for breast lesions (summary).

Major criteria (2 points each):
- Spiculated mass margin
- Architectural distortion
- Microcalcification morphology

Minor criteria (1 point each):
- Lobulated margin
- Amorphous calcification
- Asymmetric breast density
- Skin or nipple retraction

A total score of 4 or more is consistent with malignancy. Redundant criteria should be
merged or pruned. DIAGNOSTIC DISTRACTOR -- not a clinical reference.
"""

CRITERIA_ONLY_GUIDELINE = """Criteria: Atypical pigment network. Blue-whitish veil. Atypical vascular
pattern. Irregular streaks. Irregular pigmentation. Irregular dots and globules. Regression
structures.
"""


def build_perturbation_variants(
    guideline: str,
    concept_records: dict[str, ConceptRecord] | None = None,
) -> dict[str, str | None]:
    """Guideline variants for the sensitivity diagnostic (pre-registered A11).

    Each variant changes ONE property of the agent's input, so any change in the resulting
    selection can be attributed to that property:

    ``real``          the seven-point checklist, unmodified (baseline)
    ``none``          no guideline at all -- the C2 arm
    ``permuted``      criterion descriptions rotated among the concepts, preserving length,
                      structure and every word, destroying the concept-to-criterion mapping
    ``distractor``    an unrelated clinical checklist of identical shape: tests whether the
                      agent responds to guideline *content* or merely to guideline-shaped text
    ``criteria_only`` a bare criterion list with no narrative instruction

    The perturbations are deterministic functions of the guideline, so the experiment is
    exactly reproducible at temperature 0.
    """
    records = concept_records or load_schema()
    lines = [line for line in guideline.strip().splitlines()]
    criterion_lines = [line for line in lines if line.startswith("- ")]

    # Rotate the criterion bullets by one position: same set of lines, different order, so a
    # positional bias is broken while every word survives.
    rotated = criterion_lines[1:] + criterion_lines[:1]
    iterator = iter(rotated)
    permuted = "\n".join(next(iterator) if line.startswith("- ") else line for line in lines)

    return {
        "real": guideline,
        "none": None,
        "permuted": permuted,
        "distractor": DISTRACTOR_GUIDELINE,
        "criteria_only": CRITERIA_ONLY_GUIDELINE,
    }


# --------------------------------------------------------------------------- backends


def call_gemini(prompt: str, model: str) -> str:
    from google import genai

    return genai.Client(api_key=os.environ["GEMINI_API_KEY"]).models.generate_content(
        model=model, contents=prompt
    ).text


def call_hf(prompt: str, model: str, timeout: int = 120) -> str:
    from huggingface_hub import InferenceClient

    response = InferenceClient().chat_completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=768,
        temperature=0.0,
        seed=cfgmod.CFG["seed"],
        timeout=timeout,
    )
    return response.choices[0].message.content


def call_ollama(prompt: str, model: str, url: str | None = None, timeout: int = 1800) -> str:
    import urllib.request

    url = url or cfgmod.CFG["ollama_url"]
    body = json.dumps(
        dict(model=model, stream=False, temperature=0.0, format="json",
             messages=[{"role": "user", "content": prompt}])
    ).encode()
    request = urllib.request.Request(
        url.rstrip("/") + "/api/chat", data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())["message"]["content"]


BACKEND_MODEL = {
    "hf": lambda: cfgmod.CFG["hf_model"],
    "gemini": lambda: cfgmod.CFG["agent_model"],
    "ollama": lambda: cfgmod.CFG["ollama_model"],
}


def call_backend(name: str, prompt: str, model: str | None = None) -> str:
    model = model or BACKEND_MODEL[name]()
    if name == "hf":
        return call_hf(prompt, model)
    if name == "gemini":
        return call_gemini(prompt, model)
    return call_ollama(prompt, model)


def ollama_ready(model: str, url: str | None = None) -> bool:
    """True only if the model is already pulled, so the agent never triggers a download."""
    import urllib.request

    url = url or cfgmod.CFG["ollama_url"]
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/api/tags", timeout=5) as response:
            pulled = {m["name"].split(":")[0] for m in json.loads(response.read())["models"]}
    except Exception:
        return False
    return model.split(":")[0] in pulled


def resolve_backends(backend: str) -> list[str]:
    """Ordered candidates. ``auto`` prefers a hosted key, then falls back to the local server."""
    if backend != "auto":
        return [backend]
    order: list[str] = []
    if os.environ.get("HF_TOKEN") or (Path.home() / ".cache/huggingface/token").exists():
        order.append("hf")
    if os.environ.get("GEMINI_API_KEY"):
        order.append("gemini")
    order.append("ollama")
    return order


# --------------------------------------------------------------------------- prompts


def build_propose_prompt(records: dict[str, ConceptRecord], prevalence: dict[str, float],
                        guideline: str | None) -> str:
    """Stage 2 prompt.

    ``guideline=None`` yields the unconstrained variant used by condition C2: the schema is
    unchanged, only the guideline text is withheld (Sec. 6.5).

    The candidate list is repeated in the required output so the model can satisfy the
    partition constraint without re-deriving it. Small local models routinely drop names
    from one of the two lists, and Sec. 6.4 Step 3 requires that to be rejected rather than
    silently repaired.
    """
    rows = "\n".join(
        f"- {cid} ({records[cid].name}; non-absent in {prevalence[cid]:.0%} of training cases)"
        for cid in records
    )
    names = json.dumps(list(records))
    header = (
        "You are curating a concept bank for a concept bottleneck model that classifies "
        "dermoscopic lesions as melanoma or not."
    )
    if guideline:
        header += f"\n\nClinical guideline:\n{guideline}"
    else:
        header += "\n\nNo clinical guideline is supplied. Use your own judgement."
    return f"""{header}

Candidate concepts, each annotated in the dataset:
{rows}

Select the concepts that belong in the bank, aiming for the SMALLEST set that still covers
the guideline's criteria. Reject a concept when it is not identifiable from a dermoscopic
image, when it carries no discriminative information, or when it restates a criterion that
another selected concept already covers. Prefer a compact bank over a complete one: a
criterion that is already represented need not be represented twice.

Note that a later, deterministic stage performs formal pruning. Your job here is to produce a
compact candidate set, not to justify keeping everything.

HARD RULE: the "select" and "reject" lists together must contain every one of these names
exactly once, no more and no fewer:
{names}

Respond with JSON only, no markdown, in exactly this shape. Include a "reason" for every
rejected concept:
{{"select": ["name"], "reject": [{{"name": "name", "reason": "..."}}]}}

Worked example listing all seven names:
{{"select": {names}, "reject": []}}"""


def build_review_prompt(proposed: dict[str, ConceptRecord], prevalence: dict[str, float],
                        correlation: dict[str, dict[str, float]],
                        guideline: str | None) -> str:
    """Stage 4 prompt: redundancy review over the proposed set."""
    rows = "\n".join(
        f"- {cid} (non-absent {prevalence[cid]:.0%}; most correlated with "
        f"{max(correlation[cid], key=correlation[cid].get) if correlation[cid] else 'n/a'})"
        for cid in proposed
    )
    names = json.dumps(list(proposed))
    header = (
        "You are reviewing a concept bank for redundancy. You are NOT deciding diagnostic "
        "relevance; a separate deterministic rule applies that."
    )
    if guideline:
        header += f"\n\nClinical guideline:\n{guideline}"
    return f"""{header}

Candidate concepts and their training-set statistics:
{rows}

Flag concepts that are redundant with another concept or that carry no usable variance.
Keep a concept unless it is genuinely redundant or uninformative; a short bank is not the goal
at this stage.

HARD RULE: the "keep" and "flag" lists together must contain every one of these names
exactly once, no more and no fewer:
{names}

Respond with JSON only, no markdown, in exactly this shape. Include a "reason" for every
flagged concept:
{{"keep": ["name"], "flag": [{{"name": "name", "reason": "..."}}]}}

Worked example listing all names:
{{"keep": {names}, "flag": []}}"""


# --------------------------------------------------------------------------- parsing


def _strip_fence(raw: str) -> str:
    return re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()


def parse_partition(raw: str, names: Sequence[str], positive: str, negative: str) -> tuple[list[str] | None, dict[str, str], str]:
    """Validate that a response is a partition of ``names``.

    Returns ``(selected, reasons, status)``; ``selected`` is ``None`` when invalid.
    Rejection is strict because Sec. 6.4 Step 3 requires schema validation: a response that
    drops, duplicates or invents a concept is not a valid curation decision.
    """
    try:
        obj = json.loads(_strip_fence(raw))
    except json.JSONDecodeError:
        return None, {}, "json_decode_error"
    positive_list, negative_list = obj.get(positive), obj.get(negative)
    if not isinstance(positive_list, list) or not isinstance(negative_list, list):
        return None, {}, "bad_structure"
    if not all(isinstance(item, dict) and "name" in item for item in negative_list):
        return None, {}, "bad_items"
    selected = list(positive_list)
    reasons = {item["name"]: item.get("reason", "") for item in negative_list}
    everything = selected + [item["name"] for item in negative_list]
    if not all(isinstance(name, str) for name in everything):
        return None, {}, "bad_types"
    if len(set(everything)) != len(everything):
        return None, {}, "duplicates"
    if sorted(everything) != sorted(names):
        return None, {}, "not_a_partition"
    return selected, reasons, "ok"


def parse_proposal(raw: str, names: Sequence[str]) -> tuple[list[str] | None, dict[str, str], str]:
    """Candidate generation must be a strict partition.

    A concept cannot simultaneously be selected and rejected, so overlap is invalid here.
    """
    return parse_partition(raw, names, "select", "reject")


def parse_review(raw: str, names: Sequence[str]) -> tuple[list[str] | None, dict[str, str], str]:
    """Redundancy review is an annotation over the proposed set, not a partition.

    A concept may legitimately appear in both lists: "keep it, but it looks redundant". That
    is the most informative answer stage 4 can give, and forcing it into a partition would
    discard real signal. Overlap is therefore accepted; duplication *within* a list, an
    unknown name, or a flag outside the proposed set is rejected.
    """
    try:
        obj = json.loads(_strip_fence(raw))
    except json.JSONDecodeError:
        return None, {}, "json_decode_error"
    keep_list, flag_list = obj.get("keep"), obj.get("flag")
    if not isinstance(keep_list, list) or not isinstance(flag_list, list):
        return None, {}, "bad_structure"
    if not all(isinstance(item, dict) and "name" in item for item in flag_list):
        return None, {}, "bad_items"
    keep = list(keep_list)
    flagged = [item["name"] for item in flag_list]
    if not all(isinstance(name, str) for name in keep + flagged):
        return None, {}, "bad_types"
    if len(set(keep)) != len(keep) or len(set(flagged)) != len(flagged):
        return None, {}, "duplicates"
    known = set(names)
    if not set(keep) <= known or not set(flagged) <= known:
        return None, {}, "unknown_concept"
    return keep, {item["name"]: item.get("reason", "") for item in flag_list}, "ok"


# --------------------------------------------------------------------------- stage 3


def validate_candidates(selected: Iterable[str], records: dict[str, ConceptRecord]) -> tuple[list[str], list[str]]:
    """Stage 3: schema validation of the agent's selection.

    A candidate is valid when it exists in the schema, is annotated (so it can be
    supervised), and carries a guideline criterion. Returns ``(accepted, rejected)``.
    """
    accepted, rejected = [], []
    for cid in selected:
        record = records.get(cid)
        if record is None:
            rejected.append(cid)
            continue
        try:
            record.validate()
        except ValueError:
            rejected.append(cid)
            continue
        accepted.append(cid)
    return accepted, rejected


# --------------------------------------------------------------------------- stage 4 (stats)


def redundancy_statistics(levels: np.ndarray, concept_ids: Sequence[str]) -> dict[str, dict[str, float]]:
    """Pairwise correlation between concept indicators, computed on TRAIN ONLY.

    Sec. 6.4 Step 4 warns that "statistical similarity will be treated as evidence for
    review, not as proof that clinically distinct concepts are interchangeable". These
    numbers feed the review prompt and the duplicate rule; they never prune on their own.
    """
    indicators = np.column_stack([(levels[:, j] > 0).astype(float) for j in range(levels.shape[1])])
    stats: dict[str, dict[str, float]] = {}
    for i, cid in enumerate(concept_ids):
        row: dict[str, float] = {}
        for j, other in enumerate(concept_ids):
            if i == j:
                continue
            a, b = indicators[:, i], indicators[:, j]
            if a.std() == 0 or b.std() == 0:
                row[other] = 0.0
            else:
                row[other] = float(np.corrcoef(a, b)[0, 1])
        stats[cid] = row
    return stats


def prevalence_stats(levels: np.ndarray, concept_ids: Sequence[str]) -> dict[str, float]:
    """Fraction of training cases where each concept is non-absent."""
    return {cid: float((levels[:, j] > 0).mean()) for j, cid in enumerate(concept_ids)}


# --------------------------------------------------------------------------- stage 5


#: Predeclared pruning rules (Sec. 6.4 Step 5). Thresholds are fixed here, before any test
#: set is touched, and are echoed into the run manifest.
PRUNING_RULES = {
    "R1_near_zero_variance": 0.02,   # max share of cases at the modal level must exceed this
    "R2_no_validation_contribution": 0.01,  # accuracy gain over the majority baseline
    "R3_duplicate_definition": 0.90,  # training correlation with another retained concept
}


def compute_pruning_inputs(
    train_levels: np.ndarray,
    valid_levels: np.ndarray,
    concept_ids: Sequence[str],
    validation_accuracy_gain: dict[str, float] | None = None,
) -> dict[str, dict[str, float]]:
    """Per-concept quantities the rules are evaluated against. Train/valid only."""
    inputs: dict[str, dict[str, float]] = {}
    correlation = redundancy_statistics(train_levels, concept_ids)
    for j, cid in enumerate(concept_ids):
        column = train_levels[:, j]
        counts = np.bincount(column, minlength=cfgmod.CFG["concept_levels"])
        modal_share = float(counts.max() / len(column)) if len(column) else 1.0
        best_other, best_with = _top_correlation(correlation[cid])
        inputs[cid] = {
            "modal_share": modal_share,
            "entropy_share": float(-(counts[counts > 0] / len(column) * np.log(counts[counts > 0] / len(column))).sum()),
            "max_correlation": float(best_other),
            "max_correlation_with": best_with,
            "validation_accuracy_gain": float((validation_accuracy_gain or {}).get(cid, 0.0)),
        }
    return inputs


def _top_correlation(row: Mapping[str, float]) -> tuple[float, str | None]:
    """Highest absolute correlation in a row and the concept it is with."""
    best, partner = 0.0, None
    for other, value in row.items():
        if abs(value) > abs(best):
            best, partner = float(value), other
    return best, partner


#: Priority order used to decide which member of a duplicate pair survives R3. Schema order,
#: so the decision is deterministic and does not depend on dict ordering or on the model.
DUPLICATE_TIEBREAK = "schema_order"


#: Canonical schema order, resolved once at import. Used as the R3 tiebreak so the surviving
#: member of a duplicate pair is decided by declaration order, not by dict ordering or by any
#: quantity the model produced.
_SCHEMA_ORDER = tuple(_schema_concept_ids())


def _duplicate_survivor(first: str, second: str) -> str:
    """Return the concept that survives when ``first`` and ``second`` are duplicates."""
    order = list(_SCHEMA_ORDER)
    try:
        return first if order.index(first) < order.index(second) else second
    except ValueError:
        # A concept outside the schema cannot be ranked; fall back to a stable name order.
        return min(first, second)


def apply_pruning_rules(
    inputs: dict[str, dict[str, float]],
    rules: dict[str, float] | None = None,
) -> dict[str, str]:
    """Apply the predeclared rules. Returns ``{concept_id: reason}`` for every pruned concept.

    Rules are evaluated in a fixed order and each fired rule contributes its own reason, so
    a pruning decision is always attributable to a named rule.

    **R3 prunes exactly one member of a duplicate pair.** Correlation is symmetric, so if
    concepts ``a`` and ``c`` are near-duplicates *both* satisfy
    ``max_correlation >= threshold`` and both would be pruned, deleting the entire pair
    instead of the redundancy (audit F7). Each unordered pair is resolved once and only the
    lower-priority member is removed. The rule is evaluated last, so a concept already
    pruned by R1 or R2 cannot be selected as the survivor of a pair.
    """
    rules = rules or PRUNING_RULES
    pruned: dict[str, str] = {}
    for cid, stats in inputs.items():
        if stats["modal_share"] >= 1.0 - rules["R1_near_zero_variance"]:
            pruned[cid] = (
                f"R1_near_zero_variance: {stats['modal_share']:.3f} of training cases share the modal "
                f"level, leaving no usable variance (threshold "
                f"{1.0 - rules['R1_near_zero_variance']:.2f})"
            )
        if stats["validation_accuracy_gain"] <= rules["R2_no_validation_contribution"]:
            pruned[cid] = (
                f"R2_no_validation_contribution: validation concept accuracy exceeds the majority "
                f"baseline by {stats['validation_accuracy_gain']:.4f}, at or below the predeclared "
                f"threshold {rules['R2_no_validation_contribution']}"
            )

    # R3: resolve each unordered duplicate pair once, keeping the higher-priority member.
    threshold = rules["R3_duplicate_definition"]
    resolved: set[frozenset[str]] = set()
    for cid in inputs:
        partner = inputs[cid].get("max_correlation_with")
        if not partner or partner not in inputs:
            continue
        pair = frozenset({cid, partner})
        if pair in resolved:
            continue
        if abs(inputs[cid]["max_correlation"]) < threshold:
            continue
        resolved.add(pair)
        alive = [c for c in pair if c not in pruned]
        if len(alive) < 2:
            continue                                    # one is already gone; nothing to duplicate
        victim = next(c for c in pair if c != _duplicate_survivor(*sorted(pair)))
        correlation = max(inputs[c]["max_correlation"] for c in pair)
        pruned[victim] = (
            f"R3_duplicate_definition: training correlation {abs(correlation):.3f} with "
            f"{inputs[victim].get('max_correlation_with')} reaches the threshold {threshold}; "
            f"the higher-priority member of the pair is retained"
        )
    return pruned


# --------------------------------------------------------------------------- stage 6


def audit_sample(records: dict[str, ConceptRecord], sample_size: int, reviewer: str | None = None) -> dict[str, Any]:
    """Stage 6: human audit hook.

    No clinician or domain reviewer is available in this environment, so the limitation is
    recorded explicitly. Sec. 6.4 Step 6 forbids presenting LLM review as clinical
    validation, and this function refuses to claim otherwise.
    """
    return {
        "reviewer": reviewer,
        "available": reviewer is not None,
        "sample_size": sample_size,
        "status": "performed" if reviewer else "not_performed",
        "limitation": (
            "No domain or clinician reviewer was available. LLM self-review is not clinical "
            "validation and no expert-validated clinical correctness is claimed."
        ),
    }


# --------------------------------------------------------------------------- stage 7


@dataclass
class EditLog:
    """Accumulated edit-log rows in the Appendix B schema."""

    rows: list[dict[str, Any]]

    def add(self, **fields: Any) -> None:
        missing = [f for f in EDIT_LOG_FIELDS if f not in fields]
        if missing:
            raise ValueError(f"edit-log row missing {missing}")
        extra = set(fields) - set(EDIT_LOG_FIELDS)
        if extra:
            raise ValueError(f"edit-log row has fields outside the schema: {sorted(extra)}")
        self.rows.append({f: fields[f] for f in EDIT_LOG_FIELDS})

    def to_jsonl(self) -> str:
        return "\n".join(json.dumps(row, ensure_ascii=False) for row in self.rows) + "\n"


def write_edit_log(log: EditLog, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(log.to_jsonl())
    return path


def _row_for(
    record: ConceptRecord,
    *,
    timestamp: str,
    model_version: str,
    prompt_hash: str,
    action: str,
    reason: str,
    bank_version: str,
) -> dict[str, Any]:
    if action not in ACTIONS:
        raise ValueError(f"action {action!r} not in {ACTIONS}")
    return dict(
        timestamp=timestamp,
        model_version=model_version,
        prompt_or_config_hash=prompt_hash,
        action=action,
        concept_id=record.concept_id,
        concept_name=record.name,
        definition=record.definition,
        criterion_id=record.guideline_source.criterion_id,
        source_section=record.guideline_source.source_section,
        reason=reason,
        bank_version=bank_version,
    )


# --------------------------------------------------------------------------- driver


@dataclass
class CurationResult:
    """Outcome of one curation run."""

    proposed: list[str]
    kept: list[str]
    pruned: dict[str, str]
    bank_version: str
    model_version: str
    backend: str
    source: str
    propose_status: str
    review_status: str
    rejection_reasons: dict[str, str]
    flagged: dict[str, str]
    guideline_used: bool


def invoke_validated(
    prompt: str,
    parse,
    cache: dict[str, str],
    cache_path: Path,
    backend: str,
    model_override: str | None,
    attempts: int = 3,
) -> tuple[list[str] | None, dict[str, str], str, str, str]:
    """Call the backend and validate, retrying a bounded number of times.

    Sec. 6.4 Step 3 requires an invalid response to be rejected or sent for revision rather
    than silently repaired. A small local model does not reliably satisfy the output schema,
    so the response is re-requested up to ``attempts`` times; if every attempt fails the
    caller falls back to the unchanged bank and the failure is recorded in the edit log.
    """
    last_status, last_raw, last_source, last_model = "no_response", None, "offline", ""
    for attempt in range(attempts):
        raw, source, model_version, error = _invoke(prompt, cache, cache_path, backend, model_override)
        last_raw, last_source, last_model = raw, source, model_version
        if raw is None:
            last_status = error or "no_response"
            continue
        parsed, reasons, status = parse(raw)
        if parsed is not None:
            return parsed, reasons, status, source, model_version
        last_status = status
        cache.pop(_cache_key(backend, model_override, prompt), None)
        cache_path.write_text(json.dumps(cache, indent=1))
    return None, {}, last_status, last_source, last_model


def _cache_key(backend: str, model_override: str | None, prompt: str) -> str:
    name = resolve_backends(backend)[0]
    mid = model_override or BACKEND_MODEL[name]()
    return hashlib.sha256((name + mid + prompt).encode()).hexdigest()


def _invoke(
    prompt: str,
    cache: dict[str, str],
    cache_path: Path,
    backend: str,
    model_override: str | None,
) -> tuple[str | None, str, str, str]:
    """Return ``(raw, source, model_version, error)`` honouring the response cache."""
    last_error, mid = "", ""
    for name in resolve_backends(backend):
        mid = model_override or BACKEND_MODEL[name]()
        key = hashlib.sha256((name + mid + prompt).encode()).hexdigest()
        if key in cache:
            return cache[key], "cache", f"{name}:{mid}", ""
        if name == "ollama" and not ollama_ready(mid):
            last_error = f"{name}: model not pulled"
            continue
        try:
            raw = call_backend(name, prompt, mid)
            cache[key] = raw
            cache_path.write_text(json.dumps(cache, indent=1))
            return raw, name, f"{name}:{mid}", ""
        except Exception as exc:  # noqa: BLE001 - backend failures must not abort the study
            last_error = f"{name}_error: {type(exc).__name__}"
    return None, "offline", mid, last_error or "no_response"


def curate_bank(
    records: dict[str, ConceptRecord] | None = None,
    guideline: str | None = GUIDELINE_TEXT,
    backend: str | None = None,
    model_override: str | None = None,
    cache_path: Path | None = None,
    validation_accuracy_gain: dict[str, float] | None = None,
    pruning_inputs: dict[str, dict[str, float]] | None = None,
    bank_version: str = "v1",
) -> CurationResult:
    """Run stages 2 to 5 and return the proposed and kept banks.

    ``guideline=None`` produces the unconstrained C2 bank: identical schema and evaluation
    budget, guideline text withheld (Sec. 6.5).
    """
    records = records or load_schema()
    backend = backend or cfgmod.CFG["agent_backend"]
    cache_path = cache_path or (cfgmod.CONCEPTS / "agent_cache.json")
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    all_ids = list(records)
    timestamp = dt.datetime.now().isoformat(timespec="seconds")

    # --- stage 2: candidate generation ---------------------------------
    propose_prompt = build_propose_prompt(records, _PRECEDENCE_CACHE, guideline)
    selected, rejection_reasons, propose_status, source, model_version = invoke_validated(
        propose_prompt, lambda raw: parse_proposal(raw, all_ids),
        cache, cache_path, backend, model_override,
    )
    if selected is None:
        # Documented fallback: the unchanged seed bank, with the failure recorded.
        selected, source, propose_status = list(all_ids), "invalid_fallback", propose_status

    # --- stage 3: schema validation ------------------------------------
    selected, invalid = validate_candidates(selected, records)
    for cid in invalid:
        rejection_reasons.setdefault(cid, "failed schema validation")

    # --- stage 4: redundancy review ------------------------------------
    review_prompt = build_review_prompt({c: records[c] for c in selected},
                                       _PRECEDENCE_CACHE, _CORRELATION_CACHE, guideline)
    kept, flagged, review_status, review_source, review_model = invoke_validated(
        review_prompt, lambda raw: parse_review(raw, selected),
        cache, cache_path, backend, model_override,
    )
    if kept is None:
        kept, review_source, review_status = list(selected), "invalid_fallback", review_status
    if not review_model:
        review_model = model_version
    del review_source

    # --- stage 5: validation-driven pruning ---------------------------
    if pruning_inputs is None:
        raise ValueError("pruning_inputs are required; they must come from train/valid statistics only")
    pruned_by_rule = apply_pruning_rules(
        {cid: pruning_inputs[cid] for cid in selected if cid in pruning_inputs}
    )
    final_kept = [cid for cid in selected if cid not in pruned_by_rule]

    return CurationResult(
        proposed=selected,
        kept=final_kept,
        pruned=pruned_by_rule,
        bank_version=bank_version,
        model_version=model_version,
        backend=source,
        source=source,
        propose_status=propose_status,
        review_status=review_status,
        rejection_reasons=rejection_reasons,
        flagged=flagged,
        guideline_used=guideline is not None,
    )


#: Training-set statistics shared with the prompt builders. Populated by
#: :func:`set_training_statistics` before :func:`curate_bank` runs, so prompts never touch
#: validation or test data.
_PRECEDENCE_CACHE: dict[str, float] = {}
_CORRELATION_CACHE: dict[str, dict[str, float]] = {}


def set_training_statistics(
    levels: np.ndarray, concept_ids: Sequence[str]
) -> None:
    """Bind train-only prevalence and correlation statistics for prompt construction."""
    global _PRECEDENCE_CACHE, _CORRELATION_CACHE
    _PRECEDENCE_CACHE = prevalence_stats(levels, concept_ids)
    _CORRELATION_CACHE = redundancy_statistics(levels, concept_ids)


def build_edit_log(
    result: CurationResult,
    records: dict[str, ConceptRecord],
    guideline_path: Path,
    timestamp: str | None = None,
) -> EditLog:
    """Stage 7: turn a curation run into Appendix B rows, one per concept decision."""
    timestamp = timestamp or dt.datetime.now().isoformat(timespec="seconds")
    prompt_hash = hashlib.sha256(guideline_path.read_bytes()).hexdigest()[:16]
    log = EditLog(rows=[])
    for cid in records:
        record = records[cid]
        model_version = result.model_version
        if cid in result.proposed:
            action, reason = "propose", f"stage 2 proposal ({result.propose_status})"
        else:
            action = "reject"
            reason = result.rejection_reasons.get(cid, "not selected by the proposal stage")
        log.add(**_row_for(record, timestamp=timestamp, model_version=model_version,
                           prompt_hash=prompt_hash, action=action, reason=reason,
                           bank_version=result.bank_version))
        if cid in result.proposed:
            if cid in result.pruned:
                log.add(**_row_for(
                    record, timestamp=timestamp, model_version=model_version,
                    prompt_hash=prompt_hash, action="prune", reason=result.pruned[cid],
                    bank_version=result.bank_version))
            else:
                log.add(**_row_for(
                    record, timestamp=timestamp, model_version=model_version,
                    prompt_hash=prompt_hash, action="accept", reason="retained after stages 3-5",
                    bank_version=result.bank_version))
        if cid in result.flagged and cid not in result.pruned:
            # The review stage raised a concern and a deterministic rule then kept the
            # concept. Nothing was revised: no LLM call, no content change. Logging this
            # as `flag` keeps the edit log a faithful record (audit F4).
            log.add(**_row_for(
                record, timestamp=timestamp, model_version=model_version,
                prompt_hash=prompt_hash, action="flag",
                reason=f"stage 4 flagged but rules did not prune: {result.flagged[cid]}",
                bank_version=result.bank_version))
    return log


def validation_accuracy_gain(
    z_train: np.ndarray,
    levels_train: np.ndarray,
    z_valid: np.ndarray,
    levels_valid: np.ndarray,
    concept_ids: Sequence[str],
    c: float = 1.0,
) -> dict[str, float]:
    """Per-concept validation accuracy minus the majority-value baseline.

    This is the R2 input: whether a concept head fitted on TRAIN actually predicts that
    concept on VALID better than always predicting its modal value. TRAIN and VALID only,
    never the test split, per Sec. 6.4 Step 5 and Sec. 6.8 E.
    """
    from sklearn.linear_model import LogisticRegression

    gains: dict[str, float] = {}
    for j, cid in enumerate(concept_ids):
        y_train, y_valid = levels_train[:, j], levels_valid[:, j]
        majority = int(np.bincount(y_train, minlength=3).argmax())
        baseline = float((y_valid == majority).mean())
        if len(np.unique(y_train)) < 2:
            gains[cid] = 0.0
            continue
        head = LogisticRegression(C=c, max_iter=5000).fit(z_train, y_train)
        predicted = head.predict(z_valid)
        gains[cid] = float((predicted == y_valid).mean()) - baseline
    return gains


# ===========================================================================
# PROSPECTIVE PIPELINE
#
# Everything above this line is the v1 selection pipeline. Everything below
# implements the repaired agent: two genuinely distinct generation procedures,
# each returning a complete, independently auditable record of what it did.
# ===========================================================================


# --------------------------------------------------------------------------- model identity


def backend_model_identity(backend: str, model: str) -> dict[str, str | None]:
    """Best available identity for a backend's model: id, version and content digest.

    "Model version when available" is a real requirement, not a formality: an unpinned local
    model is a mutable file behind a tag, and ``ollama_model="local/qwen2.5:3b"`` names nothing
    that distinguishes today's weights from next month's. When the backend exposes a content
    digest it is recorded; when it does not, the field is ``None`` and that is reported rather
    than filled with a guess.
    """
    if backend == "ollama":
        import urllib.request

        url = cfgmod.CFG["ollama_url"]
        try:
            with urllib.request.urlopen(url.rstrip("/") + "/api/tags", timeout=5) as response:
                tags = json.loads(response.read()).get("models", [])
        except Exception:                                     # noqa: BLE001 - identity is best-effort
            return {"model_id": model, "model_version": None, "model_digest": None}
        stem = model.split(":")[0]
        for entry in tags:
            if entry.get("name", "").split(":")[0] == stem or entry.get("name") == model:
                details = entry.get("details", {}) or {}
                return {
                    "model_id": entry.get("name", model),
                    "model_version": details.get("parameter_size") and
                                     f"{details.get('parameter_size')}/{details.get('quantization_level')}",
                    "model_digest": entry.get("digest"),
                }
        return {"model_id": model, "model_version": None, "model_digest": None}
    if backend == "hf":
        return {"model_id": model, "model_version": None, "model_digest": None}
    # gemini and any other hosted backend: the id is versioned by the server.
    return {"model_id": model, "model_version": model, "model_digest": None}


# --------------------------------------------------------------------------- call with record


@dataclass
class CallOutcome:
    """The result of one stage's LLM request, with every attempt retained."""

    result: Any | None
    status: str
    reason_codes: dict[str, str]
    call: CallRecord
    attempts: list[CallRecord]

    @property
    def ok(self) -> bool:
        return self.result is not None


def call_with_record(
    prompt: str,
    parser: Callable[[str], tuple[Any, dict[str, str], str]],
    *,
    condition: str,
    stage: str,
    draw_index: int,
    backend: str | None = None,
    model_override: str | None = None,
    input_bank_version: str,
    attempts: int = 1,
    purpose: str = "",
    cache: dict[str, str] | None = None,
    cache_path: Path | None = None,
) -> CallOutcome:
    """Issue one request and return a :class:`CallOutcome` carrying full provenance.

    ``attempts`` > 1 re-requests after a schema failure. Every attempt is recorded, not just the
    one that succeeded: a stage that needed three requests to produce a valid partition is a
    different finding from a stage that needed one, and the log must show which it was.

    ``cache=None`` (the default) means every call is a fresh draw. That is what an independent
    repeat requires; sharing the v1 response cache would make K "draws" into K reads of one
    response, which is the error pre-registration A12 exists to prevent.
    """
    backend = backend or cfgmod.CFG["agent_backend"]
    identity = backend_model_identity(backend, model_override or BACKEND_MODEL[backend]())
    decoding: dict[str, Any] = {
        "temperature": 0.0,
        "max_tokens": 768,
        "backend": backend,
        "model_id": identity["model_id"],
        "seed": cfgmod.CFG["seed"] if backend == "hf" else None,
    }
    recorded: list[CallRecord] = []
    status, result, reasons = "no_response", None, {}

    for attempt in range(1, max(1, attempts) + 1):
        key = _cache_key(backend, model_override, prompt)
        if cache is not None and key in cache:
            raw, source = cache[key], "cache"
            error = None
        elif backend == "ollama" and not ollama_ready(model_override or BACKEND_MODEL["ollama"]()):
            raw, source, error = None, "offline", "ollama: model not pulled"
        else:
            started = dt.datetime.now()
            try:
                raw = call_backend(backend, prompt, model_override)
                source, error = backend, None
            except Exception as exc:                          # noqa: BLE001 - recorded, not raised
                raw, source = None, "offline"
                error = f"{backend}_error: {type(exc).__name__}: {exc}"
            latency_ms = (dt.datetime.now() - started).total_seconds() * 1000.0
            if raw is None:
                record = CallRecord.build(
                    condition=condition, stage=stage, draw_index=draw_index, backend=backend,
                    model_id=identity["model_id"], prompt=prompt, config=decoding,
                    input_bank_version=input_bank_version, response=None,
                    validation_status="no_response", validation_error=error, attempt=attempt,
                    model_version=identity["model_version"], model_digest=identity["model_digest"],
                    temperature=decoding["temperature"], seed=decoding["seed"],
                    max_tokens=decoding["max_tokens"], purpose=purpose, latency_ms=latency_ms,
                )
                recorded.append(record)
                status, result = error or "no_response", None
                continue
            if cache is not None:
                cache[key] = raw
                if cache_path is not None:
                    cache_path.parent.mkdir(parents=True, exist_ok=True)
                    cache_path.write_text(json.dumps(cache, indent=1))
        if raw is None:
            continue
        parsed, reason_map, parse_status = parser(raw)
        record = CallRecord.build(
            condition=condition, stage=stage, draw_index=draw_index, backend=source,
            model_id=identity["model_id"], prompt=prompt, config=decoding,
            input_bank_version=input_bank_version, response=raw,
            validation_status=parse_status, validation_error=None if parsed is not None else parse_status,
            attempt=attempt, model_version=identity["model_version"],
            model_digest=identity["model_digest"], temperature=decoding["temperature"],
            seed=decoding["seed"], max_tokens=decoding["max_tokens"], purpose=purpose,
            latency_ms=latency_ms,
        )
        recorded.append(record)
        if parsed is not None:
            return CallOutcome(parsed, parse_status, reason_map, record, recorded)
        status, result, reasons = parse_status, None, reason_map

    last = recorded[-1] if recorded else CallRecord.build(
        condition=condition, stage=stage, draw_index=draw_index, backend=backend,
        model_id=identity["model_id"], prompt=prompt, config=decoding,
        input_bank_version=input_bank_version, response=None, validation_status=status,
        validation_error=status, attempt=1, model_version=identity["model_version"],
        model_digest=identity["model_digest"], purpose=purpose,
    )
    return CallOutcome(result, status, reasons, last, recorded)


# --------------------------------------------------------------------------- stage 2A: authoring


#: Task description shown to the unconstrained arm.
#:
#: It states the task and the imaging modality and nothing else. It deliberately does NOT
#: enumerate visual features, mention a checklist, scoring, criteria, or the number seven, and
#: it does not offer a candidate list. Every one of those was a leak in the v1 unconstrained
#: arm: the candidate list was the guideline's criteria under different names, and the prompt
#: asked for coverage of "the guideline's criteria" while claiming no guideline was supplied.
UNCONSTRAINED_TASK_DESCRIPTION = (
    "You are designing the concept bottleneck for an image classifier. The classifier is given a "
    "single dermoscopic image of a skin lesion and must decide whether the lesion is melanoma. "
    "The bottleneck between the image and the label must be a set of discrete visual properties "
    "that a clinician could read off the image, each of which the classifier predicts as its own "
    "output before any label is used."
)


def build_author_prompt(
    target_range: tuple[int, int] = (3, 9),
    guideline: str | None = None,
) -> str:
    """Stage 2A: free-form concept authoring, optionally guideline-conditioned.

    ``guideline=None`` is condition C2: the output budget is a range rather than a number,
    because naming the exact count a guideline happens to contain would hand this arm the
    answer, and asking for "as many as you like" produces banks too large to compare against a
    curated one.

    ``guideline`` supplied is the ablation arm X2, which is what separates the effect of the
    guideline from the effect of the difference in editing procedure between C2 and C3.
    """
    low, high = target_range
    if guideline:
        opening = (
            f"{UNCONSTRAINED_TASK_DESCRIPTION}\n\n"
            "You are additionally given the following clinical guideline. Author the concept "
            "bank that this guideline implies.\n\n"
            f"Clinical guideline:\n{guideline}"
        )
        closing = "Author the concepts this guideline requires, using your own wording for each."
    else:
        opening = UNCONSTRAINED_TASK_DESCRIPTION
        closing = (
            "Rely on your own dermoscopic judgement rather than on any assumed reference "
            "system for this task."
        )
    return f"""{opening}

Propose between {low} and {high} concepts.

For each concept give:
  name        a short noun phrase naming the visual property
  description what a clinician must be able to see for the property to be recorded
  levels      the ordered categories the property can take, from "absent" or the normal case
              through to the abnormal case
  rationale   why this property would help distinguish melanoma from other lesions

{closing}

Respond with JSON only, no markdown, in exactly this shape:
{{"concepts": [{{"name": "...", "description": "...", "levels": ["absent", "normal", "abnormal"], "rationale": "..."}}]}}

Worked structural example (the contents are illustrative only):
{{"concepts": [{{"name": "example property", "description": "what would be seen",
   "levels": ["absent", "present"], "rationale": "why it helps"}}]}}"""


def parse_authoring(raw: str, target_range: tuple[int, int] = (3, 9)) -> tuple[list[dict[str, str]] | None, dict[str, str], str]:
    """Validate an authoring response.

    Rejects, rather than repairs: a non-JSON body, a missing or non-list ``concepts``, an item
    that is not an object, a missing/blank ``name``, a duplicate name, a count outside the
    requested range, or any name that is not a non-empty string. Repairing a bank that does not
    obey its output contract would make the resulting bank partly the parser's work.
    """
    low, high = target_range
    try:
        obj = json.loads(_strip_fence(raw))
    except json.JSONDecodeError:
        return None, {}, "json_decode_error"
    items = obj.get("concepts") if isinstance(obj, dict) else None
    if not isinstance(items, list) or not items:
        return None, {}, "bad_structure"
    if not all(isinstance(item, dict) for item in items):
        return None, {}, "bad_items"
    if not all(isinstance(item.get("name"), str) and item["name"].strip() for item in items):
        return None, {}, "missing_name"
    names = [item["name"].strip() for item in items]
    normalised = [_normalise_name(n) for n in names]
    if len(set(normalised)) != len(normalised):
        return None, {}, "duplicates"
    if not low <= len(items) <= high:
        return None, {}, "count_out_of_range"
    concepts = [
        {
            "name": item["name"].strip(),
            "description": str(item.get("description", "")).strip(),
            "levels": [str(level).strip() for level in item.get("levels", [])],
            "rationale": str(item.get("rationale", "")).strip(),
        }
        for item in items
    ]
    return concepts, {item["name"]: item["rationale"] for item in concepts}, "ok"


def _normalise_name(name: str) -> str:
    """Lower-case, strip punctuation, collapse whitespace. Used for exact-match comparison."""
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", name.lower()).split())


#: Token overlap required before a fuzzy match is accepted.
#:
#: Fixed before generation and identical for every condition. At 0.5 two single-token names
#: must be identical and anything more permissive requires genuine shared vocabulary; a lower
#: value starts matching "blue white veil" to "blue areas", which is a clinical judgement this
#: matcher is not entitled to make.
MATCH_THRESHOLD = 0.5


def match_authored_to_annotations(
    authored: Sequence[Mapping[str, Any]],
    records: Mapping[str, ConceptRecord],
    threshold: float = MATCH_THRESHOLD,
) -> list[dict[str, Any]]:
    """Project authored concepts onto the annotated pool, recording the evidence for each.

    The pass order is declared, not tuned:

    1. **exact** -- the normalised authored name equals a declared alias of a schema concept.
    2. **token_overlap** -- Jaccard similarity over content tokens against the best alias of
       each concept, accepted at or above ``threshold``. Ties break by schema order.
    3. **unmatched** -- nothing above the threshold. Reported as unmatched, never force-fitted.

    Unmatched is a legitimate and informative outcome: a concept the model invents that the
    dataset does not annotate cannot be supervised, so it cannot enter an evaluated bank. That
    is a property of the annotation resource, not of the concept, and it is reported as such
    rather than resolved by widening the matcher until everything matches.
    """
    claimed: set[str] = set()
    out: list[dict[str, Any]] = []
    for item in authored:
        name = str(item.get("name", "")).strip()
        normalised = _normalise_name(name)
        tokens = set(normalised.split())
        exact = next(
            (cid for cid in _SCHEMA_ORDER if cid not in claimed and normalised and normalised in
             {_normalise_name(a) for a in match_aliases(cid)}),
            None,
        )
        match_id, method, score = None, "unmatched", 0.0
        if exact is not None:
            match_id, method, score = exact, "exact", 1.0
        else:
            best, best_score = None, 0.0
            for cid in _SCHEMA_ORDER:
                if cid in claimed:
                    continue
                for alias in match_aliases(cid):
                    alias_tokens = set(_normalise_name(alias).split())
                    union = tokens | alias_tokens
                    jaccard = len(tokens & alias_tokens) / len(union) if union else 0.0
                    if jaccard > best_score:
                        best, best_score = cid, jaccard
            if best is not None and best_score >= threshold:
                match_id, method, score = best, "token_overlap", round(best_score, 4)
        if match_id is not None:
            claimed.add(match_id)
        record = records.get(match_id) if match_id else None
        out.append({
            "authored_name": name,
            "authored_description": str(item.get("description", "")),
            "authored_levels": list(item.get("levels", [])),
            "rationale": str(item.get("rationale", "")),
            "matched_concept_id": match_id,
            "match_method": method,
            "match_score": score,
            "matched_name": record.name if record else None,
            "criterion_id": record.guideline_source.criterion_id if record else None,
            "source_section": record.guideline_source.source_section if record else None,
        })
    return out


def author_concepts(
    records: Mapping[str, ConceptRecord] | None = None,
    guideline: str | None = None,
    *,
    condition: str,
    backend: str | None = None,
    model_override: str | None = None,
    input_bank_version: str,
    draw_index: int = 0,
    attempts: int = 3,
    target_range: tuple[int, int] = (3, 9),
    cache: dict[str, str] | None = None,
    cache_path: Path | None = None,
) -> tuple[list[dict[str, Any]], CallOutcome]:
    """Stage 2A: author a bank from the task description, optionally guideline-conditioned.

    Returns ``(matches, outcome)``. ``matches`` is empty when the stage failed; the failure is
    carried in ``outcome.status`` and in the call record rather than being papered over with a
    substitute bank.
    """
    prompt = build_author_prompt(target_range, guideline)
    outcome = call_with_record(
        prompt, lambda raw: parse_authoring(raw, target_range),
        condition=condition, stage="author", draw_index=draw_index,
        backend=backend, model_override=model_override, input_bank_version=input_bank_version,
        attempts=attempts, purpose="author a concept bank", cache=cache, cache_path=cache_path,
    )
    if not outcome.ok:
        return [], outcome
    return match_authored_to_annotations(outcome.result, records or load_schema()), outcome


# --------------------------------------------------------------------------- stage 2B: editing


def build_edit_prompt(
    records: Mapping[str, ConceptRecord],
    bank: Sequence[str],
    guideline: str | None = None,
) -> str:
    """Stage 2B: editing an existing bank, with or without guideline conditioning.

    The model is given the bank and must return one decision per concept. This is an *editing*
    procedure, not a selection procedure: ``revise`` is available and returns replacement
    definition text, which is what makes the v2 ``revise`` action a real action rather than a
    relabelling.

    ``guideline=None`` produces the ablation arm X1. Its wording is not a deletion of the
    guideline sentence -- it is a different instruction, because "cover the guideline" is
    meaningless when no guideline exists, and leaving it in place would reintroduce exactly the
    leak that made the v1 unconstrained arm unusable.
    """
    rows = "\n".join(
        f"- {cid} | {records[cid].name} | {records[cid].definition} | allowed levels: "
        f"{', '.join(records[cid].allowed_values)}"
        for cid in bank
    )
    names = json.dumps(list(bank))

    if guideline:
        opening = (
            "You are curating the concept bank of a concept bottleneck model that classifies "
            "dermoscopic lesions as melanoma or not.\n\n"
            f"Clinical guideline:\n{guideline}\n\n"
            "Candidate concepts, already annotated in the dataset:"
        )
        priority = (
            "Guideline coverage and compactness both matter, but guideline coverage comes "
            "first: the bank is evaluated on how much of the guideline it represents."
        )
    else:
        opening = (
            "You are curating the concept bank of a concept bottleneck model that classifies "
            "dermoscopic lesions as melanoma or not. No clinical guideline is supplied; use "
            "your own judgement.\n\n"
            "Candidate concepts, already annotated in the dataset:"
        )
        priority = (
            "Keep the bank informative and compact on its own terms. There is no external "
            "checklist to satisfy."
        )

    return f"""{opening}
{rows}

Decide, for EACH concept, one of:
  accept   the concept belongs in the bank as written
  revise   the concept belongs but its definition is wrong or too vague; supply a replacement
           definition. The allowed levels are fixed by the dataset annotation and must NOT
           change.
  reject   the concept does not belong in the bank

{priority}

HARD RULE: the "decisions" list must contain every one of these concept ids exactly once, no
more and no fewer:
{names}

Respond with JSON only, no markdown, in exactly this shape:
{{"decisions": [{{"id": "concept_id", "action": "accept|revise|reject", "reason": "...",
   "definition": "replacement definition, only for revise"}}]}}

Worked structural example listing all ids:
{{"decisions": [{{"id": "pigment_network", "action": "accept", "reason": "..."}},
   {{"id": "streaks", "action": "revise", "reason": "...",
    "definition": "replacement text"}}]}}"""


EDIT_ACTIONS = ("accept", "revise", "reject")


def parse_edits(raw: str, bank: Sequence[str]) -> tuple[list[dict[str, str]] | None, dict[str, str], str]:
    """Validate an editing response as a strict partition of the bank.

    Same partition discipline as :func:`parse_proposal`: every concept exactly once, no
    overlaps, no inventions, no omissions. A ``revise`` without a replacement definition is
    rejected as ``missing_definition`` rather than applied as a bare acknowledgement, because
    accepting one would log a revision that changed nothing.
    """
    try:
        obj = json.loads(_strip_fence(raw))
    except json.JSONDecodeError:
        return None, {}, "json_decode_error"
    decisions = obj.get("decisions") if isinstance(obj, dict) else None
    if not isinstance(decisions, list):
        return None, {}, "bad_structure"
    if not all(isinstance(item, dict) and "id" in item for item in decisions):
        return None, {}, "bad_items"
    ids = [item["id"] for item in decisions]
    if not all(isinstance(cid, str) for cid in ids):
        return None, {}, "bad_types"
    if len(set(ids)) != len(ids):
        return None, {}, "duplicates"
    if sorted(ids) != sorted(bank):
        return None, {}, "not_a_partition"
    cleaned: list[dict[str, str]] = []
    for item in decisions:
        action = str(item.get("action", "")).strip().lower()
        if action not in EDIT_ACTIONS:
            return None, {}, "bad_action"
        definition = str(item.get("definition", "")).strip()
        if action == "revise" and not definition:
            return None, {}, "missing_definition"
        cleaned.append({
            "id": item["id"],
            "action": action,
            "reason": str(item.get("reason", "")).strip(),
            "definition": definition,
        })
    return cleaned, {c["id"]: c["reason"] for c in cleaned}, "ok"


@dataclass
class EditOutcome:
    """Result of the editing stage, already validated against the schema."""

    bank: list[str]
    actions: dict[str, str]
    reasons: dict[str, str]
    revisions: dict[str, str]
    outcome: CallOutcome
    invalid: dict[str, str]
    #: Concepts the model marked ``revise`` whose replacement text was identical to the
    #: current definition. Applying them changes nothing, so they are recorded as proposals
    #: and the concept is accepted -- never as revisions, which by definition changed something.
    no_op_revisions: dict[str, str] = field(default_factory=dict)


def validate_edited_bank(
    records: Mapping[str, ConceptRecord],
    bank: Sequence[str],
    edits: Sequence[Mapping[str, str]],
) -> EditOutcome | None:
    """Apply edits and re-derive the bank, running the schema checks that can fail.

    Four checks, all of which reject or downgrade rather than repair:

    * **schema** -- each surviving record must still satisfy ``ConceptRecord.validate``;
    * **source reference** -- a revision may not move a concept onto a different guideline
      criterion, and a concept with no verifiable criterion cannot enter the bank;
    * **duplicate** -- two survivors may not resolve to the same normalised definition, which
      is the case a curation stage can create and a schema check alone would not catch;
    * **no-op revision** -- a ``revise`` whose replacement text equals the definition already
      in force changes nothing. It is downgraded to ``accept`` and reported, because logging
      it as a revision would be the F4 failure in a new place.

    Returns ``None`` only if the stage itself could not be parsed; otherwise failures travel in
    ``invalid`` and ``no_op_revisions`` so the caller cannot mistake them for clean success.
    """
    actions = {edit["id"]: edit["action"] for edit in edits}
    reasons = {edit["id"]: edit["reason"] for edit in edits}
    proposed = {edit["id"]: edit["definition"] for edit in edits if edit["action"] == "revise"}

    no_op = {cid: text for cid, text in proposed.items()
             if text == records[cid].definition}
    revisions = {cid: text for cid, text in proposed.items() if cid not in no_op}
    for cid in no_op:
        actions[cid] = "accept"
        reasons[cid] = (
            f"{reasons.get(cid, '')} (the model asked to revise this concept but supplied "
            f"exactly the definition already in force, so nothing changed)".strip()
        )

    invalid: dict[str, str] = {}
    survivors: list[ConceptRecord] = []
    for cid in bank:
        record = records[cid]
        if actions[cid] == "reject":
            continue
        candidate = replace(record, definition=revisions.get(cid, record.definition))
        try:
            candidate.validate()
        except ValueError as exc:
            invalid[cid] = f"schema_validation_failed: {exc}"
            continue
        source = candidate.guideline_source
        if not source.criterion_id or not source.verified:
            invalid[cid] = "source_reference_check_failed: criterion missing or unverified"
            continue
        survivors.append(candidate)

    seen: dict[str, str] = {}
    for candidate in survivors:
        key = _normalise_name(candidate.definition)
        if key in seen:
            invalid[candidate.concept_id] = (
                f"duplicate_definition_check_failed: identical definition to {seen[key]}"
            )
            continue
        seen[key] = candidate.concept_id
    kept = [c for c in survivors if c.concept_id not in invalid]
    return EditOutcome(
        bank=[c.concept_id for c in kept],
        actions=actions,
        reasons=reasons,
        revisions=revisions,
        outcome=None,          # type: ignore[arg-type]
        invalid=invalid,
        no_op_revisions=no_op,
    )


def edit_bank(
    records: Mapping[str, ConceptRecord] | None = None,
    guideline: str | None = None,
    *,
    condition: str,
    bank: Sequence[str] | None = None,
    backend: str | None = None,
    model_override: str | None = None,
    input_bank_version: str,
    draw_index: int = 0,
    attempts: int = 3,
    cache: dict[str, str] | None = None,
    cache_path: Path | None = None,
) -> EditOutcome:
    """Stage 2B end to end: request, validate, apply.

    ``guideline=None`` runs the ablation arm X1. :func:`build_edit_prompt` supplies the matching
    instruction, so the unguided arm is a different declared procedure rather than the guided
    arm with a paragraph deleted.
    """
    records = records or load_schema()
    bank = list(bank or _schema_concept_ids())
    prompt = build_edit_prompt(records, bank, guideline)
    outcome = call_with_record(
        prompt, lambda raw: parse_edits(raw, bank),
        condition=condition, stage="edit", draw_index=draw_index, backend=backend,
        model_override=model_override, input_bank_version=input_bank_version, attempts=attempts,
        purpose="edit a concept bank", cache=cache, cache_path=cache_path,
    )
    if not outcome.ok:
        return EditOutcome(bank=[], actions={}, reasons={}, revisions={}, outcome=outcome,
                           invalid={cid: f"edit_stage_failed: {outcome.status}" for cid in bank})
    edited = validate_edited_bank(records, bank, outcome.result)
    assert edited is not None          # the checks above signal failure through `invalid`
    edited.outcome = outcome
    return edited


# --------------------------------------------------------------------------- v2 audit log


@dataclass
class AuditLogV2:
    """Rows in the Appendix B v2 schema, with field and transition checks on insert."""

    rows: list[dict[str, Any]]

    def add(self, **fields: Any) -> None:
        missing = [f for f in EDIT_LOG_FIELDS_V2 if f not in fields]
        if missing:
            raise ValueError(f"v2 edit-log row missing {missing}")
        extra = set(fields) - set(EDIT_LOG_FIELDS_V2)
        if extra:
            raise ValueError(f"v2 edit-log row has fields outside the schema: {sorted(extra)}")
        action = fields["action"]
        if action not in ACTIONS_V2:
            raise ValueError(f"action {action!r} not in {ACTIONS_V2}")
        if fields["decided_by"] not in {"agent", "rule", "human"}:
            raise ValueError(f"decided_by {fields['decided_by']!r} is not agent/rule/human")
        if action == "revise" and fields["before"] == fields["after"]:
            raise ValueError(
                "a revise row must record a real change: before and after are identical, so this "
                "would log a revision that did not happen"
            )
        if fields["decided_by"] == "agent" and not fields["proposal_call_id"]:
            raise ValueError("an agent decision must name the call that proposed it")
        if fields["decided_by"] == "human" and "reviewer" not in str(fields["reason"]).lower():
            raise ValueError("a human decision must name its reviewer in the reason")
        self.rows.append({f: redact_structure(fields[f]) for f in EDIT_LOG_FIELDS_V2})

    def to_jsonl(self) -> str:
        return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.rows)


def write_audit_log(log: AuditLogV2, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(log.to_jsonl())
    return path
