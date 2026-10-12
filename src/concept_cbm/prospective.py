"""Deterministic re-derivation of the concept banks for the prospective evaluation.

The agent has already run. ``concepts/versions/bank_v2.json`` records, per condition, the bank the
agent proposed *before* any pruning, and the rule that chose which of the K draws is reported. What
that file does **not** contain is the pruning applied under the **corrected** case set, because the
committed run predates the PD-02 loader fix and the PD-06 exclusion: its R1/R2 statistics were
computed on validation cases that no longer belong to the validation split.

This module closes that gap without calling a model. It takes the recorded *unpruned* agent outputs
and re-applies the same predeclared rules (R1/R2/R3) using train/valid statistics measured on the
corrected splits. The agent's decisions are frozen; only the deterministic stage downstream of them
is re-run. That separation is what makes this legitimate: re-running the agent would redraw the
banks, and the backend is not deterministic, so the banks would no longer be the ones the audit
examined.

Three properties are enforced rather than documented:

1. **No model is called.** The input is a committed JSON artifact. There is no backend in scope.
2. **The test split is never read.** Pruning statistics come from train and valid only; the audit
   that measures the statistics confirms it by construction, and the test split appears nowhere in
   this module.
3. **The v2 artifact is not modified.** Output goes to a new versioned file. ``bank_v2.json`` and
   every manifest of the earlier run stay exactly as they are.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from . import agent as agentmod
from .provenance import content_hash

__all__ = ["read_recorded_banks", "derive_prospective_banks", "write_prospective_banks"]

#: Rules that depend on the case set, and therefore must be re-measured rather than inherited.
SPLIT_DEPENDENT_RULES = ("R1_near_zero_variance", "R2_no_validation_contribution",
                         "R3_duplicate_definition")


BANK_SCHEMAS = ("bank_set/v2", "bank_set/v3_prospective")


def read_recorded_banks(path: Path) -> dict[str, Any]:
    """Load a committed bank artifact (v2 generation record or v3 prospective derivation).

    Returns the recorded unpruned agent outputs (the thing pruning acts on), the selection rule
    that chose the reported draw, and the per-condition lineage. The recorded *pruned* banks are
    carried for comparison only and are never reused.
    """
    payload = json.loads(Path(path).read_text())
    if payload.get("schema") not in BANK_SCHEMAS:
        raise ValueError(
            f"expected one of {BANK_SCHEMAS}, got {payload.get('schema')!r}; this module reads "
            "committed bank artifacts and must not be pointed at anything else"
        )
    return payload


def read_condition_prune_flags(condition_dir: Path) -> dict[str, bool]:
    """Read each registered condition's declared ``prune`` factor.

    Pruning is applied exactly where the *declared procedure* says to apply it. C4 declares
    ``prune=False`` precisely so its contrast with C3 isolates pruning (H4); pruning C4 here would
    collapse C3 and C4 into the same bank and destroy the one contrast the study can still make.
    The flags are read from ``configs/conditions/`` rather than hardcoded, so the exemption follows
    the declaration instead of a name check that a rename could silently bypass.
    """
    import json as _json

    registry = _json.loads((Path(condition_dir) / "index.json").read_text())
    flags: dict[str, bool] = {}
    for filename in registry["conditions"]:
        spec = _json.loads((Path(condition_dir) / filename).read_text())
        flags[spec["condition_id"]] = bool(spec["prune"])
    return flags


def derive_prospective_banks(
    recorded: Mapping[str, Any],
    pruning_inputs: Mapping[str, Mapping[str, float]],
    *,
    rules: Mapping[str, float] | None = None,
    noise: Mapping[str, Mapping[str, Any]] | None = None,
    case_set: Mapping[str, Any] | None = None,
    prune_flags: Mapping[str, bool] | None = None,
) -> dict[str, Any]:
    """Apply the predeclared rules to each condition's recorded unpruned output.

    ``pruning_inputs`` must be the per-concept train/valid statistics of the **corrected** case
    set; ``scripts/audit_pruning.py`` produces the same quantities and records them in
    ``reports/pruning_audit.json``. ``noise`` is carried through for the record only, so the bank
    artifact records how well-determined each pruned concept's removal was. ``prune_flags`` says,
    per condition, whether the declared procedure applies pruning; a condition declaring
    ``prune=False`` keeps its full unpruned bank.
    """
    rules = dict(rules or agentmod.PRUNING_RULES)
    prune_flags = dict(prune_flags or {})
    unpruned = recorded["unpruned_banks"]
    reported = recorded["banks"]
    conditions: dict[str, Any] = {}

    for condition_id in sorted(unpruned):
        bank = list(unpruned[condition_id])
        if not bank:
            conditions[condition_id] = {
                "status": "unevaluable",
                "unpruned_bank": [],
                "bank": [],
                "pruned": {},
                "reason": (
                    "the agent produced no evaluable concept for this condition: its authored "
                    "concepts had no annotated counterpart, so nothing could enter a supervised "
                    "bank. Reported as unevaluable rather than substituted."
                ),
            }
            continue

        # A condition that declares prune=False keeps its unpruned bank. C1 is exempt by
        # conditions.ConditionSpec (pruning the fixed bank would make C1 a function of the very
        # rules whose effect C3-vs-C4 tests); C4 is exempt so C3-vs-C4 isolates pruning (H4).
        if not prune_flags.get(condition_id, condition_id != "C1"):
            conditions[condition_id] = {
                "status": "ok",
                "unpruned_bank": bank,
                "bank": bank,
                "pruned": {},
                "reason": "declared prune=False; the full unpruned bank is evaluated",
            }
            continue

        pruned = agentmod.apply_pruning_rules(
            {cid: pruning_inputs[cid] for cid in bank if cid in pruning_inputs}, rules
        )
        kept = [cid for cid in bank if cid not in pruned]
        conditions[condition_id] = {
            "status": "ok" if kept else "unevaluable",
            "unpruned_bank": bank,
            "bank": kept,
            "pruned": pruned,
            "prune_evidence": {
                cid: {
                    "modal_share_train": round(float(pruning_inputs[cid]["modal_share"]), 4),
                    "validation_accuracy_gain": round(
                        float(pruning_inputs[cid]["validation_accuracy_gain"]), 4
                    ),
                    "max_correlation": round(float(pruning_inputs[cid]["max_correlation"]), 4),
                    "gain_sd_bootstrap": (
                        round(float(noise[cid]["gain_sd_bootstrap"]), 4)
                        if noise and cid in noise else None
                    ),
                    "p_fires_under_resampling": (
                        round(float(noise[cid]["p_fires_under_resampling"]), 4)
                        if noise and cid in noise else None
                    ),
                }
                for cid in pruned
            },
        }

    return {
        "schema": "bank_set/v3_prospective",
        "derived_from": {
            "artifact": "concepts/versions/bank_v2.json",
            "schema": recorded.get("schema"),
            "bank_ids": {
                cid: recorded["conditions"][cid]["bank_id"]
                for cid in sorted(recorded.get("conditions", {}))
            },
            "selection_rule": {
                cid: recorded["conditions"][cid]["selection_rule"]
                for cid in sorted(recorded.get("conditions", {}))
            },
            "recorded_pruned_banks_superseded": reported,
        },
        "agent_calls_made": 0,
        "case_set": dict(case_set or {}),
        "rules": rules,
        "split_dependent_rules_remeasured": list(SPLIT_DEPENDENT_RULES),
        "pruning_inputs": {
            cid: {
                k: (round(float(v), 6) if isinstance(v, (int, float)) else v)
                for k, v in stats.items()
            }
            for cid, stats in sorted(pruning_inputs.items())
        },
        "conditions": conditions,
        "banks": {cid: row["bank"] for cid, row in conditions.items()},
        "unpruned_banks": {cid: row["unpruned_bank"] for cid, row in conditions.items()},
        "bank_id": content_hash({cid: row["bank"] for cid, row in conditions.items()}),
    }


def write_prospective_banks(payload: Mapping[str, Any], path: Path) -> Path:
    """Write the derived banks. Never writes over ``concepts/versions/bank_v2.json``."""
    path = Path(path)
    if path.name == "bank_v2.json":
        raise ValueError(
            "refusing to overwrite the committed v2 bank artifact; this module writes a new "
            "versioned file so the audited generation record stays intact"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=str) + "\n")
    return path