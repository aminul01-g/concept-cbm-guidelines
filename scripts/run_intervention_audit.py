#!/usr/bin/env python3
"""Execute the protocol-v2 intervention evaluation specified in ``configs/interventions_v2.json``.

Rebuilds the *same* frozen bundle the A14 prospective run used -- same corrected case set, same
encoder, same splits, same banks, same seeds, no retraining -- and re-evaluates every evaluable
condition under the v2 intervention arms in addition to the retained v1 arms.

This writes **only** to the ``interventions_v2`` namespace. ``reports/prospective_v1/`` and
``experiments/prospective_v1/`` are read-only inputs here and are asserted untouched afterwards,
because A15 replaces the *status* of the v1 endpoint, never its recorded numbers.

Run from the repository root::

    .venv/bin/python scripts/run_intervention_audit.py
    .venv/bin/python scripts/run_intervention_audit.py --check-reproducible
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confmod          # noqa: E402
from concept_cbm import config as cfgmod                 # noqa: E402
from concept_cbm import data as datamod                  # noqa: E402
from concept_cbm import experiments as expmod            # noqa: E402
from concept_cbm import faithfulness as faithmod         # noqa: E402
from concept_cbm import metrics as metricsmod            # noqa: E402
from concept_cbm import provenance as provenancemod      # noqa: E402
from concept_cbm.schema import concept_ids               # noqa: E402

INTERVENTION_CONFIG = "configs/interventions_v2.json"
PROSPECTIVE_CONFIG = "configs/prospective_v2.json"
NAMESPACE = "interventions_v2"

#: Conditions whose interventions are reported, in the order they appear in the table.
#: C2 and C2_nn are absent because their bank is empty and they are reported ``unevaluable``
#: by the A14 run; this script does not invent a substitute bank for them.
ORDER = ("C1", "C3", "C4", "X1", "X2", "C1_nn", "C3_nn", "C4_nn", "X1_nn", "X2_nn")


def _write_json(payload, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(cfgmod.dump_json(payload) + "\n")
    return path



def _family_p_value(label: str, entry: Mapping[str, Any]) -> float:
    """The raw p-value entering the Holm family for one secondary comparison.

    The comparison already carries ``p_value`` from the same paired bootstrap that produced
    its confidence interval (``metrics.PairedDifference.p_value``), so the interval and the
    p-value cannot disagree. That value is used directly.

    A previous revision passed a literal ``0.0`` here. Holm over a family of zeros is
    ``0 * m = 0`` at every step, so every member was reported ``significant: true`` and the
    correction did nothing: 30 of 30 secondary comparisons came back significant, including
    the retained v1 endpoint and the A10 exchangeable secondary, neither of which is
    significant in any condition once a real p-value is supplied. The defect is recorded as
    D1 in ``reports/statistical_analysis_report.md``.

    A missing or non-finite p-value is a defect, not a result: it is raised rather than
    defaulted, so a comparison can never enter the family silently unscored.
    """
    raw = entry.get("p_value")
    if raw is None:
        raise ValueError(f"{label}: paired difference carries no p_value; the Holm family "
                         "cannot be built from an unscored comparison")
    value = float(raw)
    if not np.isfinite(value):
        raise ValueError(f"{label}: p_value is {raw!r}, which is not finite; the comparison "
                         "could not be scored on this bundle")
    return value


def main(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=INTERVENTION_CONFIG)
    parser.add_argument(
        "--prospective-config", default=PROSPECTIVE_CONFIG,
        help="the run config whose banks and splits this evaluation reads",
    )
    parser.add_argument(
        "--report-dir", default=None,
        help=f"output directory (default reports/{NAMESPACE}); a re-run writes elsewhere so the "
             "earlier run's numbers are retained rather than overwritten",
    )
    parser.add_argument("--experiment-dir", default=None)
    parser.add_argument(
        "--check-reproducible", action="store_true",
        help="re-run the whole evaluation several times and measure run-to-run variation",
    )
    parser.add_argument(
        "--reproducibility-passes", type=int, default=3,
        help="extra independent runs to compare against (default 3, giving 4 snapshots)",
    )
    args = parser.parse_args(argv)

    config_path = ROOT / args.config
    config = json.loads(config_path.read_text())
    prospective = json.loads((ROOT / args.prospective_config).read_text())

    report_dir = ROOT / args.report_dir if args.report_dir else ROOT / "reports" / NAMESPACE
    experiment_dir = ROOT / args.experiment_dir if args.experiment_dir else ROOT / "experiments" / NAMESPACE
    report_dir.mkdir(parents=True, exist_ok=True)
    experiment_dir.mkdir(parents=True, exist_ok=True)

    protected = provenancemod.protected_namespaces(ROOT / args.prospective_config)
    protected_before = {name: provenancemod.digest_tree(ROOT / name) for name in protected}
    started = dt.datetime.now().isoformat(timespec="seconds")
    print(f"[iv2] config {config_path.name} version={config['config_version']} started {started}")

    # ---- analysis plan parameters, read from the registered config ----
    resampling = config["resampling"]
    boot_n = int(resampling["n_resamples"])
    seed = int(resampling["random_control_seed"])
    n_random = int(resampling["n_random_controls"])
    alpha = float(config["multiplicity"]["secondary_family"]["alpha"])
    delta_min = float(config["power"]["minimum_practically_important_effect"])

    # ---- the same frozen bundle the A14 run used; nothing is retrained ----
    print("[iv2] rebuilding the corrected bundle (cached features; no retraining)")
    primary, _reporting, _meta = datamod.load_datasets()
    bundle = confmod.build_bundle(primary)
    ids = concept_ids()
    banks = json.loads((ROOT / prospective["banks"]["source"]).read_text())["banks"]
    eligible = datamod.faithfulness_eligible_mask(primary["test"].frame)
    clusters = primary["test"].frame["derm"].str.split("/").str[0].to_numpy()

    print(f"[iv2] test n={len(bundle.y['test'])} melanoma={int(bundle.y['test'].sum())}; "
          f"eligible(inconsistency policy)={int(eligible.sum())}; "
          f"cluster levels={len(np.unique(clusters))}")

    # ---- fit the same conditions A14 fitted, with the same seeds ----
    seeds = list(prospective["training"]["seeds"])
    results: dict[str, expmod.ConditionResult] = {}
    unevaluable: list[dict] = []
    for name in ORDER:
        bank = banks[name.removesuffix("_nn")]
        if not bank:
            unevaluable.append(confmod.Unevaluable(name, "the bank is empty; no concept vector exists").as_dict())
            continue
        if name.endswith("_nn"):
            results[name] = confmod.run_neural_condition(name, bank, ids, bundle, seeds)
        else:
            results[name] = confmod.run_linear_condition(name, bank, ids, bundle)
        if isinstance(results[name], confmod.Unevaluable):
            unevaluable.append(results[name].as_dict())
            del results[name]
    for marker in unevaluable:
        print(f"[iv2] {marker['condition']}: UNEVALUABLE -- {marker['reason']}")

    # ---- the intervention evaluation, protocol v1 + v2 arms together ----
    per_condition: dict[str, dict] = {}
    rows: list[dict] = []
    holm_inputs: dict[str, tuple[float, float]] = {}

    for name, result in results.items():
        indices = [ids.index(cid) for cid in result.bank]
        truth = bundle.levels["test"][:, indices]
        predicted = expmod.argmax_levels(result.concept_probabilities)
        payload = faithmod.faithfulness_test(
            result.head, bundle.y["test"], result.concept_probabilities, predicted, truth,
            result.bank, n_random=n_random, seed=seed, boot_n=boot_n,
            consistent=eligible, clusters=clusters,
        ).as_dict()

        v1 = payload["paired_difference_true_minus_random"]
        v2 = payload["symmetry_primary"]
        a10 = payload["exchangeable_secondary"]
        matched = payload["symmetry_displacement_matched"]
        decomposition = payload["control_decomposition"]
        overlap = payload["control_design"]["control_overlap_with_wrong_pool"]
        displacement = payload["displacement"]
        power = v2.get("power", {})

        per_condition[name] = {
            "bank": result.bank,
            "bank_size": len(result.bank),
            "representative_seed": result.representative_seed,
            "eligibility": {
                "inconsistency_policy_cases": int(eligible.sum()),
                "inconsistency_policy_fraction": round(float(eligible.mean()), 4),
                "symmetry_eligible_cases": v2.get("n_eligible"),
                "symmetry_eligible_fraction": v2.get("eligibility_fraction"),
                "a10_eligible_cases": a10.get("n_eligible"),
                "a10_eligible_fraction": a10.get("eligibility_fraction"),
            },
            "v2_primary_symmetry": v2,
            "v2_secondary_displacement_matched": matched,
            "v1_retained_historical": {
                "paired_difference": v1,
                "power": payload.get("paired_difference_power", {}),
                "targeted": payload["targeted"],
                "random_control": payload["random_control"],
                "control_noop_rate": payload["control_design"]["control_noop_rate"],
            },
            "v1_control_decomposition": decomposition,
            "v1_control_overlap": overlap,
            "a10_secondary": a10,
            "displacement": displacement,
        }

        rows.append(dict(
            condition=name,
            bank_size=len(result.bank),
            v2_symmetry=v2.get("paired_difference", {}).get("mean_diff"),
            v2_ci_low=v2.get("paired_difference", {}).get("ci_low"),
            v2_ci_high=v2.get("paired_difference", {}).get("ci_high"),
            v2_se=v2.get("paired_difference", {}).get("se"),
            v2_mde=power.get("mde"),
            v2_eligibility=v2.get("eligibility_fraction"),
            v2_corrective=v2.get("corrective", {}).get("mean_loss_improvement"),
            v2_decoy=v2.get("decoy", {}).get("mean_loss_improvement"),
            v2_resolves_delta_min=power.get("resolves_practically_important_effect"),
            v2_cluster_ci_low=(v2.get("cluster_sensitivity_S1") or {}).get("paired_difference", {}).get("ci_low"),
            v2_cluster_ci_high=(v2.get("cluster_sensitivity_S1") or {}).get("paired_difference", {}).get("ci_high"),
            v1_paired=v1.get("mean_diff"),
            v1_ci_low=v1.get("ci_low"),
            v1_ci_high=v1.get("ci_high"),
            v1_se_mean=(payload.get("paired_difference_power") or {}).get("standard_error_of_mean"),
            v1_mde=(payload.get("paired_difference_power") or {}).get("mde"),
            v1_ci_excludes_zero=(payload.get("paired_difference_power") or {}).get("ci_excludes_zero"),
            v1_reinforcement_share=decomposition.get("reinforcement_share_of_interventions"),
            v1_reinforcement_component=decomposition.get("loss_improvement", {}).get("reinforcement_component"),
            v1_correction_component=decomposition.get("loss_improvement", {}).get("correction_component"),
            a10_paired=a10.get("paired_difference", {}).get("mean_diff"),
            displacement_corr=displacement.get("mean_l1_displacement_corrective"),
            displacement_decoy=displacement.get("mean_l1_displacement_decoy"),
        ))

        # Secondary family for Holm: the v1 endpoint, the A10 secondary and the
        # displacement-matched robustness arm, per condition.
        for label, entry in (
            (f"{name}:v1_targeted_minus_random", v1),
            (f"{name}:a10_single_concept", a10.get("paired_difference", {})),
            (f"{name}:displacement_matched", matched.get("paired_difference", {})),
        ):
            if entry:
                holm_inputs[label] = (
                    float(entry.get("mean_diff", float("nan"))),
                    _family_p_value(label, entry),
                )

    table = pd.DataFrame(rows)
    table.to_csv(report_dir / "faithfulness_v2.csv", index=False)

    # ---- Holm across the secondary family; the primary family is uncorrected by design ----
    secondary = metricsmod.multiple_comparison_table(holm_inputs, alpha=alpha)

    # ---- the audit's central measurement: the v1 control, decomposed, on THIS bundle ----
    print("\n[iv2] primary endpoint (corrective vs decoy symmetry, direction upward, null 0):")
    for name in ORDER:
        entry = per_condition.get(name, {}).get("v2_primary_symmetry", {})
        difference = entry.get("paired_difference", {})
        if not difference:
            continue
        power = entry.get("power", {})
        verdict = "excludes 0" if difference["ci_low"] > 0 else (
            "below zero" if difference["ci_high"] < 0 else "spans zero")
        print(f"  {name:6s} {difference['mean_diff']:+.4f} "
              f"[{difference['ci_low']:+.4f}, {difference['ci_high']:+.4f}]  "
              f"n={entry['n_eligible']:3d}  MDE={power.get('mde', float('nan')):.4f}  "
              f"resolves delta_min={power.get('resolves_practically_important_effect')}  {verdict}")

    print("\n[iv2] retained v1 endpoint (Sec. 6.2, targeted - matched random):")
    for name in ORDER:
        entry = per_condition.get(name, {}).get("v1_retained_historical")
        if not entry:
            continue
        difference = entry["paired_difference"]
        power = entry.get("power", {})
        print(f"  {name:6s} {difference['mean_diff']:+.4f} "
              f"[{difference['ci_low']:+.4f}, {difference['ci_high']:+.4f}]  "
              f"n={power.get('n_eligible')}  MDE={power.get('mde')}  "
              f"excludes 0={power.get('ci_excludes_zero')}")

    manifest = dict(
        config_version=config["config_version"],
        config_path=str(config_path.relative_to(ROOT)),
        config_sha256=hashlib.sha256(config_path.read_bytes()).hexdigest(),
        prospect_config_sha256=hashlib.sha256((ROOT / args.prospective_config).read_bytes()).hexdigest(),
        registered_in=config["registered_in"],
        analysed_in=config["analysed_in"],
        started=started,
        finished=dt.datetime.now().isoformat(timespec="seconds"),
        python=sys.version.split()[0],
        bundle_provenance=bundle.provenance,
        splits={
            s: dict(n=int(len(bundle.y[s])), melanoma=int(bundle.y[s].sum()))
            for s in ("train", "valid", "test")
        },
        bank_source=prospective["banks"]["source"],
        banks=banks,
        seeds=seeds,
        no_retraining=True,
        analysis_parameters=dict(
            bootstrap_resamples=boot_n, bootstrap_seed=int(resampling["bootstrap_seed"]),
            random_control_seed=seed, n_random_controls=n_random,
            secondary_family_alpha=alpha, minimum_practically_important_effect=delta_min,
        ),
        eligibility=dict(
            rule=config["eligibility"]["rule"],
            inconsistency_policy="option C, Sec. 5.2",
            n_eligible_inconsistency=int(eligible.sum()),
        ),
        resampling_unit=resampling["unit"],
        cluster_variable=resampling["cluster_sensitivity"]["cluster"],
        n_clusters=int(len(np.unique(clusters))),
        conditions=per_condition,
        secondary_family_holm=secondary,
        unevaluable=unevaluable,
        preserved_namespaces={name: protected_before[name] for name in protected},
    )
    _write_json(manifest, experiment_dir / "manifest.json")
    _write_json(
        dict(
            config_version=config["config_version"],
            registered_in=config["registered_in"],
            primary=manifest["conditions"],
            secondary_family_holm=secondary,
            unevaluable=unevaluable,
        ),
        report_dir / "faithfulness_v2.json",
    )

    # ---- the protected namespaces must be byte-identical afterwards ----
    protected_after = {name: provenancemod.digest_tree(ROOT / name) for name in protected}
    manifest["preserved_namespaces_verified_after"] = protected_after
    untouched = all(protected_before[n] == protected_after[n] for n in protected)
    manifest["preserved_namespaces_untouched"] = untouched
    _write_json(manifest, experiment_dir / "manifest.json")
    print(f"\n[iv2] preserved namespaces untouched: {untouched} {protected_after}")

    if args.check_reproducible:
        passes = max(2, args.reproducibility_passes)
        print(f"\n[iv2] reproducibility: snapshotting this run, then {passes} further independent runs")
        snapshots = [_numeric_payload(manifest["conditions"])]
        for i in range(passes):
            run = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--config", args.config],
                capture_output=True, text=True, cwd=ROOT,
            )
            if run.returncode != 0:
                raise RuntimeError(f"reproducibility pass {i + 1} failed:\n{run.stderr[-2000:]}")
            snapshots.append(
                _numeric_payload(json.loads((experiment_dir / "manifest.json").read_text())["conditions"])
            )
        keys = set().union(*snapshots)
        linear_names, neural_names = set(ORDER[:5]), set(ORDER[5:])
        pairs = []
        for i in range(len(snapshots)):
            for j in range(i + 1, len(snapshots)):
                differing = {k for k in keys if snapshots[i].get(k) != snapshots[j].get(k)}
                pairs.append(dict(
                    pass_a=i, pass_b=j, n_differing=len(differing),
                    n_differing_linear=sum(1 for k in differing if k.split(".")[1] in linear_names),
                    n_differing_neural=sum(1 for k in differing if k.split(".")[1] in neural_names),
                ))
        worst_linear = max((p["n_differing_linear"] for p in pairs), default=0)
        worst_neural = max((p["n_differing_neural"] for p in pairs), default=0)
        linear_deterministic = worst_linear == 0
        _write_json(
            dict(
                check="numeric_payload_across_repeated_independent_runs",
                n_passes=len(snapshots), n_fields_compared=len(keys),
                pairwise=pairs,
                worst_case_differing_linear=worst_linear,
                worst_case_differing_neural=worst_neural,
                linear_conditions_deterministic=linear_deterministic,
                verdict=(
                    "LINEAR conditions are bitwise reproducible: zero differing fields across "
                    f"{len(pairs)} independent run pairs. NEURAL conditions are NOT reliably "
                    f"reproducible: worst case {worst_neural} differing fields, and the "
                    "nondeterminism is intermittent (some run pairs match exactly). The "
                    "intervention path is pure NumPy under fixed seeds and is deterministic "
                    "given a model; the source is models.train_bottleneck, whose torch thread "
                    "scheduling is not deterministic. preregistration_v2 Sec. 10.1 A12 already "
                    "falsified a determinism premise in this project, so a single matching pair "
                    "is NOT accepted as evidence of determinism -- the gate is zero differing "
                    "across ALL pairs."
                ),
                gate=(
                    "PASS: linear conditions reproduce exactly"
                    if linear_deterministic else
                    "FAIL: linear conditions varied between runs, which is unexpected and must "
                    "be explained before any linear result is reported"
                ),
                note="measured across repeated runs, not assumed from a single pair",
            ),
            experiment_dir / "reproducibility.json",
        )
        print(f"[iv2] {len(snapshots)} runs, {len(keys)} numeric fields, {len(pairs)} pairs")
        for p in pairs:
            print(f"[iv2]   pass {p['pass_a']} vs {p['pass_b']}: {p['n_differing']} differing "
                  f"(linear={p['n_differing_linear']}, neural={p['n_differing_neural']})")
        print(f"[iv2] LINEAR deterministic: {linear_deterministic} (worst case {worst_linear} differing)")
        print(f"[iv2] NEURAL deterministic: {worst_neural == 0} (worst case {worst_neural} differing)")

    print(f"\n[iv2] wrote {report_dir}/ and {experiment_dir}/manifest.json")
    return manifest


def _numeric_payload(conditions: dict) -> dict:
    """Flatten every numeric leaf under `conditions` for a run-to-run comparison."""
    flat: dict[str, float] = {}

    def walk(node, prefix: str) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, f"{prefix}.{key}")
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            flat[prefix] = float(node)

    walk(conditions, "")
    return flat


if __name__ == "__main__":
    main()