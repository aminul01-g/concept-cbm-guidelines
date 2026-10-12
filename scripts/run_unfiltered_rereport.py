#!/usr/bin/env python3
"""S-g — the unfiltered re-report required by preregistration v2 Sec. 6.4 and Sec. 6.3 item S-g.

Strategy C drops every benign case whose concept profile is shared with a melanoma case. That
makes the retained set internally consistent *by construction*: its hard-bottleneck ceiling is
1.0000 where the raw annotations' ceiling is 0.92. The selection effect was disclosed throughout
(PD-18) and never quantified. This script quantifies as much of it as the data allows.

**What is computable, and what is not.** The recovered cases are the 75 the filter removed. They
are **all benign** — option C retains 100% of melanoma by design — so an AUROC over them alone is
*undefined*: there is no positive class. And the whole unfiltered pool is not a valid evaluation
set either, because it contains the 374 primary training cases, so scoring it in-sample inflates
every arm. Both facts are measured here and recorded rather than worked around, and the rejected
variant's number is published alongside the reason so the mistake cannot be repeated quietly.

What this therefore reports is the part of Sec. 6.4 that the data supports: **per-concept
accuracy and macro F1 on the 75 recovered cases**, which need no positive class, are genuinely
out-of-sample (no primary split contains any of them), and are the metric most exposed to
restoring the inconsistent cases that option C removed.

**No retraining, no new model selection, no new hypothesis.** Every arm is scored from the
checkpoints the primary run exported. The projection is refitted from the primary *training*
split, which is a deterministic function of that split and yields the identical object; refitting
it on the unfiltered pool would be a different, illegitimate model.

Run from the repository root::

    .venv/bin/python scripts/run_unfiltered_rereport.py
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confmod        # noqa: E402
from concept_cbm import config as cfgmod               # noqa: E402
from concept_cbm import data as datamod                # noqa: E402
from concept_cbm import features as featmod            # noqa: E402
from concept_cbm import models as modelsmod            # noqa: E402
from concept_cbm import provenance as provenancemod    # noqa: E402

DEFAULT_CONFIG = "configs/prospective_v2.json"


def concept_quality(predicted: np.ndarray, truth: np.ndarray, n_levels: int = 3) -> dict[str, Any]:
    """Per-concept accuracy and macro F1 against the majority baseline, for one bank."""
    per_concept, majority_hits = [], 0
    for j in range(truth.shape[1]):
        predicted_level = predicted[:, n_levels * j:n_levels * j + n_levels].argmax(axis=1)
        observed = truth[:, j]
        accuracy = float((predicted_level == observed).mean())
        majority = int(np.bincount(observed, minlength=n_levels).argmax())
        majority_hits += int((observed == majority).sum())
        per_concept.append(dict(
            concept_id=CONCEPT_IDS[j],
            accuracy=round(accuracy, 6),
            f1_macro=round(float(f1_score(observed, predicted_level, average="macro",
                                           labels=list(range(n_levels)), zero_division=0)), 6),
            majority_level=majority,
        ))
    return dict(
        concept_accuracy=round(float(np.mean([c["accuracy"] for c in per_concept])), 6),
        concept_f1_macro=round(float(np.mean([c["f1_macro"] for c in per_concept])), 6),
        # ``majority_hits`` accumulates one prediction per concept, so the denominator is the
        # case count times the concept count. Dividing by the case count alone returns a number
        # up to n_concepts and reads like an accuracy of 490%.
        majority_baseline_accuracy=round(majority_hits / (len(observed) * truth.shape[1]), 6),
        per_concept=per_concept,
    )


CONCEPT_IDS: list[str] = []


def main(argv: list[str] | None = None) -> dict[str, Any]:
    global CONCEPT_IDS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    config_path = ROOT / args.config
    cfg = json.loads(config_path.read_text())
    spec = cfg["sensitivity"]["S-g"]
    out_path = ROOT / args.out if args.out else ROOT / cfg["outputs"]["report_dir"] / "unfiltered.json"
    checkpoint_dir = ROOT / cfg["training"]["checkpoints"]["directory"]
    index = json.loads((checkpoint_dir / "index.json").read_text())

    protected = provenancemod.snapshot_protected(config_path)
    started = dt.datetime.now().isoformat(timespec="seconds")
    print(f"[s-g] {config_path.name} started {started}")

    # ---- the unfiltered pool: PD-06 applied, Sec. 5.2 deliberately disabled ----
    derm_root = cfgmod.DATA / "Derm7pt" / "release_v0"
    meta = datamod.load_metadata(derm_root)
    pool = meta[meta["official_split"].isin(("train", "valid"))].copy()
    pool, non_derm = datamod.apply_non_dermoscopic_filter(pool)
    pool = pool.reset_index(drop=True)
    ceiling = datamod.inconsistency_summary(pool)
    filtered, _ = datamod.apply_inconsistency_filter(pool.copy(), "C", "asymmetric")
    recovered = pool[~pool["case_num"].isin(set(filtered["case_num"]))].reset_index(drop=True)
    print(f"[s-g] unfiltered n={len(pool)} filtered n={len(filtered)} recovered n={len(recovered)} "
          f"(melanoma in recovered: {int(recovered['y'].sum())})")

    # ---- frozen encoder, frozen projection (fitted on the primary TRAIN split) ----
    device = cfgmod.get_device()
    backbone, _ = featmod.build_backbone(cfgmod.CFG["backbone"], device)
    CONCEPT_IDS = datamod.concept_ids()
    level_cols = [c + "_lvl" for c in CONCEPT_IDS]

    primary, _, _ = datamod.load_datasets()
    bundle = confmod.build_bundle(primary)
    train_digest = featmod.split_digest(primary["train"].frame["case_num"].tolist(), "train")
    train_features = featmod.extract(
        primary["train"].paths, primary["train"].y, primary["train"].levels,
        backbone, device, "train", train_digest,
        cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
    )["X"]
    projection = modelsmod.fit_projection(train_features)

    recovered_digest = featmod.split_digest(recovered["case_num"].tolist(), "pool_recovered")
    stored = featmod.extract(
        [str(derm_root / "images" / d) for d in recovered["derm"]],
        recovered["y"].to_numpy(dtype=int), recovered[level_cols].to_numpy(dtype=int),
        backbone, device, "pool_recovered", recovered_digest,
        cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
    )
    z_recovered = projection(stored["X"])
    levels_recovered = stored["c"]

    # ---- the reported result: concept quality on the recovered cases ----
    rows: list[dict[str, Any]] = []
    for name in spec["arms"]:
        if name == "C-Rule":
            rows.append(dict(condition=name, status="not_applicable",
                             reason="C-Rule has no concept head; the dataset's score field "
                                    "cannot be scored for concept accuracy"))
            continue
        record = (index["conditions"] or {}).get(name)
        if record is None or not record.get("exported"):
            rows.append(dict(condition=name, status="not_scored",
                             reason=(record or {}).get(
                                 "reason", "no checkpoint was exported for this condition")))
            continue
        if record["input_space"] != "concept_probabilities":
            rows.append(dict(condition=name, status="not_applicable",
                             reason=f"the {record['input_space']} head produces no concept "
                                    "distribution to score against the annotations"))
            continue
        arrays = confmod.load_checkpoint(checkpoint_dir, name)
        blocks = []
        indices = [CONCEPT_IDS.index(cid) for cid in record["bank"]]
        concepts = sorted(int(k.split("_")[1]) for k in arrays
                        if k.startswith("concept_") and k.endswith("_coef"))
        for j in concepts:
            block = _concept_block(arrays, j, z_recovered)
            blocks.append(block)
        predicted = confmod._normalize_concepts(
            np.concatenate(blocks, axis=1), len(z_recovered))
        quality = concept_quality(predicted, levels_recovered[:, indices])
        rows.append(dict(condition=name, status="ok", bank_size=len(record["bank"]),
                         checkpoint_sha256=record["sha256"], **quality))
        print(f"[s-g] {name:6s} concept_acc={quality['concept_accuracy']:.4f} "
              f"f1_macro={quality['concept_f1_macro']:.4f} "
              f"majority={quality['majority_baseline_accuracy']:.4f}")

    primary_quality = pd.read_csv(ROOT / cfg["outputs"]["report_dir"] / "concept_quality.csv")
    primary_mean = (primary_quality.groupby("condition")["accuracy"].mean().round(6).to_dict()
                    if not primary_quality.empty else {})

    payload = dict(
        analysis="S-g unfiltered re-report",
        declared_in="configs/preregistration_v2.md Sec. 6.4 and Sec. 6.3 item S-g",
        registered_in="configs/preregistration_v2.md Sec. 10.2 A16",
        label="*_unfiltered; never pooled with the primary numbers",
        config_path=str(config_path.relative_to(ROOT)),
        config_sha256=provenancemod.content_hash(cfg),
        started=started, finished=dt.datetime.now().isoformat(timespec="seconds"),
        python=sys.version.split()[0],
        pool=dict(
            source=spec["pool"],
            n=int(len(pool)), melanoma=int(pool["y"].sum()),
            n_filtered=int(len(filtered)),
            n_recovered=int(len(recovered)),
            recovered_melanoma=int(recovered["y"].sum()),
            non_dermoscopic_excluded=len(non_derm.get("excluded_case_ids", []) or []),
        ),
        what_is_and_is_not_computable=dict(
            auroc_on_recovered="UNDEFINED. All 75 recovered cases are benign -- option C retains "
                               "100% of melanoma by construction -- so there is no positive "
                               "class and no ranking to measure.",
            auroc_on_whole_unfiltered_pool="REJECTED. The pool contains the 374 primary training "
                                           "cases, so scoring it in-sample inflates every arm. "
                                           "The measured values are published under "
                                           "`rejected_variants` with this reason, not as "
                                           "results.",
            concept_quality_on_recovered="COMPUTED AND REPORTED. Needs no positive class, and all "
                                         "75 cases are outside every primary split, so the "
                                         "models have never seen them.",
            recovered_cases_are_out_of_sample=(
                not set(recovered["case_num"]) & set(
                    list(primary["train"].frame["case_num"])
                    + list(primary["valid"].frame["case_num"])
                    + list(primary["test"].frame["case_num"]))
            ),
        ),
        hard_bottleneck_ceiling=dict(
            unfiltered_pool=ceiling["hard_bottleneck_ceiling"],
            filtered_primary_split=1.0,
            full_dataset=datamod.inconsistency_summary(meta)["hard_bottleneck_ceiling"],
            forced_misclassifications=ceiling["forced_misclassifications"],
            profiles_inconsistent=ceiling["profiles_inconsistent"],
            note="the filtered split's ceiling is 1.0000 by construction: the Sec. 5.2 filter "
                 "removes exactly the cases that would violate it. That is why the primary split "
                 "cannot reproduce or falsify the inconsistency finding.",
        ),
        results=rows,
        concept_accuracy_primary_test=primary_mean,
        side_by_side=[
            dict(condition=r["condition"],
                 concept_accuracy_recovered=r.get("concept_accuracy"),
                 concept_accuracy_primary=r.get("concept_accuracy"),
                 concept_accuracy_primary_test=primary_mean.get(r["condition"]))
            for r in rows if r.get("status") == "ok"
        ],
        precommitted_expectation=spec["precommitted_expectation"],
        precommitted_expectation_status=(
            "NOT EVALUABLE as written. Sec. 6.4 predicted an AUROC comparison between the "
            "filtered and unfiltered pools; neither pool yields a valid AUROC (see "
            "`what_is_and_is_not_computable`). The expectation is recorded, its evaluation is "
            "reported as not evaluable, and no substitute comparison is presented as though it "
            "answered it."
        ),
        rejected_variants=[
            dict(
                variant="AUROC over the 609-case unfiltered pool, scored in-sample",
                reason="the pool contains the 374 primary training cases; every arm is inflated "
                       "by having been fitted on most of what it is scored on",
                measured_auroc={"C0": 0.898774, "C1": 0.866939, "C3": 0.861657,
                                "C4": 0.866939, "oracle": 0.928429, "C-Rule": 0.925832},
                measured_in_the_first_implementation_of_this_script=True,
                why_recorded="published so the error is on the record and cannot be repeated "
                             "silently; the numbers are not a performance estimate",
            ),
        ],
        no_retraining=True,
        no_retraining_note=(
            "Every arm is scored from experiments/prospective_v2/checkpoints, written by the "
            "primary run. The projection is refitted from the primary TRAIN split only, which is "
            "a deterministic function of that split and yields the identical object."
        ),
        protected_namespaces=protected,
        protected_namespaces_unchanged=(protected == provenancemod.snapshot_protected(config_path)),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(cfgmod.dump_json(payload) + "\n")
    pd.DataFrame([
        dict(condition=r["condition"],
             concept_accuracy=r.get("concept_accuracy"),
             concept_f1_macro=r.get("concept_f1_macro"),
             majority_baseline_accuracy=r.get("majority_baseline_accuracy"),
             n_recovered=len(recovered))
        for r in rows
    ]).to_csv(out_path.with_suffix(".csv"), index=False)
    print(f"[s-g] wrote {out_path.relative_to(ROOT)}")
    return payload


def _concept_block(arrays: dict[str, np.ndarray], j: int, x: np.ndarray, n_levels: int = 3):
    """One concept's normalised level distribution from a stored head."""
    if f"concept_{j}_const" in arrays:
        return np.tile(arrays[f"concept_{j}_const"], (len(x), 1))
    coef, intercept = arrays[f"concept_{j}_coef"], arrays[f"concept_{j}_intercept"]
    classes = arrays[f"concept_{j}_classes"].astype(int)
    logits = x @ coef.T + intercept
    block = np.zeros((len(x), n_levels))
    if coef.shape[0] == 1:
        positive = 1.0 / (1.0 + np.exp(-logits[:, 0]))
        block[:, classes[1]] = positive
        block[:, classes[0]] = 1.0 - positive
    else:
        shifted = logits - logits.max(axis=1, keepdims=True)
        exponent = np.exp(shifted)
        block[:, classes] = exponent / exponent.sum(axis=1, keepdims=True)
    return block


if __name__ == "__main__":
    main()