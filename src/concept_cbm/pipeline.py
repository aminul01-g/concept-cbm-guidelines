"""End-to-end study runner.

One call to :func:`run_study` executes every stage the final proposal specifies and writes
every artifact it names. The notebook is a thin driver over this module.

**What is and is not enforced structurally.** The bank must be frozen before the test split
is *used for any decision*, and pruning may only use train/validation statistics (Sec. 6.8 E).

The enforced part: concept selection. Stage 5 pruning consumes train/valid statistics only
(``agent.compute_pruning_inputs`` is called with ``levels["train"]`` and ``levels["valid"]``,
and ``agent.validation_accuracy_gain`` is likewise train/valid), so no test quantity can
influence which concepts are retained.

The part that is *not* structurally isolated: test-split **features** are extracted at the
same time as train features, because the encoder is frozen and shared, and the test concept
matrix is materialised in the same pass. An earlier version of this docstring claimed
``primary["test"]`` "is not read until after the bank is written", which was not true of the
feature extraction and overstated the guarantee. What is true, and what matters, is that no
test-derived quantity reaches a selection decision. The previous audit confirmed no leakage
resulted. Do not reintroduce a stronger claim here than the code supports.

**This runner reproduces the v1 banks, and that is deliberate.** Phase B below still calls
``agent.curate_bank`` -- the v1 selection pipeline -- and therefore writes
``concepts/versions/bank_v1.json``, whose ``C2`` and ``C3`` are the same two concepts.
Measurement of why is in ``reports/agent_workflow_audit.md`` §3-§4; the v1 artifacts are
historical results and are preserved in ``concepts/historical/``.

The repaired generation procedures are in ``conditions.py``, declared in
``configs/conditions/`` and run by ``scripts/generate_banks.py``, which writes
``concepts/versions/bank_v2.json``. They are deliberately **not** wired into this runner:
doing so without a fresh, pre-registered evaluation would replace a historical result with a
new one and leave the committed ``reports/*.csv`` describing banks that no longer match the
code that produced them. Wiring them in is a protocol step, recorded in
``configs/preregistration_v2.md`` §10.2 A13, and not an implementation detail.
"""

from __future__ import annotations

import datetime as dt
import json
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch

from . import (agent, config as cfgmod, data, explain, experiments, features, faithfulness,
               metrics, models, report)
from .schema import load_schema, validate_schema, write_schema


def evaluate_h2(
    conditions: dict[str, experiments.ConditionResult],
    banks: dict[str, list[str]],
    records: dict[str, Any],
    y_test: np.ndarray,
    levels_test: np.ndarray,
    concept_ids: list[str],
    boot_n: int,
) -> dict[str, Any]:
    """H2 on the two estimands the proposal actually names (Sec. 2.4; audit F3).

    1. **Concept-level performance** -- paired bootstrap on concept accuracy, C3 vs C2 and
       C3 vs C1, restricted to concepts present in both banks.
    2. **Guideline coverage** -- per bank, over the seven checklist criteria.

    A negative result here is a finding, not a failure of the phase. The proposal Sec. 8
    pre-authorizes negative results, and the untested data already favours the baselines.
    """
    index = {cid: j for j, cid in enumerate(concept_ids)}
    predictions: dict[str, np.ndarray] = {}
    for name in ("C1", "C2", "C3"):
        result = conditions.get(name)
        if result is None or result.concept_probabilities is None:
            continue
        indices = [index[cid] for cid in result.bank]
        predictions[name] = experiments.argmax_levels(result.concept_probabilities)

    def _compare(a: str, b: str) -> dict[str, Any]:
        # Structural check first: if the banks are the same set, no amount of prediction
        # data can make the contrast informative.
        if set(banks[a]) == set(banks[b]):
            # The two arms are the same bank, so their difference is identically zero by
            # construction. Reporting 0.0000 would read as "no effect found" when the truth
            # is that the comparison carries no information at all.
            return {
                "estimand": "concept_accuracy",
                "available": False,
                "identical_banks": True,
                "bank": sorted(set(banks[a])),
                "reason": (
                    f"banks {a} and {b} are the same set of concepts, so the difference is "
                    "identically zero by construction. This is not evidence of no effect: the "
                    "agent proposed the same concepts with and without the guideline, and the "
                    "pruning rules reduced both arms to the same bank, so this run cannot "
                    "identify the guideline-conditioning effect."
                ),
            }
        if a not in predictions or b not in predictions:
            return {"estimand": "concept_accuracy", "available": False,
                    "reason": f"condition {a if a not in predictions else b} has no concept predictions"}
        shared = [cid for cid in banks[a] if cid in set(banks[b])]
        if not shared:
            return {"estimand": "concept_accuracy", "available": False,
                    "reason": f"banks {a} and {b} share no concept; no common estimand"}
        truth = levels_test[:, [index[cid] for cid in shared]]
        # Both prediction matrices are reindexed onto `shared`, so the comparison is made
        # concept-by-concept on the overlap rather than position-by-position.
        order_b = [list(banks[b]).index(cid) for cid in shared]
        out = metrics.paired_concept_accuracy(
            predictions[a][:, [banks[a].index(cid) for cid in shared]],
            predictions[b][:, order_b],
            truth,
            n=boot_n,
        )
        payload = out.as_dict()
        payload.update(available=True, shared_concepts=shared, n_cases=int(len(truth)),
                       n_concepts=len(shared))
        return payload

    coverage = report.bank_coverage(records, banks)
    identical_arms = {
        f"{a} vs {b}": sorted(set(banks[a]))
        for a, b in (("C3", "C2"), ("C3", "C1"))
        if set(banks[a]) == set(banks[b])
    }
    return {
        "estimand": (
            "Sec. 2.4 H2: agent-edited bank outperforms the unconstrained bank on concept-level "
            "performance OR improves guideline coverage without materially increasing redundancy."
        ),
        "concept_accuracy": {
            "comparison": _compare("C3", "C2"),
            "comparison_vs_c1": _compare("C3", "C1"),
        },
        "guideline_coverage": coverage,
        "identical_bank_pairs": identical_arms or None,
        "interpretation": (
            "One or more bank pairs are identical, so those contrasts carry no information and "
            "are reported as unavailable rather than as a measured difference of zero."
            if identical_arms else
            "All bank pairs differ, so each contrast identifies the effect of its own factor."
        ),
        "redundancy_note": (
            "Redundancy is reported as evidence for review, not proof of interchangeability "
            "(Sec. 6.4 Step 4, Sec. 7). See reports/guideline_coverage_and_redundancy.json."
        ),
    }


def run_study(force_backend: str | None = None) -> dict[str, Any]:
    cfgmod.ensure_dirs()
    cfgmod.set_seed(int(cfgmod.CFG["seed"]))
    device = cfgmod.get_device()
    cfgmod.write_config()
    started = dt.datetime.now().isoformat(timespec="seconds")

    run: dict[str, Any] = dict(started=started, device=str(device))

    # ---------------------------------------------------------------- phase A: schema
    records = load_schema()
    validate_schema(records)
    schema_path = write_schema(records, cfgmod.CONCEPTS / "schema")
    concept_ids = data.concept_ids(records)
    run["schema"] = dict(path=str(schema_path), n_concepts=len(records), version="1.0.0")
    print(f"[A] concept schema: {len(records)} concepts -> {schema_path}")

    # ---------------------------------------------------------------- splits
    primary, reporting, meta = data.load_datasets()
    # Sec. 5.5 / D1: disjointness is re-asserted here, on the frame the study actually uses,
    # after the Sec. 5.4 filter has removed cases. stratified_split already asserted it on
    # the filtered pool; this is an independent second check at the call site.
    data.assert_splits_disjoint(
        pd.concat([ds.frame for ds in primary.values()], ignore_index=True)
    )
    test_frame = primary["test"].frame
    consistency = data.inconsistency_summary(test_frame)
    run["splits"] = pd.concat([data.split_summary(primary), data.split_summary(reporting)], ignore_index=True)
    run["inconsistency"] = dict(
        strategy=cfgmod.CFG["inconsistency_strategy"],
        filter=cfgmod.CFG["inconsistency_filter"],
        test_split_consistency=consistency,
    )
    print(f"[H] splits: " + ", ".join(
        f"{name} n={len(ds)} (+{ds.melanoma} melanoma)"
        for name, ds in {**primary, **reporting}.items()))
    print(f"[H] Sec. 5.4 strategy {cfgmod.CFG['inconsistency_strategy']} "
          f"({cfgmod.CFG['inconsistency_filter']}): test profiles inconsistent "
          f"{consistency['profiles_inconsistent']}/{consistency['profiles_total']}, "
          f"hard-bottleneck ceiling {consistency['hard_bottleneck_ceiling']:.4f}")

    # ---------------------------------------------------------------- features
    backbone, feat_dim = features.build_backbone(cfgmod.CFG["backbone"], device)
    all_datasets = {**primary, **reporting}
    stored: dict[str, dict[str, np.ndarray]] = {}
    for name, dataset in all_datasets.items():
        digest = features.split_digest(dataset.frame["case_num"].tolist(), name)
        stored[name] = features.extract(
            dataset.paths, dataset.y, dataset.levels, backbone, device,
            name, digest, cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
        )
        print(f"[7] features {name}: {stored[name]['X'].shape}")

    # ---------------------------------------------------------------- projection (train only)
    train_split = primary["train"]
    projection = models.fit_projection(stored["train"]["X"])
    z = {name: projection(stored[name]["X"]) for name in ("train", "valid", "test")}
    levels = {name: stored[name]["c"] for name in ("train", "valid", "test")}
    y = {name: stored[name]["y"] for name in ("train", "valid", "test")}

    # ---------------------------------------------------------------- phase B: curation
    guideline, guideline_path = agent.load_guideline()
    agent.set_training_statistics(levels["train"], concept_ids)
    gain = agent.validation_accuracy_gain(
        z["train"], levels["train"], z["valid"], levels["valid"], concept_ids
    )
    pruning_inputs = agent.compute_pruning_inputs(
        levels["train"], levels["valid"], concept_ids, validation_accuracy_gain=gain
    )

    constrained = agent.curate_bank(records, guideline, force_backend, pruning_inputs=pruning_inputs,
                                    bank_version="v1-constrained")
    unconstrained = agent.curate_bank(records, None, force_backend, pruning_inputs=pruning_inputs,
                                      bank_version="v1-unconstrained")

    banks = {
        # C1: every annotated concept, no agent involved.
        "C1": concept_ids,
        # C2: the unconstrained agent, *pruned*. Identical curation pipeline to C3 with the
        # guideline text withheld, so the C3-vs-C2 contrast isolates guideline conditioning
        # and nothing else. Using the unpruned proposal here would have compared pruning
        # against no-pruning as well, confounding the two factors (audit F8.4); the
        # pre-registration Sec. 12 describes C2 as "pruning without guideline text".
        "C2": unconstrained.kept or concept_ids,
        # C3: guideline-conditioned proposal + validation-driven pruning.
        "C3": constrained.kept,
        # C4: the same guideline-conditioned proposals with pruning omitted, isolating
        # pruning itself (H4).
        "C4": constrained.proposed,
    }
    banks = {name: (bank or concept_ids) for name, bank in banks.items()}

    log = agent.build_edit_log(constrained, records, guideline_path)
    edit_log_path = agent.write_edit_log(log, cfgmod.CONCEPTS / "edits.jsonl")
    version_path = cfgmod.CONCEPTS / "versions" / "bank_v1.json"
    version_path.parent.mkdir(parents=True, exist_ok=True)
    version_path.write_text(json.dumps(
        {name: bank for name, bank in banks.items()} | {"pruned": constrained.pruned}, indent=2))

    run["banks"] = banks
    run["agent"] = dict(
        constrained=dict(proposed=constrained.proposed, kept=constrained.kept,
                         pruned=constrained.pruned, source=constrained.source,
                         model=constrained.model_version,
                         propose_status=constrained.propose_status,
                         review_status=constrained.review_status),
        unconstrained=dict(proposed=unconstrained.proposed, kept=unconstrained.kept,
                          guideline_used=unconstrained.guideline_used, source=unconstrained.source),
        edit_log=str(edit_log_path),
        human_audit=agent.audit_sample(records, sample_size=20),
    )
    print(f"[B] agent: proposed {constrained.proposed}, pruned {list(constrained.pruned)}, kept {constrained.kept}")
    print(f"[B] C2 (unconstrained) proposed: {unconstrained.proposed}")

    # ---------------------------------------------------------------- phase C/G: conditions
    conditions: dict[str, experiments.ConditionResult] = {}

    label_proba, label_hp = experiments.run_label_only(
        z["train"], y["train"], z["valid"], y["valid"], z["test"])
    conditions["C0"] = experiments.ConditionResult(
        name="C0", bank=[], is_concept_based=False, test_proba=label_proba, hyperparams=label_hp,
        notes=["direct image-to-label path; not concept-mediated (Sec. 6.3)"])

    # C-Rule scores the TEST split. Using the training split here would evaluate the
    # published rule on cases it was never applied to.
    rule_score_test = primary["test"].frame["seven_point_score"].fillna(0).to_numpy(dtype=float)
    rule_proba = experiments.run_rule_baseline(rule_score_test)
    conditions["C-Rule"] = experiments.ConditionResult(
        name="C-Rule", bank=[], is_concept_based=False, test_proba=rule_proba,
        notes=["published seven-point score applied directly; no learning"])

    oracle_proba, oracle_hp = experiments.run_oracle(
        levels["train"], y["train"], levels["valid"], y["valid"], levels["test"])
    conditions["oracle"] = experiments.ConditionResult(
        name="oracle", bank=concept_ids, is_concept_based=True, test_proba=oracle_proba,
        hyperparams=oracle_hp, notes=["ceiling for a perfect bottleneck; not an experimental condition"])

    train_probabilities: dict[str, np.ndarray] = {}
    for name in ("C1", "C2", "C3", "C4"):
        result = experiments.run_linear_cbm(name, banks[name], concept_ids, levels, z, y)
        indices = [concept_ids.index(cid) for cid in banks[name]]
        heads = models.fit_concept_heads(
            z["train"], levels["train"][:, indices], result.hyperparams["C_concept"])
        train_probabilities[name] = models.predict_concepts(heads, z["train"])
        conditions[name] = result
    conditions["C3_nn"] = experiments.run_neural_cbm("C3_nn", banks["C3"], concept_ids, levels, z, y, device)
    conditions["C1_nn"] = experiments.run_neural_cbm("C1_nn", banks["C1"], concept_ids, levels, z, y, device)

    print(f"[C] banks: " + ", ".join(f"{k}={len(v)}" for k, v in banks.items()))

    # ---------------------------------------------------------------- evaluate
    n_random = int(cfgmod.CFG["n_random_controls"])
    boot_n = int(cfgmod.CFG["boot_n"])
    # Sec. 5.4 item 2: the primary faithfulness endpoint is defined only over cases whose
    # annotations are valid. Under option C the filter has already run, so this is all-True;
    # under option A it would exclude every remaining inconsistent profile.
    eligible_mask = data.faithfulness_eligible_mask(test_frame)
    intervals: dict[str, tuple[float, float]] = {}
    for name, result in conditions.items():
        if result.n_seeds > 1:
            # seeded conditions: seed SD is the training-variance summary
            result.classification = metrics.classification_metrics(y["test"], result.test_proba)
            continue
        intervals[name] = metrics.bootstrap_ci(y["test"], result.test_proba, n=boot_n)
        train_prob = train_probabilities.get(name)
        experiments.evaluate_condition(
            result, y["test"], levels["test"], concept_ids, train_prob, n_random, boot_n,
            int(cfgmod.CFG["random_control_seed"]), eligible_mask,
        )

    # neural concept metrics on the representative seed
    for name in ("C3_nn", "C1_nn"):
        result = conditions[name]
        indices = [concept_ids.index(cid) for cid in result.bank]
        truth = levels["test"][:, indices]
        predicted = experiments.argmax_levels(result.concept_probabilities)
        report_data = metrics.concept_metrics(predicted, truth, result.bank)
        masking, _ = faithfulness.masking_effects(
            result.head, y["test"], result.concept_probabilities, result.bank, len(result.bank))
        report_data["masking"] = masking
        report_data["faithfulness"] = faithfulness.faithfulness_test(
            result.head, y["test"], result.concept_probabilities, predicted, truth, result.bank,
            n_random=n_random, seed=int(cfgmod.CFG["random_control_seed"]), boot_n=boot_n,
            consistent=eligible_mask).as_dict()
        result.concept_report = report_data

    # ---------------------------------------------------------------- phase G: gate
    noise = report.measure_noise_floor(y["test"], rule_proba, label_proba, boot_n)
    tolerance = float(noise["se"])
    learned = {n: conditions[n].classification["auroc"] for n in ("C1", "C2", "C3", "C4", "C3_nn", "C1_nn")
               if n in conditions}
    best_name = max(learned, key=learned.get)
    decision = report.evaluate_gate(
        oracle_auroc=conditions["oracle"].classification["auroc"],
        rule_auroc=conditions["C-Rule"].classification["auroc"],
        label_only_auroc=conditions["C0"].classification["auroc"],
        best_bottleneck_auroc=learned[best_name],
        best_bottleneck_name=best_name,
        tolerance=tolerance,
    )
    gate_payload = dict(decision=decision.as_dict(), noise_floor=noise,
                        branches=list(report.GATE_BRANCHES),
                        retired_margin=0.02,
                        retired_margin_reason=(
                            "H1 non-inferiority was withdrawn (decision D2). A 0.02 AUROC margin is "
                            "below the measured paired-bootstrap noise floor on this test split, so "
                            "H1 is reported descriptively (Sec. 7.1 requires the margin be justified)."
                        ))
    report.write_json(gate_payload, cfgmod.REPORTS / "feasibility_gate.json")
    print(f"[G] gate: {decision.branch} (tolerance {tolerance:.4f} from measured SE)")

    # ---------------------------------------------------------------- statistics (Sec. 7.1)
    h1 = metrics.paired_difference(y["test"], conditions["C3"].test_proba, label_proba, n=boot_n)
    # Sec. 2.4 H2 names *concept-level performance* or *guideline coverage*. The comparison
    # below is classification AUROC, which is neither, so it is labelled for what it is and
    # cannot be read as H2 (audit F3).
    h2_classification = metrics.paired_difference(
        y["test"], conditions["C3"].test_proba, conditions["C2"].test_proba, n=boot_n
    )
    h4 = metrics.paired_difference(y["test"], conditions["C3"].test_proba, conditions["C4"].test_proba, n=boot_n)

    # --- H2 on its stated estimands -------------------------------------
    h2 = evaluate_h2(conditions, banks, records, y["test"], levels["test"], concept_ids, boot_n)

    # --- Sec. 7.1 statistical plan -------------------------------------
    # Wilcoxon across seeds for paired conditions, Holm across secondary comparisons.
    # Both functions existed and were unit-tested but were never called by this pipeline,
    # so the plan was declared but not executed (audit F6).
    seeded_pairs = [
        ("C1_nn vs C3_nn", "C1_nn", "C3_nn"),
        ("C3_nn vs C0", "C3_nn", "C0"),
    ]
    wilcoxon = metrics.seedwise_wilcoxon(conditions, seeded_pairs)
    secondary = {
        label: entry for label, entry in wilcoxon.items() if entry.get("available")
    }
    holm = metrics.multiple_comparison_table(
        {label: (entry["statistic"], entry["p_raw"]) for label, entry in secondary.items()}
    )
    statistics = {
        "seedwise_wilcoxon": wilcoxon,
        "holm_across_secondary": holm,
        "note": (
            "Sec. 7.1 requires Wilcoxon across seeds and Holm across secondary comparisons. "
            "Both are executed here. With the five seeds Sec. 6.9 mandates, the smallest "
            "attainable two-sided p-value is 0.0625, so no seed-level test can reach "
            "alpha = 0.05; these are consistency checks, not significance tests."
        ),
    }

    comparisons = {
        "H1 C3 vs C0 (classification)": h1.as_dict(),
        "H2 C3 vs C2 (concept accuracy)": h2["concept_accuracy"]["comparison"],
        "H2 C3 vs C1 (concept accuracy)": h2["concept_accuracy"]["comparison_vs_c1"],
        "H2 C3 vs C2 (guideline coverage)": h2["guideline_coverage"],
        "H2_classification C3 vs C2 (classification AUROC, not H2)": h2_classification.as_dict(),
        "H4 C3 vs C4 (classification)": h4.as_dict(),
        "C-Rule vs C0": noise,
        "statistics": statistics,
    }
    report.write_json({**comparisons, "H2_detail": h2}, cfgmod.REPORTS / "primary_comparisons.json")
    print(f"[H] H1 (descriptive): C3-C0 = {h1.mean:+.4f}  95% CI [{h1.ci_low:+.4f}, {h1.ci_high:+.4f}]")
    concept_result = h2["concept_accuracy"]["comparison"]
    print(f"[H] H2 concept accuracy C3-C2 = "
          f"{concept_result.get('mean_diff', float('nan')):+.4f}"
          + ("  [NOT IDENTIFIABLE: identical banks]"
             if concept_result.get("identical_banks") else ""))
    print(f"[H] H2 guideline coverage: C3 {h2['guideline_coverage']['C3']['coverage']:.3f} "
          f"| C2 {h2['guideline_coverage']['C2']['coverage']:.3f} "
          f"| C1 {h2['guideline_coverage']['C1']['coverage']:.3f}")
    if holm:
        print(f"[H] Wilcoxon/Holm: " + ", ".join(
            f"{k} p_raw={v['p_raw']:.4f} p_holm={v['p_holm']:.4f}" for k, v in holm.items()))

    # ---------------------------------------------------------------- phase E: tables
    table = report.results_table(conditions, intervals)
    table.to_csv(cfgmod.REPORTS / "results_test.csv", index=False)
    report.per_seed_table(conditions).to_csv(cfgmod.REPORTS / "results_per_seed.csv", index=False)
    concept_table = report.concept_quality_table(conditions)
    concept_table.to_csv(cfgmod.REPORTS / "concept_quality.csv", index=False)
    report.intervention_table(conditions).to_csv(
        cfgmod.REPORTS / "concept_interventions.csv", index=False)
    coverage = report.coverage_and_redundancy(records, levels["train"], concept_ids, banks)
    report.write_json(coverage, cfgmod.REPORTS / "guideline_coverage_and_redundancy.json")
    print(table.to_string(index=False))

    # ---------------------------------------------------------------- phase F: traces
    c3 = conditions["C3"]
    test_meta = primary["test"].frame
    traces = [
        explain.build_trace(
            i, int(test_meta.case_num.iloc[i]), c3.head, c3.concept_probabilities, c3.bank,
            records, int(y["test"][i]), levels["test"][i][
                [concept_ids.index(cid) for cid in c3.bank]],
            diagnosis=str(test_meta.diagnosis.iloc[i]),
            run_metadata=dict(condition="C3", bank_version="v1-constrained"),
        )
        for i in range(len(y["test"]))
    ]
    trace_path = explain.write_traces(explain.attach_narrative(traces), cfgmod.REPORTS / "explanation_traces.jsonl")
    audit = explain.audit_traces(
        explain.attach_narrative(traces), c3.head, c3.concept_probabilities, c3.bank, records,
        levels["test"][:, [concept_ids.index(cid) for cid in c3.bank]], y["test"],
        sample_size=min(20, len(traces)), seed=0,
        diagnoses=[str(t["ground_truth"]["diagnosis"]) for t in traces])
    audit.pop("reports", None)
    audit["path"] = str(trace_path)
    report.write_json(audit, cfgmod.REPORTS / "explanation_trace_audit.json")
    print(f"[F] traces: {len(traces)} written, audit pass rate {audit['pass_rate']:.2f}")

    # ---------------------------------------------------------------- manifest
    run["coverage"] = coverage
    run["gate"] = gate_payload
    run["primary_comparisons"] = comparisons
    run["trace_audit"] = audit
    run["finished"] = dt.datetime.now().isoformat(timespec="seconds")
    manifest = dict(
        created=run["finished"], python=sys.version.split()[0], platform=platform.platform(),
        torch=torch.__version__, device=str(device), config=cfgmod.CFG,
        schema_version="1.0.0", n_concepts=len(records), banks=banks,
        agent=run["agent"], gate=gate_payload, primary_comparisons=comparisons,
        splits=json.loads((cfgmod.MANIFESTS / "split_summary.json").read_text()),
        deviations=[
            "Backbone is frozen ImageNet ResNet-50, not a vision-language encoder (Sec. 6.3).",
            "Official test split is reporting-only; it was executed repeatedly during debugging.",
            "H1 non-inferiority withdrawn; reported descriptively with a measured noise floor.",
            "C2 in THIS run is the v1 arm and was guideline-derived by construction: the "
            "candidate list, the instruction and the worked example all carried the guideline "
            "despite guideline=None. It is replaced by the authoring procedure in "
            "conditions.py (configs/preregistration_v2.md Sec. 10.2 A13). See "
            "reports/agent_workflow_audit.md Sec. 4.",
            "No narrative rendering (decision D5); no localization (no annotations exist).",
        ],
        outputs=sorted(str(p.relative_to(cfgmod.ROOT)) for p in [
            cfgmod.REPORTS / "results_test.csv", cfgmod.REPORTS / "results_per_seed.csv",
            cfgmod.REPORTS / "concept_quality.csv", cfgmod.REPORTS / "concept_interventions.csv",
            cfgmod.REPORTS / "feasibility_gate.json",
            cfgmod.REPORTS / "primary_comparisons.json", cfgmod.REPORTS / "explanation_traces.jsonl",
            cfgmod.REPORTS / "explanation_trace_audit.json", cfgmod.CONCEPTS / "edits.jsonl",
        ]),
    )
    report.write_json(manifest, cfgmod.EXPERIMENTS / "manifest.json")
    print("[I] manifest written")
    return run

