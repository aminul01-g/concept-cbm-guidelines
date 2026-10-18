#!/usr/bin/env python3
"""S-f — the prefix-grouped 5-fold sensitivity analysis (preregistration v2 Sec. 5.3, Sec. 6.3).

Every split in this study ignores the directory prefix, which carries substantial label
information on its own (0.8218 majority-vote accuracy; 9 of 35 prefixes are single-class; and
**every** primary test case shares a prefix with train). Sec. 5.3 therefore requires this
sensitivity analysis and Sec. 6.3 lists it as S-f: repeat the primary classification endpoint
under a split where the grouping variable is actually respected.

**This is not the cluster bootstrap.** Session 6 ran a prefix-clustered bootstrap, which resamples
the existing test split and therefore leaves the prefix overlap exactly where it was. This
script re-partitions the pool so that no prefix appears in both sides of any fold boundary.
The two answer different questions and neither substitutes for the other.

**Labelled a sensitivity analysis. Never reported as a primary result** (Sec. 6.4 records the
analogous rule for the unfiltered re-report). If the grouped AUROC is materially lower, that is
the more honest generalisation estimate and Sec. 5.3 requires it to be reported alongside the
primary -- not in place of it.

What it does and does not bound: the prefix is a directory, not a patient. Derm7pt carries no
patient identifier (PD-07), so holding prefixes out bounds the *prefix* confound and not
patient clustering. No grouping key is fabricated to substitute for the missing one.

Run from the repository root::

    .venv/bin/python scripts/run_grouped_sensitivity.py
    .venv/bin/python scripts/run_grouped_sensitivity.py --config configs/prospective_v2.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod                # noqa: E402
from concept_cbm import data as datamod                 # noqa: E402
from concept_cbm import features as featmod             # noqa: E402
from concept_cbm import metrics as metricsmod           # noqa: E402
from concept_cbm import models as modelsmod             # noqa: E402
from concept_cbm import provenance as provenancemod     # noqa: E402

DEFAULT_CONFIG = "configs/prospective_v2.json"

#: Fraction of each fold's training cases held out for hyperparameter selection. The primary
#: protocol tunes on 15% of the pool; holding out the same fraction inside a fold keeps the
#: tuning budget identical in proportion rather than identical in absolute size.
INNER_VALID_FRACTION = 0.15


def grouped_folds(frame: pd.DataFrame, n_folds: int, seed: int) -> list[np.ndarray]:
    """Assign cases to ``n_folds`` folds with no prefix spanning a fold boundary.

    Greedy least-loaded assignment over groups, with the group order shuffled by ``seed`` so the
    partition is not simply the dataset's directory order. Strata cannot be balanced exactly
    here and pretending otherwise would be worse than saying so: 9 of 35 prefixes are
    single-class, so some folds necessarily carry a different prevalence from the pool. The
    per-fold composition is reported for that reason.
    """
    groups = frame["prefix"].value_counts().to_dict()
    rng = np.random.default_rng(seed)
    order = sorted(groups)
    rng.shuffle(order)

    sizes = np.zeros(n_folds, dtype=int)
    assignment: dict[str, int] = {}
    for group in order:
        target = int(np.argmin(sizes))
        assignment[group] = target
        sizes[target] += groups[group]
    return [
        np.flatnonzero(frame["prefix"].map(assignment).to_numpy() == fold)
        for fold in range(n_folds)
    ]


def fit_black_box(z_train, y_train, z_valid, y_valid, z_eval):
    """C0 under the identical tuning rule the primary run uses: ``tune_c`` on validation only."""
    c = modelsmod.tune_c(z_train, y_train, z_valid, y_valid)
    head = LogisticRegression(C=c, max_iter=5000).fit(z_train, y_train)
    return head.predict_proba(z_eval)[:, 1], dict(C_label=c)


def fit_bottleneck(z_train, levels_train, y_train, z_valid, levels_valid, y_valid, z_eval, bank, ids):
    """C3 under the identical pipeline ``experiments.run_linear_cbm`` uses."""
    indices = [list(ids).index(cid) for cid in bank]
    lv_train, lv_valid = levels_train[:, indices], levels_valid[:, indices]
    concept_c = modelsmod.tune_concept_c(z_train, lv_train, z_valid, lv_valid)
    heads = modelsmod.fit_concept_heads(z_train, lv_train, concept_c)
    p_train = modelsmod.predict_concepts(heads, z_train)
    p_valid = modelsmod.predict_concepts(heads, z_valid)
    label_c = modelsmod.tune_c(p_train, y_train, p_valid, y_valid)
    label = LogisticRegression(C=label_c, max_iter=5000).fit(p_train, y_train)
    return label.predict_proba(modelsmod.predict_concepts(heads, z_eval))[:, 1], dict(
        C_concept=concept_c, C_label=label_c, n_concepts=len(bank),
    )


def main(argv: list[str] | None = None) -> dict[str, Any]:
    global DEFAULT_CONFIG
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--out", default=None, help="override the output path")
    args = parser.parse_args(argv)

    config_path = ROOT / args.config
    cfg = json.loads(config_path.read_text())
    spec = cfg["sensitivity"]["S-f"]
    n_folds = int(spec["n_folds"])
    seed = int(spec["grouping_seed"])
    arms = list(spec["arms"])
    out_path = ROOT / args.out if args.out else (
        ROOT / cfg["outputs"]["report_dir"] / "sensitivity_grouped.json"
    )

    protected = provenancemod.snapshot_protected(config_path)
    started = dt.datetime.now().isoformat(timespec="seconds")
    print(f"[s-f] {config_path.name} n_folds={n_folds} grouping_seed={seed} started {started}")

    # ---- the pool the primary run studied, rebuilt rather than read back ----
    derm_root = cfgmod.DATA / "Derm7pt" / "release_v0"
    meta = datamod.load_metadata(derm_root)
    pool = meta[meta["official_split"].isin(("train", "valid"))].copy()
    pool, non_derm = datamod.apply_non_dermoscopic_filter(pool)
    pool, inconsistency = datamod.apply_inconsistency_filter(pool, "C", "asymmetric")
    pool = pool.reset_index(drop=True)
    pool["prefix"] = pool["derm"].astype(str).str.split("/").str[0]
    print(f"[s-f] pool n={len(pool)} melanoma={int(pool['y'].sum())} "
          f"prefixes={pool['prefix'].nunique()}")

    # ---- one feature pass over the pool; the projection is refitted per fold ----
    device = cfgmod.get_device()
    backbone, feat_dim = featmod.build_backbone(cfgmod.CFG["backbone"], device)
    ids = datamod.concept_ids()
    level_cols = [c + "_lvl" for c in ids]
    paths = [str(derm_root / "images" / d) for d in pool["derm"]]
    digest = featmod.split_digest(pool["case_num"].tolist(), "pool_grouped")
    stored = featmod.extract(
        paths, pool["y"].to_numpy(dtype=int), pool[level_cols].to_numpy(dtype=int),
        backbone, device, "pool_grouped", digest,
        cfgmod.CFG["backbone"], int(cfgmod.CFG["concept_levels"]),
    )
    X, levels_all, y_all = stored["X"], stored["c"], stored["y"]
    bank = json.loads((ROOT / cfg["banks"]["source"]).read_text())["banks"]["C3"]

    # ---- folds ----
    folds = grouped_folds(pool, n_folds, seed)
    fold_rows: list[dict[str, Any]] = []
    oof: dict[str, list[float]] = {arm: [] for arm in arms}
    oof_index: list[int] = []

    for fold, holdout in enumerate(folds):
        train_idx = np.flatnonzero(~np.isin(np.arange(len(pool)), holdout))
        inner = pool.iloc[train_idx].copy()
        inner["split"] = "train"
        # stratify the inner holdout on the label exactly as the primary split is stratified
        rng = np.random.default_rng(seed + fold)
        positives = inner.index[inner["y"] == 1].to_numpy(dtype=int).copy()
        negatives = inner.index[inner["y"] == 0].to_numpy(dtype=int).copy()
        rng.shuffle(positives)
        rng.shuffle(negatives)
        n_valid = max(1, int(round(INNER_VALID_FRACTION * len(inner))))
        pos_valid = positives[: int(round(n_valid * len(positives) / len(inner)))]
        neg_valid = negatives[: n_valid - len(pos_valid)]
        valid_idx = np.sort(np.concatenate([pos_valid, neg_valid]))
        train_idx = np.sort(np.setdiff1d(train_idx, valid_idx))

        # the guarantee this analysis exists to impose
        leaked = sorted(set(pool.iloc[holdout]["prefix"]) & set(pool.iloc[train_idx]["prefix"]))
        if leaked:
            raise SystemExit(f"[s-f] fold {fold} leaks prefixes across the boundary: {leaked}")

        projection = modelsmod.fit_projection(X[train_idx])
        z = {k: projection(X[train_idx if k == "train" else valid_idx if k == "valid" else holdout])
             for k in ("train", "valid", "eval")}

        row: dict[str, Any] = dict(
            fold=fold, n_holdout=int(len(holdout)),
            melanoma_holdout=int(y_all[holdout].sum()),
            n_train=int(len(train_idx)), n_valid=int(len(valid_idx)),
            train_melanoma=int(y_all[train_idx].sum()),
            valid_melanoma=int(y_all[valid_idx].sum()),
            n_prefixes_held_out=int(pool.iloc[holdout]["prefix"].nunique()),
            prefixes_leaking_into_train=0,
        )
        probs: dict[str, np.ndarray] = {}
        if "C0" in arms:
            probs["C0"], hp = fit_black_box(
                z["train"], y_all[train_idx], z["valid"], y_all[valid_idx], z["eval"])
            row["C0_hyperparams"] = hp
        if "C3" in arms:
            probs["C3"], hp = fit_bottleneck(
                z["train"], levels_all[train_idx], y_all[train_idx],
                z["valid"], levels_all[valid_idx], y_all[valid_idx], z["eval"], bank, ids)
            row["C3_hyperparams"] = hp
        for arm, proba in probs.items():
            row[f"{arm}_auroc"] = round(float(metricsmod.auc(y_all[holdout], proba)), 6)
            oof[arm].extend(proba.tolist())
        oof_index.extend(holdout.tolist())
        fold_rows.append(row)
        print(f"[s-f] fold {fold}: n={row['n_holdout']} melanoma={row['melanoma_holdout']} "
              + " ".join(f"{a}={row.get(f'{a}_auroc')}" for a in arms))

    # ---- pooled out-of-fold estimates ----
    order = np.argsort(np.asarray(oof_index))
    y_pool = y_all[np.asarray(oof_index)[order]]
    pooled = {arm: float(metricsmod.auc(y_pool, np.asarray(oof[arm])[order])) for arm in arms}
    print(f"[s-f] pooled out-of-fold AUROC: "
          + " ".join(f"{a}={v:.4f}" for a, v in pooled.items()))

    comparison: dict[str, Any] = {"available": False}
    if "C3" in arms and "C0" in arms:
        # Both arm arrays are in fold order while y_pool is in pool order; reindex the arms
        # with the same permutation used for ``pooled`` above. Passing the fold-order arrays
        # against the pool-order y misaligns the pairs (finding R6,
        # reports/session22_issue_register.json), which flipped the sign of the contrast.
        paired = confmod_paired(np.asarray(oof["C3"])[order], np.asarray(oof["C0"])[order],
                                 y_pool,
                                 int(cfg["endpoints"]["bootstrap_resamples"]),
                                 int(cfg["endpoints"]["bootstrap_seed"]))
        comparison = dict(
            available=True, comparison="C3 minus C0, out of fold",
            mean_diff=round(paired["mean_diff"], 6),
            ci_low=round(paired["ci_low"], 6), ci_high=round(paired["ci_high"], 6),
            n=len(y_pool), n_resamples=int(cfg["endpoints"]["bootstrap_resamples"]),
            per_fold_diffs=[round(f["C3_auroc"] - f["C0_auroc"], 6) for f in fold_rows],
        )
        print(f"[s-f] C3 - C0 = {comparison['mean_diff']:+.4f} "
              f"[{comparison['ci_low']:+.4f}, {comparison['ci_high']:+.4f}]")

    payload = dict(
        analysis="S-f prefix-grouped 5-fold AUROC",
        declared_in="configs/preregistration_v2.md Sec. 5.3 and Sec. 6.3 item S-f",
        registered_in="configs/preregistration_v2.md Sec. 10.2 A16",
        label="sensitivity analysis; not a primary result and never pooled with it",
        registered_before_evaluation=True,
        grouping_seed=seed,
        grouping_seed_note=spec["grouping_seed_note"],
        config_path=str(config_path.relative_to(ROOT)),
        config_sha256=provenancemod.content_hash(cfg),
        started=started, finished=dt.datetime.now().isoformat(timespec="seconds"),
        python=sys.version.split()[0],
        pool=dict(
            source="official train+valid, PD-06 exclusion applied, Sec. 5.2 option C applied",
            n=int(len(pool)), melanoma=int(y_all.sum()),
            n_prefixes=int(pool["prefix"].nunique()),
            prefixes_all_melanoma=sorted(pool.groupby("prefix")["y"].sum()
                                         .loc[lambda s: s == pool.groupby("prefix")["y"].size()].index),
            prefixes_zero_melanoma=sorted(pool.groupby("prefix")["y"].sum()
                                          .loc[lambda s: s == 0].index),
        ),
        bank=bank,
        arms=arms,
        folds=fold_rows,
        fold_composition_note=(
            "Strata cannot be balanced exactly under grouping: 9 of 35 prefixes are single-class, "
            "so some folds necessarily carry a different melanoma prevalence from the pool. The "
            "per-fold counts are reported for that reason rather than hidden."
        ),
        pooled_out_of_fold_auroc={k: round(v, 6) for k, v in pooled.items()},
        comparison=comparison,
        interval_note=(
            "The interval is a paired case-level bootstrap on the pooled out-of-fold "
            "predictions, matching the primary procedure so the two are read the same way. It "
            "does not carry fold-to-fold variance; the per-fold differences are reported "
            "alongside for that, and with 5 folds no interval over folds would be informative."
        ),
        what_this_bounds=(
            "The directory-prefix confound (PD-08). It does not bound patient-level "
            "clustering: Derm7pt carries no patient identifier (PD-07), and none is fabricated."
        ),
        distinguish_from="the prefix-cluster bootstrap of Session 6, which resamples the "
                         "existing test split and leaves the prefix overlap in place",
        protected_namespaces=protected,
        protected_namespaces_unchanged=(
            protected == provenancemod.snapshot_protected(config_path)
        ),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(cfgmod.dump_json(payload) + "\n")
    print(f"[s-f] wrote {out_path.relative_to(ROOT)}")
    return payload


def confmod_paired(a: list[float], b: list[float], y: np.ndarray, boot_n: int, seed: int):
    """Paired AUROC difference on the pooled out-of-fold predictions.

    Delegates to ``confirmatory.paired_comparison`` so the interval is produced by the same code
    that produces every other interval in this study, rather than by a second implementation
    that could drift from it.
    """
    from concept_cbm import confirmatory as confmod
    from concept_cbm.experiments import ConditionResult

    bundle = SimpleNamespace(y={"test": y})
    results = {
        "C3": ConditionResult(name="C3", bank=[], is_concept_based=True,
                              test_proba=np.asarray(a, dtype=float)),
        "C0": ConditionResult(name="C0", bank=[], is_concept_based=False,
                              test_proba=np.asarray(b, dtype=float)),
    }
    return confmod.paired_comparison(bundle, results, "C3", "C0", boot_n, seed)


if __name__ == "__main__":
    main()