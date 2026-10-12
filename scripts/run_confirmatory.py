#!/usr/bin/env python3
"""Execute the prospective evaluation specified in ``configs/prospective_v1.json``.

Reads the versioned config, evaluates every declared condition on the shared corrected bundle,
writes results to the config's versioned output namespace, and asserts the comparability gates
before reporting anything.

This never writes to the paths the v1 results occupy. The corrected case set changes which cases
are studied, so the v1 numbers are superseded rather than overwritten.

Run from the repository root::

    .venv/bin/python scripts/run_confirmatory.py
    .venv/bin/python scripts/run_confirmatory.py --config configs/prospective_v1.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confmod          # noqa: E402
from concept_cbm import config as cfgmod                 # noqa: E402
from concept_cbm import data as datamod                  # noqa: E402
from concept_cbm import experiments as experimentsmod    # noqa: E402
from concept_cbm import explain as explainmod            # noqa: E402
from concept_cbm import metrics as metricsmod            # noqa: E402
from concept_cbm.experiments import ConditionResult      # noqa: E402
from concept_cbm.schema import concept_ids, load_schema  # noqa: E402

DEFAULT_CONFIG = "configs/prospective_v1.json"


def _write_json(payload, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(cfgmod.dump_json(payload) + "\n")
    return path


def main(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--seeds", type=int, default=None,
                        help="override the seed count (diagnostic only; recorded in the manifest)")
    args = parser.parse_args(argv)

    config_path = ROOT / args.config
    cfg = json.loads(config_path.read_text())
    ns = cfg["outputs"]["namespace"]
    report_dir = ROOT / cfg["outputs"]["report_dir"]
    experiment_dir = ROOT / cfg["outputs"]["experiment_dir"]
    report_dir.mkdir(parents=True, exist_ok=True)
    experiment_dir.mkdir(parents=True, exist_ok=True)
    started = dt.datetime.now().isoformat(timespec="seconds")
    print(f"[conf] config {config_path.name} version={cfg['config_version']} started {started}")

    # ---- gates declared in the config are checked before anything is computed ----
    banks_path = ROOT / cfg["banks"]["source"]
    banks_payload = json.loads(banks_path.read_text())
    banks = banks_payload["banks"]
    seeds = cfg["training"]["seeds"] if args.seeds is None else list(range(args.seeds))
    print(f"[conf] banks from {cfg['banks']['source']} "
          f"(agent calls made: {banks_payload['agent_calls_made']}); seeds={seeds}")
    assert banks_payload["agent_calls_made"] == 0, "the prospective banks must involve no agent calls"
    expected_bank_id = cfg["banks"].get("expected_bank_id")
    if expected_bank_id is not None and banks_payload["bank_id"] != expected_bank_id:
        raise SystemExit(
            f"[conf] bank id {banks_payload['bank_id']} does not match the expected "
            f"{expected_bank_id}.\nThe re-derived banks no longer reproduce the frozen bank, so "
            "the run would be evaluating a different concept set from the one the protocol "
            "names. Stop and diagnose rather than reporting these numbers."
        )

    # ---- corrected case set, shared bundle ----
    print("[conf] loading corrected splits (PD-02 row offsets, PD-06 exclusion applied)")
    primary, reporting, meta = datamod.load_datasets()
    bundle = confmod.build_bundle(primary)
    ids = concept_ids()
    print(f"[conf] train n={len(bundle.y['train'])} valid n={len(bundle.y['valid'])} "
          f"test n={len(bundle.y['test'])}; projection={bundle.provenance['n_pca']} PCA "
          f"fitted on train only; backbone={bundle.provenance['backbone']}")

    eligible = datamod.faithfulness_eligible_mask(primary["test"].frame)

    # ---- baselines ----
    rule_proba = confmod.run_rule_baseline(bundle, primary)

    # ---- conditions ----
    print(f"[conf] evaluating {len(banks)} declared banks (linear) and {len(banks)} neural variants")
    all_results, evaluable, unevaluable = confmod.evaluate_conditions(
        bundle, banks, ids,
        seeds=seeds,
        n_random=cfg["endpoints"]["n_random_controls"],
        boot_n=cfg["endpoints"]["bootstrap_resamples"],
        seed=cfg["endpoints"]["random_control_seed"],
        eligible=eligible,
    )
    all_results["C-Rule"] = ConditionResult(
        name="C-Rule", bank=[], is_concept_based=False, test_proba=rule_proba,
        notes=["the dataset's own seven_point_score, applied to the test split; no learning "
               "(Sec. 6.5: this is the dataset's annotation, not a re-implementation of the rule)"],
    )
    for name in ("C0", "C-Rule", "oracle"):
        all_results[name].classification = metricsmod.classification_metrics(
            bundle.y["test"], all_results[name].test_proba
        )
    for marker in unevaluable:
        print(f"[conf] {marker.name}: UNEVALUABLE -- {marker.reason[:90]}")

    # ---- comparability gates ----
    order_gate = confmod.assert_shared_evaluation_order(evaluable, bundle)
    print(f"[conf] shared-test-case gate: passed={order_gate['passed']} "
          f"(n_test={order_gate['n_test_cases']})")

    # ---- statistics ----
    boot_n = cfg["endpoints"]["bootstrap_resamples"]
    comparisons = {
        "H1 C3 vs C0 (classification, descriptive)": confmod.paired_comparison(
            bundle, all_results, "C3", "C0", boot_n),
        "H4 C3 vs C4 (pruning)": confmod.paired_comparison(
            bundle, all_results, "C3", "C4", boot_n),
        "RQ2' X1 vs C3 (guideline, editing arm)": confmod.paired_comparison(
            bundle, all_results, "X1", "C3", boot_n),
        "RQ2' X2 vs C2 (guideline, authoring arm)": confmod.paired_comparison(
            bundle, all_results, "X2", "C2", boot_n),
        "C3 vs C1 (agent-edited vs fixed bank)": confmod.paired_comparison(
            bundle, all_results, "C3", "C1", boot_n),
    }
    available = {k: (v["mean_diff"], 1.0) for k, v in comparisons.items() if v.get("available")}
    seedwise = confmod.seedwise_table(
        evaluable,
        [(f"{a}_nn vs {b}_nn", f"{a}_nn", f"{b}_nn") for a, b in (("C1", "C3"), ("X1", "C3"))],
    )

    records = load_schema()
    coverage = confmod.coverage_by_bank(records, banks)

    # ---- tables ----
    table_rows = []
    for name in ["C-Rule", "oracle", "C0"] + sorted(banks) + [f"{b}_nn" for b in sorted(banks)]:
        result = all_results.get(name)
        if result is None:
            continue
        if isinstance(result, confmod.Unevaluable):
            table_rows.append(dict(condition=name, status="unevaluable", bank_size=len(result.bank),
                                   note=result.reason))
            continue
        c = result.classification
        rep = result.concept_report or {}
        row = dict(
            condition=name, status="ok", bank_size=len(result.bank),
            auroc=round(c.get("auroc", float("nan")), 4),
            balanced_accuracy=round(c.get("balanced_accuracy", float("nan")), 4),
            sensitivity=round(c.get("sensitivity", float("nan")), 4),
            specificity=round(c.get("specificity", float("nan")), 4),
            seed_sd=round(float(np.std(result.seed_auroc, ddof=1)), 4) if result.n_seeds > 1 else None,
        )
        if rep:
            row["concept_accuracy"] = round(float(rep.get("concept_accuracy", float("nan"))), 4)
            masking = (rep.get("masking") or {}).get("ALL")
            if masking:
                row["mask_drop_loss"] = round(float(masking["mean_loss_improvement"]), 4)
            paired = (rep.get("faithfulness") or {}).get("paired_difference_true_minus_random")
            if paired:
                row["faithfulness_paired"] = round(float(paired["mean_diff"]), 4)
                row["faithfulness_ci"] = f"[{paired['ci_low']:.4f}, {paired['ci_high']:.4f}]"
            sec = (rep.get("faithfulness") or {}).get("exchangeable_secondary") or {}
            if sec.get("paired_difference"):
                row["faithfulness_exch_secondary"] = round(float(sec["paired_difference"]["mean_diff"]), 4)
                row["faithfulness_exch_eligibility"] = sec.get("eligibility_fraction")
        if result.notes:
            row["note"] = "; ".join(result.notes)
        table_rows.append(row)
    table = pd.DataFrame(table_rows)
    table.to_csv(report_dir / "results_test.csv", index=False)

    per_seed = pd.DataFrame([r for res in evaluable.values() for r in res.per_seed])
    per_seed.to_csv(report_dir / "results_per_seed.csv", index=False)

    concept_rows = []
    for name, res in evaluable.items():
        for entry in (res.concept_report.get("per_concept") or []):
            concept_rows.append(dict(condition=name, **entry))
    pd.DataFrame(concept_rows).to_csv(report_dir / "concept_quality.csv", index=False)

    # S-b requires the majority-class baseline beside every concept metric, and S-e requires the
    # per-concept masking and correction effects with their n. Both were computed but not written,
    # so neither declared endpoint had an artifact a reader could check. They are emitted here
    # from the same fitted predictions the table above reports, not recomputed from anything.
    quality_rows, effect_rows = [], []
    for name, res in sorted(evaluable.items()):
        indices = [ids.index(cid) for cid in res.bank]
        truth = bundle.levels["test"][:, indices]
        predicted = experimentsmod.argmax_levels(res.concept_probabilities)
        report = metricsmod.concept_metrics(predicted, truth, res.bank)
        masking = res.concept_report.get("masking") or {}
        for j, cid in enumerate(res.bank):
            majority_level = int(np.bincount(truth[:, j], minlength=3).argmax())
            majority_accuracy = float((truth[:, j] == majority_level).mean())
            accuracy = float(report["per_concept"][j]["accuracy"])
            effect = masking.get(cid) or {}
            quality_rows.append(dict(
                condition=name, concept_id=cid, n=int(len(truth)),
                accuracy=round(accuracy, 6),
                f1_macro=round(float(report["per_concept"][j]["f1_macro"]), 6),
                majority_level=majority_level,
                majority_baseline_accuracy=round(majority_accuracy, 6),
                beats_majority_baseline=accuracy > majority_accuracy,
            ))
            effect_rows.append(dict(
                condition=name, concept_id=cid,
                n=effect.get("n"), mean_loss_improvement=effect.get("mean_loss_improvement"),
                median_loss_improvement=effect.get("median_loss_improvement"),
                mean_logit_delta=effect.get("mean_logit_delta"),
                fraction_improved=effect.get("fraction_improved"),
                fraction_worsened=effect.get("fraction_worsened"),
                fraction_negligible=effect.get("fraction_negligible"),
                directional_hit_rate=effect.get("directional_hit_rate"),
            ))
        aggregate = masking.get("ALL") or {}
        effect_rows.append(dict(
            condition=name, concept_id="ALL",
            n=aggregate.get("n"),
            mean_loss_improvement=aggregate.get("mean_loss_improvement"),
            median_loss_improvement=aggregate.get("median_loss_improvement"),
            mean_logit_delta=aggregate.get("mean_logit_delta"),
            fraction_improved=aggregate.get("fraction_improved"),
            fraction_worsened=aggregate.get("fraction_worsened"),
            fraction_negligible=aggregate.get("fraction_negligible"),
            directional_hit_rate=aggregate.get("directional_hit_rate"),
        ))
    pd.DataFrame(quality_rows).to_csv(report_dir / "concept_quality.csv", index=False)
    pd.DataFrame(effect_rows).to_csv(report_dir / "concept_effects.csv", index=False)
    print(f"[conf] concept quality: {len(quality_rows)} rows with majority baselines; "
          f"concept effects: {len(effect_rows)} rows (S-b, S-e)")

    # ---- traces (C3, the preregistered bottleneck condition) ----
    if "C3" in evaluable:
        c3 = evaluable["C3"]
        test_meta = primary["test"].frame
        indices = [ids.index(cid) for cid in c3.bank]
        traces = [
            explainmod.build_trace(
                i, int(test_meta.case_num.iloc[i]), c3.head, c3.concept_probabilities, c3.bank,
                records, int(bundle.y["test"][i]), bundle.levels["test"][i][indices],
                diagnosis=str(test_meta.diagnosis.iloc[i]),
                run_metadata=dict(condition="C3", config=cfg["config_version"],
                                  representative_seed=c3.representative_seed),
            )
            for i in range(len(bundle.y["test"]))
        ]
        trace_path = report_dir / "explanation_traces.jsonl"
        narrated = explainmod.attach_narrative(traces)
        explainmod.write_traces(narrated, trace_path)
        trace_audit = explainmod.audit_traces(
            narrated, c3.head, c3.concept_probabilities, c3.bank,
            records, bundle.levels["test"][:, indices], bundle.y["test"],
            sample_size=min(20, len(traces)), seed=0,
            diagnoses=[str(t["ground_truth"]["diagnosis"]) for t in traces],
        )
        trace_audit.pop("reports", None)
        _write_json(trace_audit, report_dir / "explanation_trace_audit.json")
        print(f"[conf] traces: {len(traces)} written, pass rate {trace_audit['pass_rate']:.2f}")

    # ---- checkpoints: the fitted parameters, not only the numbers they produced ----
    checkpoint_index = {}
    if cfg["training"]["checkpoints"]["export"]:
        checkpoint_dir = ROOT / cfg["training"]["checkpoints"]["directory"]
        checkpoint_index = confmod.export_checkpoints(all_results, checkpoint_dir)
        index_path = checkpoint_dir / "index.json"
        _write_json(checkpoint_index, index_path)
        print(f"[conf] checkpoints: {len(checkpoint_index['conditions'])} written to "
              f"{checkpoint_dir.relative_to(ROOT)}")

    # ---- manifest ----
    manifest = dict(
        config_version=cfg["config_version"],
        config_path=str(config_path.relative_to(ROOT)),
        config_sha256=hashlib.sha256(config_path.read_bytes()).hexdigest(),
        started=started, finished=dt.datetime.now().isoformat(timespec="seconds"),
        python=sys.version.split()[0],
        seeds=seeds,
        banks=banks,
        bank_source=cfg["banks"]["source"],
        bank_id=banks_payload["bank_id"],
        expected_bank_id=cfg["banks"].get("expected_bank_id"),
        bank_id_matches_expected=(
            None if cfg["banks"].get("expected_bank_id") is None
            else banks_payload["bank_id"] == cfg["banks"]["expected_bank_id"]
        ),
        agent_calls_made=banks_payload["agent_calls_made"],
        bundle_provenance=bundle.provenance,
        splits={
            s: dict(n=int(len(bundle.y[s])), melanoma=int(bundle.y[s].sum()))
            for s in ("train", "valid", "test")
        },
        reporting_split=dict(
            name="official_test", n=len(reporting["official_test"]),
            melanoma=int(reporting["official_test"].y.sum()),
            role="reporting only; never used for selection",
        ),
        shared_evaluation_order_gate=order_gate,
        unevaluable=[m.as_dict() for m in unevaluable],
        coverage_by_bank=coverage,
        comparisons=comparisons,
        seedwise_wilcoxon=seedwise,
        checkpoints=checkpoint_index,
        declared_not_identifiable=cfg["declared_not_identifiable"],
        outputs=sorted(str(p.relative_to(ROOT)) for p in report_dir.glob("*")),
    )
    _write_json(manifest, experiment_dir / "manifest.json")
    _write_json(
        dict(config_version=cfg["config_version"], comparisons=comparisons,
             seedwise_wilcoxon=seedwise, coverage_by_bank=coverage,
             declared_not_identifiable=cfg["declared_not_identifiable"],
             unevaluable=[m.as_dict() for m in unevaluable],
             shared_evaluation_order_gate=order_gate),
        report_dir / "comparisons.json",
    )

    print(f"\n{config_path.name} results:")
    print(table.to_string(index=False))
    print("\ncomparisons:")
    for label, entry in comparisons.items():
        if entry.get("available"):
            print(f"  {label}: {entry['mean_diff']:+.4f} [{entry['ci_low']:+.4f}, {entry['ci_high']:+.4f}]")
        else:
            print(f"  {label}: NOT AVAILABLE -- {entry.get('reason', '')[:80]}")
    print(f"\n[conf] wrote {report_dir}/ and {experiment_dir}/manifest.json")
    return manifest


if __name__ == "__main__":
    main()