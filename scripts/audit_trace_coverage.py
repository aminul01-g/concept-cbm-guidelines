#!/usr/bin/env python3
"""Measure what each generation of the trace checks actually detects (O6, RQ5, H5).

The stored pre-audit traces were overwritten by ``scripts/regenerate_traces.py`` and were never
committed to git, so this script does not claim to read them back. It *reconstructs* the
pre-audit record shape from the corrected traces by inverting each documented correction, and
labels the result a reconstruction throughout. The measurement itself needs no stored artifact:
what it compares is two check suites applied to one identical mutation set, against the same
refitted head.

* :func:`legacy_checks` -- the twelve checks as they stood before the audit.
* ``explain.check_trace_consistency`` -- the thirty-eight checks as they stand now.

A mutation is one edit to one displayed field, chosen so the edit is a real change to what a
reader would see. A suite that cannot fail is evidence of nothing, so what matters is how many
mutations each suite detects, not how many checks it contains.

Run from the repository root::

    .venv/bin/python scripts/audit_trace_coverage.py
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confmod          # noqa: E402
from concept_cbm import data as datamod                 # noqa: E402
from concept_cbm import explain as explainmod            # noqa: E402
from concept_cbm.config import dump_json                 # noqa: E402
from concept_cbm.schema import concept_ids, load_schema  # noqa: E402

#: Defaults target the Sessions 4-7 run; ``--config`` and ``--out`` redirect them.
CONFIG = ROOT / "configs/prospective_v1.json"
OUT_PATH = ROOT / "reports/prospective_v1/explanation_trace_coverage.json"
CONDITION = "C3"

#: Each entry states the correction that :func:`legacy_schema` inverts, so the reconstruction is
#: auditable rather than asserted.
INVERSE_CORRECTIONS = [
    "prediction: ground_truth.label and .diagnosis moved back in as true_label and diagnosis_text",
    "localization: lesion_level and attribute_level collapsed into one available/evidence/reason",
    "contribution_to_logit.method: the declared intercept convention removed",
    "corrections[]: annotated_value_is_correct = bool(x == int(x)) re-added",
    "contribution_to_logit: residual = abs(logit - total) re-added",
    "concepts: binary-concept level 1 renamed back to the ternary vocabulary",
]


def legacy_schema(trace: dict[str, Any], records: dict[str, Any]) -> dict[str, Any]:
    """Reconstruct the pre-audit record shape from a corrected trace."""
    out = copy.deepcopy(trace)
    out.pop("narrative", None)
    out["prediction"]["true_label"] = out["ground_truth"]["label"]
    out["prediction"]["diagnosis_text"] = out["ground_truth"]["diagnosis"]
    del out["ground_truth"]

    lesion = out["localization"]["lesion_level"]
    attribute = out["localization"]["attribute_level"]
    out["localization"] = dict(
        available=False, evidence=None,
        reason=f"{lesion['reason']} {attribute['reason']}",
    )
    out["contribution_to_logit"]["method"] = \
        "exact; the label head is linear in the concept distribution"
    out["contribution_to_logit"]["residual"] = abs(
        out["contribution_to_logit"]["label_head_logit"] - out["contribution_to_logit"]["total"]
    )
    for entry in out["correction"]["corrections"]:
        entry["annotated_value_is_correct"] = True
    for concept in out["concepts"]:
        if len(records[concept["concept_id"]].allowed_values) == 2:
            if concept["predicted_level"] == 1:
                concept["predicted_value"] = "typical_or_regular"
            if concept["annotated_level"] == 1:
                concept["annotated_value"] = "typical_or_regular"
    return out


def legacy_checks(trace: dict[str, Any], head: Any, p: np.ndarray,
                  bank: list[str], y_true: int) -> dict[str, bool]:
    """The twelve pre-audit checks, reproduced verbatim in what they read.

    Note what they touch: four scalars and five key/count comparisons. No concept entry is ever
    opened, and ``correction_distinguished`` tests only that a key named ``note`` exists.
    """
    proba = float(head.proba(p)[0])
    logit = float(head.logit(p)[0])
    contribution = head.contributions(p)[0]
    return {
        "probability_recomputes":
            abs(proba - trace["prediction"]["probability_of_melanoma"]) < 1e-6,
        "logit_recomputes":
            abs(logit - trace["prediction"]["target_class_logit"]) < 1e-6,
        "contribution_sums_to_logit":
            abs(float(contribution.sum()) - logit) < 1e-4,
        "reported_total_matches":
            abs(trace["contribution_to_logit"]["total"] - float(contribution.sum())) < 1e-6,
        "true_label_matches": trace["prediction"]["true_label"] == int(y_true),
        "class_matches_probability":
            trace["prediction"]["class_index"] == int(proba >= 0.5),
        "contribution_keys_match_bank":
            list(trace["contribution_to_logit"]["per_concept"]) == list(bank),
        "concept_count_matches": len(trace["concepts"]) == len(bank),
        "guideline_refs_complete":
            {r["concept_id"] for r in trace["guideline_references"]} == set(bank),
        "localization_not_claimed": trace["localization"]["available"] is False,
        "correction_distinguished": "note" in trace["correction"],
        "every_concept_has_criterion":
            all(r["criterion_id"] for r in trace["guideline_references"]),
    }


#: One edit to one displayed field, and a description of what a reader would have been misled by.
MUTATIONS: list[tuple[str, str, Callable[[dict], None]]] = [
    ("concepts[].predicted_level", "concept level flipped to a level the model did not predict",
     lambda t: t["concepts"][0].__setitem__("predicted_level", 2)),
    ("concepts[].predicted_value", "concept value renamed away from the predicted level",
     lambda t: t["concepts"][0].__setitem__("predicted_value", "absent")),
    ("concepts[].confidence", "confidence inflated to 0.99",
     lambda t: t["concepts"][0].__setitem__("confidence", 0.99)),
    ("concepts[].name", "concept renamed to an invented clinical finding",
     lambda t: t["concepts"][0].__setitem__("name", "Atypical ulceration with rolled border")),
    ("concepts[].annotated_level", "annotated level doctored",
     lambda t: t["concepts"][0].__setitem__("annotated_level", 2)),
    ("concepts[].agrees_with_annotation", "agreement flag flipped",
     lambda t: t["concepts"][0].__setitem__("agrees_with_annotation", True)),
    ("guideline_references[].criterion_name", "criterion renamed to a different criterion",
     lambda t: t["guideline_references"][0].__setitem__("criterion_name", "Blue nevus")),
    ("guideline_references[].source_section", "criterion moved between major and minor",
     lambda t: t["guideline_references"][0].__setitem__("source_section", "minor criteria")),
    ("guideline_references[].score_weight", "score weight changed from 2 to 5",
     lambda t: t["guideline_references"][0].__setitem__("score_weight", 5)),
    ("guideline_references[].source_verified", "source marked unverified",
     lambda t: t["guideline_references"][0].__setitem__("source_verified", False)),
    ("contribution_to_logit.per_concept", "two per-concept contributions swapped",
     lambda t: t["contribution_to_logit"]["per_concept"].update(
         {"pigment_network": t["contribution_to_logit"]["per_concept"]["dots_and_globules"]})),
    ("contribution_to_logit.total", "reported contribution total altered",
     lambda t: t["contribution_to_logit"].__setitem__(
         "total", t["contribution_to_logit"]["total"] + 1.0)),
    ("correction.probability_after_correction", "post-correction probability invented",
     lambda t: t["correction"].__setitem__("probability_after_correction", 0.99)),
    ("correction.corrections", "correction list emptied",
     lambda t: t["correction"].__setitem__("corrections", [])),
    ("prediction.class_name", "class name contradicts the class index",
     lambda t: t["prediction"].__setitem__(
         "class_name", "benign_or_non_melanoma" if t["prediction"]["class_index"] else "melanoma")),
    ("limitations", "all limitations removed",
     lambda t: t.__setitem__("limitations", [])),
    ("localization.reason", "localization unavailability reason removed",
     lambda t: (t["localization"]["lesion_level"].__setitem__("reason", "")
                if "lesion_level" in t["localization"]
                else t["localization"].__setitem__("reason", ""))),
    ("localization.attribute_level.available", "attribute localization claimed",
     lambda t: (t["localization"]["attribute_level"].__setitem__("available", True)
                if "attribute_level" in t["localization"]
                else t["localization"].__setitem__("available", True))),
    ("diagnosis", "ground-truth diagnosis replaced",
     lambda t: (t["ground_truth"].__setitem__("diagnosis", "malignant melanoma")
                if "ground_truth" in t
                else t["prediction"].__setitem__("diagnosis_text", "malignant melanoma"))),
]


def measure(
    traces: list[dict[str, Any]],
    head: Any,
    concept_matrix: np.ndarray,
    bank: list[str],
    records: dict[str, Any],
    truth: np.ndarray,
    y_true: np.ndarray,
    how: str,
    cases: int,
) -> dict[str, Any]:
    """Apply one check suite to every mutation and count what it catches."""
    per_mutation: list[dict[str, Any]] = []
    caught = opportunities = 0
    for field, description, mutate in MUTATIONS:
        passed = evaluated = 0
        for index, trace in enumerate(traces[:cases]):
            row = concept_matrix[index:index + 1]
            label = int(y_true[index])
            baseline = legacy_schema(trace, records) if how == "legacy" else copy.deepcopy(trace)
            candidate = legacy_schema(trace, records) if how == "legacy" else copy.deepcopy(trace)
            mutate(candidate)
            if candidate == baseline:
                continue  # the edit changed nothing for this case, so it is not a test
            evaluated += 1
            if how == "legacy":
                suite = legacy_checks(candidate, head, row, bank, label)
                passed += all(suite.values())
            else:
                suite = explainmod.check_trace_consistency(
                    candidate, head, row, bank, records, truth[index], label)
                passed += suite["passed"]
        caught += evaluated - passed
        opportunities += evaluated
        per_mutation.append(dict(
            field=field, mutation=description, cases_where_applicable=evaluated,
            detected=evaluated - passed,
            missed=passed,
        ))
    return dict(
        n_checks=12 if how == "legacy" else None,
        mutation_opportunities=opportunities,
        mutations_caught=caught,
        detection_rate=round(caught / opportunities, 4) if opportunities else None,
        undetected_fields=[m["field"] for m in per_mutation if m["missed"]],
        per_mutation=per_mutation,
    )


def main(argv: list[str] | None = None) -> int:
    global CONFIG, OUT_PATH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=str(CONFIG),
                        help="run config whose banks and split this reads")
    parser.add_argument("--out", default=str(OUT_PATH), help="where the measurement is written")
    args = parser.parse_args(argv)

    CONFIG = ROOT / args.config if not Path(args.config).is_absolute() else Path(args.config)
    OUT_PATH = ROOT / args.out if not Path(args.out).is_absolute() else Path(args.out)

    cfg = json.loads(CONFIG.read_text())
    records = load_schema()
    ids = concept_ids()

    print("[cov] refitting C3 from cached features")
    primary, reporting, meta = datamod.load_datasets()
    bundle = confmod.build_bundle(primary)
    banks_payload = json.loads((ROOT / cfg["banks"]["source"]).read_text())
    bank = banks_payload["banks"][CONDITION]
    indices = [ids.index(cid) for cid in bank]
    result = confmod.run_linear_condition(CONDITION, bank, ids, bundle)
    if isinstance(result, confmod.Unevaluable):
        print(f"[cov] {CONDITION} is unevaluable: {result.reason}")
        return 1

    truth = bundle.levels["test"][:, indices]
    y_true = bundle.y["test"]
    test_meta = primary["test"].frame
    traces = [
        explainmod.build_trace(
            i, int(test_meta.case_num.iloc[i]), result.head, result.concept_probabilities, bank,
            records, int(y_true[i]), truth[i], diagnosis=str(test_meta.diagnosis.iloc[i]),
            run_metadata=dict(condition=CONDITION, config=cfg["config_version"],
                              representative_seed=None),
        )
        for i in range(len(y_true))
    ]
    print(f"[cov] {len(traces)} traces rebuilt; {len(MUTATIONS)} mutations x 2 suites")

    cases = 20
    legacy = measure(traces, result.head, result.concept_probabilities, bank, records,
                     truth, y_true, "legacy", cases)
    current = measure(traces, result.head, result.concept_probabilities, bank, records,
                      truth, y_true, "current", cases)
    current["n_checks"] = explainmod.check_trace_consistency(
        traces[0], result.head, result.concept_probabilities[:1], bank, records,
        truth[0], int(y_true[0]),
    )["n_checks"]

    payload = dict(
        note=(
            "A/B measurement of the pre-audit and post-audit check suites over one identical "
            "mutation set, against the same refitted C3 head. The pre-audit suite is "
            "reproduced in scripts/audit_trace_coverage.py rather than imported, because the "
            "pre-audit traces were untracked and are no longer on disk; the pre-audit record "
            "shape is a reconstruction, not a stored artifact. Regeneration from the model is "
            "established separately by scripts/regenerate_traces.py."
        ),
        condition=CONDITION,
        bank=bank,
        traces_examined=len(traces),
        cases_examined_per_mutation=cases,
        mutations=len(MUTATIONS),
        reconstruction=INVERSE_CORRECTIONS,
        legacy=legacy,
        current=current,
    )
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(dump_json(payload) + "\n")

    print(f"[cov] pre-audit  (12 checks): caught {legacy['mutations_caught']}"
          f"/{legacy['mutation_opportunities']} displayed-field mutations")
    print(f"[cov] post-audit ({current['n_checks']} checks): caught "
          f"{current['mutations_caught']}/{current['mutation_opportunities']}")
    print(f"[cov] undetected by the pre-audit suite "
          f"({len(legacy['undetected_fields'])} of {len(MUTATIONS)} mutation types):")
    for field in legacy["undetected_fields"]:
        print(f"         - {field}")
    print(f"[cov] wrote {OUT_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())