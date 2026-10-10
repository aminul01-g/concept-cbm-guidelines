"""Logged, constrained LLM-agent concept curation (final proposal Sec. 6.4).

The proposal specifies seven stages. This module implements all of them:

1. Guideline ingestion      -- :func:`load_guideline`
2. Candidate generation     -- ``propose`` (LLM); this stage was entirely absent before
3. Schema validation        -- :func:`validate_candidates`
4. Redundancy review        -- ``review`` (LLM) + :func:`redundancy_statistics`
5. Validation-driven pruning-- :func:`apply_pruning_rules` (deterministic rules, train/valid only)
6. Human audit              -- :func:`audit_sample` (flagged when no reviewer is available)
7. Versioned logging        -- :func:`write_edit_log` in the Appendix B schema

Stage 5 is deliberately *not* delegated to the LLM. Sec. 6.4 Step 5 requires pruning to
follow "predefined training/validation rules", and Sec. 6.8 E forbids using test-set
intervention outcomes to select concepts.

**On O2's five actions.** Sec. 2.2 names propose / accept / revise / reject / prune. Four are
implemented. ``revise`` is not, because no revision occurs -- see the note on
:data:`ACTIONS`. Logging a stage-4 flag as ``revise`` would record a decision that never
happened in the one artifact whose purpose is to let a reader check exactly that
(audit F4).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

import numpy as np

from . import config as cfgmod
from .schema import (
    SCHEMA_VERSION,
    ConceptRecord,
    GuidelineSource,
    concept_ids as _schema_concept_ids,
    criterion_weight,
    load_schema,
)

EDIT_LOG_FIELDS = (
    "timestamp", "model_version", "prompt_or_config_hash", "action", "concept_id",
    "concept_name", "definition", "criterion_id", "source_section", "reason", "bank_version",
)

#: Actions an edit-log row may carry.
#:
#: O2 (Sec. 2.2) and Sec. 6.4 Step 3 name five actions, including ``revise``. ``revise`` is
#: **not** declared here because no revision occurs: no LLM call is made, and no definition,
#: criterion mapping or allowed-value set is changed. The previous log emitted ``revise`` for
#: concepts that stage 4 flagged and the pruning rules declined to remove, which recorded a
#: decision that never happened in the artifact that is the sole evidence for Contribution 2
#: (audit F4). ``flag`` records exactly what occurs: the review stage raised a concern that a
#: deterministic rule then resolved by keeping the concept.
#:
#: ``revise`` should be added back when, and only when, a real revision path exists -- an LLM
#: call that returns modified content which is then applied and logged.
ACTIONS = ("propose", "accept", "flag", "reject", "prune")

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
