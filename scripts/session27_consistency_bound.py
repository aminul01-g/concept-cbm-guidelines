"""Session 27 — the concept-consistency bound.

Pre-registered in ``research_audit/PROTOCOL_ADDENDUM_S27.md`` (frozen before execution; its sha256
is recorded in the output). Read-only with respect to every frozen artifact: the script consumes
``data/Derm7pt/release_v0/meta/meta.csv``, ``data/manifests/primary_splits.csv``, the ResNet-50
feature cache, and the Session-24 out-of-fold predictions, and writes only into
``reports/session27_consistency_bound/``.

Parts
-----
S27-H1  Independent replication of the published rough-set census (Nápoles et al. 2026) on all
        1,011 released cases. Integrity gate.
S27-H2  Census on the 534-case analysed pool: the manuscript's "12.7% inconsistent" limitation is
        tested against the population actually analysed.
S27-H3  The ceiling as a function of concept-encoding granularity (raw / 3-level / binary).
S27-H4  Two achievable ceilings under the Session-24 folds (theoretical and train-derived), compared
        with the measured out-of-fold accuracy of OR7/C1L/C3L/BB/C1S.
S27-H5  Re-run of the Session-24 harness on the level-consistent subset (robustness of the
        equivalence verdicts).

Usage
-----
    .venv/bin/python scripts/session27_consistency_bound.py
    .venv/bin/python scripts/session27_consistency_bound.py --skip-subset
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from concept_cbm import config as cfgmod  # noqa: E402

OUT = ROOT / "reports" / "session27_consistency_bound"
PROTOCOL = ROOT / "research_audit" / "PROTOCOL_ADDENDUM_S27.md"

CONCEPT_IDS = [
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
]
LEVEL_COLS = [f"{c}_lvl" for c in CONCEPT_IDS]

#: Published census (Nápoles, Grau & Salgueiro, Scientific Reports 16:26545, 2026, §3).
PUBLISHED = dict(n_cases=1011, n_profiles=305, n_inconsistent_profiles=50, profile_rate=0.164,
                 images_on_inconsistent=306, image_rate=0.303, ceiling=0.921)

N_SPLITS = 5
N_REPEATS = 10
FOLD_SEED_BASE = 20261205


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def load_module(name: str, path: Path):
    """Load a sibling script by path.

    The module must be registered in ``sys.modules`` *before* execution, otherwise ``@dataclass``
    cannot resolve ``cls.__module__`` and raises during decoration.
    """
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


# ------------------------------------------------------------------ rough-set census

def census(frame: pd.DataFrame, keys: list[str]) -> dict:
    """Rough-set census of a concept space.

    ``IND(C)`` is the partition induced by the concept columns: two cases are indistinguishable
    when they share a concept profile. A profile is inconsistent when it contains both labels.
    The ceiling is the accuracy of the majority label within each profile — the best any function
    of the concepts alone can do *in sample*.
    """
    grouped = frame.groupby(keys, observed=True)["y"]
    sizes = grouped.size()
    positives = grouped.sum()
    inconsistent = (positives > 0) & (positives < sizes)
    majority = np.maximum(positives, sizes - positives)
    ceiling = float(majority.sum() / len(frame))
    return dict(
        n_cases=int(len(frame)),
        n_profiles=int(len(sizes)),
        n_inconsistent_profiles=int(inconsistent.sum()),
        profile_rate=float(inconsistent.mean()),
        images_on_inconsistent=int(sizes[inconsistent].sum()),
        image_rate=float(sizes[inconsistent].sum() / len(frame)),
        ceiling=ceiling,
        forced_misclassifications=int(len(frame) - majority.sum()),
        max_profile_size=int(sizes.max()),
        n_singleton_profiles=int((sizes == 1).sum()),
    )


def consistency_flag(frame: pd.DataFrame, keys: list[str]) -> pd.Series:
    """True where the case sits on a single-label profile *within this frame*."""
    return frame.groupby(keys)["y"].transform(lambda s: s.nunique() == 1)


# ------------------------------------------------------------------ achieved vs achievable

def ceiling_under_folds(frame: pd.DataFrame, repeats: int = N_REPEATS) -> dict:
    """A theoretical bound and a profile-lookup baseline under the Session-24 splitter.

    *Theoretical*: within the held-out fold, the majority label of each profile. Uses the test
    labels, so it is unreachable by construction — an upper bound on any concept-only function.
    *Profile lookup*: the training folds' majority label per profile, applied to the test fold,
    with the training majority class as the fallback for unseen profiles.

    NOTE (deviation, logged in the artifact): the addendum called the lookup rule a "realistic
    ceiling". It is **not** one. A lookup rule is a high-variance non-parametric estimator, not an
    optimum: a smoothed head can generalise across profiles and exceed it. In this run it does
    (OR7 accuracy > lookup accuracy), which falsifies the bound reading. The quantity is therefore
    reported as a **baseline**, and only the omniscient quantity is used as a bound.
    """
    y = frame["y"].to_numpy()
    profiles = frame[LEVEL_COLS].astype(int).astype(str).agg("|".join, axis=1).to_numpy()
    splitter = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=repeats,
                                       random_state=FOLD_SEED_BASE)
    per_repeat: dict[int, dict[str, list[float]]] = {}
    for k, (tr, te) in enumerate(splitter.split(frame, y)):
        repeat = k // N_SPLITS

        train = pd.DataFrame({"p": profiles[tr], "y": y[tr]})
        majority_map = train.groupby("p")["y"].agg(lambda s: int(s.mean() >= 0.5)).to_dict()
        fallback = int(y[tr].mean() >= 0.5)
        predicted = np.array([majority_map.get(p, fallback) for p in profiles[te]])
        realistic = float(accuracy_score(y[te], predicted))

        test = pd.DataFrame({"p": profiles[te], "y": y[te]})
        grouped = test.groupby("p")["y"]
        best = float(np.maximum(grouped.sum(), grouped.size() - grouped.sum()).sum() / len(te))

        per_repeat.setdefault(repeat, {"profile_lookup": [], "theoretical": []})
        per_repeat[repeat]["profile_lookup"].append(realistic)
        per_repeat[repeat]["theoretical"].append(best)

    repeats_out = [
        dict(repeat=r,
             profile_lookup_accuracy=float(np.mean(v["profile_lookup"])),
             theoretical_ceiling=float(np.mean(v["theoretical"])))
        for r, v in sorted(per_repeat.items())
    ]
    return dict(
        per_repeat=repeats_out,
        profile_lookup_mean=float(np.mean([r["profile_lookup_accuracy"] for r in repeats_out])),
        profile_lookup_sd=float(np.std([r["profile_lookup_accuracy"] for r in repeats_out], ddof=1)),
        theoretical_mean=float(np.mean([r["theoretical_ceiling"] for r in repeats_out])),
        theoretical_sd=float(np.std([r["theoretical_ceiling"] for r in repeats_out], ddof=1)),
        n_repeats=len(repeats_out),
        n_splits=N_SPLITS,
        fold_seed_base=FOLD_SEED_BASE,
    )


def measured_accuracy(oof_path: Path, y: np.ndarray, repeats: int = N_REPEATS) -> dict:
    """Per-repeat out-of-fold accuracy and AUROC of the Session-24 conditions (read-only)."""
    with np.load(oof_path) as handle:
        oof = {key: handle[key] for key in handle.files}
    names = sorted({key.split("__r")[0] for key in oof})
    out = {}
    for name in names:
        accs, aucs = [], []
        for r in range(repeats):
            proba = oof[f"{name}__r{r}"]
            accs.append(float(accuracy_score(y, (proba >= 0.5).astype(int))))
            aucs.append(float(roc_auc_score(y, proba)))
        out[name] = dict(accuracy_mean=float(np.mean(accs)),
                         accuracy_sd=float(np.std(accs, ddof=1)),
                         auroc_mean=float(np.mean(aucs)),
                         per_repeat_accuracy=accs)
    return out


# ------------------------------------------------------------------ robustness re-run

def subset_rerun(frame: pd.DataFrame, features: np.ndarray, levels: np.ndarray,
                 repeats: int = N_REPEATS) -> dict:
    """Re-run the Session-24 harness unchanged on the level-consistent subset."""
    powered = load_module("s24eval", ROOT / "scripts" / "session24_powered_eval.py")
    analysis = load_module("s24analysis", ROOT / "scripts" / "session24_analysis.py")

    y = frame["y"].to_numpy()
    started = time.time()
    folds = powered.run_cv(features, frame, y, levels, repeats=repeats)
    elapsed = time.time() - started

    names = sorted(folds[0].predictions)
    oof = {f"{name}__r{r}": np.zeros(len(y)) for name in names for r in range(repeats)}
    for f in folds:
        for name in names:
            oof[f"{name}__r{f.repeat}"][f.test_index] = f.predictions[name]

    averaged = {name: np.mean([oof[f"{name}__r{r}"] for r in range(repeats)], axis=0)
                for name in names}
    contrasts = {}
    for cid, left, right in (("H-A1", "C1L", "BB"), ("H-A2", "C3S", "BB"),
                             ("H-B1", "C3L", "C1L")):
        boot = analysis.bootstrap_difference(averaged[left], averaged[right], y)
        rng = np.random.default_rng(analysis.BOOT_SEED)
        draws = []
        for _ in range(analysis.BOOT_N):
            index = rng.integers(0, len(y), len(y))
            if y[index].min() == y[index].max():
                continue
            draws.append(roc_auc_score(y[index], averaged[left][index])
                         - roc_auc_score(y[index], averaged[right][index]))
        draws = np.asarray(draws)
        contrasts[cid] = dict(
            left=left, right=right, **boot,
            verdicts={f"delta_{d}": analysis.verdict(boot["low"], boot["high"], d)
                      for d in analysis.MARGINS},
            tost_p_delta_0_02=list(analysis.tost_p_value(draws, 0.02)),
            auroc_left=float(roc_auc_score(y, averaged[left])),
            auroc_right=float(roc_auc_score(y, averaged[right])),
        )
    return dict(n_cases=int(len(y)), n_repeats=repeats, runtime_seconds=round(elapsed, 1),
                contrasts=contrasts, oof=oof, names=names)


# ------------------------------------------------------------------ main

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-subset", action="store_true")
    parser.add_argument("--repeats", type=int, default=N_REPEATS)
    args = parser.parse_args()

    cfgmod.ensure_dirs()
    OUT.mkdir(parents=True, exist_ok=True)

    meta = pd.read_csv(ROOT / "data" / "Derm7pt" / "release_v0" / "meta" / "meta.csv")
    meta["y"] = meta["diagnosis"].str.startswith("melanoma").astype(int)
    pool = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    cache = next((ROOT / "data" / "features").glob("pool_grouped_*.npz"))
    with np.load(cache) as handle:
        features, labels, levels = handle["X"], handle["y"].astype(int), handle["c"].astype(int)
    if not np.array_equal(labels, pool["y"].to_numpy()):
        raise SystemExit("pool cache is not aligned with the manifest; refusing to compute")

    # ---------- S27-H1: replication of the published census
    log("S27-H1 replication on 1,011 released cases")
    raw_census_full = census(meta, CONCEPT_IDS)
    replication = dict(
        published=PUBLISHED,
        observed=raw_census_full,
        checks={
            "n_profiles": raw_census_full["n_profiles"] == PUBLISHED["n_profiles"],
            "n_inconsistent_profiles": (raw_census_full["n_inconsistent_profiles"]
                                        == PUBLISHED["n_inconsistent_profiles"]),
            "images_on_inconsistent": (raw_census_full["images_on_inconsistent"]
                                       == PUBLISHED["images_on_inconsistent"]),
            "ceiling": abs(raw_census_full["ceiling"] - PUBLISHED["ceiling"]) < 5e-4,
        },
    )
    replication["pass"] = all(replication["checks"].values())
    log(f"  profiles={raw_census_full['n_profiles']} inconsistent="
        f"{raw_census_full['n_inconsistent_profiles']} images="
        f"{raw_census_full['images_on_inconsistent']} ceiling="
        f"{raw_census_full['ceiling']:.4f} -> {'PASS' if replication['pass'] else 'FAIL'}")

    # ---------- S27-H2/H3: the pool, under three encodings
    log("S27-H2/H3 census on the 534-case pool under three encodings")
    raw_for_pool = meta.set_index("derm").loc[pool["derm"]].reset_index()
    binary = pool.copy()
    for c in CONCEPT_IDS:
        binary[c] = (binary[f"{c}_lvl"] > 0).astype(int)
    pool_censuses = dict(
        raw=census(raw_for_pool, CONCEPT_IDS),
        level3=census(pool, LEVEL_COLS),
        binary=census(binary, CONCEPT_IDS),
    )
    consistent = consistency_flag(pool, LEVEL_COLS)
    pre_filter = json.loads((ROOT / "data" / "manifests" / "split_summary.json").read_text())
    pool_block = dict(
        censuses=pool_censuses,
        level_consistent_subset=dict(
            n_cases=int(consistent.sum()),
            melanoma=int(pool.loc[consistent, "y"].sum()),
            prevalence=float(pool.loc[consistent, "y"].mean()),
            n_excluded=int((~consistent).sum()),
        ),
        manifest_pre_filter=pre_filter["inconsistency_5_4"]["before"],
        manifest_post_filter=pre_filter["inconsistency_5_4"]["after"],
        verdict=("manuscript claim of 12.7% on the analysed pool is WRONG: 12.7% is the pre-filter "
                 "rate on 609 cases; the analysed 534-case pool has 0 raw-inconsistent images"
                 if pool_censuses["raw"]["images_on_inconsistent"] == 0
                 else "manuscript claim stands"),
    )
    log(f"  raw: {pool_censuses['raw']['n_profiles']} profiles, ceiling "
        f"{pool_censuses['raw']['ceiling']:.4f}; level3: "
        f"{pool_censuses['level3']['n_profiles']} profiles, ceiling "
        f"{pool_censuses['level3']['ceiling']:.4f}; binary: "
        f"{pool_censuses['binary']['n_profiles']} profiles, ceiling "
        f"{pool_censuses['binary']['ceiling']:.4f}")

    # ---------- S27-H4: achievable ceiling vs measured accuracy
    log("S27-H4 achievable ceilings under the Session-24 folds")
    achievable = ceiling_under_folds(pool, repeats=args.repeats)
    measured = measured_accuracy(ROOT / "reports" / "session24_powered" / "oof_predictions_r50.npz",
                                 pool["y"].to_numpy(), repeats=args.repeats)
    lookup_gap = measured["OR7"]["accuracy_mean"] - achievable["profile_lookup_mean"]
    bound_gap = achievable["theoretical_mean"] - measured["OR7"]["accuracy_mean"]
    h4 = dict(
        achievable=achievable,
        measured=measured,
        or7_minus_profile_lookup=float(lookup_gap),
        or7_below_theoretical_bound=float(bound_gap),
        construct_validity=dict(
            lookup_is_an_upper_bound=bool(lookup_gap <= 0),
            note=("A profile-lookup rule is an estimator, not an optimum. OR7 exceeds it, so the "
                  "addendum's 'realistic ceiling' construction is invalid as a bound; the "
                  "pre-registered decision rule is VOID and is reported as a deviation. Only the "
                  "omniscient quantity is treated as a bound, and it is compared descriptively."
                  if lookup_gap > 0 else
                  "lookup rule was not dominated; the addendum's reading is admissible"),
        ),
        decision_rule_status=("VOID — comparator failed its own validity check"
                              if lookup_gap > 0 else "applied"),
        verdict=(f"OR7 reaches {measured['OR7']['accuracy_mean']:.4f} against an omniscient bound of "
                 f"{achievable['theoretical_mean']:.4f} ({bound_gap:+.4f} below); it exceeds the "
                 f"profile-lookup baseline by {lookup_gap:+.4f}. The gap to 1.000 is therefore "
                 f"partly irreducible (encoding inconsistency) and partly not claimed."),
    )
    log(f"  profile lookup {achievable['profile_lookup_mean']:.4f} "
        f"(SD {achievable['profile_lookup_sd']:.4f}); omniscient bound "
        f"{achievable['theoretical_mean']:.4f}; OR7 accuracy "
        f"{measured['OR7']['accuracy_mean']:.4f}; OR7-lookup {lookup_gap:+.4f}; "
        f"OR7-below-bound {bound_gap:+.4f}")

    payload = dict(
        session="session27",
        generated=str(pd.Timestamp.now(tz="UTC")),
        protocol=dict(path=str(PROTOCOL.relative_to(ROOT)), sha256=sha256_file(PROTOCOL)),
        inputs={
            "meta.csv": sha256_file(ROOT / "data" / "Derm7pt" / "release_v0" / "meta" / "meta.csv"),
            "primary_splits.csv": sha256_file(ROOT / "data" / "manifests" / "primary_splits.csv"),
            cache.name: sha256_file(cache),
            "oof_predictions_r50.npz": sha256_file(
                ROOT / "reports" / "session24_powered" / "oof_predictions_r50.npz"),
        },
        S27_H1_replication=replication,
        S27_H2_H3_pool=pool_block,
        S27_H4_achievable_ceiling=h4,
    )
    if replication["pass"] is False:
        (OUT / "consistency_bound.json").write_text(cfgmod.dump_json(payload))
        log("replication FAILED; writing partial artifact and stopping before interpretation")
        return 1

    # ---------- S27-H5: robustness on the level-consistent subset
    if not args.skip_subset:
        log("S27-H5 robustness re-run on the level-consistent subset")
        subset_frame = pool.loc[consistent].reset_index(drop=True)
        subset_features = features[consistent.to_numpy()]
        subset_levels = levels[consistent.to_numpy()]
        result = subset_rerun(subset_frame, subset_features, subset_levels, repeats=args.repeats)
        np.savez_compressed(OUT / "oof_predictions_r50_consistent.npz", **result.pop("oof"))
        result.pop("names")
        payload["S27_H5_subset_robustness"] = dict(
            encoder="r50",
            subset=f"level-consistent ({int(consistent.sum())} of {len(pool)})",
            **result)
        for cid, record in result["contrasts"].items():
            log(f"  {cid} {record['left']}-{record['right']}: {record['point']:+.4f} "
                f"[{record['low']:+.4f}, {record['high']:+.4f}] {record['verdicts']}")

    (OUT / "consistency_bound.json").write_text(cfgmod.dump_json(payload))
    log(f"wrote {OUT / 'consistency_bound.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
