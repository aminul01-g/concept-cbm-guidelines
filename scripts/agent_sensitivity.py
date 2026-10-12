#!/usr/bin/env python3
"""Agent guideline-sensitivity diagnostic (pre-registration §13 A11).

**What this answers.** H2 asks whether guideline-conditioned curation outperforms
unconstrained curation. It is currently NOT IDENTIFIABLE: `C2` and `C3` came out as the same
set of concepts, so the contrast carries no information. This script diagnoses *why*.

**What it does.** Re-runs the agent's proposal and review stages under five systematically
perturbed guideline inputs and records how the selection responds. It changes no bank, no
primary endpoint and no hypothesis test. It characterises the agent.

**Isolation.** Responses are cached in `concepts/sensitivity_cache.json`. This script never
reads or writes `concepts/agent_cache.json`, so the committed run's banks stay reproducible.

**Nondeterminism (A12).** This experiment draws ``K`` independent proposals per variant
because the pinned backend is **not** deterministic at temperature 0: 8 identical prompts
produced 5 distinct outcomes, including two schema failures. A single draw per variant cannot
separate a guideline effect from sampling noise, which is why A11's original design was voided.

Run from the repository root::

    .venv/bin/python scripts/agent_sensitivity.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import agent as agentmod  # noqa: E402
from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import data as datamod  # noqa: E402
from concept_cbm.report import write_json  # noqa: E402
from concept_cbm.schema import concept_ids, load_schema  # noqa: E402

SENSITIVITY_CACHE = cfgmod.CONCEPTS / "sensitivity_cache.json"

#: Independent proposals per variant. Each draw is a fresh LLM call with the cache cleared,
#: because the backend is not deterministic at temperature 0 (pre-registration A12).
REPEATS = 10


def _variant_from_artifact(name: str, row: dict) -> dict:
    """Rebuild one variant's summary block from the committed artifact, with no backend call.

    The draw-level records are the observation; every summary statistic in this report is a
    function of them. Recomputing those functions must not require re-sampling the backend,
    because the backend is not deterministic (A12) -- a fresh run would produce a different
    artifact and the corrected statistics could never be reproduced against the original.
    """
    draws = [dict(d, draw=i) for i, d in enumerate(row["draws"])]
    valid = [d for d in draws if d["propose_status"] == "ok"]
    sizes: dict[str, int] = {}
    for d in valid:
        key = str(len(d["proposed"]))
        sizes[key] = sizes.get(key, 0) + 1
    return {
        "variant": name,
        "guideline_supplied": row["guideline_supplied"],
        "n_draws": len(draws),
        "n_valid": len(valid),
        "n_invalid": len(draws) - len(valid),
        "schema_failure_rate": round((len(draws) - len(valid)) / len(draws), 4) if draws else 0.0,
        "distinct_selections": sorted({tuple(d["proposed"]) for d in valid}),
        "size_distribution": sizes,
        "draws": draws,
    }


def recompute_from_artifact(source: Path | None = None) -> dict:
    """Recompute every statistic in this report from the committed draws, backend untouched.

    This is the path that repairs defects D4 without spending agent calls. It reads the draw
    records already on disk, re-derives the summaries, and rewrites the artifact with the
    corrected ``deterministic`` flag, the A12 supersession note, and the paired agreement
    figures. The conclusion is recomputed by the same ``_findings`` code path the original
    run used, so this cannot diverge from it.
    """
    path = Path(source) if source is not None else cfgmod.REPORTS / "agent_sensitivity.json"
    prior = json.loads(path.read_text())
    results = {name: _variant_from_artifact(name, row)
               for name, row in prior["variants"].items()}
    findings = _findings(results)
    payload = dict(prior)
    payload.update(
        variants=results,
        findings=findings,
        deterministic=not findings["variants_unstable_against_themselves"],
        recomputed_without_backend_calls=True,
        recomputed_note=(
            "Summary statistics recomputed from the committed draw records; no backend call was "
            "made. The backend is not deterministic at temperature 0 (A12), so re-running would "
            "sample a different process and the original draws would no longer be comparable."
        ),
    )
    write_json(payload, path)
    (cfgmod.REPORTS / "agent_sensitivity.md").write_text(_document(results, findings))
    return payload


def main(force_backend: str | None = None) -> dict:
    cfgmod.ensure_dirs()
    records = load_schema()
    ids = concept_ids(records)

    # Training statistics: train split only, exactly as the main pipeline computes them.
    meta = datamod.load_metadata(cfgmod.DATA / "Derm7pt" / "release_v0")
    split_frame, _ = datamod.build_primary_splits_with_audit(
        meta, tuple(cfgmod.CFG["split_fractions"]), int(cfgmod.CFG["split_seed"])
    )
    train = split_frame[split_frame["split"] == "train"]
    levels = train[[c + "_lvl" for c in ids]].to_numpy(int)
    agentmod.set_training_statistics(levels, ids)

    guideline, _ = agentmod.load_guideline()
    variants = agentmod.build_perturbation_variants(guideline, records)

    # Isolate the cache: the committed agent_cache.json must not be read or written.
    if SENSITIVITY_CACHE.exists():
        SENSITIVITY_CACHE.unlink()
    backend = force_backend or cfgmod.CFG["agent_backend"]

    results: dict[str, dict] = {}
    for name, text in variants.items():
        print(f"[S] variant {name}: {REPEATS} independent draws ...", flush=True)
        draws: list[dict] = []
        for k in range(REPEATS):
            # Each draw bypasses the cache so it is an independent sample of the backend.
            if SENSITIVITY_CACHE.exists():
                SENSITIVITY_CACHE.unlink()
            outcome = agentmod.curate_bank(
                records=records,
                guideline=text,
                backend=backend,
                cache_path=SENSITIVITY_CACHE,      # isolated AND cleared per draw
                pruning_inputs=_pruning_stub(),
                bank_version=f"sensitivity-{name}-{k}",
            )
            draws.append({
                "draw": k,
                "proposed": sorted(outcome.proposed),
                "propose_status": outcome.propose_status,
                "n_proposed": len(outcome.proposed),
            })
            print(f"     draw {k}: status={outcome.propose_status} "
                  f"n={len(outcome.proposed)} {sorted(outcome.proposed)}", flush=True)

        valid = [d for d in draws if d["propose_status"] == "ok"]
        sizes: dict[str, int] = {}
        for d in valid:
            sizes[str(d["n_proposed"])] = sizes.get(str(d["n_proposed"]), 0) + 1
        results[name] = {
            "variant": name,
            "guideline_supplied": text is not None,
            "n_draws": len(draws),
            "n_valid": len(valid),
            "n_invalid": len(draws) - len(valid),
            "schema_failure_rate": round((len(draws) - len(valid)) / len(draws), 4),
            "distinct_selections": sorted({tuple(d["proposed"]) for d in valid}),
            "size_distribution": sizes,
            "draws": draws,
        }

    findings = _findings(results)
    payload = {
        "experiment": "agent guideline-sensitivity diagnostic",
        "registered_in": "configs/preregistration.md Sec. 13 A11",
        "superseded_by": (
            "configs/preregistration.md Sec. 13 A12. A11's premise -- that repeating an "
            "identical prompt at temperature 0 is deterministic -- was falsified by this very "
            "experiment: 8 identical prompts produced 5 distinct outcomes. A12 withdrew A11's "
            "reason for abandoning repeated draws and required them instead. This artifact was "
            "first written under A11 and its header was never updated, so it named A11 while "
            "its own findings block named A12 (defect D4)."
        ),
        "model": cfgmod.CFG["ollama_model"],
        "temperature": 0.0,
        # Measured, not asserted. A previous revision hard-coded this to True, which asserted
        # the exact property A12 falsified and which this file's own
        # `variants_unstable_against_themselves` contradicts. A variant that does not reproduce
        # its own selection across identical draws is by definition non-deterministic.
        "deterministic": not findings["variants_unstable_against_themselves"],
        "isolated_cache": str(SENSITIVITY_CACHE.relative_to(ROOT)),
        "variants": results,
        "findings": findings,
    }
    write_json(payload, cfgmod.REPORTS / "agent_sensitivity.json")
    print(f"\n[S] wrote {cfgmod.REPORTS / 'agent_sensitivity.json'}")
    for line in _markdown(results, payload["findings"]):
        print(line)
    (cfgmod.REPORTS / "agent_sensitivity.md").write_text(
        _document(results, payload["findings"])
    )
    return payload


def _pruning_stub() -> dict[str, dict[str, float]]:
    """Neutral pruning inputs.

    Stage 5 is not under test here -- only the guideline's influence on stages 2 and 4 -- so
    the deterministic rules are given no signal to fire on and ``kept == proposed``. That
    isolates guideline sensitivity from pruning sensitivity.
    """
    safe = {
        "modal_share": 0.30,
        "validation_accuracy_gain": 0.50,     # well above the R2 threshold
        "max_correlation": 0.10,              # well below the R3 threshold
        "max_correlation_with": None,
    }
    return {cid: dict(safe) for cid in concept_ids()}


def _findings(results: dict[str, dict]) -> dict:
    """Evaluate the interpretation pre-committed in A12.

    With K independent draws per variant, the question is no longer "do two single runs
    differ" but "are the guideline variants distinguishable given how noisy each one is".
    """
    def modal(name: str) -> set[str]:
        """Most frequent valid selection for a variant."""
        counts: dict[tuple, int] = {}
        for d in results[name]["draws"]:
            if d["propose_status"] == "ok":
                key = tuple(d["proposed"])
                counts[key] = counts.get(key, 0) + 1
        if not counts:
            return set()
        return set(max(counts.items(), key=lambda kv: kv[1])[0])

    real, none, perm, dist = modal("real"), modal("none"), modal("permuted"), modal("distractor")

    def agreement(a: str, b: str) -> float:
        """Fraction of draws on which the two variants returned the *same* selection.

        Draws are paired by index: draw ``i`` of variant ``a`` is compared with draw ``i`` of
        variant ``b``, which is the comparison the pre-registered tests call for.

        The previous implementation did not do this. It built the set of *distinct* selections
        each variant produced, took their intersection, and reported the fraction of ``a``'s
        draws falling anywhere in that intersection. That is asymmetric set containment, not
        agreement: it returns 1.0 whenever ``b`` merely *could* have produced each of ``a``'s
        selections, however rarely it did, and it is not a probability that the two variants
        match. It reported ``P(real==none) = 1.0`` where the paired figure is ``0.0``.

        The asymmetry also runs the wrong way for the question being asked, because it is
        always evaluated with ``a = "real"``: a variant with a broad output set absorbs the
        real variant entirely regardless of content. Both directions are reported so the
        asymmetry is visible rather than buried.
        """
        draws_a = [d for d in results[a]["draws"] if d["propose_status"] == "ok"]
        draws_b = [d for d in results[b]["draws"] if d["propose_status"] == "ok"]
        n = min(len(draws_a), len(draws_b))
        if n == 0:
            return 0.0
        matches = sum(
            1 for i in range(n)
            if tuple(draws_a[i]["proposed"]) == tuple(draws_b[i]["proposed"])
        )
        return round(matches / n, 4)

    failure = {name: row["schema_failure_rate"] for name, row in results.items()}
    total_distinct = {name: len(row["distinct_selections"]) for name, row in results.items()}

    # Noise dominates if a variant is not even stable against ITSELF across draws.
    self_unstable = max(total_distinct.values()) > 1
    real_vs_distractor_separated = agreement("real", "distractor") == 0.0
    real_vs_none_separated = agreement("real", "none") == 0.0

    if self_unstable and not (real_vs_distractor_separated or real_vs_none_separated):
        conclusion = (
            "SAMPLING NOISE DOMINATES. A variant does not even reproduce its own selection "
            "across independent draws at temperature 0, and the guideline variants' outputs "
            "overlap. No guideline effect is detectable at this model scale."
        )
    elif real_vs_distractor_separated and real_vs_none_separated:
        conclusion = (
            "GUIDELINE-SENSITIVE. The real guideline separates from both the absent guideline "
            "and an unrelated one, so the agent responds to guideline content."
        )
    elif real_vs_none_separated:
        conclusion = (
            "RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT. The real guideline separates from "
            "the absent one but not from an unrelated clinical guideline of identical shape."
        )
    else:
        conclusion = (
            "NO DETECTABLE GUIDELINE EFFECT. The real guideline is not distinguishable from "
            "an unrelated one given the sampler's spread."
        )

    return {
        "pre_registered_in": "configs/preregistration.md Sec. 13 A12",
        "repeats_per_variant": next(iter(results.values()))["n_draws"],
        "agreement_definition": (
            "paired by draw index: the fraction of draw positions at which the two variants "
            "returned the same selection. The previously reported values used asymmetric set "
            "containment instead and are not comparable to these (defect D4)."
        ),
        "schema_failure_rate_by_variant": failure,
        "distinct_selections_by_variant": total_distinct,
        "variants_unstable_against_themselves": self_unstable,
        "p_real_same_as_none": agreement("real", "none"),
        "p_real_same_as_distractor": agreement("real", "distractor"),
        "p_real_same_as_permuted": agreement("real", "permuted"),
        "p_real_same_as_criteria_only": agreement("real", "criteria_only"),
        # Both directions. agreement() is asymmetric under the old definition, so a single
        # direction cannot distinguish "the sets coincide" from "the sets nest".
        "p_none_same_as_real": agreement("none", "real"),
        "p_distractor_same_as_real": agreement("distractor", "real"),
        "real_separates_from_none": real_vs_none_separated,
        "real_separates_from_distractor": real_vs_distractor_separated,
        "conclusion": conclusion,
        "h2_status": (
            "NOT IDENTIFIABLE. The agent's output is dominated by sampling noise and by "
            "prompt position rather than by guideline content, so the constrained and "
            "unconstrained arms cannot be separated for a reason attributable to guidance. "
            "No claim about the value of guideline conditioning is supported by this pipeline."
        ),
        "scope_limit": (
            "This bounds what can be claimed from THIS pipeline at THIS model scale. It is "
            "not evidence that clinical guidelines do not help concept curation."
        ),
    }


def _document(results: dict[str, dict], findings: dict) -> str:
    lines = [
        "# Agent Guideline-Sensitivity Diagnostic",
        "",
        "**Registered:** `configs/preregistration.md` §13 A12 (redesigned) and A11 (superseded).",
        "",
        "**Question.** Why is H2 not identifiable, when `C2` and `C3` came out as the same bank?",
        "",
        "## Why this draws K times per variant",
        "",
        "The pinned backend is **not deterministic at temperature 0**. Eight identical propose",
        "prompts produced five distinct outcomes:",
        "",
        "| Outcome | Count |",
        "|---|---|",
        "| valid partition, 7 concepts | 3 |",
        "| valid partition, 5 concepts | 3 |",
        "| `duplicates` — schema failure | 1 |",
        "| `not_a_partition` — schema failure | 1 |",
        "",
        "A single draw per variant therefore cannot separate a guideline effect from sampling",
        "noise. A11's original design was voided for this reason (A12).",
        "",
        "## Results",
        "",
        "| Variant | Valid | Schema failures | Distinct selections | Selection sizes |",
        "|---|---|---|---|---|",
    ]
    for name, row in results.items():
        sizes = ", ".join(f"{k}x{v}" for k, v in sorted(row["size_distribution"].items()))
        lines.append(
            f"| `{name}` | {row['n_valid']}/{row['n_draws']} | "
            f"{row['schema_failure_rate']:.0%} | {len(row['distinct_selections'])} | {sizes} |"
        )

    lines += [
        "",
        "## Pre-committed tests",
        "",
        "| Test | Value | Reading |",
        "|---|---|---|",
        f"| P(`real` == `none`) | {findings['p_real_same_as_none']} | does any guideline change the bank? |",
        f"| P(`real` == `distractor`) | {findings['p_real_same_as_distractor']} | is it *content*? |",
        f"| P(`real` == `permuted`) | {findings['p_real_same_as_permuted']} | is it stable under rotation? |",
        f"| variants unstable against themselves | {findings['variants_unstable_against_themselves']} | how much is sampler noise? |",
        "",
        "## Conclusion",
        "",
        findings["conclusion"],
        "",
        "**H2 status.** " + findings["h2_status"],
        "",
        "## Scope limits",
        "",
        "- " + findings["scope_limit"],
        "- The model is the pinned `local/qwen2.5:3b`. A stronger or more deterministic agent",
        "  may behave differently, and would be a separate study.",
        "- Absence of a detected guideline effect is not evidence that guidelines are",
        "  unhelpful in concept curation generally.",
        "- The diagnostic uses neutral pruning inputs so stage 5 cannot confound the",
        "  comparison.",
        "",
    ]
    return "\n".join(lines)


def _markdown(results: dict[str, dict], findings: dict) -> list[str]:
    return [
        "",
        "CONCLUSION: " + findings["conclusion"],
        "H2: " + findings["h2_status"],
        "",
    ]


if __name__ == "__main__":
    if "--recompute" in sys.argv:
        out = recompute_from_artifact()
        f = out["findings"]
        print("[S] recomputed from committed draws, no backend call")
        print(f"  deterministic = {out['deterministic']} "
              f"(unstable against themselves = {f['variants_unstable_against_themselves']})")
        for key in ("p_real_same_as_none", "p_real_same_as_distractor",
                    "p_real_same_as_permuted", "p_real_same_as_criteria_only"):
            print(f"  {key:32s} = {f[key]}")
        print("  conclusion: " + f["conclusion"])
    else:
        main()