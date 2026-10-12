#!/usr/bin/env python3
"""Re-derive the concept banks for the prospective evaluation (no agent calls).

Reads the committed v2 generation record, measures the pruning statistics on the corrected
case set, and re-applies the predeclared R1/R2/R3 rules. Writes ``bank_v3_prospective.json``;
the audited ``bank_v2.json`` is never modified.

Run from the repository root::

    .venv/bin/python scripts/derive_prospective_banks.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import agent as agentmod                    # noqa: E402
from concept_cbm import config as cfgmod                     # noqa: E402
from concept_cbm import data as datamod                      # noqa: E402
from concept_cbm import features as featmod                  # noqa: E402
from concept_cbm import models as modelsmod                  # noqa: E402
from concept_cbm import prospective as promod                # noqa: E402


def main(argv: list[str] | None = None) -> dict:
    print("[derive] reading committed v2 generation record (no agent calls)")
    recorded = promod.read_recorded_banks(cfgmod.CONCEPTS / "versions" / "bank_v2.json")

    print("[derive] loading corrected splits; test split will not be read")
    primary, _, _ = datamod.load_datasets()
    device = cfgmod.get_device()
    backbone, _ = featmod.build_backbone(cfgmod.CFG["backbone"], device)
    stored = {}
    for split in ("train", "valid"):
        dataset = primary[split]
        digest = featmod.split_digest(dataset.frame["case_num"].tolist(), split)
        stored[split] = featmod.extract(
            dataset.paths, dataset.y, dataset.levels, backbone, device, split, digest,
            cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
        )
    projection = modelsmod.fit_projection(stored["train"]["X"])
    z = {s: projection(stored[s]["X"]) for s in ("train", "valid")}
    levels = {s: stored[s]["c"] for s in ("train", "valid")}
    ids = datamod.concept_ids()
    print(f"[derive] train n={len(levels['train'])} valid n={len(levels['valid'])}")

    gain = agentmod.validation_accuracy_gain(
        z["train"], levels["train"], z["valid"], levels["valid"], ids
    )
    pruning_inputs = agentmod.compute_pruning_inputs(
        levels["train"], levels["valid"], ids, validation_accuracy_gain=gain
    )

    noise = None
    audit_path = cfgmod.REPORTS / "pruning_audit.json"
    if audit_path.exists():
        noise = json.loads(audit_path.read_text()).get("r2_noise_floor")

    prune_flags = promod.read_condition_prune_flags(cfgmod.CONFIGS / "conditions")
    payload = promod.derive_prospective_banks(
        recorded, pruning_inputs, noise=noise, prune_flags=prune_flags,
        case_set={
            "note": "corrected for PD-02 (row-offset loader) and PD-06 (clinical-image exclusion)",
            "splits": {"train": int(len(levels["train"])), "valid": int(len(levels["valid"]))},
            "encoding_digest": featmod.encoding_digest(),
        },
    )
    payload["prune_flags_from_registry"] = prune_flags
    out = cfgmod.CONCEPTS / "versions" / "bank_v3_prospective.json"
    promod.write_prospective_banks(payload, out)

    print("[derive] bank id:", payload["bank_id"][:16])
    for cid, row in payload["conditions"].items():
        print(f"  {cid}: {row['status']:12s} bank={row['bank']}"
              + (f"  pruned={sorted(row['pruned'])}" if row["pruned"] else ""))
    print(f"[derive] wrote {out}")
    return payload


if __name__ == "__main__":
    main()