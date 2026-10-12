#!/usr/bin/env python3
"""Prospective bank generation for conditions C1-C4 (and the two attribution arms).

Runs the versioned procedures in ``configs/conditions/`` and writes, for each condition:

* the bank, its content-addressed version id and its lineage
* every LLM call: model id and version, prompt hash, decoding configuration, seed where the
  backend takes one, input-bank version, raw response (redacted) and validation verdict
* one audit-log row per agent or rule decision, in the Appendix B v2 schema
* the repeat distribution over draws, so no determinism claim rests on a temperature argument

**It never writes over the v1 artifacts.** Those are historical results, preserved in
``concepts/historical/`` with their hashes; this script writes to ``*_v2`` paths.

Run from the repository root::

    .venv/bin/python scripts/generate_banks.py
    .venv/bin/python scripts/generate_banks.py --conditions C1 C2 C3 C4 --draws 10
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import agent as agentmod                      # noqa: E402
from concept_cbm import config as cfgmod                       # noqa: E402
from concept_cbm import conditions as condmod                  # noqa: E402
from concept_cbm import data as datamod                        # noqa: E402
from concept_cbm import features as featuresmod                # noqa: E402
from concept_cbm import models as modelsmod                    # noqa: E402
from concept_cbm import provenance as provmod                 # noqa: E402
from concept_cbm.schema import concept_ids, load_schema        # noqa: E402

CONDITION_DIR = cfgmod.CONFIGS / "conditions"
CACHE_DIR = cfgmod.CONCEPTS / "provenance"


def load_registry() -> dict:
    return json.loads((CONDITION_DIR / "index.json").read_text())


def load_specs(names: list[str] | None = None, draws: int | None = None) -> list[condmod.ConditionSpec]:
    registry = load_registry()
    files = registry["conditions"]
    specs = []
    for name in files:
        payload = json.loads((CONDITION_DIR / name).read_text())
        spec = condmod.ConditionSpec.from_dict(payload)
        if names and spec.condition_id not in names:
            continue
        # The registry is the authority for values that must be identical across conditions.
        # `--draws` is a diagnostic override and is recorded in the output, never silently
        # applied: a committed artifact must state which value was used.
        spec = condmod.ConditionSpec(**{
            **spec.__dict__,
            "draws": (draws if draws and spec.generation_mode != "fixed" else
                      (1 if spec.generation_mode == "fixed" else registry["draws"])),
            "backend": spec.backend if spec.backend != "ollama" else registry["backend"],
            "model_id": spec.model_id if spec.model_id != "local/qwen2.5:3b" else registry["model_id"],
            "temperature": registry["temperature"],
        })
        specs.append(spec)
    if names:
        missing = set(names) - {s.condition_id for s in specs}
        if missing:
            raise SystemExit(f"unknown condition(s): {sorted(missing)}")
    return specs


def training_statistics(records) -> tuple[dict, dict]:
    """Train/valid-only inputs to the predeclared pruning rules.

    R1 (modal share) and R3 (pairwise correlation) need only the concept-level arrays. R2
    (validation contribution) needs fitted concept heads, which need image features; those are
    read from the on-disk feature cache under exactly the cache key the pipeline would use, so
    this script and ``pipeline.run_study`` cannot drift apart.

    The test split is never read. Sec. 6.4 Step 5 and Sec. 6.8 E forbid test outcomes from
    entering a concept selection rule, and the returned payload contains no test-derived
    quantity for that reason.
    """
    ids = concept_ids(records)
    primary, _, _ = datamod.load_datasets()
    device = cfgmod.get_device()
    backbone, _ = featuresmod.build_backbone(cfgmod.CFG["backbone"], device)
    stored = {}
    for split in ("train", "valid"):
        dataset = primary[split]
        digest = featuresmod.split_digest(dataset.frame["case_num"].tolist(), split)
        stored[split] = featuresmod.extract(
            dataset.paths, dataset.y, dataset.levels, backbone, device, split, digest,
            cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
        )
    projection = modelsmod.fit_projection(stored["train"]["X"])
    z = {split: projection(stored[split]["X"]) for split in ("train", "valid")}
    levels = {split: stored[split]["c"] for split in ("train", "valid")}

    gain = agentmod.validation_accuracy_gain(
        z["train"], levels["train"], z["valid"], levels["valid"], ids
    )
    pruning_inputs = agentmod.compute_pruning_inputs(
        levels["train"], levels["valid"], ids, validation_accuracy_gain=gain
    )
    print(f"[gen] pruning inputs from train n={len(levels['train'])} "
          f"valid n={len(levels['valid'])}; test split not read")
    return pruning_inputs, gain


def _relabel_committed_log() -> dict:
    """Re-apply the artifact-flag rule to the committed edit log without regenerating draws.

    ``is_research_artifact`` is a property of a decision *and* the finished bank, so it is set
    at write time. This path exists for the case where the rule changes after a run: it
    rewrites the log from the decisions already on disk, and it does **not** touch the banks,
    the calls, or the draw outcomes. It is a relabelling, not a regeneration, and says so.
    """
    audit_path = cfgmod.CONCEPTS / "edits_v2.jsonl"
    banks_path = cfgmod.CONCEPTS / "versions" / "bank_v2.json"
    if not audit_path.exists() or not banks_path.exists():
        raise SystemExit("no committed v2 artifacts; run a full generation first")
    banks = json.loads(banks_path.read_text())["banks"]
    decisions = [provmod.DecisionRecord(**json.loads(line))
                 for line in audit_path.read_text().strip().splitlines()]
    before = sum(1 for d in decisions if d.is_research_artifact)
    relabelled = condmod.mark_research_artifacts(decisions, banks)
    log = agentmod.AuditLogV2(rows=[])
    for decision in relabelled:
        log.add(**decision.as_dict())
    agentmod.write_audit_log(log, audit_path)
    after = sum(1 for d in relabelled if d.is_research_artifact)
    print(f"[gen] relabelled {len(relabelled)} rows in {audit_path}: "
          f"research artifacts {before} -> {after} (draws unchanged)")
    return {"rows": len(relabelled), "research_artifacts_before": before,
            "research_artifacts_after": after, "path": str(audit_path)}


def main(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conditions", nargs="*", default=None,
                        help="condition ids to run; default is every registered condition")
    parser.add_argument("--reviewer", default=None,
                        help="name of the human reviewer; omit to record that none was available")
    parser.add_argument("--draws", type=int, default=None,
                        help="override the registry draw count (diagnostic use; recorded in the output)")
    parser.add_argument("--no-cache", action="store_true",
                        help="bypass the response cache, so every draw is an independent sample")
    parser.add_argument("--relabel-only", action="store_true",
                        help="re-apply the is_research_artifact rule to the committed edit log "
                             "without calling a model; the draws are not regenerated")
    args = parser.parse_args(argv)
    if args.relabel_only:
        return _relabel_committed_log()
    if args.draws is not None:
        print(f"[gen] WARNING: draw count overridden to {args.draws}; the registry declares "
              f"{load_registry()['draws']}. This is a diagnostic run, not the committed protocol.")

    cfgmod.ensure_dirs()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    records = load_schema()
    guideline, guideline_path = agentmod.load_guideline()
    digest = hashlib.sha256(guideline_path.read_bytes()).hexdigest()
    print(f"[gen] guideline {guideline_path} sha256={digest[:16]}")

    pruning_inputs, _ = training_statistics(records)
    specs = load_specs(args.conditions, args.draws)
    print(f"[gen] running: {[s.condition_id for s in specs]}")

    generations = condmod.generate(
        specs, records, guideline,
        pruning_inputs=pruning_inputs,
        reviewer=args.reviewer,
        cache_dir=None if args.no_cache else CACHE_DIR,
    )
    payload = condmod.write_condition_artifacts(
        generations,
        banks_path=cfgmod.CONCEPTS / "versions" / "bank_v2.json",
        calls_path=cfgmod.CONCEPTS / "provenance" / "calls_v2.jsonl",
        audit_path=cfgmod.CONCEPTS / "edits_v2.jsonl",
        report_path=cfgmod.REPORTS / "bank_generation_v2.json",
    )
    payload["guideline"] = {
        "path": str(guideline_path.relative_to(cfgmod.ROOT)),
        "sha256": digest,
        "provenance": agentmod.CITATION_STATE,
    }
    cfgmod.REPORTS.joinpath("bank_generation_v2.json").write_text(
        json.dumps(payload, indent=2, default=str) + "\n"
    )
    audit = payload["provenance_audit"]
    print(f"[gen] provenance audit passed={audit['passed']} "
          f"({audit['n_calls']} calls, {audit['n_decisions']} decisions)")
    if not audit["passed"]:
        print(f"[gen] VIOLATIONS: {json.dumps(audit['violations'], indent=2)}", file=sys.stderr)
        return payload
    for cid, gen in generations.items():
        print(f"[gen] {cid}: bank={list(gen.bank)} "
              f"draws={gen.nondeterminism['n_distinct_outcomes']} distinct / "
              f"{gen.nondeterminism['n_repeats']} repeats "
              f"[{gen.nondeterminism['verdict']}]")
    return payload


if __name__ == "__main__":
    main()
