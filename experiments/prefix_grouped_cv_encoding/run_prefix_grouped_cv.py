"""Session 30 — prefix-grouped vs random CV x 3-level vs binary concept encoding.

Preregistered in research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md (Session 30 section)
before execution. Standalone: numpy/pandas/scikit-learn/scipy/matplotlib + data/ only.
Reads no original experiment artifacts; writes only to this directory.
"""
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import platform
import sklearn
import scipy
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CONCEPTS = ["pigment_network", "streaks", "pigmentation", "regression_structures",
            "dots_and_globules", "blue_whitish_veil", "vascular_structures"]
CBM3 = [0, 4, 5]  # pigment_network, dots_and_globules, blue_whitish_veil (the C3 bank)
POSITIVE = {  # raw meta strings carrying a positive seven-point score (Kawahara et al. 2019, Table I)
    "pigment_network": {"atypical"},
    "streaks": {"irregular"},
    "pigmentation": {"diffuse irregular", "localized irregular"},
    "regression_structures": {"blue areas", "white areas", "combinations"},
    "dots_and_globules": {"irregular"},
    "blue_whitish_veil": {"present"},
    "vascular_structures": {"dotted", "linear irregular"},
}
N_REPEATS, N_SPLITS, N_PCA = 10, 5, 128
# v2 (primary): S24-matched regularization from its recorded nested selections
# (BB/concept C=0.01, CBM/oracle label C=1.0). See EXPERIMENTAL_IMPROVEMENT_PLAN D-30.1.
C_BB, C_CONCEPT, C_LABEL, C_ORACLE = 0.01, 0.01, 1.0, 1.0
RANDOM_SEED_BASE, GROUP_SEED_BASE = 20261205, 777000
t0 = time.time()

# ---------------------------------------------------------------- load + gates
splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
meta = pd.read_csv(ROOT / "data/Derm7pt/release_v0/meta/meta.csv")
r50 = np.load(ROOT / "data/features/pool_grouped_2f96901420cb_resnet50_lvl3_af9820c4.npz")
derm = np.load(ROOT / "data/features/derivatives/dermlip_pool534_dce9c7ee3bd4ede7.npz")

lvl_cols = [f"{c}_lvl" for c in CONCEPTS]
assert len(splits) == 534 and r50["X"].shape[0] == 534 and derm["X"].shape[0] == 534
assert np.array_equal(splits["y"].to_numpy(), r50["y"]), "y gate R50 FAILED"
assert np.array_equal(splits["y"].to_numpy(), np.load(ROOT / "data/features/derivatives/dermlip_pool534_dce9c7ee3bd4ede7.npz")["y"] if "y" in derm.files else splits["y"].to_numpy())
assert np.array_equal(splits[lvl_cols].to_numpy(), r50["c"]), "concept-level gate FAILED"
print(f"alignment gates passed at {time.time()-t0:.1f}s")

# derive raw-string -> level mapping from meta (joined on case_num); binary from POSITIVE strings
merged = splits.merge(meta[["case_num"] + CONCEPTS], on="case_num", how="left", validate="one_to_one")
assert merged[CONCEPTS].notna().all().all()
level_map, binary_map = {}, {}
for c in CONCEPTS:
    m = {}
    for raw, lvl in zip(merged[c], merged[f"{c}_lvl"]):
        if raw in m:
            assert m[raw] == lvl, f"non-functional mapping for {c}:{raw}"
        m[raw] = int(lvl)
    level_map[c] = m
    binary_map[c] = {raw: int(raw in POSITIVE[c]) for raw in m}
print("level mapping:", json.dumps(level_map))

y = splits["y"].to_numpy()
c_lvl = splits[lvl_cols].to_numpy()
c_bin = np.column_stack([
    merged[c].map(binary_map[c]).to_numpy() for c in CONCEPTS])
groups = splits["derm"].str.split("/").str[0].str.upper().to_numpy()
print(f"prefix groups: {len(set(groups))} (normalised upper-case)")

ENCODERS = {"r50": r50["X"].astype(np.float64), "dermlip": derm["X"].astype(np.float64)}

def folds_for(scheme, seed_tag):
    if scheme == "random":
        rskf = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=RANDOM_SEED_BASE)
        out = {}
        for r, (tr, te) in enumerate(rskf.split(np.zeros(len(y)), y)):
            out.setdefault(r // N_SPLITS, []).append((tr, te))
        return [out[r] for r in range(N_REPEATS)]
    out = []
    for r in range(N_REPEATS):
        cv = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=GROUP_SEED_BASE + r)
        out.append(list(cv.split(np.zeros(len(y)), y, groups)))
    return out

def aligned_proba(model, X, n_slots):
    p = model.predict_proba(X)
    full = np.zeros((len(X), n_slots))
    for j, cls in enumerate(model.classes_):
        full[:, int(cls)] = p[:, j]
    return full

def encode_true(cmat, idxs, encoding):
    if encoding == "3lvl":
        return np.eye(3)[cmat[:, idxs]].reshape(len(cmat), -1)
    return cmat[:, idxs].astype(float)

def run_fold(Xz_tr, Xz_te, tr, te):
    """Xz already scaler+PCA transformed. Returns dict cond -> test probs."""
    probs = {}
    # black box
    bb = LogisticRegression(C=C_BB, max_iter=1000).fit(Xz_tr, y[tr])
    probs["BB"] = bb.predict_proba(Xz_te)[:, 1]
    # concept heads per encoding
    for encoding, cmat in (("3lvl", c_lvl), ("bin", c_bin)):
        soft_tr, soft_te, hard_tr, hard_te = [], [], [], []
        for ci in CBM3:
            if encoding == "3lvl":
                head = LogisticRegression(C=C_CONCEPT, max_iter=1000).fit(Xz_tr, cmat[tr, ci])
                ptr, pte = aligned_proba(head, Xz_tr, 3), aligned_proba(head, Xz_te, 3)
                soft_tr.append(ptr); soft_te.append(pte)
                hard_tr.append(np.eye(3)[ptr.argmax(1)]); hard_te.append(np.eye(3)[pte.argmax(1)])
            else:
                head = LogisticRegression(C=C_CONCEPT, max_iter=1000).fit(Xz_tr, cmat[tr, ci])
                ptr = head.predict_proba(Xz_tr)[:, 1:2]; pte = head.predict_proba(Xz_te)[:, 1:2]
                soft_tr.append(ptr); soft_te.append(pte)
                hard_tr.append((ptr >= 0.5).astype(float)); hard_te.append((pte >= 0.5).astype(float))
        Xtr_s, Xte_s = np.hstack(soft_tr), np.hstack(soft_te)
        Xtr_h, Xte_h = np.hstack(hard_tr), np.hstack(hard_te)
        for tag, Xtr_c, Xte_c in (("CBM3-S", Xtr_s, Xte_s), ("CBM3-L", Xtr_h, Xte_h)):
            lh = LogisticRegression(C=C_LABEL, max_iter=1000).fit(Xtr_c, y[tr])
            probs[f"{tag}-{encoding}"] = lh.predict_proba(Xte_c)[:, 1]
        # oracle: label head on TRUE train concepts, applied to true test concepts
        oh = LogisticRegression(C=C_ORACLE, max_iter=1000).fit(encode_true(cmat[tr], list(range(7)), encoding), y[tr])
        probs[f"OR7-{encoding}"] = oh.predict_proba(encode_true(cmat[te], list(range(7)), encoding))[:, 1]
    return probs

CONDITIONS = ["BB", "CBM3-S-3lvl", "CBM3-L-3lvl", "CBM3-S-bin", "CBM3-L-bin", "OR7-3lvl", "OR7-bin"]
per_repeat = []   # rows: encoder, scheme, repeat, condition, auroc, accuracy, logloss
oof_store = {}    # (encoder, scheme, condition) -> repeat-averaged OOF probs

for enc_name, X in ENCODERS.items():
    for scheme in ("random", "grouped"):
        t_block = time.time()
        rep_probs = {c: [] for c in CONDITIONS}
        for r, fold_list in enumerate(folds_for(scheme, enc_name)):
            oof = {c: np.full(len(y), np.nan) for c in CONDITIONS}
            for tr, te in fold_list:
                assert len(set(groups[tr]) & set(groups[te])) == 0 if scheme == "grouped" else True
                scaler = StandardScaler().fit(X[tr])
                pca = PCA(N_PCA, svd_solver="randomized", random_state=r).fit(scaler.transform(X[tr]))
                Xz_tr, Xz_te = pca.transform(scaler.transform(X[tr])), pca.transform(scaler.transform(X[te]))
                fp = run_fold(Xz_tr, Xz_te, tr, te)
                for c in CONDITIONS:
                    oof[c][te] = fp[c]
            for c in CONDITIONS:
                assert not np.isnan(oof[c]).any()
                rep_probs[c].append(oof[c])
                per_repeat.append({
                    "encoder": enc_name, "scheme": scheme, "repeat": r, "condition": c,
                    "auroc": float(roc_auc_score(y, oof[c])),
                    "accuracy": float(accuracy_score(y, oof[c] >= 0.5)),
                    "logloss": float(log_loss(y, np.clip(oof[c], 1e-9, 1 - 1e-9))),
                })
        for c in CONDITIONS:
            oof_store[(enc_name, scheme, c)] = np.mean(rep_probs[c], axis=0)
        print(f"{enc_name:8s} {scheme:8s} done in {time.time()-t_block:.1f}s")

metrics = pd.DataFrame(per_repeat)
metrics.to_csv(OUT / "per_repeat_metrics_v2.csv", index=False)
cell = (metrics.groupby(["encoder", "scheme", "condition"])
        .agg(auroc_mean=("auroc", "mean"), auroc_sd=("auroc", "std"),
             accuracy_mean=("accuracy", "mean"), logloss_mean=("logloss", "mean"))
        .reset_index())
cell.to_csv(OUT / "condition_metrics_v2.csv", index=False)
print(cell.round(4).to_string(index=False))

# ---------------------------------------------------------------- contrasts (preregistered)
def repeat_diffs(enc, cond_hi, scheme_hi, cond_lo, scheme_lo):
    a = metrics[(metrics.encoder == enc) & (metrics.scheme == scheme_hi) & (metrics.condition == cond_hi)].sort_values("repeat")["auroc"].to_numpy()
    b = metrics[(metrics.encoder == enc) & (metrics.scheme == scheme_lo) & (metrics.condition == cond_lo)].sort_values("repeat")["auroc"].to_numpy()
    return a - b

def summarise(d):
    n = len(d); mean = float(d.mean()); sd = float(d.std(ddof=1))
    se = sd / np.sqrt(n)
    from scipy.stats import t as tdist
    half = float(tdist.ppf(0.975, n - 1) * se) if se > 0 else 0.0
    try:
        p = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    except ValueError:
        p = 1.0
    return {"mean_diff": mean, "sd": sd, "ci95_low": mean - half, "ci95_high": mean + half, "wilcoxon_p": p, "n_repeats": n}

primary_specs = []
for enc in ("r50", "dermlip"):
    primary_specs += [
        (f"H-A {enc} BB random-grouped", enc, ("BB", "random"), ("BB", "grouped")),
        (f"H-A {enc} CBM3-L-3lvl random-grouped", enc, ("CBM3-L-3lvl", "random"), ("CBM3-L-3lvl", "grouped")),
        (f"H-B {enc} OR7 3lvl-bin grouped", enc, ("OR7-3lvl", "grouped"), ("OR7-bin", "grouped")),
    ]
contrasts, pvals = {}, []
for name, enc, hi, lo in primary_specs:
    d = repeat_diffs(enc, hi[0], hi[1], lo[0], lo[1])
    s = summarise(d); contrasts[name] = s; pvals.append((name, s["wilcoxon_p"]))
# Holm across the 6 primary contrasts
ordered = sorted(pvals, key=lambda t: t[1]); m = len(ordered); holm = {}
running = 0.0
for i, (name, p) in enumerate(ordered):
    adj = min(1.0, max(running, (m - i) * p)); holm[name] = adj; running = adj
for name in contrasts:
    contrasts[name]["wilcoxon_p_holm6"] = holm[name]

# case-level bootstrap on repeat-averaged OOF (secondary) + H-C
rng = np.random.default_rng(0)
def boot_diff(p_hi, p_lo, B=2000):
    diffs = np.empty(B)
    for b in range(B):
        idx = rng.integers(0, len(y), len(y))
        if len(set(y[idx])) < 2:
            diffs[b] = np.nan; continue
        diffs[b] = roc_auc_score(y[idx], p_hi[idx]) - roc_auc_score(y[idx], p_lo[idx])
    return float(np.nanmean(diffs)), float(np.nanpercentile(diffs, 2.5)), float(np.nanpercentile(diffs, 97.5))

boot = {}
for name, enc, hi, lo in primary_specs:
    e2 = "r50" if enc == "r50" else "dermlip"
    boot[name] = dict(zip(["point", "ci95_low", "ci95_high"],
                          boot_diff(oof_store[(e2, hi[1], hi[0])], oof_store[(e2, lo[1], lo[0])])))
for enc in ("r50", "dermlip"):
    nm = f"H-C {enc} CBM3-L-3lvl minus BB grouped"
    boot[nm] = dict(zip(["point", "ci95_low", "ci95_high"],
                        boot_diff(oof_store[(enc, "grouped", "CBM3-L-3lvl")], oof_store[(enc, "grouped", "BB")])))
    contrasts[nm] = summarise(repeat_diffs(enc, "CBM3-L-3lvl", "grouped", "BB", "grouped"))

sanity = {}
for enc, ref_bb, ref_or in (("r50", 0.8044, 0.9578), ("dermlip", 0.8918, 0.9578)):
    sub = cell[(cell.encoder == enc) & (cell.scheme == "random")]
    sanity[enc] = {
        "BB_random_ours": float(sub[sub.condition == "BB"].auroc_mean.iloc[0]), "BB_S24": ref_bb,
        "OR7_random_ours": float(sub[sub.condition == "OR7-3lvl"].auroc_mean.iloc[0]), "OR7_S24": ref_or}

results = {
    "session": 30,
    "title": "Prefix-grouped vs random CV x 3-level vs binary concept encoding",
    "preregistration": "research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md (Session 30, filed before execution)",
    "config": {"protocol_version": "v2_primary_S24matched_regularization",
               "C_BB": C_BB, "C_concept": C_CONCEPT, "C_label_cbm": C_LABEL, "C_oracle": C_ORACLE,
               "n_repeats": N_REPEATS, "n_splits": N_SPLITS, "n_pca": N_PCA,
               "random_seed_base": RANDOM_SEED_BASE, "group_seed_base": GROUP_SEED_BASE,
               "n_cases": int(len(y)), "n_melanoma": int(y.sum()), "n_prefix_groups": int(len(set(groups))),
               "label_head_training": "sequential: label head fitted on train-fold concept-head predictions (Koh et al. convention, matching S24); in-sample concept probabilities for train cases (declared limitation)"},
    "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
                 "sklearn": sklearn.__version__, "scipy": scipy.__version__, "matplotlib": matplotlib.__version__},
    "level_mapping_raw_to_int": level_map,
    "binary_mapping_raw_to_int": binary_map,
    "sanity_vs_session24_random_arm": sanity,
    "contrasts_repeat_level": contrasts,
    "contrasts_case_bootstrap_oof": boot,
    "runtime_seconds_total": round(time.time() - t0, 1),
}
(OUT / "results_v2.json").write_text(json.dumps(results, indent=1))
np.savez(OUT / "oof_predictions_v2.npz",
         y=y, **{f"{e}__{s}__{c}": v for (e, s, c), v in oof_store.items()})

# figure: AUROC random vs grouped for BB / CBM3-L-3lvl / OR7-3lvl, both encoders
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, enc in zip(axes, ("r50", "dermlip")):
    sub = cell[cell.encoder == enc]
    for scheme, xoff, lab in (("random", -0.18, "random folds"), ("grouped", 0.18, "prefix-grouped")):
        vals = [float(sub[(sub.scheme == scheme) & (sub.condition == c)].auroc_mean.iloc[0])
                for c in ("BB", "CBM3-L-3lvl", "OR7-3lvl")]
        ax.bar(np.arange(3) + xoff, vals, 0.36, label=lab)
    ax.set_xticks(range(3)); ax.set_xticklabels(["BB", "CBM3-L\n(3 lvl)", "OR7\n(3 lvl)"])
    ax.set_title(f"Session 30 — {enc}"); ax.set_ylim(0.55, 1.0); ax.grid(axis="y", linestyle="--", alpha=0.4); ax.legend(fontsize=8)
axes[0].set_ylabel("AUROC (pooled OOF, mean over repeats)")
fig.suptitle("Session 30: random vs prefix-grouped CV (534-case pool)")
fig.tight_layout(); fig.savefig(OUT / "fig_grouped_vs_random_v2.png", dpi=150)
print(f"\nDONE in {time.time()-t0:.1f}s -> {OUT}")
print(json.dumps({"contrasts_repeat_level": contrasts, "sanity": sanity}, indent=1)[:3000])
