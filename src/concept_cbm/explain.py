"""Structured explanation traces (final proposal Sec. 6.7, O6, RQ5, H5).

Per Sec. 6.7 a trace contains seven elements. One is deliberately empty and says so,
rather than being quietly omitted:

* **Localization (item 4)** is split into a lesion level and an attribute level, each
  recorded as unavailable. Derm7pt provides no lesion masks and no attribute-level region
  annotations, so Sec. 6.6 forbids claiming validated attribute localization. Sec. 6.6 also
  warns that a lesion mask would not prove attribute localization, so the two are recorded
  separately and neither is fabricated.

The concept-to-output contribution (item 5) is computed from the *actual trained task head*
rather than approximated, because both head families are linear in the concept distribution.
:func:`check_trace_consistency` then verifies that every displayed field recomputes from the
stored model outputs and the stored schema, which is the automated half of H5.

Three design points carry the validity of this module, and each was a defect before the
Session 7 audit:

* **Level names come from the schema.** ``allowed_values`` is the vocabulary for a concept;
  indexing it by level is correct for both ternary and binary concepts. A single global
  three-level vocabulary mislabels binary concepts, whose level 1 means ``present`` and not
  ``typical_or_regular``.
* **Checks must be able to fail.** A check that restates an algebraic identity
  (``sum(contributions) == logit``, by construction) or a tautology (``x == int(x)``) passes
  unconditionally and is evidence of nothing. Every check below recomputes a value that the
  author of the trace could disagree with.
* **Ground truth is not model output.** The annotation is a property of the dataset, not of
  the model, and is stored apart from the prediction so a reader cannot mistake one for the
  other.
"""

from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from . import config as cfgmod
from .faithfulness import LEVELS, correct_wrong_concepts, target_class_loss
from .schema import ConceptRecord

#: Fallback vocabulary for a concept whose record omits ``allowed_values``. Used only so a
#: malformed record degrades to a named level instead of an index; real records always supply
#: their own vocabulary and the check ``concept_values_in_schema_vocabulary`` enforces that.
_FALLBACK_LEVEL_NAMES = ("absent", "typical_or_regular", "atypical_or_irregular")

#: Text shown when lesion-level localization is unavailable. Kept separate from the attribute
#: text so neither can stand in for the other (Sec. 6.6).
_LESION_UNAVAILABLE_REASON = (
    "Derm7pt ships no lesion masks or bounding boxes, so no lesion-region evidence exists "
    "to display. Declared unavailable rather than approximated."
)
_ATTRIBUTE_UNAVAILABLE_REASON = (
    "Derm7pt ships no attribute-level region annotations, so no evidence localizes a "
    "specific criterion such as an irregular margin. Declared unavailable rather than "
    "approximated. A lesion mask would not establish this either: lesion localization and "
    "attribute localization are different claims."
)
_LOCALIZATION_DISTINCTION = (
    "Lesion localization and attribute localization are recorded separately and are not "
    "interchangeable. Evidence for the first is not evidence for the second."
)

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def level_names(record: ConceptRecord) -> tuple[str, ...]:
    """The level vocabulary for one concept, taken from the schema record.

    The schema's ``allowed_values`` is indexed by level, so it is correct for ternary
    concepts and for binary concepts alike. ``LEVEL_NAMES`` applied globally would label
    level 1 of a binary concept ``typical_or_regular`` when the schema defines it as
    ``present``.
    """
    values = tuple(getattr(record, "allowed_values", ()) or ())
    return values or _FALLBACK_LEVEL_NAMES


def level_name(record: ConceptRecord, value: int) -> str:
    """Name of one level of one concept, or a diagnostic label if the level is out of range."""
    names = level_names(record)
    index = int(value)
    return names[index] if 0 <= index < len(names) else f"level_{index}"


def _corrections_from(
    bank: Sequence[str],
    records: dict[str, ConceptRecord],
    predicted_levels: np.ndarray,
    true_levels: np.ndarray,
    changed: np.ndarray,
) -> list[dict[str, Any]]:
    """Describe each intervened concept slot, naming values with that concept's vocabulary."""
    entries: list[dict[str, Any]] = []
    for j, cid in enumerate(bank):
        if not changed[0, j]:
            continue
        entries.append(dict(
            concept_id=cid,
            was=level_name(records[cid], predicted_levels[j]),
            now=level_name(records[cid], int(true_levels[j])),
        ))
    return entries


def build_trace(
    case_index: int,
    case_id: int,
    head: Any,
    concept_probabilities: np.ndarray,
    bank: Sequence[str],
    records: dict[str, ConceptRecord],
    y_true: int,
    true_levels: np.ndarray,
    diagnosis: str | None = None,
    run_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble the Sec. 6.7 trace for one evaluated image.

    ``true_levels`` is ordered like ``bank``. Every displayed value is read from ``head`` or
    from ``records``; nothing here is generated prose.
    """
    single = concept_probabilities[case_index:case_index + 1]
    probabilities = single.reshape(1, len(bank), LEVELS)
    predicted_levels = probabilities.argmax(axis=2)[0]
    confidence = probabilities[0].max(axis=1)

    contribution = head.contributions(single)[0]
    logit = float(head.logit(single)[0])
    proba = float(head.proba(single)[0])
    predicted_class = int(proba >= 0.5)

    # item 6: correction results, kept explicitly separate from the original prediction
    corrected, changed = correct_wrong_concepts(
        single, predicted_levels[None, :], true_levels[None, :]
    )
    corrected_proba = float(head.proba(corrected)[0])

    total_contribution = float(contribution.sum())
    return dict(
        case_id=int(case_id),
        generated_at=dt.datetime.now().isoformat(timespec="seconds"),
        # 1. final predicted class and relevant scores -- model output only
        prediction=dict(
            class_index=predicted_class,
            class_name="melanoma" if predicted_class else "benign_or_non_melanoma",
            probability_of_melanoma=proba,
            target_class_logit=logit,
        ),
        # 2. predicted concept names, values and confidence scores
        concepts=[
            dict(
                concept_id=cid,
                name=records[cid].name,
                predicted_level=int(predicted_levels[j]),
                predicted_value=level_name(records[cid], predicted_levels[j]),
                confidence=float(confidence[j]),
                annotated_level=int(true_levels[j]),
                annotated_value=level_name(records[cid], int(true_levels[j])),
                agrees_with_annotation=bool(int(predicted_levels[j]) == int(true_levels[j])),
            )
            for j, cid in enumerate(bank)
        ],
        # 3. guideline criterion ids and source references
        guideline_references=[
            dict(
                concept_id=cid,
                criterion_id=records[cid].guideline_source.criterion_id,
                criterion_name=records[cid].guideline_source.criterion_name,
                source_section=records[cid].guideline_source.source_section,
                guideline=records[cid].guideline_source.guideline,
                guideline_edition=records[cid].guideline_source.edition,
                score_weight=records[cid].score_weight,
                source_verified=records[cid].guideline_source.verified,
            )
            for cid in bank
        ],
        # 4. localization evidence - lesion level and attribute level recorded separately,
        #    neither available on this dataset
        localization=dict(
            lesion_level=dict(
                available=False,
                evidence=None,
                reason=_LESION_UNAVAILABLE_REASON,
            ),
            attribute_level=dict(
                available=False,
                evidence=None,
                reason=_ATTRIBUTE_UNAVAILABLE_REASON,
            ),
            distinction_note=_LOCALIZATION_DISTINCTION,
        ),
        # 5. concept-to-output contribution from the actual trained head
        contribution_to_logit=dict(
            method=(
                "Exact linear decomposition of the trained label head over the concept blocks. "
                "The intercept is split evenly across concepts as an attribution convention, "
                "so the per-concept values sum exactly to the logit but their individual "
                "shares of the intercept are not identified by the model."
            ),
            per_concept={cid: float(contribution[j]) for j, cid in enumerate(bank)},
            total=total_contribution,
            label_head_logit=logit,
        ),
        # 6. correction results, distinguished from the original prediction
        correction=dict(
            applied=bool(changed.any()),
            n_concepts_corrected=int(changed.sum()),
            corrections=_corrections_from(bank, records, predicted_levels, true_levels, changed),
            probability_after_correction=corrected_proba,
            class_after_correction=int(corrected_proba >= 0.5),
            target_class_loss_before=float(target_class_loss([y_true], [proba])[0]),
            target_class_loss_after=float(target_class_loss([y_true], [corrected_proba])[0]),
            note="These values are the result of an intervention and are not the model's original output.",
        ),
        # 7. missing annotations, uncertainty and limitations
        limitations=[
            "An intervention result demonstrates model sensitivity to the concept representation; "
            "it does not establish clinical reasoning (Sec. 11.4).",
            "Guideline alignment is not expert validation (Sec. 11.4).",
            "No domain or clinician reviewer audited these concepts (Sec. 6.4 Step 6).",
            "No lesion or attribute localization evidence exists for this dataset (Sec. 6.6).",
            "The trace is a research artifact, not a clinical recommendation (Sec. 6.7).",
        ],
        # Dataset annotation, held apart from every model output above.
        ground_truth=dict(
            note="Dataset annotation, not a model output. Shown for comparison only.",
            label=int(y_true),
            label_name="melanoma" if int(y_true) else "benign_or_non_melanoma",
            diagnosis=diagnosis,
        ),
        run=run_metadata or {},
    )


# --------------------------------------------------------------------------- consistency

#: Number of values that must agree for a recomputed field to count as a match. The concept
#: distributions are float64 and the head is evaluated in float32 on some paths, so an exact
#: comparison would fail on representation alone.
_TOLERANCE = 1e-6


def _close(a: float, b: float, tolerance: float = _TOLERANCE) -> bool:
    return abs(float(a) - float(b)) <= tolerance


def check_trace_consistency(
    trace: dict[str, Any],
    head: Any,
    concept_probabilities: np.ndarray,
    bank: Sequence[str],
    records: dict[str, ConceptRecord],
    true_levels: np.ndarray,
    y_true: int,
    diagnosis: str | None = None,
    tolerance: float = _TOLERANCE,
) -> dict[str, Any]:
    """Recompute every displayed field and report which ones disagree (Sec. 7, H5).

    Each check compares a stored value against a value recomputed from the head, the concept
    distribution, or the schema record. A check that cannot fail carries no information and is
    not written here.

    ``diagnosis`` is the dataset's diagnosis column. It is displayed in the ``ground_truth``
    block, so it is checked here too; pass ``diagnosis=None`` to assert only that the block
    records ``None``, which is what a run without the column available can support.

    Returns a report; a trace with any failed check is an explanation failure.
    """
    checks: dict[str, bool] = {}

    proba = float(head.proba(concept_probabilities)[0])
    logit = float(head.logit(concept_probabilities)[0])
    contribution = head.contributions(concept_probabilities)[0]
    probabilities = concept_probabilities.reshape(1, len(bank), LEVELS)
    predicted_levels = probabilities.argmax(axis=2)[0]
    confidence = probabilities[0].max(axis=1)

    prediction = trace["prediction"]
    checks["probability_recomputes"] = _close(proba, prediction["probability_of_melanoma"], tolerance)
    checks["logit_recomputes"] = _close(logit, prediction["target_class_logit"], tolerance)
    checks["class_matches_probability"] = prediction["class_index"] == int(proba >= 0.5)
    checks["class_name_matches_class"] = prediction["class_name"] == (
        "melanoma" if prediction["class_index"] else "benign_or_non_melanoma"
    )

    # --- ground truth is recorded, and is not a model output
    truth = trace.get("ground_truth")
    checks["ground_truth_present"] = isinstance(truth, dict)
    if isinstance(truth, dict):
        checks["ground_truth_label_matches"] = truth.get("label") == int(y_true)
        checks["ground_truth_diagnosis_matches"] = truth.get("diagnosis") == diagnosis
        checks["ground_truth_separate_from_prediction"] = "true_label" not in prediction
        checks["ground_truth_declares_provenance"] = "not a model output" in truth.get("note", "")

    # --- concept block: every displayed value must recompute
    concepts = trace["concepts"]
    checks["concept_count_matches"] = len(concepts) == len(bank)
    checks["concept_ids_match_bank_in_order"] = [c["concept_id"] for c in concepts] == list(bank)

    by_id = {c["concept_id"]: c for c in concepts}
    if len(by_id) == len(concepts) and all(cid in by_id for cid in bank):
        checks["concept_levels_match_distribution"] = all(
            by_id[cid]["predicted_level"] == int(predicted_levels[j]) for j, cid in enumerate(bank)
        )
        checks["concept_confidence_matches_distribution"] = all(
            _close(by_id[cid]["confidence"], float(confidence[j]), tolerance)
            for j, cid in enumerate(bank)
        )
        checks["concept_names_match_schema"] = all(
            by_id[cid]["name"] == records[cid].name for cid in bank
        )
        checks["concept_values_in_schema_vocabulary"] = all(
            by_id[cid]["predicted_value"] in level_names(records[cid])
            and by_id[cid]["annotated_value"] in level_names(records[cid])
            for cid in bank
        )
        checks["concept_annotated_levels_match_data"] = all(
            by_id[cid]["annotated_level"] == int(true_levels[j]) for j, cid in enumerate(bank)
        )
        checks["agreement_flags_consistent"] = all(
            by_id[cid]["agrees_with_annotation"]
            == (by_id[cid]["predicted_level"] == by_id[cid]["annotated_level"])
            for cid in bank
        )
        checks["level_names_match_schema_vocabulary"] = all(
            by_id[cid]["predicted_value"] == level_name(records[cid], by_id[cid]["predicted_level"])
            and by_id[cid]["annotated_value"] == level_name(records[cid], by_id[cid]["annotated_level"])
            for cid in bank
        )

    # --- contribution: per-concept values, not only keys
    per_concept = trace["contribution_to_logit"]["per_concept"]
    checks["contribution_keys_match_bank"] = list(per_concept) == list(bank)
    checks["per_concept_contributions_recompute"] = list(per_concept) == list(bank) and all(
        _close(per_concept[cid], float(contribution[j]), tolerance) for j, cid in enumerate(bank)
    )
    checks["reported_total_matches"] = _close(
        trace["contribution_to_logit"]["total"], float(contribution.sum()), tolerance
    )
    checks["contribution_method_declares_intercept_convention"] = (
        "intercept" in trace["contribution_to_logit"]["method"].lower()
    )

    # --- guideline references must match the schema record, not merely be present
    references = {r["concept_id"]: r for r in trace["guideline_references"]}
    checks["guideline_refs_complete"] = set(references) == set(bank)
    if set(references) == set(bank) and len(references) == len(bank):
        source_checks = [
            references[cid]["criterion_id"] == records[cid].guideline_source.criterion_id
            and references[cid]["criterion_name"] == records[cid].guideline_source.criterion_name
            and references[cid]["source_section"] == records[cid].guideline_source.source_section
            and references[cid]["guideline"] == records[cid].guideline_source.guideline
            and references[cid]["guideline_edition"] == records[cid].guideline_source.edition
            and references[cid]["score_weight"] == records[cid].score_weight
            and bool(references[cid]["source_verified"]) == bool(records[cid].guideline_source.verified)
            for cid in bank
        ]
        checks["guideline_refs_match_schema"] = all(source_checks)

    # --- localization: neither level may be claimed, and neither reason may be empty
    localization = trace["localization"]
    for level in ("lesion_level", "attribute_level"):
        block = localization.get(level) or {}
        checks[f"localization_{level}_not_claimed"] = block.get("available") is False
        checks[f"localization_{level}_no_evidence"] = block.get("evidence") is None
        checks[f"localization_{level}_reason_present"] = bool(block.get("reason"))
    checks["localization_levels_distinguished"] = bool(localization.get("distinction_note"))

    # --- correction recomputes, and stays labelled as an intervention
    correction = trace["correction"]
    corrected, changed = correct_wrong_concepts(
        concept_probabilities, predicted_levels[None, :], true_levels[None, :]
    )
    expected_corrected_proba = float(head.proba(corrected)[0])
    checks["correction_probability_recomputes"] = _close(
        correction["probability_after_correction"], expected_corrected_proba, tolerance
    )
    checks["correction_count_matches_mask"] = correction["n_concepts_corrected"] == int(changed.sum())
    checks["correction_entries_match_mask"] = [
        e["concept_id"] for e in correction["corrections"]
    ] == [cid for j, cid in enumerate(bank) if changed[0, j]]
    if all(e.get("concept_id") in bank for e in correction["corrections"]):
        checks["correction_entries_name_values"] = all(
            e["was"] == level_name(records[e["concept_id"]], predicted_levels[bank.index(e["concept_id"])])
            and e["now"] == level_name(records[e["concept_id"]], int(true_levels[bank.index(e["concept_id"])]))
            for e in correction["corrections"]
        )
    else:
        checks["correction_entries_name_values"] = False
    checks["correction_class_after_matches"] = correction["class_after_correction"] == int(
        expected_corrected_proba >= 0.5
    )
    checks["correction_applied_flag"] = correction["applied"] == bool(changed.any())
    checks["correction_distinguished"] = "not the model's original output" in correction.get("note", "")
    checks["correction_not_mixed_into_prediction"] = "probability_after_correction" not in prediction

    checks["limitations_present"] = bool(trace.get("limitations"))

    failures = sorted(name for name, passed in checks.items() if not passed)
    return dict(passed=not failures, checks=checks, failures=failures, n_checks=len(checks))


# --------------------------------------------------------------------------- narrative

#: Clinical-scope statement attached to every rendered narrative (Sec. 6.7).
NARRATIVE_SCOPE_NOTE = (
    "This is a research artifact describing a model's computation. It is not a clinical "
    "recommendation, and no image finding, clinical fact, guideline rule or model "
    "computation is stated here that is not present in the structured trace above."
)


def _fmt(value: float, digits: int = 3) -> str:
    return f"{float(value):.{digits}f}"


def render_narrative(trace: dict[str, Any]) -> dict[str, Any]:
    """Render a human-readable narrative from an already-built trace.

    Every sentence is a template whose only variables are fields of ``trace``. The renderer
    adds no clinical observation, no guideline rule and no model computation of its own, so
    an unsupported narrative claim is not possible by construction. Each sentence records the
    field paths it consumed, and :func:`validate_narrative` re-derives the text and compares.

    The order is fixed, so the same trace always renders the same narrative.
    """
    prediction = trace["prediction"]
    concepts = trace["concepts"]
    correction = trace["correction"]
    contributions = trace["contribution_to_logit"]["per_concept"]
    references = {r["concept_id"]: r for r in trace["guideline_references"]}

    sentences: list[dict[str, Any]] = []

    def say(text: str, fields: Sequence[str]) -> None:
        sentences.append(dict(text=text, fields=list(fields)))

    say(
        f"The model classified case {trace['case_id']} as {prediction['class_name']}, "
        f"assigning probability {_fmt(prediction['probability_of_melanoma'])} to melanoma "
        f"(target-class logit {_fmt(prediction['target_class_logit'])}).",
        ["case_id", "prediction.class_name", "prediction.probability_of_melanoma",
         "prediction.target_class_logit"],
    )

    for concept in concepts:
        reference = references.get(concept["concept_id"], {})
        say(
            f"Concept '{concept['name']}' ({concept['concept_id']}) was predicted as "
            f"'{concept['predicted_value']}' with confidence {_fmt(concept['confidence'])}; "
            f"the dataset annotates it as '{concept['annotated_value']}'.",
            ["concepts.predicted_value", "concepts.confidence", "concepts.annotated_value"],
        )
        say(
            f"The concept is aligned to guideline criterion '{reference.get('criterion_name')}' "
            f"({reference.get('criterion_id')}, {reference.get('source_section')}), "
            f"carrying {reference.get('score_weight')} point(s) in that checklist.",
            ["guideline_references.criterion_name", "guideline_references.criterion_id",
             "guideline_references.source_section", "guideline_references.score_weight"],
        )

    ranked = sorted(contributions.items(), key=lambda item: item[1], reverse=True)
    strongest_id, strongest_value = ranked[0]
    say(
        f"The concept-to-output contribution to the target-class logit is computed by exact "
        f"linear decomposition of the trained label head; the largest contribution is "
        f"'{strongest_id}' at {_fmt(strongest_value)}, and the contributions total "
        f"{_fmt(trace['contribution_to_logit']['total'])}.",
        ["contribution_to_logit.total", "contribution_to_logit.per_concept"],
    )

    for level in ("lesion_level", "attribute_level"):
        block = trace["localization"][level]
        if block.get("available"):
            say(f"{level.replace('_', ' ')} evidence: {block.get('evidence')}.", [f"localization.{level}"])
        else:
            say(
                f"No {level.replace('_', ' ')} evidence is available: {block.get('reason')}",
                [f"localization.{level}.reason"],
            )

    if correction["applied"]:
        changed = ", ".join(
            f"{entry['concept_id']} from '{entry['was']}' to '{entry['now']}'"
            for entry in correction["corrections"]
        )
        say(
            f"After an intervention that corrected {correction['n_concepts_corrected']} concept(s) "
            f"({changed}), the probability of melanoma became "
            f"{_fmt(correction['probability_after_correction'])}. This is the result of that "
            f"intervention and not the model's original output.",
            ["correction.corrections", "correction.probability_after_correction"],
        )
    else:
        say(
            "No concept-correction intervention was applied because the model agreed with the "
            "annotation on every concept in the bank.",
            ["correction.applied"],
        )

    for limitation in trace["limitations"]:
        say(limitation, ["limitations"])

    return dict(
        case_id=trace["case_id"],
        scope_note=NARRATIVE_SCOPE_NOTE,
        renderer="deterministic_template_v1",
        sentences=sentences,
        provenance=dict(
            rule=(
                "Every sentence is rendered from the structured record only. The renderer "
            "introduces no clinical observation, guideline rule or model computation that is "
            "not already a field of the trace."
            ),
            fields_consumed=sorted({field for s in sentences for field in s["fields"]}),
        ),
    )


def _numeric_tokens(text: str) -> set[str]:
    return set(_NUMBER.findall(text))


def _trace_numbers(value: Any, out: set[str]) -> set[str]:
    """Every rendering of every number stored anywhere in ``value``.

    A number reaches the prose either verbatim from the record or through :func:`_fmt`, so
    both renderings are collected. Levels and counts are integers and are collected whole and
    at display precision, because the templates print them with a trailing ``.000``. Numbers
    embedded in stored strings are collected too: the limitation sentences are themselves
    stored in the trace and legitimately appear in the prose.
    """
    if isinstance(value, bool):
        return out
    if isinstance(value, (int, float)):
        out.add(str(value))
        out.add(_fmt(value))
        if float(value).is_integer():
            out.add(f"{int(value)}.0")
        return out
    if isinstance(value, str):
        out |= _numeric_tokens(value)
        return out
    if isinstance(value, dict):
        for item in value.values():
            _trace_numbers(item, out)
        return out
    if isinstance(value, (list, tuple)):
        for item in value:
            _trace_numbers(item, out)
    return out


def validate_narrative(trace: dict[str, Any], narrative: dict[str, Any]) -> dict[str, Any]:
    """Verify a rendered narrative says nothing the trace does not already contain.

    Two independent tests, because either alone is insufficient:

    * **Re-derivation** -- rendering the trace again must reproduce the narrative exactly. This
      catches a narrative that does not correspond to this trace.
    * **Numeric containment** -- every number appearing in the prose must already be stored
      somewhere in the trace. This catches a fabricated quantity and holds the prose to
      figures the record actually contains, independently of re-derivation.

    Text that is neither a stored field value nor a fixed template literal cannot survive
    re-derivation, so a new clinical observation cannot pass either test.
    """
    checks: dict[str, bool] = {}

    expected = render_narrative(trace)
    checks["narrative_matches_renderer"] = narrative == expected
    checks["narrative_marked_deterministic"] = narrative.get("renderer") == "deterministic_template_v1"
    checks["narrative_scope_note_present"] = bool(narrative.get("scope_note"))
    checks["every_sentence_declares_fields"] = bool(narrative.get("sentences")) and all(
        s.get("fields") for s in narrative.get("sentences", [])
    )

    prose_numbers: set[str] = set()
    for sentence in narrative.get("sentences", []):
        prose_numbers |= _numeric_tokens(sentence.get("text", ""))

    stored_numbers = _trace_numbers(trace, set())
    checks["narrative_invents_no_numbers"] = prose_numbers <= stored_numbers

    prose_texts = [s.get("text") for s in narrative.get("sentences", [])]
    checks["limitations_carried_through"] = all(limitation in prose_texts for limitation in trace["limitations"])

    failures = sorted(name for name, passed in checks.items() if not passed)
    return dict(passed=not failures, checks=checks, failures=failures, n_checks=len(checks))


def attach_narrative(traces: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Render and attach the narrative layer to each trace, validating as it goes."""
    out: list[dict[str, Any]] = []
    for trace in traces:
        enriched = dict(trace)
        narrative = render_narrative(trace)
        report = validate_narrative(trace, narrative)
        if not report["passed"]:
            raise ValueError(
                f"narrative for case {trace.get('case_id')} failed validation: {report['failures']}"
            )
        enriched["narrative"] = narrative
        out.append(enriched)
    return out


# --------------------------------------------------------------------------- audit + io


def write_traces(traces: list[dict[str, Any]], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in traces))
    return path


def audit_traces(
    traces: list[dict[str, Any]],
    head: Any,
    concept_probabilities: np.ndarray,
    bank: Sequence[str],
    records: dict[str, ConceptRecord],
    true_levels: np.ndarray,
    y_true: np.ndarray,
    sample_size: int = 20,
    seed: int = 0,
    diagnoses: Sequence[str | None] | None = None,
) -> dict[str, Any]:
    """Run the consistency and narrative checks over a deterministic sample (Sec. 7).

    A pass rate is a statement about these checks on this sample. It is not a statement that
    every displayed claim is clinically accurate, which no automated check can establish.
    """
    rng = np.random.default_rng(seed)
    n = min(sample_size, len(traces))
    sample = sorted(rng.choice(len(traces), size=n, replace=False).tolist())
    reports = [
        check_trace_consistency(
            traces[i], head, concept_probabilities[i:i + 1], bank, records,
            true_levels[i], int(y_true[i]),
            diagnosis=(diagnoses[i] if diagnoses is not None else None),
        )
        for i in sample
    ]
    narrative_reports = [
        validate_narrative(traces[i], traces[i].get("narrative") or render_narrative(traces[i]))
        for i in sample
    ]
    failure_kinds = sorted({f for r in reports for f in r["failures"]})
    narrative_failure_kinds = sorted({f for r in narrative_reports for f in r["failures"]})
    passed = sum(r["passed"] for r in reports) + sum(r["passed"] for r in narrative_reports)
    total = len(reports) + len(narrative_reports)
    return dict(
        n_audited=n,
        n_passed=sum(r["passed"] for r in reports),
        pass_rate=sum(r["passed"] for r in reports) / n if n else float("nan"),
        n_checks_per_trace=reports[0]["n_checks"] if reports else 0,
        failure_kinds=failure_kinds,
        narrative=dict(
            n_passed=sum(r["passed"] for r in narrative_reports),
            pass_rate=sum(r["passed"] for r in narrative_reports) / n if n else float("nan"),
            n_checks_per_trace=narrative_reports[0]["n_checks"] if narrative_reports else 0,
            failure_kinds=narrative_failure_kinds,
        ),
        combined_pass_rate=passed / total if total else float("nan"),
        scope=(
            "Measures whether each audited trace is internally consistent with the head and "
            "schema that produced it. It does not establish that the concepts are clinically "
            "correct, which requires the manual audit defined in reports/rq_adjudication.md."
        ),
        reports=reports,
        narrative_reports=narrative_reports,
    )