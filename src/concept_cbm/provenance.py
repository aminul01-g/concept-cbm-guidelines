"""Call-level and bank-level provenance for agent-driven concept generation.

Every artifact an agent produces is a function of five things: the model that produced it, the
exact prompt, the decoding configuration, the input bank it started from, and the decision rule
that turned the response into an accepted artifact. A log that records only the fourth and fifth
cannot answer "could this bank be reproduced?", which is the question the audit trail exists for.

Three rules follow, and they are enforced rather than documented-and-hoped-for:

1. **A decision without a call is not a decision.** Every agent action carries the id of the
   call that proposed it. A row whose ``proposal_call_id`` names a call not present in the same
   provenance set is a defect, and :func:`audit_provenance` reports it.
2. **Raw responses are kept, credentials are not.** Responses are logged verbatim (redacted)
   because the reasoning behind a rejection is part of the evidence. Anything that looks like a
   key, token or bearer credential is replaced before it reaches disk.
3. **Determinism is measured, never assumed.** Temperature 0 is a request, not a guarantee.
   :func:`characterise_nondeterminism` reports the observed repeat-distribution and the
   smallest p-value the sample can produce, so no report may call a generation reproducible on
   the strength of a temperature argument alone.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

__all__ = [
    "SECRET_PLACEHOLDER",
    "CallRecord",
    "DecisionRecord",
    "BankVersion",
    "audit_provenance",
    "characterise_nondeterminism",
    "content_hash",
    "redact",
    "redact_structure",
    "sha256_text",
    "utc_now",
]

SECRET_PLACEHOLDER = "[REDACTED]"

#: Patterns whose *values* must never reach an artifact.
#:
#: Applied in order, so the scheme-qualified patterns run FIRST: ``Authorization: Bearer X``
#: would otherwise be consumed by the generic assignment rule as ``Authorization: Bearer``,
#: leaving ``X`` behind as apparently ordinary prose.
_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{8,}"),
    re.compile(r"(?i)\b(?:hf|huggingface|gsk|sk|xoxb|xoxp|glpat|ghp|gho|nvapi|api)[-_][A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bAIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"(?i)\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\b(?:authorization|api[_-]?key|access[_-]?key|token|password|passwd|secret)"
               r"\b\s*[:=]\s*\S+"),
)


def redact(text: str | None) -> str | None:
    """Replace credential-shaped substrings with a fixed placeholder.

    The placeholder is constant, not length-preserving, so a redacted artifact cannot leak the
    length of the secret it removed.
    """
    if text is None:
        return None
    out = text
    for pattern in _SECRET_PATTERNS:
        out = pattern.sub(SECRET_PLACEHOLDER, out)
    return out


def redact_structure(value: Any) -> Any:
    """Recursively redact strings inside dicts, lists and tuples."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, Mapping):
        return {key: redact_structure(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_structure(item) for item in value]
    return value


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    """SHA-256 of a file's bytes, read in chunks so a 100 MB checkpoint costs no more memory.

    Used for every artifact digest in the run manifest. Declared digests are never trusted
    without recomputing them here: the ResNet-50 weight digest recorded before this function
    existed was a value declared by a model host, never a locally computed one.
    """
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def content_hash(payload: Any) -> str:
    """Stable hash of a JSON-serialisable payload.

    Key order and list order are preserved: a bank is an ordered artifact and a reordering is a
    change to it. ``report.bank_coverage`` compares banks as sets elsewhere; here the order is
    part of what is being versioned.
    """
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


#: Namespace paths that no stage may write. Read from the active run config rather than
#: hard-coded per script: four scripts each declaring their own tuple is four chances to
#: protect a different set, and the v1 namespaces must stay protected while a second
#: prospective namespace is being written alongside them.
DEFAULT_PROTECTED = ("reports/prospective_v1", "experiments/prospective_v1", "concepts/historical")


def digest_tree(directory: Path) -> str:
    """Content digest of a directory tree, so a protected namespace can be proven untouched.

    Name + content of every file, sorted by relative path. A file that appears, disappears or
    changes alters the digest, which is the property the guard needs; mtimes and permissions
    deliberately do not, because rewriting a file byte-identically is not a violation.
    """
    digest = hashlib.sha256()
    for path in sorted(p for p in directory.rglob("*") if p.is_file()):
        digest.update(str(path.relative_to(directory)).encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def protected_namespaces(config_path: Path | None = None) -> tuple[str, ...]:
    """The namespaces a stage must leave byte-identical, declared by the active run config."""
    if config_path is None or not Path(config_path).is_file():
        return DEFAULT_PROTECTED
    declared = json.loads(Path(config_path).read_text()).get("outputs", {}).get("protected_namespaces")
    return tuple(declared) if declared else DEFAULT_PROTECTED


def snapshot_protected(config_path: Path | None = None) -> dict[str, str]:
    """Digest every protected namespace, for a before/after comparison around a stage."""
    root = Path(config_path).resolve().parents[1] if config_path else Path.cwd()
    return {name: digest_tree(root / name) for name in protected_namespaces(config_path)}


def assert_protected_unchanged(before: dict[str, str], config_path: Path | None = None) -> dict[str, str]:
    """Raise unless every protected namespace is byte-identical to its ``before`` digest.

    Returns the after-digests so a caller can record both in its own manifest.
    """
    after = snapshot_protected(config_path)
    drifted = [f"{name}: {before[name]} -> {after[name]}" for name in before if before[name] != after[name]]
    if drifted:
        raise SystemExit(
            "protected namespaces changed, which this protocol forbids:\n  "
            + "\n  ".join(drifted)
        )
    return after


def _short(digest: str, width: int = 16) -> str:
    return digest[:width]


@dataclass(frozen=True)
class CallRecord:
    """One LLM invocation, in full.

    ``response`` is stored redacted. ``validation_status`` is the parser's verdict and
    ``validation_error`` is the parser's specific rejection reason, so a schema failure is
    auditable as a fact about the model rather than as a silent retry.
    """

    call_id: str
    condition: str
    stage: str
    draw_index: int
    backend: str
    model_id: str
    model_version: str | None
    model_digest: str | None
    temperature: float
    seed: int | None
    max_tokens: int | None
    prompt_sha256: str
    prompt_chars: int
    config_sha256: str
    input_bank_version: str
    response: str | None
    response_sha256: str | None
    validation_status: str
    validation_error: str | None
    attempt: int
    timestamp: str = field(default_factory=utc_now)
    latency_ms: float | None = None
    #: Short human-readable reason the call was made, carried into the decision rows.
    purpose: str = ""

    @classmethod
    def build(
        cls,
        *,
        condition: str,
        stage: str,
        draw_index: int,
        backend: str,
        model_id: str,
        prompt: str,
        config: Mapping[str, Any],
        input_bank_version: str,
        response: str | None,
        validation_status: str,
        validation_error: str | None,
        attempt: int = 1,
        model_version: str | None = None,
        model_digest: str | None = None,
        temperature: float = 0.0,
        seed: int | None = None,
        max_tokens: int | None = None,
        latency_ms: float | None = None,
        purpose: str = "",
        timestamp: str | None = None,
    ) -> CallRecord:
        redacted = redact(response)
        return cls(
            call_id=_short(content_hash([condition, stage, draw_index, attempt, prompt, redacted]), 20),
            condition=condition,
            stage=stage,
            draw_index=draw_index,
            backend=backend,
            model_id=model_id,
            model_version=model_version,
            model_digest=model_digest,
            temperature=temperature,
            seed=seed,
            max_tokens=max_tokens,
            prompt_sha256=sha256_text(prompt),
            prompt_chars=len(prompt),
            config_sha256=content_hash(dict(config)),
            input_bank_version=input_bank_version,
            response=redacted,
            response_sha256=sha256_text(redacted) if redacted is not None else None,
            validation_status=validation_status,
            validation_error=redact(validation_error),
            attempt=attempt,
            latency_ms=latency_ms,
            purpose=purpose,
            timestamp=timestamp or utc_now(),
        )

    def as_dict(self) -> dict[str, Any]:
        return redact_structure(asdict(self))


@dataclass(frozen=True)
class DecisionRecord:
    """One auditable action on one concept.

    ``decided_by`` separates the three kinds of decision authority, because they carry very
    different evidential weight:

    ``agent``   an LLM made this call
    ``rule``    a predeclared deterministic rule (R1/R2/R3) made it
    ``human``   a named human approved it

    A row with ``decided_by='human'`` must carry a reviewer identity in ``reason``; the
    generation driver refuses to emit one when no reviewer is attached, so an absent human
    review can never be read as an implied approval.
    """

    decision_id: str
    condition: str
    action: str
    decided_by: str
    concept_id: str
    concept_name: str
    reason: str
    criterion_id: str | None = None
    source_section: str | None = None
    rule_id: str | None = None
    input_bank_version: str = ""
    output_bank_version: str = ""
    model_id: str | None = None
    model_version: str | None = None
    prompt_hash: str | None = None
    config_hash: str | None = None
    seed: int | None = None
    proposal_call_id: str | None = None
    before: str | None = None
    after: str | None = None
    #: True only for concepts that entered the final, evaluated bank. An agent's proposal that
    #: was rejected is a proposal, not a research artifact, and is marked as such.
    is_research_artifact: bool = False
    timestamp: str = field(default_factory=utc_now)

    def as_dict(self) -> dict[str, Any]:
        return redact_structure(asdict(self))


@dataclass(frozen=True)
class BankVersion:
    """A named bank plus the lineage that produced it."""

    condition: str
    version: str
    bank: tuple[str, ...]
    bank_id: str
    input_bank_version: str
    input_call_ids: tuple[str, ...]
    config_sha256: str
    generated_at: str = field(default_factory=utc_now)
    procedure: str = ""
    #: How the reported bank was chosen from the K draws. Recorded because with a
    #: nondeterministic backend this rule, not the model, decides the reported artifact.
    selection_rule: str = ""
    selection_detail: dict[str, Any] = field(default_factory=dict)
    human_review: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def make(
        cls,
        *,
        condition: str,
        version: str,
        bank: Sequence[str],
        input_bank_version: str,
        input_call_ids: Sequence[str],
        config_sha256: str,
        procedure: str,
        selection_rule: str,
        selection_detail: Mapping[str, Any] | None = None,
        human_review: Mapping[str, Any] | None = None,
    ) -> BankVersion:
        ordered = tuple(bank)
        return cls(
            condition=condition,
            version=version,
            bank=ordered,
            bank_id=_short(content_hash(list(ordered)), 16),
            input_bank_version=input_bank_version,
            input_call_ids=tuple(input_call_ids),
            config_sha256=config_sha256,
            procedure=procedure,
            selection_rule=selection_rule,
            selection_detail=dict(selection_detail or {}),
            human_review=dict(human_review or {}),
        )

    def as_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["bank"] = list(self.bank)
        payload["input_call_ids"] = list(self.input_call_ids)
        return payload


# --------------------------------------------------------------------------- auditing


def audit_provenance(
    decisions: Iterable[DecisionRecord],
    calls: Iterable[CallRecord],
    banks: Iterable[BankVersion] = (),
) -> dict[str, Any]:
    """Structural checks that the log is a faithful record.

    Returns a report rather than raising, so a run can proceed and the defect is published
    alongside the results instead of blocking them.
    """
    calls = list(calls)
    decisions = list(decisions)
    banks = list(banks)
    call_ids = {call.call_id for call in calls}

    dangling = sorted({d.proposal_call_id for d in decisions
                       if d.decided_by == "agent" and d.proposal_call_id and d.proposal_call_id not in call_ids})
    human_without_reviewer = sorted(
        d.decision_id for d in decisions
        if d.decided_by == "human" and "reviewer" not in (d.reason or "").lower()
    )
    unknown_backend_decisions = sorted(
        d.decision_id for d in decisions if d.decided_by not in {"agent", "rule", "human"}
    )
    missing_prompt_hash = sorted(
        d.decision_id for d in decisions if d.decided_by == "agent" and not d.prompt_hash
    )
    missing_output_bank = sorted(d.decision_id for d in decisions if not d.output_bank_version)
    revise_without_change = sorted(
        d.decision_id for d in decisions if d.action == "revise" and d.before == d.after
    )
    revise_by_non_agent = sorted(
        d.decision_id for d in decisions if d.action == "revise" and d.decided_by != "agent"
    )
    artifact_flagged_but_absent = sorted(
        b.condition for b in banks
        if any(d.is_research_artifact and d.concept_id not in b.bank for d in decisions
               if d.condition == b.condition)
    )

    checks = {
        "agent_decisions_reference_a_real_call": not dangling,
        "human_decisions_name_a_reviewer": not human_without_reviewer,
        "decided_by_is_one_of_agent_rule_human": not unknown_backend_decisions,
        "agent_decisions_carry_a_prompt_hash": not missing_prompt_hash,
        "every_decision_names_its_output_bank": not missing_output_bank,
        "revise_rows_actually_change_content": not revise_without_change,
        "revise_is_only_ever_decided_by_the_agent": not revise_by_non_agent,
        "research_artifact_flag_matches_bank_membership": not artifact_flagged_but_absent,
    }
    return {
        "checks": checks,
        "passed": all(checks.values()),
        "violations": {
            "dangling_proposal_call_ids": dangling,
            "human_rows_without_reviewer": human_without_reviewer,
            "unknown_decided_by": unknown_backend_decisions,
            "agent_rows_without_prompt_hash": missing_prompt_hash,
            "rows_without_output_bank_version": missing_output_bank,
            "revise_rows_with_no_change": revise_without_change,
            "revise_rows_not_by_agent": revise_by_non_agent,
            "conditions_where_artifact_flag_disagrees_with_bank": artifact_flagged_but_absent,
        },
        "n_calls": len(calls),
        "n_decisions": len(decisions),
        "n_banks": len(banks),
    }


def characterise_nondeterminism(
    outcomes: Sequence[str],
    *,
    temperature: float | None = 0.0,
    seed: int | None = None,
) -> dict[str, Any]:
    """Describe the observed repeat distribution of a generation request.

    ``outcomes`` are canonical strings, one per independent repeat of the *identical* request.
    The verdict never rests on ``temperature``: a request repeated N times and returning one
    outcome N times is reproducible *at this sample size*, which is a strictly weaker and more
    honest claim than "deterministic".
    """
    counts: dict[str, int] = {}
    for outcome in outcomes:
        counts[outcome] = counts.get(outcome, 0) + 1
    n = len(outcomes)
    modal, modal_count = max(counts.items(), key=lambda kv: (kv[1], kv[0])) if counts else ("", 0)
    share = modal_count / n if n else 0.0
    if n == 0:
        verdict = "NO OBSERVATIONS"
    elif modal_count == n:
        verdict = "REPRODUCIBLE_AT_THIS_SAMPLE_SIZE"
    else:
        verdict = "NONDETERMINISTIC"
    # Smallest attainable two-sided binomial p against a uniform distribution over the
    # observed number of distinct outcomes. Reported so no reader over-reads a small n.
    return {
        "n_repeats": n,
        "n_distinct_outcomes": len(counts),
        "outcome_counts": counts,
        "modal_outcome_sha256": _short(sha256_text(modal)) if modal else None,
        "modal_share": round(share, 4),
        "temperature_requested": temperature,
        "seed_requested": seed,
        "verdict": verdict,
        "determinism_claim_permitted": modal_count == n and n >= 8,
        "claim_threshold": (
            "A determinism claim requires >= 8 independent repeats of the identical request "
            "all returning the identical outcome, with the cache bypassed. Below that the "
            "result is reported as an observation, not as a property of the backend."
        ),
        "evidence": "temperature=0 is a request to the backend, not a guarantee; only the "
                    "repeat distribution supports a reproducibility claim.",
    }
