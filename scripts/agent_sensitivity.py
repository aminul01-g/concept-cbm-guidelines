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

**Determinism.** The backend runs at temperature 0 and every perturbation is a deterministic
function of the guideline text, so this experiment is exactly reproducible.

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
        print(f"[S] variant {name} ...", flush=True)
        outcome = agentmod.curate_bank(
            records=records,
            guideline=text,
            backend=backend,
            cache_path=SENSITIVITY_CACHE,          # isolated
            pruning_inputs=_pruning_stub(),
            bank_version=f"sensitivity-{name}",
        )
        results[name] = {
            "variant": name,
            "guideline_supplied": text is not None,
            "proposed": sorted(outcome.proposed),
            "kept": sorted(outcome.kept),
            "propose_status": outcome.propose_status,
            "review_status": outcome.review_status,
            "model": outcome.model_version,
            "source": outcome.source,
            "n_proposed": len(outcome.proposed),
        }
        print(f"     proposed {sorted(outcome.proposed)}  (status={outcome.propose_status})")

    baseline = set(results["real"]["proposed"])
    for name, row in results.items():
        selection = set(row["proposed"])
        union = baseline | selection
        row["jaccard_vs_real"] = round(len(baseline & selection) / len(union), 4) if union else 1.0
        row["identical_to_real"] = selection == baseline

    payload = {
        "experiment": "agent guideline-sensitivity diagnostic",
        "registered_in": "configs/preregistration.md Sec. 13 A11",
        "model": cfgmod.CFG["ollama_model"],
        "temperature": 0.0,
        "deterministic": True,
        "isolated_cache": str(SENSITIVITY_CACHE.relative_to(ROOT)),
        "variants": results,
        "findings": _findings(results),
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
    """Evaluate the pre-committed interpretation from A11.

    **The pre-registered decision rule was `real != distractor`. That rule is necessary but
    not sufficient**, and this run shows why: `permuted` contains *identical clinical content*
    to `real` with the criterion bullets rotated by one position. An agent reading content must
    treat `permuted` and `real` alike. If it does not, the difference is not comprehension.

    Both the pre-registered verdict and the sharper reading are reported. Overriding the
    pre-registered verdict is a deviation and is labelled as one.
    """
    def sel(name: str) -> set[str]:
        return set(results[name]["proposed"])

    real, none, perm, dist, crit = (sel("real"), sel("none"), sel("permuted"),
                                   sel("distractor"), sel("criteria_only"))
    invariant = len({frozenset(real), frozenset(none), frozenset(perm),
                     frozenset(dist), frozenset(crit)}) == 1
    content_sensitive = real != dist

    # The discriminating test the pre-registration did not include.
    identical_content_differs = real != perm
    noncanonical_collapse = len({frozenset(perm), frozenset(dist), frozenset(crit)}) == 1

    preregistered_verdict = (
        "NO GUIDELINE-SENSITIVITY: the selection is identical under every guideline variant "
        "including an unrelated one."
        if invariant else
        "GUIDELINE-SENSITIVITY PRESENT: the selection changes when the guideline changes."
        if content_sensitive else
        "PARTIAL: the selection varies but real does not differ from the distractor."
    )

    if invariant:
        conclusion = (
            "NO GUIDELINE-SENSITIVITY. The selection is identical under every guideline "
            "variant including an unrelated one."
        )
    elif identical_content_differs and noncanonical_collapse:
        conclusion = (
            "NOT CONTENT-DRIVEN. The pre-registered rule fired (real differs from the "
            "distractor), but the discriminating test shows why that verdict should not be "
            "read as comprehension: `permuted` carries IDENTICAL clinical content to `real` "
            "with only the criterion bullets rotated by one position, and it produces a "
            "selection identical to the distractor. All three non-canonical variants "
            "collapse to the same all-concepts selection. The agent's curation is governed by "
            "prompt position and a collapse-to-all default, not by guideline content."
        )
    elif content_sensitive:
        conclusion = (
            "GUIDELINE-SENSITIVITY PRESENT: the selection tracks guideline content."
        )
    else:
        conclusion = (
            "PARTIAL: the selection varies but no content-specific response is detectable."
        )

    return {
        # --- pre-registered tests ---
        "invariant_across_all_variants": invariant,
        "real_differs_from_distractor": content_sensitive,
        "pre_registered_verdict": preregistered_verdict,
        # --- added after seeing the result; labels the deviation ---
        "added_post_hoc": True,
        "deviation_from_preregistration": (
            None if not (identical_content_differs and noncanonical_collapse) else
            "A11's decision rule used only `real != distractor`. That test cannot distinguish "
            "content-sensitivity from position-sensitivity. `permuted` (identical content, "
            "rotated order) was run for exactly this reason but its discriminating role was "
            "not specified in A11. The verdict above therefore reports the pre-registered rule "
            "AND the corrected reading."
        ),
        "identical_content_differs_under_rotation": identical_content_differs,
        "noncanonical_variants_collapse_to_one_selection": noncanonical_collapse,
        "conclusion": conclusion,
        "h2_status": (
            "NOT IDENTIFIABLE. Not because the two arms happened to coincide, but because "
            "the curation stage is not reliably responsive to guideline content: rotating the "
            "criterion order alone changes the bank, and every non-canonical guideline "
            "collapses to the same all-concepts selection. No claim about the value of "
            "guideline conditioning can be supported with this agent."
            if (invariant or identical_content_differs)
            else "IDENTIFIABLE IN PRINCIPLE: the agent tracks guideline content."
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
        "**Registered:** `configs/preregistration.md` §13 A11 (before running).",
        "**Question:** why is H2 not identifiable, when `C2` and `C3` are the same bank?",
        "",
        "## Variants",
        "",
        "| Variant | Guideline | n | Selected | Identical to `real` |",
        "|---|---|---|---|---|",
    ]
    for name, row in results.items():
        supplied = "yes" if row["guideline_supplied"] else "**none**"
        lines.append(
            f"| `{name}` | {supplied} | {row['n_proposed']} | {', '.join(row['proposed'])} "
            f"| {row['identical_to_real']} |"
        )

    lines += [
        "",
        "## The discriminating result",
        "",
        "`permuted` contains **identical clinical content** to `real` — the same seven criteria,",
        "rotated by one position. An agent that reads guideline content must treat them alike.",
        "",
        f"- `real` selects **{results['real']['n_proposed']}** concepts.",
        f"- `permuted` selects **{results['permuted']['n_proposed']}** concepts.",
        f"- `permuted`, `distractor` and `criteria_only` all produce the **same** selection: "
        f"**{findings['noncanonical_variants_collapse_to_one_selection']}**.",
        "",
        "Every non-canonical guideline collapses to select all seven concepts. The agent is",
        "governed by prompt position and a collapse-to-all default, not by guideline content.",
        "",
        "## Deviation from the pre-registered decision rule",
        "",
        "A11's rule used only `real != distractor`. That fires here, and its verdict was",
        "**GUIDELINE-SENSITIVITY PRESENT**. That verdict would be wrong to read as",
        "comprehension, and the run says so: content-identical guidelines produce different",
        "banks. The pre-registered verdict and the corrected reading are both reported above;",
        "the correction is labelled `added_post_hoc` in the JSON.",
        "",
        "**Conclusion.** " + findings["conclusion"],
        "",
        "**H2 status.** " + findings["h2_status"],
        "",
        "## Scope limits",
        "",
        "- " + findings["scope_limit"],
        "- The model is the pinned `local/qwen2.5:3b`. A stronger agent may behave differently.",
        "- Absence of detected content-sensitivity is not evidence that guidelines are",
        "  unhelpful in concept curation generally.",
        "- The diagnostic uses neutral pruning inputs so stage 5 cannot confound the",
        "  comparison; `kept` equals `proposed` by construction here.",
        "- Temperature is 0 and the perturbations are deterministic, so this result is exactly",
        "  reproducible and carries no sampling error.",
        "",
    ]
    return "\n".join(lines)


def _markdown(results: dict[str, dict], findings: dict) -> list[str]:
    return [
        "",
        "PRE-REGISTERED VERDICT (A11 rule: real != distractor): " + findings["pre_registered_verdict"],
        "",
        "CORRECTED READING (content-identical rotation changes the bank):",
        "  " + findings["conclusion"],
        "",
        "H2: " + findings["h2_status"],
        "",
    ]


if __name__ == "__main__":
    main()