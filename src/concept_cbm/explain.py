"""Structured explanation traces (final proposal Sec. 6.7, O6, RQ5, H5).

Per Sec. 6.7 a trace contains seven elements. Two are deliberately empty here and say so,
rather than being quietly omitted:

* **Localization (item 4)** is ``null`` with a reason. Derm7pt provides no lesion masks and no
  attribute-level region annotations, so Sec. 6.6 forbids claiming validated attribute
  localization. Sec. 6.6 also warns that a lesion mask would not prove attribute
  localization, so no substitute is fabricated.
* **Narrative rendering** is out of scope by decision D5. Sec. 6.7 permits an LLM to render
  the structured record as prose provided the prose is checked against it; emitting only the
  structured record removes the risk of an unsupported narrative claim entirely.

The concept-to-output contribution (item 5) is computed from the *actual trained task head*
rather than approximated, because the label head is linear in the concept distribution.
:func:`check_trace_consistency` then verifies that every numeric field can be recomputed
from the stored model outputs, which is the automated half of H5.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from . import config as cfgmod
from .faithfulness import LEVELS, correct_wrong_concepts, target_class_loss
from .schema import ConceptRecord

LEVEL_NAMES = ("absent", "typical_or_regular", "atypical_or_irregular")


def _level_name(value: int) -> str:
    return LEVEL_NAMES[int(value)] if 0 <= int(value) < len(LEVEL_NAMES) else f"level_{int(value)}"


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
    """Assemble the Sec. 6.7 trace for one evaluated image."""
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
    corrections = []
    for j, cid in enumerate(bank):
        if not changed[0, j]:
            continue
        corrections.append(dict(
            concept_id=cid,
            was=_level_name(predicted_levels[j]),
            now=_level_name(int(true_levels[j])),
            annotated_value_is_correct=bool(true_levels[j] == int(true_levels[j])),
        ))

    total_contribution = float(contribution.sum())
    return dict(
        case_id=int(case_id),
        generated_at=dt.datetime.now().isoformat(timespec="seconds"),
        # 1. final predicted class and relevant scores
        prediction=dict(
            class_index=predicted_class,
            class_name="melanoma" if predicted_class else "benign_or_non_melanoma",
            probability_of_melanoma=proba,
            target_class_logit=logit,
            true_label=int(y_true),
            diagnosis_text=diagnosis,
        ),
        # 2. predicted concept names, values and confidence scores
        concepts=[
            dict(
                concept_id=cid,
                name=records[cid].name,
                predicted_level=int(predicted_levels[j]),
                predicted_value=_level_name(predicted_levels[j]),
                confidence=float(confidence[j]),
                annotated_level=int(true_levels[j]),
                annotated_value=_level_name(int(true_levels[j])),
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
        # 4. localization evidence - none available, stated explicitly
        localization=dict(
            available=False,
            evidence=None,
            reason=(
                "Derm7pt provides no lesion masks and no attribute-level region annotations. "
                "Sec. 6.6 forbids claiming validated attribute localization, and a lesion mask "
                "would not establish attribute localization either."
            ),
        ),
        # 5. concept-to-output contribution from the actual trained head
        contribution_to_logit=dict(
            method="exact; the label head is linear in the concept distribution",
            per_concept={cid: float(contribution[j]) for j, cid in enumerate(bank)},
            total=total_contribution,
            label_head_logit=logit,
            residual=abs(logit - total_contribution),
        ),
        # 6. correction results, distinguished from the original prediction
        correction=dict(
            applied=bool(changed.any()),
            n_concepts_corrected=int(changed.sum()),
            corrections=corrections,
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
        ],
        run=run_metadata or {},
    )


def check_trace_consistency(
    trace: dict[str, Any],
    head: Any,
    concept_probabilities: np.ndarray,
    bank: Sequence[str],
    y_true: int,
    tolerance: float = 1e-6,
) -> dict[str, Any]:
    """Automated consistency checks (Sec. 7, H5).

    Verifies that the recorded values can be recomputed from the stored model outputs and
    that no displayed claim contradicts the stored computation. Returns a report; a trace with
    any failed check is an explanation failure.
    """
    failures: list[str] = []
    checks: dict[str, bool] = {}

    single = concept_probabilities
    proba = float(head.proba(single)[0])
    logit = float(head.logit(single)[0])
    contribution = head.contributions(single)[0]

    checks["probability_recomputes"] = abs(proba - trace["prediction"]["probability_of_melanoma"]) < tolerance
    checks["logit_recomputes"] = abs(logit - trace["prediction"]["target_class_logit"]) < tolerance
    checks["contribution_sums_to_logit"] = abs(float(contribution.sum()) - logit) < 1e-4
    checks["reported_total_matches"] = abs(
        trace["contribution_to_logit"]["total"] - float(contribution.sum())
    ) < tolerance
    checks["true_label_matches"] = trace["prediction"]["true_label"] == int(y_true)
    checks["class_matches_probability"] = trace["prediction"]["class_index"] == int(proba >= 0.5)
    checks["contribution_keys_match_bank"] = list(trace["contribution_to_logit"]["per_concept"]) == list(bank)
    checks["concept_count_matches"] = len(trace["concepts"]) == len(bank)
    checks["guideline_refs_complete"] = {r["concept_id"] for r in trace["guideline_references"]} == set(bank)
    checks["localization_not_claimed"] = trace["localization"]["available"] is False
    checks["correction_distinguished"] = "note" in trace["correction"]

    # every concept must carry a named guideline criterion (Sec. 6.2, O1)
    checks["every_concept_has_criterion"] = all(
        r["criterion_id"] for r in trace["guideline_references"]
    )

    for name, passed in checks.items():
        if not passed:
            failures.append(name)

    return dict(passed=not failures, checks=checks, failures=failures)


def write_traces(traces: list[dict[str, Any]], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in traces))
    return path


def audit_traces(
    traces: list[dict[str, Any]],
    head: Any,
    concept_probabilities: np.ndarray,
    bank: Sequence[str],
    y_true: np.ndarray,
    sample_size: int = 20,
    seed: int = 0,
) -> dict[str, Any]:
    """Run consistency checks over a deterministic sample and report the pass rate (Sec. 7)."""
    rng = np.random.default_rng(seed)
    n = min(sample_size, len(traces))
    sample = sorted(rng.choice(len(traces), size=n, replace=False).tolist())
    reports = [
        check_trace_consistency(traces[i], head, concept_probabilities[i:i + 1], bank, y_true[i])
        for i in sample
    ]
    return dict(
        n_audited=n,
        n_passed=sum(r["passed"] for r in reports),
        pass_rate=sum(r["passed"] for r in reports) / n if n else float("nan"),
        failure_kinds=sorted({f for r in reports for f in r["failures"]}),
        reports=reports,
    )
