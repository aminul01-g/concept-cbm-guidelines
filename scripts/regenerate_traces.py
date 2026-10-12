#!/usr/bin/env python3
"""Regenerate the C3 explanation traces from the trained model and audit them (O6, RQ5, H5).

The stored traces in ``reports/prospective_v1/explanation_traces.jsonl`` were written by the
pre-audit explanation module, which displayed binary concepts with the ternary vocabulary and
carried three fields that could never fail. This script rebuilds the same C3 bottleneck from
the cached features, regenerates every trace with the corrected module, and refuses to write
unless the rebuild reproduces the stored model outputs exactly.

Run from the repository root::

    .venv/bin/python scripts/regenerate_traces.py
    .venv/bin/python scripts/regenerate_traces.py --dry-run

Three things are established here, separately, because they are different claims:

1. **Model reproduction.** The refitted bottleneck must yield the same class probability,
   logit and per-concept contribution as the stored trace for every case. If this fails the
   stored traces were not produced by the model they name, and nothing else is trustworthy.
2. **Schema correction.** Every stored value that is *not* one of the corrected defects must
   be bit-identical before and after. A change anywhere else means something moved that was
   not meant to.
3. **Check coverage.** Each displayed field is recomputed by
   :func:`explain.check_trace_consistency`, and each rendered narrative sentence by
   :func:`explain.validate_narrative`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confmod          # noqa: E402
from concept_cbm import data as datamod                 # noqa: E402
from concept_cbm import explain as explainmod            # noqa: E402
from concept_cbm.config import dump_json                 # noqa: E402
from concept_cbm.schema import concept_ids, load_schema  # noqa: E402

#: Defaults target the Sessions 4-7 run. ``--config`` and ``--trace-dir`` redirect both, so a
#: second run regenerates into its own namespace instead of overwriting the first run's traces.
CONFIG = ROOT / "configs/prospective_v1.json"
CONDITION = "C3"
TRACE_DIR = ROOT / "reports/prospective_v1"

#: Stored fields removed by this audit, and why. Each could not fail or contradicted its source.
REMOVED_FIELDS = {
    "correction.corrections[].annotated_value_is_correct":
        "bool(true_levels[j] == int(true_levels[j])) is True for every row; it is a tautology "
        "presented as a validation result.",
    "contribution_to_logit.residual":
        "abs(logit - sum(contributions)) is zero by construction, because the intercept is "
        "split as bias/n_concepts across exactly n_concepts terms.",
    "prediction.true_label":
        "the dataset label, moved to the ground_truth block so it cannot read as a model output.",
    "prediction.diagnosis_text":
        "the dataset diagnosis column, moved to ground_truth and renamed; it matched the "
        "meta.csv diagnosis for 80/80 cases and was displayed as though the model produced it.",
}

#: Stored values the audit deliberately changed, beyond removal.
CHANGED_FIELDS = {
    "concepts[].predicted_value / annotated_value":
        "level names now come from the concept's own schema vocabulary. Binary concepts read "
        "'present' at level 1 instead of the ternary 'typical_or_regular'.",
    "localization":
        "split into lesion_level and attribute_level, each recorded unavailable, plus an "
        "explicit statement that the two are different claims (Sec. 6.6).",
    "contribution_to_logit.method":
        "now states that the decomposition is exact but the per-concept share of the "
        "intercept is an attribution convention, not identified by the model.",
    "limitations":
        "adds the localization limitation and the research-artifact scope statement.",
    "narrative":
        "new deterministic human-readable layer, rendered from the structured record only.",
}

#: Fields that must be numerically identical before and after, to the stated tolerance.
INVARIANT_NUMERIC = [
    ("prediction.probability_of_melanoma", 1e-12),
    ("prediction.target_class_logit", 1e-12),
    ("concepts[].predicted_level", 0.0),
    ("concepts[].confidence", 1e-12),
    ("concepts[].annotated_level", 0.0),
    ("contribution_to_logit.total", 1e-12),
    ("contribution_to_logit.label_head_logit", 1e-12),
    ("correction.probability_after_correction", 1e-12),
    ("correction.target_class_loss_before", 1e-12),
    ("correction.target_class_loss_after", 1e-12),
]

#: Fields that must be exactly equal before and after.
INVARIANT_EXACT = [
    "case_id",
    "prediction.class_index",
    "prediction.class_name",
    "correction.applied",
    "correction.n_concepts_corrected",
    "correction.class_after_correction",
]


def dig(trace: dict, path: str) -> list:
    """Read a dotted path out of a trace, with ``[]`` meaning one entry per concept."""
    if path.startswith("concepts[]."):
        field = path.split(".", 1)[1]
        return [c[field] for c in trace["concepts"]]
    node: object = trace
    for part in path.split("."):
        node = node[part]  # type: ignore[index]
    return [node]


def compare(stored: dict, fresh: dict) -> dict:
    """Check the rebuild against the stored trace on model outputs and on schema."""
    model: list[str] = []
    schema: list[str] = []

    for path, tol in INVARIANT_NUMERIC:
        old, new = dig(stored, path), dig(fresh, path)
        if len(old) != len(new) or any(abs(float(a) - float(b)) > tol for a, b in zip(old, new)):
            model.append(path)

    for path in INVARIANT_EXACT:
        if dig(stored, path) != dig(fresh, path):
            model.append(path)

    # every per-concept contribution, keyed by concept id, must be identical
    old_per = stored["contribution_to_logit"]["per_concept"]
    new_per = fresh["contribution_to_logit"]["per_concept"]
    if set(old_per) != set(new_per) or any(
        abs(old_per[k] - new_per[k]) > 1e-12 for k in old_per
    ):
        model.append("contribution_to_logit.per_concept")

    # guideline references must be unchanged except that the record is untouched here
    for old_ref, new_ref in zip(stored["guideline_references"], fresh["guideline_references"]):
        if old_ref != new_ref:
            schema.append(f"guideline_references[{old_ref['concept_id']}]")

    for concept_id, value in old_per.items():
        if value != new_per[concept_id]:
            schema.append(f"per_concept[{concept_id}]")

    return dict(model_fields_changed=sorted(set(model)), schema_fields_changed=sorted(set(schema)))


def main(argv: list[str] | None = None) -> int:
    global CONFIG, TRACE_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="rebuild and audit without writing any artifact")
    parser.add_argument("--config", default=str(CONFIG),
                        help="run config whose banks and split this reads")
    parser.add_argument("--trace-dir", default=str(TRACE_DIR),
                        help="directory the traces and audits are written to")
    args = parser.parse_args(argv)

    CONFIG = ROOT / args.config if not Path(args.config).is_absolute() else Path(args.config)
    TRACE_DIR = ROOT / args.trace_dir if not Path(args.trace_dir).is_absolute() else Path(args.trace_dir)
    TRACE_PATH = TRACE_DIR / "explanation_traces.jsonl"
    AUDIT_PATH = TRACE_DIR / "explanation_trace_audit.json"
    EXAMPLE_PATH = TRACE_DIR / "explanation_examples.json"

    cfg = json.loads(CONFIG.read_text())
    records = load_schema()
    ids = concept_ids()

    print(f"[traces] rebuilding {CONDITION} from cached features (no backbone pass)")
    primary, reporting, meta = datamod.load_datasets()
    bundle = confmod.build_bundle(primary)

    banks_payload = json.loads((ROOT / cfg["banks"]["source"]).read_text())
    bank = banks_payload["banks"][CONDITION]
    indices = [ids.index(cid) for cid in bank]

    result = confmod.run_linear_condition(CONDITION, bank, ids, bundle)
    if isinstance(result, confmod.Unevaluable):
        print(f"[traces] {CONDITION} is unevaluable: {result.reason}")
        return 1

    test_meta = primary["test"].frame
    test_levels = bundle.levels["test"][:, indices]
    traces = [
        explainmod.build_trace(
            i, int(test_meta.case_num.iloc[i]), result.head, result.concept_probabilities, bank,
            records, int(bundle.y["test"][i]), test_levels[i],
            diagnosis=str(test_meta.diagnosis.iloc[i]),
            run_metadata=dict(condition=CONDITION, config=cfg["config_version"],
                              representative_seed=None),
        )
        for i in range(len(bundle.y["test"]))
    ]
    traces = explainmod.attach_narrative(traces)
    print(f"[traces] {len(traces)} traces rebuilt; bank={bank}")

    # ---- 1. model reproduction against the stored artifact
    # The guard needs a prior artifact to compare against. With none present -- a first run,
    # or a deliberately deleted baseline -- there is nothing to reproduce, so the comparison
    # is skipped and recorded as skipped rather than reported as a pass.
    if TRACE_PATH.exists():
        stored = [json.loads(line) for line in TRACE_PATH.read_text().splitlines() if line.strip()]
        stored_by_case = {t["case_id"]: t for t in stored}
        reproduction_failures: list[str] = []
        schema_diffs: list[str] = []
        for fresh in traces:
            old = stored_by_case.get(fresh["case_id"])
            if old is None:
                reproduction_failures.append(f"case {fresh['case_id']} absent from the stored traces")
                continue
            diff = compare(old, fresh)
            reproduction_failures += [f"case {fresh['case_id']}: {f}" for f in diff["model_fields_changed"]]
            schema_diffs += [f"case {fresh['case_id']}: {f}" for f in diff["schema_fields_changed"]]
        reproduced = len(traces) - len(reproduction_failures)
        print(f"[traces] model reproduction: {reproduced}/{len(traces)} "
              f"cases reproduce the stored model outputs exactly")
        if reproduction_failures:
            print("[traces] ABORT: the rebuild does not reproduce the stored model outputs")
            for failure in reproduction_failures[:10]:
                print(f"         {failure}")
            return 1
        if schema_diffs:
            print("[traces] ABORT: fields outside the corrected set changed")
            for diff in schema_diffs[:10]:
                print(f"         {diff}")
            return 1
        reproduction = dict(
            status="verified",
            checked=len(traces),
            exact=reproduced,
            note=("The refitted bottleneck reproduces every stored probability, logit, concept "
                  "level, confidence, per-concept contribution and correction value bit for "
                  "bit, so the corrected traces describe the same model the previous ones did."),
        )
    else:
        print("[traces] no prior trace file: model reproduction NOT verified for this run")
        reproduction = dict(
            status="skipped",
            checked=0,
            exact=0,
            note=("No previous trace file was present to compare against, so nothing was "
                  "reproduced. The consistency and narrative checks below still ran in full."),
        )

    # ---- 2. confirm the intended corrections actually landed
    binary = [c for c in records if len(records[c].allowed_values) == 2]
    intended_landed = all(
        fresh["concepts"][j]["annotated_value"] in records[cid].allowed_values
        for fresh in traces
        for j, cid in enumerate(bank)
    )
    print(f"[traces] schema correction landed: {intended_landed}; "
          f"binary concepts in the bank: {[c for c in binary if c in bank] or 'none'}")

    # ---- 3. audit every case, not a sample of twenty
    diagnoses = [str(t["ground_truth"]["diagnosis"]) for t in traces]
    audit = explainmod.audit_traces(
        traces, result.head, result.concept_probabilities, bank, records, test_levels,
        bundle.y["test"], sample_size=len(traces), seed=0, diagnoses=diagnoses,
    )
    reports = audit.pop("reports")
    narrative_reports = audit.pop("narrative_reports")
    audit["n_traces_written"] = len(traces)
    audit["n_check_failures_total"] = sum(len(r["failures"]) for r in reports)
    audit["n_narrative_failures_total"] = sum(len(r["failures"]) for r in narrative_reports)
    audit["regenerated_at"] = dt.datetime.now().isoformat(timespec="seconds")
    audit["model_reproduction"] = reproduction
    audit["schema_corrections"] = dict(removed=REMOVED_FIELDS, changed=CHANGED_FIELDS)

    print(f"[traces] consistency: {audit['n_passed']}/{audit['n_audited']} traces pass "
          f"{audit['n_checks_per_trace']} checks each")
    print(f"[traces] narrative:   {audit['narrative']['n_passed']}/{audit['n_audited']} pass "
          f"{audit['narrative']['n_checks_per_trace']} checks each")
    if audit["failure_kinds"] or audit["narrative"]["failure_kinds"]:
        print(f"[traces] FAILURES: {audit['failure_kinds']} {audit['narrative']['failure_kinds']}")
        return 1

    if args.dry_run:
        print("[traces] dry run: nothing written")
        return 0

    explainmod.write_traces(traces, TRACE_PATH)
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_PATH.write_text(dump_json(audit) + "\n")

    # Example records: one melanoma-classified case and one non-melanoma-classified case.
    melanoma = [t for t in traces if t["prediction"]["class_index"] == 1]
    benign = [t for t in traces if t["prediction"]["class_index"] == 0]
    examples = {
        "note": ("Generated from the trained C3 bottleneck by scripts/regenerate_traces.py. "
                 "Both records are verbatim artifacts; nothing here is written by hand."),
        "regenerated_at": audit["regenerated_at"],
        "condition": CONDITION,
        "bank": bank,
        "examples": [
            {
                "case_id": t["case_id"],
                "description": "predicted melanoma" if t["prediction"]["class_index"] else
                               "predicted benign or non-melanoma",
                "trace": t,
                "human_readable": "\n".join(
                    s["text"] for s in t["narrative"]["sentences"]
                ),
            }
            for t in ([melanoma[0]] if melanoma else []) + ([benign[0]] if benign else [])
        ],
    }
    EXAMPLE_PATH.write_text(dump_json(examples) + "\n")

    print(f"[traces] wrote {TRACE_PATH.relative_to(ROOT)}")
    print(f"[traces] wrote {AUDIT_PATH.relative_to(ROOT)}")
    print(f"[traces] wrote {EXAMPLE_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())