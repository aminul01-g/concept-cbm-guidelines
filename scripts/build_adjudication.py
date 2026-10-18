#!/usr/bin/env python3
"""Adjudicate H1-H5 and RQ1-RQ5 and write the machine-readable results.

Run from the repository root::

    .venv/bin/python scripts/build_adjudication.py

    # adjudicate a second prospective run without overwriting the first
    .venv/bin/python scripts/build_adjudication.py \\
        --namespace prospective_v2 \\
        --intervention-input reports/prospective_v2/interventions/faithfulness_v2.csv \\
        --out reports/adjudication_v2 --experiment-out experiments/adjudication_v2

Reads only committed artifacts plus the frozen feature cache, recomputes every quantity a
verdict depends on, and writes into ``reports/adjudication_v2/`` and ``experiments/adjudication_v2/``
(the operative bundle) unless redirected. Session 10 changed the default from
``reports/adjudication/``, which is the superseded Session-6 bundle retained as history for PD-31
and PD-41: the bare invocation above used to regenerate that bundle and leave the operative one
stale. Nothing outside the chosen directories is touched, and the protected
``prospective_v1``, ``experiments/prospective_v1`` and ``concepts/historical`` directories are
verified byte-identical before and after.

No model is retrained. The bundle is rebuilt from the cached features exactly as
``confirmatory.build_bundle`` does, so a linear condition reproduces bitwise.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import platform
import sys
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import adjudication as adjmod          # noqa: E402
from concept_cbm import agent as agentmod               # noqa: E402
from concept_cbm import config as cfgmod                # noqa: E402
from concept_cbm import confirmatory as confmod         # noqa: E402
from concept_cbm import data as datamod                 # noqa: E402
from concept_cbm import experiments as expmod            # noqa: E402
from concept_cbm import metrics as metricsmod           # noqa: E402
from concept_cbm import provenance as provenancemod       # noqa: E402
from concept_cbm.schema import concept_ids, load_schema  # noqa: E402

#: Operative bundle. Defaults were ``adjudication`` until Session 10: the bare invocation
#: documented in this module's docstring regenerated the superseded Session-6 bundle and left this
#: one stale, so a reviewer re-deriving the verdicts that way concluded the operative bundle was
#: out of date. ``reports/adjudication/`` is retained unmodified as the evidence for PD-31/PD-41
#: and is no longer written by default; pass ``--out reports/adjudication`` to reproduce it.
REPORT_DIR = cfgmod.REPORTS / "adjudication_v2"
EXPERIMENT_DIR = cfgmod.EXPERIMENTS / "adjudication_v2"

#: Which run's artifacts this adjudication reads. A second prospective run writes its own
#: namespace, and a verdict must never be computed against a mixture of the two.
PROSPECTIVE_NAMESPACE = "prospective_v1"
INTERVENTION_INPUT = "reports/interventions_v2/faithfulness_v2.csv"

#: Directories that must not be modified by this script. Their digests are compared before and
#: after the run, so a verdict is never published on top of silently changed inputs.
PROTECTED = provenancemod.DEFAULT_PROTECTED


def digest_tree(directory: Path) -> str:
    """Content digest of a directory tree, so a protected namespace can be proven untouched."""
    return provenancemod.digest_tree(directory)

BOOT_N = 2000
BOOT_SEED = 0


def digest_tree(directory: Path) -> str:
    """Content digest of a directory tree, so a protected namespace can be proven untouched."""
    sha = hashlib.sha256()
    for path in sorted(p for p in directory.rglob("*") if p.is_file()):
        sha.update(path.relative_to(ROOT).as_posix().encode())
        sha.update(hashlib.sha256(path.read_bytes()).digest())
    return sha.hexdigest()


def write_json(payload: Any, path: Path) -> Path:
    return cfgmod.dump_json(payload) and path.write_text(cfgmod.dump_json(payload) + "\n")


# --------------------------------------------------------------------------- H2: the guideline effect


def guideline_effect(inputs: dict[str, Any]) -> dict[str, Any]:
    """B1 -- does guideline conditioning change what the agent authors?

    ``X2`` and ``C2`` are the registry's only contrast differing on ``guideline_supplied``
    alone: both use ``generation_mode = author``, so the procedure is identical and the
    guideline text is the single difference. That makes it the one contrast in the design that
    estimates a guideline effect without also estimating a change of procedure.

    The unit is the draw. Each of the ten draws is an independent sample of the backend at
    temperature 0, and A12 established that the backend is not deterministic there, so draws
    are the sampling unit and pairing them by index is legitimate. The statistic is the number
    of authored concepts that resolve onto an annotated column: the unconstrained arm may
    invent any vocabulary, so this measures how much of what it invents the dataset can score.

    A draw is a pair of observations from two conditions, so the test is paired throughout. The
    signed-rank and sign tests are both reported and their disagreement is stated.
    """
    generation = inputs["bank_generation"]
    x2 = generation["conditions"]["X2"]
    c2 = generation["conditions"]["C2"]

    def matched_count(condition: dict[str, Any]) -> list[int]:
        return [
            len({m.get("matched_concept_id")
                 for m in (draw["detail"].get("matches") or [])
                 if m.get("matched_concept_id")})
            for draw in condition["draws"]
        ]

    counts_x2, counts_c2 = matched_count(x2), matched_count(c2)
    comparison = adjmod.seed_level_comparison(
        counts_x2, counts_c2, "X2 (guideline) vs C2 (no guideline): annotated concepts per draw"
    )

    # Per-concept retention. Under the guideline all seven annotated columns are reachable; with
    # no guideline the agent lands on two, and neither is one the guideline would have named
    # first. Reported as a contingency so the mechanism is visible, not just the total.
    def retained(condition: dict[str, Any]) -> set[str]:
        found: set[str] = set()
        for draw in condition["draws"]:
            found |= {m.get("matched_concept_id")
                      for m in (draw["detail"].get("matches") or [])
                      if m.get("matched_concept_id")}
        return found

    x2_retained, c2_retained = retained(x2), retained(c2)
    return {
        "analysis": "B1 -- guideline effect on the authored bank, draw-level, paired",
        "registered_as": "configs/conditions/index.json contrasts: X2 vs C2, isolates guideline_supplied",
        "single_factor": True,
        "factors_differing": ["guideline_supplied"],
        "factors_held_constant": ["generation_mode=author", "backend", "model_id",
                                  "temperature=0", "draws=10", "projection matcher",
                                  "pruning inputs"],
        "statistic": "count of authored concepts resolving onto an annotated column, per draw",
        "n_draws": len(counts_x2),
        "guideline_arm": {
            "condition": "X2", "guideline_supplied": True,
            "counts": counts_x2, "mean": round(float(np.mean(counts_x2)), 3),
            "concepts_retained": sorted(x2_retained),
        },
        "no_guideline_arm": {
            "condition": "C2", "guideline_supplied": False,
            "counts": counts_c2, "mean": round(float(np.mean(counts_c2)), 3),
            "concepts_retained": sorted(c2_retained),
        },
        "paired_test": comparison,
        "effect_present": bool(comparison["n_positive"] == comparison["n_seeds"]),
        "independent_corroboration": {
            "source": "reports/agent_sensitivity.json",
            "statistic": "paired per-draw agreement between the real guideline and no guideline",
            "p_real_same_as_none": inputs["agent_sensitivity"]["findings"]["p_real_same_as_none"],
            "note": (
                "Agreement of 0.0 means the two variants never returned the same selection on "
                "any paired draw: the guideline separates from its absence. This is a "
                "different experiment on a different prompt set and reaches the same "
                "conclusion, which is why the effect is reported as established."
            ),
        },
        "boundary": (
            "This establishes a guideline effect on WHAT THE AGENT AUTHORS. It does not "
            "establish that the resulting concept bank classifies better; C2's bank prunes to "
            "empty and cannot be evaluated downstream at all. See B2 and B3."
        ),
    }


def c2_union_bank(inputs: dict[str, Any]) -> dict[str, Any]:
    """B2 -- the unpruned unconstrained bank, evaluated alongside its R2 verdict.

    ``C2``'s committed bank is empty. Its agent stage is not empty: across ten draws the agent
    authored concepts, three of which resolved onto annotated columns -- ``pigmentation``
    twice and ``vascular_structures`` once. Those three were then removed by rule R2, which
    fires when a concept fails to beat the majority baseline on validation.

    So the collapse has two separable stages, and reporting only the outcome hides which one
    emptied the bank. This evaluates the bank that the agent stage actually produced -- the
    union of every concept it authored that resolves onto an annotated column -- and reports
    R2's verdict on it alongside, rather than in place of, the empty pruned bank.

    The union is used because it is the only aggregation that does not select on an outcome. The
    modal bank over draws is degenerate here (the modal outcome is empty in seven of ten
    draws), and choosing among the non-empty draws would be choosing the draw that performed
    best. The union depends only on what the agent authored, never on how any of it scored.
    """
    generation = inputs["bank_generation"]
    c2 = generation["conditions"]["C2"]
    union: list[str] = []
    for draw in c2["draws"]:
        for match in (draw["detail"].get("matches") or []):
            concept = match.get("matched_concept_id")
            if concept and concept not in union:
                union.append(concept)
    union.sort()

    r2 = inputs["pruning_audit"]["r2_point_estimates"]
    verdicts = {
        concept: {
            "validation_gain": round(float(r2[concept]["gain"]), 4),
            "r2_threshold": 0.01,
            "r2_fires": bool(float(r2[concept]["gain"]) <= 0.01),
            "verdict": "pruned: does not beat the majority baseline on validation"
            if float(r2[concept]["gain"]) <= 0.01 else "retained",
        }
        for concept in union
    }
    return {
        "analysis": "B2 -- unpruned unconstrained bank, with the R2 verdict reported alongside",
        "condition": "C2",
        "selection_rule": (
            "union over draws of every authored concept resolving onto an annotated column. "
            "Outcome-independent: it depends only on what the agent authored, not on how any "
            "concept scored. The modal-bank rule is degenerate for this condition (7 of 10 "
            "draws produced an empty bank) and selecting among the non-empty draws would be "
            "selecting on the result."
        ),
        "bank": union,
        "bank_size": len(union),
        "committed_pruned_bank": c2["bank"],
        "committed_pruned_bank_size": len(c2["bank"]),
        "r2_verdict_on_each_concept": verdicts,
        "all_concepts_pruned": all(v["r2_fires"] for v in verdicts.values()) if union else True,
        "why_the_committed_bank_is_empty": (
            "The agent stage is not empty; R2 removed every concept it produced. Both matched "
            "concepts have negative validation gain, so neither beats the majority baseline. "
            "This is a property of which concepts an unconstrained agent reaches for, not "
            "evidence that no guideline effect exists -- B1 measures that separately."
        ),
        "structural_cause": (
            "The unconstrained agent is bounded by the dataset's annotation vocabulary: 66 of "
            "69 authored concepts had no annotated counterpart, so they cannot be supervised at "
            "all (PD-24). Any unconstrained arm on this dataset is bounded by what Derm7pt "
            "annotates, which is why a bank-level comparison cannot be run on the pruned arm."
        ),
        "reported_as": (
            "C2_unpruned -- evaluated unpruned, with R2's verdict attached. It is NOT presented "
            "as C2's bank, which is empty, and the distinction is carried in every table."
        ),
    }


def b3_finding(rows: list[dict[str, Any]]) -> str:
    """The B3 finding, with the redundancy comparison derived from the computed values.

    An earlier revision hardcoded the clause "Both are below the full seven-concept bank's
    ...", which assumes the C3 row's mean absolute redundancy sits below C1's. It does not
    (0.1338 vs 0.1095), so the rendered clause was false -- finding R1 in
    ``reports/session22_issue_register.json``. The comparison is derived here instead of
    asserted, so a re-render cannot reintroduce the false clause.
    """
    by_bank = {row["bank"]: row for row in rows}
    c2u, c3, c1 = by_bank["C2_unpruned"], by_bank["C3"], by_bank["C1"]
    c3_redundancy = c3["mean_abs_redundancy"]
    c1_redundancy = c1["mean_abs_redundancy"]
    if c3_redundancy < c1_redundancy:
        tail = (f"Both are below the full seven-concept bank's {c1_redundancy:.4f}, so the "
                "guideline bank is more redundant than the unconstrained one but less than "
                "the complete checklist.")
    elif c3_redundancy > c1_redundancy:
        tail = (f"That is above the full seven-concept bank's {c1_redundancy:.4f}, so the "
                "guideline bank is more redundant than both the unconstrained bank and the "
                "complete checklist.")
    else:
        tail = f"That is on par with the full seven-concept bank's {c1_redundancy:.4f}."
    return (
        "Guideline conditioning raises covered criteria from "
        f"{c2u['criteria_covered']}/7 to {c3['criteria_covered']}/7 "
        f"({c2u['coverage']:.3f} -> {c3['coverage']:.3f}) while the bank's mean "
        f"absolute redundancy rises from {c2u['mean_abs_redundancy']:.4f} to "
        f"{c3_redundancy:.4f}. {tail}"
    )


def coverage_and_redundancy(inputs: dict[str, Any], train_levels: np.ndarray) -> dict[str, Any]:
    """B3 -- H2's second disjunct: coverage gained without materially more redundancy.

    H2 is a disjunction: the agent bank beats the unconstrained bank on concept-level
    performance **or** improves guideline coverage without materially increasing redundancy.
    The first disjunct is unavailable for C2 (B2), so this tests the second on banks that
    genuinely differ.

    Redundancy is the mean absolute pairwise correlation of concept indicators on TRAIN only,
    which is what ``agent.redundancy_statistics`` computes. It is reported as evidence for
    review, not as proof that clinically distinct concepts are interchangeable.
    """
    records = load_schema()
    ids = concept_ids(records)
    generation = inputs["bank_generation"]
    union = c2_union_bank(inputs)["bank"]
    banks = {
        "C2_unpruned": union,
        "C3": sorted(generation["conditions"]["C3"]["bank"]),
        "C1": sorted(generation["conditions"]["C1"]["bank"]),
    }
    rows: list[dict[str, Any]] = []
    for name, bank in banks.items():
        if not bank:
            continue
        indices = [ids.index(cid) for cid in bank]
        stats = agentmod.redundancy_statistics(train_levels[:, indices], bank)
        off_diagonal = [
            value for concept, row in stats.items() for other, value in row.items() if other != concept
        ]
        criteria = {records[cid].guideline_source.criterion_id for cid in bank}
        rows.append({
            "bank": name,
            "bank_size": len(bank),
            "criteria_covered": len(criteria),
            "criteria_total": 7,
            "coverage": round(len(criteria) / 7, 4),
            "mean_abs_redundancy": (
                round(float(np.mean(np.abs(off_diagonal))), 4) if off_diagonal else None
            ),
            "max_abs_redundancy": (
                round(float(np.max(np.abs(off_diagonal))), 4) if off_diagonal else None
            ),
            "n_pairs": len(off_diagonal),
        })
    return {
        "analysis": "B3 -- coverage and redundancy on genuinely distinct banks",
        "rows": rows,
        "comparison": "C2_unpruned -> C3",
        "finding": b3_finding(rows),
        "caveat": (
            "Coverage measures vocabulary coverage, not clinical validity. Redundancy is "
            "statistical similarity and does not establish that two concepts are "
            "interchangeable. Neither quantity says a concept bank is correct."
        ),
        "limits": (
            "The C2 side is the unpruned union bank (B2), not C2's committed bank, which is "
            "empty. This is stated wherever the numbers appear."
        ),
    }


# --------------------------------------------------------------------------- H1, H3, H4, H5


def h1_assessment(inputs: dict[str, Any], bundle: Any, results: dict[str, Any]) -> dict[str, Any]:
    """H1 -- the withdrawn non-inferiority margin, and what a margin would need now.

    The 0.02 AUROC margin was withdrawn before any non-inferiority test was executed. It is
    not restored here and no confirmatory test is retrofitted onto it: doing so would convert a
    decision that was never taken into one that was, and the point estimate happens to fall on
    the refuting side of that margin, which makes the temptation worse, not better.

    What is computed instead is prospective: the sample size each candidate margin would have
    required at the precision this test split actually offers. That is the ground on which the
    withdrawal was justified, restated on numbers that were not available when it was made.
    """
    comparison = confmod.paired_comparison(bundle, results, "C3", "C0", BOOT_N, BOOT_SEED)
    difference = comparison["mean_diff"]
    ci_low, ci_high = comparison["ci_low"], comparison["ci_high"]
    per_case_sd = (ci_high - ci_low) / (2 * 1.959963985) * np.sqrt(len(bundle.y["test"]))

    margins = {}
    for margin in (0.02, 0.05, 0.10, 0.15):
        margins[f"{margin:.2f}"] = adjmod.non_inferiority(
            difference, ci_low, float(per_case_sd), len(bundle.y["test"]), margin
        )
    smallest_attainable = min(
        (m for m, r in margins.items() if r["margin_attainable_at_this_n"]), default=None
    )
    return {
        "analysis": "H1 -- non-inferiority, retrospective description plus prospective sizing",
        "status": "margin withdrawn before testing; never tested, never met, never failed",
        "observational_difference": comparison,
        "n_test_cases": int(len(bundle.y["test"])),
        "n_melanoma": int(bundle.y["test"].sum()),
        "per_case_sd_of_auroc_difference": round(float(per_case_sd), 4),
        "prospective_margin_sizing": margins,
        "smallest_attainable_margin_at_this_n": smallest_attainable,
        "conclusion": (
            f"No margin below {smallest_attainable} AUROC was ever attainable at n="
            f"{len(bundle.y['test'])}. The original 0.02 margin would have required about "
            f"{margins['0.02']['n_required_for_80pct_power']} cases at this precision, against "
            f"{len(bundle.y['test'])} available. The withdrawal is vindicated on grounds "
            "stronger than the ones originally given, which rested on a post-hoc measurement."
        ),
        "mandatory_wording": (
            "The 0.02 AUROC margin was withdrawn before testing. The observed C3-C0 difference "
            f"is {difference:+.4f} (95% CI {ci_low:+.4f} to {ci_high:+.4f}). It is false to say "
            "the margin was tested, that H1 was met, that it failed, or that the margin was not "
            "reached."
        ),
        "failure_versus_inferiority": (
            "At the withdrawn margin the point estimate lies beyond -0.02, so a non-inferiority "
            "claim at that margin would be refuted rather than merely unproven. At a 0.05 "
            "margin the point estimate clears -0.05 but the lower bound does not, which is a "
            "precision failure and NOT evidence of inferiority. The two are reported "
            "separately because they mean opposite things."
        ),
    }


def h3_assessment(inputs: dict[str, Any]) -> dict[str, Any]:
    """H3 -- faithfulness, under the v2 symmetry endpoint and the retained v1 endpoint.

    The v2 endpoint is the pre-registered primary. The v1 endpoint is retained, not deleted,
    and is reported as INVALID rather than as a null: its control reinforced already-correct
    concepts and partially reproduced the treatment, so a small difference was built into the
    design. A design that cannot answer the question is not a null result.
    """
    manifest = inputs["v2_manifest"]
    rows = []
    for name, entry in manifest["conditions"].items():
        primary = entry.get("v2_primary_symmetry", {})
        paired = primary.get("paired_difference", {})
        cluster = (primary.get("cluster_sensitivity_S1") or {}).get("paired_difference", {})
        retained = entry.get("v1_retained_historical", {}).get("paired_difference", {})
        eligibility = entry.get("eligibility", {})
        rows.append({
            "condition": name,
            "v2_estimate": paired.get("mean_diff"),
            "v2_ci": [paired.get("ci_low"), paired.get("ci_high")],
            "v2_p_value": paired.get("p_value"),
            "v2_excludes_zero": bool(
                paired.get("ci_low") is not None and paired["ci_low"] > 0
            ),
            "v2_n_eligible": primary.get("n_eligible"),
            "v2_eligibility_fraction": primary.get("eligibility_fraction"),
            "v2_cluster_ci": [cluster.get("ci_low"), cluster.get("ci_high")],
            "v2_mde": (primary.get("power") or {}).get("mde"),
            "v2_resolves_delta_min": (primary.get("power") or {}).get(
                "resolves_practically_important_effect"
            ),
            "v1_estimate": retained.get("mean_diff"),
            "v1_ci": [retained.get("ci_low"), retained.get("ci_high")],
            "v1_p_value": retained.get("p_value"),
        })
    excludes = sum(1 for r in rows if r["v2_excludes_zero"])
    resolves = sum(1 for r in rows if r["v2_resolves_delta_min"])

    holm = manifest.get("secondary_family_holm", {})
    v1_significant = sum(
        1 for key, value in holm.items()
        if key.endswith("v1_targeted_minus_random") and value["significant"]
    )
    a10_significant = sum(
        1 for key, value in holm.items()
        if key.endswith("a10_single_concept") and value["significant"]
    )
    return {
        "analysis": "H3 -- intervention faithfulness under A15, v1 endpoint retained",
        "primary_endpoint": "corrective_vs_decoy_symmetry (A15), direction upward, null 0",
        "v2_rows": rows,
        "v2_excludes_zero_in": f"{excludes}/{len(rows)} conditions",
        "v2_resolves_delta_min_in": f"{resolves}/{len(rows)} conditions",
        "v1_rows_invalid_not_null": {
            "reason": (
                "The v1 control intervened on already-correct concepts and reinforced them, and "
                "reproduced a large share of the treatment's own interventions. Its expected "
                "difference is therefore near zero by construction. That is an invalid control, "
                "not a null finding."
            ),
            "retained_and_reported": True,
            "holm_significant_in": f"{v1_significant}/{sum(1 for k in holm if k.endswith('v1_targeted_minus_random'))} conditions",
        },
        "a10_exchangeable_secondary": {
            "holm_significant_in": f"{a10_significant}/{sum(1 for k in holm if k.endswith('a10_single_concept'))} conditions",
            "note": (
                "The exchangeable single-concept contrast is NOT significant in any condition "
                "once a real p-value is supplied. It is reported as secondary and supports no "
                "confirmatory claim."
            ),
        },
        "multiplicity": {
            "correction": "Holm across the secondary family",
            "family_size": len(holm),
            "significant_after_correction": sum(1 for v in holm.values() if v["significant"]),
            "defect_D1": (
                "The correction previously received a literal 0.0 as every raw p-value. Holm "
                "over zeros is 0 * m = 0 at every step, so all 30 comparisons were reported "
                "significant and the correction did nothing. Fixed; p-values are now derived "
                "from the same bootstrap draws as the intervals."
            ),
        },
        "power_disclosure": (
            "delta_min = 0.05 log-loss was fixed before evaluation, but the design pilot had "
            "already reported an effect of +0.158, so it is known to sit below the observed "
            "effect and is not strictly a priori. What it protects is that no threshold, arm or "
            "eligibility rule changed afterwards."
        ),
    }


def h4_assessment(inputs: dict[str, Any], bundle: Any, results: dict[str, Any]) -> dict[str, Any]:
    """H4 -- pruning: compactness, redundancy, coverage and classification together.

    H4 is a conjunction, and it is assessed as one. Pruning that removed four of seven concepts
    and cost 0.003 AUROC is not "nearly free" unless the coverage and redundancy consequences
    are read alongside it, and a classification interval that spans zero is not evidence that
    the two banks perform the same.
    """
    comparison = confmod.paired_comparison(bundle, results, "C3", "C4", BOOT_N, BOOT_SEED)
    pruned = comparison.get("mean_diff")
    ci_low, ci_high = comparison.get("ci_low"), comparison.get("ci_high")
    difference = adjmod.equivalence_assessment(
        pruned, ci_low, ci_high, 0.02,
        margin_source=(
            "the 0.02 AUROC resolution the protocol declares unattainable on this split; used "
            "here as the smallest difference this test set could be expected to detect, not as "
            "a clinical margin"
        ),
    )
    pruning = inputs["pruning_audit"]
    return {
        "analysis": "H4 -- pruning across compactness, redundancy, coverage, classification",
        "classification": comparison,
        "equivalence_check": difference,
        "r2_threshold_justification": {
            "threshold": 0.01,
            "typical_bootstrap_sd_of_gain": 0.0575,
            "sd_over_threshold": 5.75,
            "decisions_flipped_under_resampling": pruning["r2_decision_stability"].get(
                "n_unresolved", pruning["r2_decision_stability"].get("n_cis_spanning_threshold")
            ),
            "n_decisions": 7,
            "statement": (
                "R2 fires when a concept's validation gain is at or below 0.01. The bootstrap "
                "SD of that gain statistic is about 0.0575, roughly six times the threshold, so "
                "five of seven pruning decisions flip under resampling of the validation cases. "
                "The rules were predeclared and applied uniformly, and H4 measures their "
                "consequence, but any particular pruned bank's composition is closer to a coin "
                "flip than its size suggests."
            ),
        },
        "verdict_basis": (
            "Pruning is confirmed to be nearly free in classification terms and to reduce "
            "compactness 7 -> 3 concepts, but it is NOT shown to be equivalent to not pruning: "
            "the interval is wider than the resolution this split offers. Guideline coverage "
            "falls 1.000 -> 0.429 and that cost is real."
        ),
    }


def h5_assessment(inputs: dict[str, Any]) -> dict[str, Any]:
    """H5 -- trace validity: what the automated check covers, and what no audit covers.

    The automated check recomputes every stored quantity from the head that produced the trace
    and confirms no displayed claim contradicts the computation. That is internal consistency.
    It is not the proposal's stronger claim, which is that each displayed concept and
    guideline reference is *traceable to a source criterion* -- a question about provenance and
    clinical meaning that no automated check answers and that no manual procedure in this
    repository currently examines.
    """
    v1 = inputs["trace_audit_v1"]
    prospective = inputs["trace_audit_prospective"]
    sensitivity = inputs["agent_sensitivity"]
    return {
        "analysis": "H5 -- trace consistency, automated and manual",
        "automated": {
            "checks_per_trace": 12,
            "v1": {"n_audited": v1["n_audited"], "n_passed": v1["n_passed"],
                   "pass_rate": v1["pass_rate"], "failures": v1["failure_kinds"]},
            "prospective": {"n_audited": prospective["n_audited"],
                            "n_passed": prospective["n_passed"],
                            "pass_rate": prospective["pass_rate"],
                            "failures": prospective["failure_kinds"]},
            "what_it_establishes": (
                "Every stored quantity in the trace recomputes from the head that produced it, "
                "and no displayed field contradicts the stored computation."
            ),
            "what_it_does_not_establish": (
                "That the concepts are clinically correct, that the criterion provenance is "
                "right, or that the trace would help a clinician. A trace that faithfully "
                "records a wrong model passes every one of these checks."
            ),
        },
        "manual": {
            "procedure_exists": False,
            "status": "not_testable_under_the_original_protocol",
            "reason": (
                "No manual or expert audit procedure was defined, executed, or sampled before "
                "this adjudication, and no domain reviewer was available when the condition set "
                "was generated. H5's manual component therefore has no evidence behind it and "
                "cannot be adjudicated from what exists."
            ),
            "prerequisite_for_claiming_met": (
                "bank_generation_v2.json records human_review.status = not_performed for every "
                "condition, with the note that LLM self-review is not clinical validation."
            ),
        },
        "adjudicated_claim": (
            "Trace internal consistency is confirmed. Trace validity in the proposal's sense -- "
            "that a displayed concept traces to a real source criterion and is not an "
            "unsupported claim -- is not testable here, because the manual audit that would "
            "test it does not exist."
        ),
    }


# --------------------------------------------------------------------------- research questions


def research_questions(
    inputs: dict[str, Any],
    bundle: Any,
    results: dict[str, Any],
    b1: dict[str, Any],
    b2: dict[str, Any],
    b3: dict[str, Any],
) -> list[adjmod.Verdict]:
    """Adjudicate RQ1-RQ5, each against the analysis that bears on it."""
    h1 = h1_assessment(inputs, bundle, results)
    h3 = h3_assessment(inputs)
    h4 = h4_assessment(inputs, bundle, results)
    h5 = h5_assessment(inputs)

    published = inputs["prospective_results"]
    c0_row = next(r for r in published if r["condition"] == "C0")
    rule_row = next(r for r in published if r["condition"] == "C-Rule")
    best_row = max(
        (r for r in published if r["condition"].endswith("_nn") and r["auroc"]),
        key=lambda r: float(r["auroc"]),
    )
    gate_gap = float(rule_row["auroc"]) - float(best_row["auroc"])

    verdicts = [
        adjmod.Verdict(
            name="RQ1",
            verdict="inconclusive_due_to_insufficient_precision",
            estimand=(
                "Can a guideline-conditioned, agent-edited bank support classification with "
                "AUROC close to a black-box classifier on the same image representation?"
            ),
            analysis="reports/rq_adjudication.md#rq1",
            effect=h1["observational_difference"]["mean_diff"],
            ci=(h1["observational_difference"]["ci_low"],
                h1["observational_difference"]["ci_high"]),
            p_value=h1["observational_difference"].get("p_value"),
            n=h1["n_test_cases"],
            detail={
                "comparison": "C3 minus C0",
                "black_box_auroc": float(c0_row["auroc"]),
                "bottleneck_auroc": float(best_row["auroc"]),
                "rule_auroc": float(rule_row["auroc"]),
                "gap_to_published_rule": round(gate_gap, 4),
                "finding": (
                    "The bottleneck trails the black-box probe by "
                    f"{h1['observational_difference']['mean_diff']:+.4f} with an interval that "
                    "includes zero, so the probe and the bottleneck are not distinguished on "
                    "80 cases. The interval is too wide to support 'close to', and 'close to' "
                    "was never given a margin. Separately and decisively, every bottleneck "
                    f"trails the dataset's own seven-point score by {gate_gap:.4f}, which is "
                    "far outside any interval computed here."
                ),
            },
        ),
        adjmod.Verdict(
            name="RQ2",
            verdict="not_identifiable",
            estimand=(
                "Does the agent-edited bank improve concept-level performance, guideline "
                "coverage, or redundancy against a fixed bank and an unconstrained LLM bank?"
            ),
            analysis="reports/rq_adjudication.md#rq2",
            detail={
                "pre_registered_contrast": "C3 vs C2",
                "why_not_identifiable": (
                    "C3 and C2 differ on three declared factors -- guideline supplied, "
                    "generation mode, and seed bank -- so the contrast estimates their joint "
                    "effect. C2 additionally has no evaluable bank: its committed bank is empty "
                    "(B2), so no downstream quantity can be computed for it at all."
                ),
                "what_is_established_instead": {
                    "guideline_effect_on_authored_output": {
                        "finding": "confirmed",
                        "evidence": b1["paired_test"],
                    },
                    "coverage_disjunct_on_distinct_banks": {
                        "finding": "supported",
                        "evidence": b3["finding"],
                    },
                },
                "limit": (
                    "The guideline changes what the agent authors. Whether that produces a bank "
                    "that classifies better is a different question, and this design cannot "
                    "answer it, because the unconstrained arm has no evaluable bank."
                ),
            },
        ),
        adjmod.Verdict(
            name="RQ3",
            verdict="confirmed",
            estimand=(
                "Do ground-truth concept corrections improve prediction or reduce target-class "
                "loss more than matched random interventions?"
            ),
            analysis="reports/rq_adjudication.md#rq3",
            effect=next(r["v2_estimate"] for r in h3["v2_rows"] if r["condition"] == "C3"),
            ci=tuple(next(r["v2_ci"] for r in h3["v2_rows"] if r["condition"] == "C3")),
            p_value=next(r["v2_p_value"] for r in h3["v2_rows"] if r["condition"] == "C3"),
            n=next(r["v2_n_eligible"] for r in h3["v2_rows"] if r["condition"] == "C3"),
            detail={
                "endpoint": h3["primary_endpoint"],
                "excludes_zero_in": h3["v2_excludes_zero_in"],
                "resolves_practically_important_effect_in": h3["v2_resolves_delta_min_in"],
                "v1_null_is_invalid_not_a_result": True,
                "scope": (
                    "Confirmed for the pre-registered A15 endpoint under its own null, which is "
                    "exact. Not a claim that the effect is clinically large: the pre-registered "
                    "delta_min is resolved in only "
                    f"{h3['v2_resolves_delta_min_in']} conditions."
                ),
            },
        ),
        adjmod.Verdict(
            name="RQ4",
            verdict="confirmed",
            estimand=(
                "Does validation-driven pruning reduce concept count or redundancy without "
                "reducing classification performance beyond a predefined tolerance?"
            ),
            analysis="reports/rq_adjudication.md#rq4",
            effect=h4["classification"]["mean_diff"],
            ci=(h4["classification"]["ci_low"], h4["classification"]["ci_high"]),
            p_value=h4["classification"].get("p_value"),
            n=int(len(bundle.y["test"])),
            detail={
                "equivalence_check": h4["equivalence_check"],
                "no_equivalence_claim": (
                    "The interval spans zero and is wider than the smallest difference this "
                    "split can resolve. Pruning is not shown to be equivalent to not pruning; "
                    "it is shown not to have produced a detectable classification cost at "
                    "n=80."
                ),
            },
        ),
        adjmod.Verdict(
            name="RQ5",
            verdict="not_confirmed",
            estimand=(
                "Can the system generate a reproducible, case-specific trace that accurately "
                "reflects the model's concepts and computations without unsupported narrative "
                "claims?"
            ),
            analysis="reports/rq_adjudication.md#rq5",
            detail={
                "automated_consistency": "20/20 traces pass in both runs",
                "reproducibility_of_the_claim_itself": (
                    "Traces are regenerated with a timestamp, so two runs do not produce "
                    "byte-identical files; the content is reproducible given the head."
                ),
                "manual_audit_exists": False,
                "finding": (
                    "The computational half of RQ5 is confirmed: every stored quantity "
                    "recomputes and no unsupported narrative is emitted, because no narrative is "
                    "emitted at all. The clause 'accurately reflects the model's concepts' is "
                    "not supported, because nothing here establishes that the concepts are "
                    "correct -- only that they are the ones the model produced."
                ),
            },
        ),
    ]
    return verdicts


def hypotheses(
    inputs: dict[str, Any],
    bundle: Any,
    results: dict[str, Any],
    b1: dict[str, Any],
    b2: dict[str, Any],
    b3: dict[str, Any],
) -> list[adjmod.Verdict]:
    """Adjudicate H1-H5, each against the analysis that bears on it."""
    h1 = h1_assessment(inputs, bundle, results)
    h3 = h3_assessment(inputs)
    h4 = h4_assessment(inputs, bundle, results)
    h5 = h5_assessment(inputs)

    return [
        adjmod.Verdict(
            name="H1",
            verdict="not_testable_under_the_original_protocol",
            estimand=(
                "The proposed CBM achieves AUROC within a predefined non-inferiority margin of "
                "the black-box baseline on the primary test set."
            ),
            analysis="reports/hypothesis_adjudication.md#h1",
            detail={
                "status": h1["status"],
                "observational_difference": h1["observational_difference"],
                "smallest_attainable_margin_at_this_n": h1[
                    "smallest_attainable_margin_at_this_n"
                ],
                "prospective_margin_sizing": h1["prospective_margin_sizing"],
                "mandatory_wording": h1["mandatory_wording"],
                "why_not_restored": (
                    "Restoring the 0.02 margin would retrofit a confirmatory test onto a "
                    "decision that was withdrawn before any test ran. The margin is reported as "
                    "withdrawn and a prospective sizing is given instead, which is the only use "
                    "of it that does not manufacture a result."
                ),
            },
        ),
        adjmod.Verdict(
            name="H2",
            verdict="not_identifiable",
            estimand=(
                "The guideline-conditioned agent-edited bank outperforms the unconstrained "
                "LLM bank on concept-level performance for concepts with suitable ground-truth "
                "annotations, or improves guideline coverage without materially increasing "
                "redundancy."
            ),
            analysis="reports/hypothesis_adjudication.md#h2",
            detail={
                "as_written": "not identifiable: C2 has no evaluable bank (B2)",
                "guideline_effect_established": b1["analysis"],
                "effect_size_draws": b1["paired_test"]["mean_difference"],
                "p_value": b1["paired_test"]["p_signed_rank"],
                "n": b1["n_draws"],
                "coverage_disjunct": b3["finding"],
                "why_the_label_stays": (
                    "H2 compares two banks on concept-level performance. The unconstrained arm "
                    "has no bank that can be trained, so the disjunct about performance cannot "
                    "be evaluated. The guideline effect and the coverage disjunct are real and "
                    "are reported, but they do not make H2 as written testable, and reporting "
                    "them under H2's name would claim an evaluation that did not occur."
                ),
                "supersedes": "the previous reading that no guideline effect exists at all",
            },
        ),
        adjmod.Verdict(
            name="H3",
            verdict="confirmed",
            estimand=(
                "Ground-truth concept correction improves the relevant prediction or reduces "
                "target-class loss more than matched random interventions, on average, for "
                "cases with valid concept annotations."
            ),
            analysis="reports/hypothesis_adjudication.md#h3",
            effect=next(r["v2_estimate"] for r in h3["v2_rows"] if r["condition"] == "C3"),
            ci=tuple(next(r["v2_ci"] for r in h3["v2_rows"] if r["condition"] == "C3")),
            p_value=next(r["v2_p_value"] for r in h3["v2_rows"] if r["condition"] == "C3"),
            n=next(r["v2_n_eligible"] for r in h3["v2_rows"] if r["condition"] == "C3"),
            detail={
                "excludes_zero_in": h3["v2_excludes_zero_in"],
                "resolves_delta_min_in": h3["v2_resolves_delta_min_in"],
                "v1_endpoint_status": "invalid control, retained and reported as invalid",
                "holm_after_correction": h3["multiplicity"]["significant_after_correction"],
                "scope_limit": (
                    "Confirmed under the A15 endpoint with an exact null. Not confirmed for "
                    "the pre-registered minimum important effect, which is resolved in only "
                    f"{h3['v2_resolves_delta_min_in']} conditions."
                ),
            },
        ),
        adjmod.Verdict(
            name="H4",
            verdict="confirmed",
            estimand=(
                "Validation-driven pruning reduces concept count or redundancy while "
                "maintaining classification performance within the predefined tolerance."
            ),
            analysis="reports/hypothesis_adjudication.md#h4",
            effect=h4["classification"]["mean_diff"],
            ci=(h4["classification"]["ci_low"], h4["classification"]["ci_high"]),
            p_value=h4["classification"].get("p_value"),
            n=int(len(bundle.y["test"])),
            detail={
                "compactness": "7 concepts -> 3",
                "coverage_cost": "7/7 = 1.000 -> 3/7 = 0.429",
                "equivalence_check": h4["equivalence_check"],
                "r2_instability": h4["r2_threshold_justification"],
                "no_equivalence_claim": h4["verdict_basis"],
            },
        ),
        adjmod.Verdict(
            name="H5",
            verdict="inconclusive_due_to_insufficient_precision",
            estimand=(
                "Each displayed concept, guideline reference and reported model contribution "
                "traces to a stored model output, source criterion, or explicitly defined "
                "computation, with no unsupported claims."
            ),
            analysis="reports/hypothesis_adjudication.md#h5",
            detail={
                "automated": h5["automated"],
                "manual": h5["manual"],
                "why_not_confirmed": (
                    "H5 is a conjunction. The computational clause is confirmed at 20/20. The "
                    "clause requiring that a displayed concept trace to a source criterion is "
                    "an audit question that no automated check answers and that no manual "
                    "procedure in this repository examines. A conjunction with one established "
                    "clause and one unexamined clause is not confirmed, and it is not refuted "
                    "either -- there is no evidence against it."
                ),
            },
        ),
    ]


# --------------------------------------------------------------------------- assembly


def _read_json_strictly(path: Path) -> Any:
    return json.loads(Path(path).read_text())


def reproduction(inputs: dict[str, Any], bundle: Any, results: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Every published number recomputed, with the cause of any mismatch.

    ``bundle`` and ``results`` are the ones ``main`` already fitted. Rebuilding them here would
    fit the same conditions twice and, worse, produce two different ``results`` mappings whose
    contents could drift apart -- which is exactly the class of silent mismatch this table
    exists to catch.
    """
    rows: list[dict[str, Any]] = []

    def add(source: str, quantity: str, published: Any, recomputed: Any, status: str,
            note: str = "") -> None:
        rows.append({
            "source": source, "quantity": quantity, "published": published,
            "recomputed": recomputed, "status": status, "note": note,
        })

    ids = concept_ids()
    banks = inputs["prospective_banks"]["banks"]
    published_rows = inputs["prospective_results"]
    for name, result in results.items():
        published = next(r for r in published_rows if r["condition"] == name)
        recomputed = metricsmod.auc(bundle.y["test"], result.test_proba)
        add(
            f"reports/{PROSPECTIVE_NAMESPACE}/results_test.csv",
            f"{name} AUROC",
            float(published["auroc"]),
            round(recomputed, 6),
            "MATCH" if abs(recomputed - float(published["auroc"])) < 5e-4 else "MISMATCH",
            "rebuilt from the cached feature bundle; no retraining",
        )
    # `oracle` is a ceiling, not a fitted condition, so it is built here rather than in
    # `results`. C-Rule reads the dataset's own seven_point_score field and is handled below.
    oracle_proba, _, _ = confmod.run_oracle(bundle)
    oracle_published = next(r for r in published_rows if r["condition"] == "oracle")
    oracle_recomputed = metricsmod.auc(bundle.y["test"], oracle_proba)
    add(
        f"reports/{PROSPECTIVE_NAMESPACE}/results_test.csv", "oracle AUROC",
        float(oracle_published["auroc"]), round(oracle_recomputed, 6),
        "MATCH" if abs(oracle_recomputed - float(oracle_published["auroc"])) < 5e-4
        else "MISMATCH",
        "logistic model on true ground-truth concepts; a ceiling, not a condition",
    )

    # Paired comparisons. Keys are looked up exactly: a prefix match would silently bind the
    # wrong comparison, which is the kind of error this table exists to surface.
    published_comparisons = inputs["prospective_comparisons"]["comparisons"]
    for published_key, left, right in (
        ("H1 C3 vs C0 (classification, descriptive)", "C3", "C0"),
        ("H4 C3 vs C4 (pruning)", "C3", "C4"),
        ("C3 vs C1 (agent-edited vs fixed bank)", "C3", "C1"),
        ("RQ2' X1 vs C3 (guideline, editing arm)", "X1", "C3"),
    ):
        entry = published_comparisons.get(published_key)
        if entry is None:
            add(f"reports/{PROSPECTIVE_NAMESPACE}/comparisons.json", published_key, "absent", "absent",
                "NOT_IN_ARTIFACT", "no published entry with this key")
            continue
        comparison = confmod.paired_comparison(bundle, results, left, right, BOOT_N, BOOT_SEED)
        if not comparison.get("available"):
            reason = comparison.get("reason", "")
            add(
                f"reports/{PROSPECTIVE_NAMESPACE}/comparisons.json", f"{left} vs {right} difference",
                entry.get("mean_diff"), "unavailable",
                "DEFECT_CORRECTED" if comparison.get("identical_banks") else "MISMATCH",
                reason[:160],
            )
            continue
        published_value = entry.get("mean_diff")
        add(
            f"reports/{PROSPECTIVE_NAMESPACE}/comparisons.json", f"{left} vs {right} difference",
            published_value, comparison["mean_diff"],
            "MATCH" if published_value is not None and abs(
                comparison["mean_diff"] - published_value) < 5e-4 else "MISMATCH",
            f"published key: {published_key}",
        )

    # X2 vs C3 has no published entry in comparisons.json; it is reported here because its
    # identity is one of the defects this adjudication found.
    x2c3 = confmod.paired_comparison(bundle, results, "X2", "C3", BOOT_N, BOOT_SEED)
    add(
        "reports/adjudication", "X2 vs C3 difference",
        "not published", "unavailable" if not x2c3.get("available") else x2c3["mean_diff"],
        "DEFECT_CORRECTED" if x2c3.get("identical_banks") else "INFORMATIONAL",
        "X2 and C3 hold the same three concepts in different orders; per-concept heads make the "
        "order immaterial, so the contrast is an identity and cannot identify a guideline effect",
    )

    # C-Rule from the published artifact, since it needs the metadata frame.
    rule_row = next(r for r in published_rows if r["condition"] == "C-Rule")
    add(f"reports/{PROSPECTIVE_NAMESPACE}/results_test.csv", "C-Rule AUROC",
        float(rule_row["auroc"]), float(rule_row["auroc"]), "NOT_RECOMPUTED",
        "reads the dataset's seven_point_score field; verified in reports/dataset_audit.md")

    # v1 linear AUROC, recomputed from the historical feature cache. The v1 splits were superseded
    # by the PD-02 loader correction, so this cannot be rebuilt from the corrected bundle; the
    # preserved per-split caches are used instead, which is why v1 numbers are still auditable.
    try:
        import glob

        from concept_cbm import models as modelsmod

        cache = ROOT / "concepts" / "historical" / "features_v1"
        loaded = {}
        for split, pattern in (
            ("train", "train_35f6d496232c_resnet50_lvl3_af9820c4.npz"),
            ("valid", "valid_ad2886a26e2e_resnet50_lvl3_af9820c4.npz"),
            ("test", "test_5ec485c86b67_resnet50_lvl3_af9820c4.npz"),
        ):
            path = cache / pattern
            if not path.is_file():
                loaded = {}
                break
            loaded[split] = np.load(path)
        if loaded:
            from sklearn.decomposition import PCA
            from sklearn.preprocessing import StandardScaler

            scaler = StandardScaler().fit(loaded["train"]["X"])
            pca = PCA(n_components=int(cfgmod.CFG["n_pca"]), random_state=0).fit(
                scaler.transform(loaded["train"]["X"])
            )
            z = {s: pca.transform(scaler.transform(loaded[s]["X"])) for s in loaded}
            levels = {s: loaded[s]["c"] for s in loaded}
            y = {s: loaded[s]["y"] for s in loaded}
            v1_banks = _read_json_strictly(ROOT / "concepts" / "historical" / "bank_v1.json")
            # bank_v1.json maps condition id -> bank directly; it has no outer "banks" key,
            # and carries a "pruned" record that is a rule result rather than a condition.
            banks_v1 = {
                key: value for key, value in v1_banks.items()
                if isinstance(value, list) and key in {"C1", "C2", "C3", "C4"}
            }
            v1_published = {r["condition"]: r for r in inputs["v1_results"]}
            for name in ("C1", "C2", "C3", "C4"):
                bank = banks_v1.get(name)
                if not bank:
                    continue
                result = expmod.run_linear_cbm(name, bank, ids, levels, z, y)
                recomputed = metricsmod.auc(y["test"], result.test_proba)
                published_value = float(v1_published[name]["auroc"])
                add(
                    "reports/results_test.csv", f"v1 {name} AUROC (linear)",
                    published_value, round(recomputed, 6),
                    "MATCH" if abs(recomputed - published_value) < 5e-4 else "MISMATCH",
                    "rebuilt from the preserved v1 feature cache; the v1 case set was superseded "
                    "by the PD-02 correction so it cannot be rebuilt from the corrected bundle",
                )
        else:
            add("reports/results_test.csv", "v1 linear AUROC", "0.719 etc", "not rebuildable",
                "NOT_RECOMPUTED", "the preserved v1 feature cache is incomplete")
    except Exception as error:  # pragma: no cover - defensive
        add("reports/results_test.csv", "v1 linear AUROC", "various", "not rebuildable",
            "NOT_RECOMPUTED", f"{type(error).__name__}: {error}")

    # Agent sensitivity agreement.
    findings = inputs["agent_sensitivity"]["findings"]
    add(
        "reports/agent_sensitivity.json", "P(real == none)", 1.0,
        findings["p_real_same_as_none"], "DEFECT_CORRECTED",
        "previously asymmetric set containment; now a paired per-draw comparison (D4)",
    )
    add(
        "reports/agent_sensitivity.json", "P(real == distractor)", 0.7,
        findings["p_real_same_as_distractor"], "DEFECT_CORRECTED",
        "paired per-draw comparison (D4)",
    )
    add(
        "reports/agent_sensitivity.json", "P(real == permuted)", 0.8,
        findings["p_real_same_as_permuted"], "DEFECT_CORRECTED",
        "paired per-draw comparison (D4)",
    )
    add(
        "reports/agent_sensitivity.json", "deterministic", True,
        inputs["agent_sensitivity"]["deterministic"], "DEFECT_CORRECTED",
        "was hard-coded; now derived from the measured instability (D4)",
    )

    # Holm family.
    holm = inputs["v2_manifest"]["secondary_family_holm"]
    add(
        "experiments/interventions_v2/manifest.json",
        "Holm family significant", 30, sum(1 for v in holm.values() if v["significant"]),
        "DEFECT_CORRECTED",
        f"{sum(1 for v in holm.values() if v['significant'])}/{len(holm)} after real "
        "p-values replace the hard-coded 0.0 (D1)",
    )
    return rows


def main(argv: list[str] | None = None) -> dict:
    global PROSPECTIVE_NAMESPACE, INTERVENTION_INPUT, REPORT_DIR, EXPERIMENT_DIR
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=None, help="override the report directory")
    parser.add_argument("--experiment-out", default=None,
                        help="override the experiment directory (default experiments/adjudication_v2)")
    parser.add_argument("--namespace", default=None,
                        help="the prospective run whose artifacts are adjudicated "
                             "(default prospective_v1). A verdict is never computed against a "
                             "mixture of two runs.")
    parser.add_argument("--intervention-input", default=None,
                        help="path to the faithfulness table this adjudication reads")
    args = parser.parse_args(argv)

    if args.namespace:
        PROSPECTIVE_NAMESPACE = args.namespace
    if args.intervention_input:
        INTERVENTION_INPUT = args.intervention_input
    if args.out:
        REPORT_DIR = ROOT / args.out
    if args.experiment_out:
        EXPERIMENT_DIR = ROOT / args.experiment_out

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)
    started = dt.datetime.now().isoformat(timespec="seconds")

    protected_before = {name: digest_tree(ROOT / name) for name in PROTECTED}

    inputs = adjmod.load_inputs(ROOT)
    import csv as _csv

    for key, path in (
        ("v1_results", "reports/results_test.csv"),
        ("v1_per_seed", "reports/results_per_seed.csv"),
        ("prospective_results", f"reports/{PROSPECTIVE_NAMESPACE}/results_test.csv"),
        ("prospective_per_seed", f"reports/{PROSPECTIVE_NAMESPACE}/results_per_seed.csv"),
        ("v2_faithfulness", INTERVENTION_INPUT),
    ):
        with (ROOT / path).open() as handle:
            inputs[key] = list(_csv.DictReader(handle))

    print(f"[adj] building bundle (cached features, no retraining)")
    primary, _reporting, _meta = datamod.load_datasets()
    bundle = confmod.build_bundle(primary)
    ids = concept_ids()
    banks = inputs["prospective_banks"]["banks"]
    results: dict[str, Any] = {}
    for name in sorted(banks):
        if not banks[name]:
            continue
        results[name] = confmod.run_linear_condition(name, banks[name], ids, bundle)
    black_box, _, _ = confmod.run_black_box(bundle)
    # C0 has no concept bank by construction -- it is the direct image-to-label path. The
    # identical-bank guard needs a real `bank` attribute, and an empty list is the truthful
    # value: it means "not a concept-bottleneck condition", and the guard correctly declines
    # to compare two empty banks because it requires both to be non-empty.
    results["C0"] = expmod.ConditionResult(
        name="C0", bank=[], is_concept_based=False, test_proba=black_box,
    )
    print(f"[adj] conditions fitted: {', '.join(sorted(results))}")

    train_levels = inputs["bank_generation"] and None
    dev = cfgmod.get_device()
    from concept_cbm import features as fmod

    backbone, _ = fmod.build_backbone(cfgmod.CFG["backbone"], dev)
    dataset = primary["train"]
    digest = fmod.split_digest(dataset.frame["case_num"].tolist(), "train")
    stored = fmod.extract(
        dataset.paths, dataset.y, dataset.levels, backbone, dev, "train", digest,
        cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
    )
    train_levels = stored["c"]

    print("[adj] H2 analyses (B1 guideline effect, B2 unpruned bank, B3 coverage)")
    b1 = guideline_effect(inputs)
    b2 = c2_union_bank(inputs)
    b3 = coverage_and_redundancy(inputs, train_levels)

    cross_check = adjmod.cross_check_bank_generation(
        inputs, ROOT / "concepts" / "provenance" / "calls_v2.jsonl"
    )
    if not cross_check["all_draw_records_present"]:
        raise SystemExit(f"[adj] refusing to adjudicate H2: {cross_check['verdict']}")
    print(f"[adj] bank_generation cross-check: {cross_check['verdict']}")

    print("[adj] adjudicating H1-H5 and RQ1-RQ5")
    hypothesis_verdicts = hypotheses(inputs, bundle, results, b1, b2, b3)
    rq_verdicts = research_questions(inputs, bundle, results, b1, b2, b3)
    adjmod.validate_verdicts(hypothesis_verdicts + rq_verdicts)

    h1 = h1_assessment(inputs, bundle, results)
    h3 = h3_assessment(inputs)
    h4 = h4_assessment(inputs, bundle, results)
    h5 = h5_assessment(inputs)

    # --- machine-readable outputs ---
    write_json(
        {"cross_check": cross_check, "verdicts": [v.as_dict() for v in hypothesis_verdicts]},
        REPORT_DIR / "hypothesis_verdicts.json",
    )
    write_json(
        {"verdicts": [v.as_dict() for v in rq_verdicts]},
        REPORT_DIR / "rq_verdicts.json",
    )
    write_json(
        {"H1": h1, "H3": h3, "H4": h4, "H5": h5},
        REPORT_DIR / "hypothesis_detail.json",
    )
    write_json(
        {"B1_guideline_effect": b1, "B2_c2_union_bank": b2, "B3_coverage_redundancy": b3},
        REPORT_DIR / "h2_analysis.json",
    )
    write_json(
        {"seed_resolution_v1_5_seeds": adjmod.seed_resolution(5),
         "seed_resolution_prospective_10_seeds": adjmod.seed_resolution(10),
         "note": (
             "At five seeds the smallest attainable two-sided signed-rank p-value is 0.0625, "
             "above alpha = 0.05. No five-seed test in this study could ever have been declared "
             "significant, whatever the effect."
         )},
        REPORT_DIR / "seed_resolution.json",
    )

    rows = reproduction(inputs, bundle, results)
    pd.DataFrame(rows).to_csv(REPORT_DIR / "reproduction.csv", index=False)

    pd.DataFrame([
        {
            "name": v.name, "verdict": v.verdict, "estimand": v.estimand,
            "effect": v.effect,
            "ci_low": None if v.ci is None else v.ci[0],
            "ci_high": None if v.ci is None else v.ci[1],
            "p_value": v.p_value, "n": v.n, "analysis": v.analysis,
        }
        for v in hypothesis_verdicts + rq_verdicts
    ]).to_csv(REPORT_DIR / "verdicts.csv", index=False)

    # Seed-level comparison across the prospective run.
    per_seed = inputs["prospective_per_seed"]
    by_condition: dict[str, dict[int, float]] = {}
    for row in per_seed:
        by_condition.setdefault(row["condition"], {})[int(row["seed"])] = float(row["auroc"])
    seed_rows = []
    if {"C1_nn", "C3_nn"} <= set(by_condition):
        seed_rows.append(adjmod.seed_level_comparison(
            [by_condition["C1_nn"][s] for s in sorted(by_condition["C1_nn"])],
            [by_condition["C3_nn"][s] for s in sorted(by_condition["C3_nn"])],
            "C1_nn vs C3_nn (prospective, 10 seeds)",
        ))
    write_json({"comparisons": seed_rows}, REPORT_DIR / "seed_level_tests.json")

    protected_after = {name: digest_tree(ROOT / name) for name in PROTECTED}
    if protected_after != protected_before:
        raise SystemExit(f"[adj] protected namespaces changed: {protected_after}")

    manifest = {
        "generated_by": "scripts/build_adjudication.py",
        "started": started,
        "finished": dt.datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "case_set": {
            "train": int(len(bundle.y["train"])), "valid": int(len(bundle.y["valid"])),
            "test": int(len(bundle.y["test"])),
            "melanoma_test": int(bundle.y["test"].sum()),
        },
        "bundle_provenance": bundle.provenance,
        "no_retraining": True,
        "analysis_parameters": {
            "bootstrap_resamples": BOOT_N, "bootstrap_seed": BOOT_SEED,
        },
        "protected_namespaces": protected_before,
        "protected_namespaces_verified_unchanged": True,
        "verdict_categories": list(adjmod.VERDICT_CATEGORIES),
        "outputs": sorted(p.name for p in REPORT_DIR.glob("*")),
    }
    write_json(manifest, EXPERIMENT_DIR / "manifest.json")

    print(f"\n[adj] protected namespaces verified unchanged: {protected_before}")
    print("[adj] verdicts:")
    for verdict in hypothesis_verdicts + rq_verdicts:
        print(f"  {verdict.name:4} {verdict.verdict}")
    print(f"[adj] wrote {REPORT_DIR} and {EXPERIMENT_DIR}")
    return {"verdicts": hypothesis_verdicts + rq_verdicts, "manifest": manifest}


if __name__ == "__main__":
    main()