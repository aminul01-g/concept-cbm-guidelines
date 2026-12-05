"""Session 34 — PD-CBM (prefix-debiased soft CBM) + lesion-group sensitivity + official-test eval.

Preregistered in research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md (Addendum 2).
ResNet-50 features only. S30-v2 settings otherwise (scaler+PCA128, C_concept=0.01,
C_BB=0.01, C_label=1.0, 3-level soft CBM3).
"""
import json
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as tdist, wilcoxon
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CONCEPTS = ["pigment_network", "streaks", "pigmentation", "regression_structures",
            "dots_and_globules", "blue_whitish_veil", "vascular_structures"]
CBM3 = [0, 4, 5]
t0 = time.time()

splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
meta = pd.read_csv(ROOT / "data/Derm7pt/release_v0/meta/meta.csv")
r50 = np.load(ROOT / "data/features/pool_grouped_2f96901420cb_resnet50_lvl3_af9820c4.npz")
X, y = r50["X"].astype(float), splits["y"].to_numpy()
lvl_cols = [f"{c}_lvl" for c in CONCEPTS]
C = splits[lvl_cols].to_numpy()
assert np.array_equal(y, r50["y"]) and np.array_equal(C, r50["c"])
prefix = splits["derm"].str.split("/").str[0].str.upper().to_numpy()

def lesion_stem(derm_path):
    stem = Path(derm_path).stem.lower()
    if stem.endswith("bis"):
        stem = stem[:-3]
    return stem.upper()

lesion_grp = splits["derm"].map(lesion_stem).to_numpy()
n_lesion_groups = len(set(lesion_grp))
multi = pd.Series(lesion_grp).value_counts()
print(f"lesion-stem groups: {n_lesion_groups} | groups with >1 case: {(multi > 1).sum()} "
      f"| cases in multi groups: {int(multi[multi > 1].sum())} | prefix groups: {len(set(prefix))}")

def prefix_weights(idx):
    """IPW breaking prefix->label association, train-fold only, Laplace-smoothed, clipped."""
    ytr = y[idx]; gtr = prefix[idx]
    p_y = ytr.mean()
    w = np.empty(len(idx))
    for g in np.unique(gtr):
        m = gtr == g
        p_gy = (ytr[m].sum() + 1) / (m.sum() + 2)
        w[m & (ytr == 1)] = p_y / p_gy
        w[m & (ytr == 0)] = (1 - p_y) / (1 - p_gy)
    return np.clip(w, 0.25, 4.0)

def aligned_proba(model, X_, slots=3):
    p = model.predict_proba(X_)
    full = np.zeros((len(X_), slots))
    for j, cls in enumerate(model.classes_):
        full[:, int(cls)] = p[:, j]
    return full

def fit_cbm_soft(Ztr, ctr_lvl, ytr, Zte, weights=None):
    soft_tr, soft_te = [], []
    for ci in CBM3:
        h = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, ctr_lvl[:, ci], sample_weight=weights)
        soft_tr.append(aligned_proba(h, Ztr)); soft_te.append(aligned_proba(h, Zte))
    lh = LogisticRegression(C=1.0, max_iter=1000).fit(np.hstack(soft_tr), ytr)
    return lh.predict_proba(np.hstack(soft_te))[:, 1]

def eval_folds(fold_list, conditions):
    """conditions subset of {BB, STD-S, PD-S}. Returns per-repeat AUROC dict."""
    per_rep = {c: [] for c in conditions}
    for fold_seed_r, folds in enumerate(fold_list):
        oof = {c: np.full(len(y), np.nan) for c in conditions}
        for tr, te in folds:
            sc = StandardScaler().fit(X[tr])
            pca = PCA(128, svd_solver="randomized", random_state=fold_seed_r).fit(sc.transform(X[tr]))
            Ztr, Zte = pca.transform(sc.transform(X[tr])), pca.transform(sc.transform(X[te]))
            if "BB" in conditions:
                bb = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, y[tr])
                oof["BB"][te] = bb.predict_proba(Zte)[:, 1]
            if "STD-S" in conditions:
                oof["STD-S"][te] = fit_cbm_soft(Ztr, C[tr], y[tr], Zte)
            if "PD-S" in conditions:
                oof["PD-S"][te] = fit_cbm_soft(Ztr, C[tr], y[tr], Zte, weights=prefix_weights(tr))
        for c in conditions:
            per_rep[c].append(float(roc_auc_score(y, oof[c])))
    return per_rep

def grouped_folds(groups_arr, n_rep, seed_base):
    return [list(StratifiedGroupKFold(5, shuffle=True, random_state=seed_base + r)
                 .split(np.zeros(len(y)), y, groups_arr)) for r in range(n_rep)]

def summarise(d):
    d = np.asarray(d); se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else 0.0
    half = float(tdist.ppf(0.975, len(d) - 1) * se) if se > 0 else 0.0
    try:
        p = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    except ValueError:
        p = 1.0
    return {"mean_diff": float(d.mean()), "ci95_low": float(d.mean() - half),
            "ci95_high": float(d.mean() + half), "wilcoxon_p": p, "n_repeats": int(len(d))}

# Eval A: prefix-grouped CV (primary), S30 protocol, 10x5
repA = eval_folds(grouped_folds(prefix, 10, 777000), ["BB", "STD-S", "PD-S"])
diffA = np.array(repA["PD-S"]) - np.array(repA["STD-S"])
print(f"EvalA grouped AUROC means: BB={np.mean(repA['BB']):.4f} STD-S={np.mean(repA['STD-S']):.4f} "
      f"PD-S={np.mean(repA['PD-S']):.4f} | PD-STD={summarise(diffA)}")

# Eval B: lesion-group sensitivity, 5x5
repB = eval_folds(grouped_folds(lesion_grp, 5, 888000), ["BB", "STD-S"])
print(f"EvalB lesion-grouped AUROC means: BB={np.mean(repB['BB']):.4f} STD-S={np.mean(repB['STD-S']):.4f}")

# Eval C: official test (393) — direct alignment verification first
off_splits = pd.read_csv(ROOT / "data/manifests/official_splits.csv")
off = np.load(ROOT / "data/features/official_test_164d66349b91_resnet50_lvl3_af9820c4.npz")
test_rows = off_splits[off_splits["official_split"] == "test"].reset_index(drop=True)
y_off, c_off = off["y"], off["c"]
align_y = bool(np.array_equal(test_rows["y"].to_numpy(), y_off))
# level mapping from pool (string->int), apply to official meta rows
pool_mg = splits.merge(meta[["case_num"] + CONCEPTS], on="case_num", how="left", validate="one_to_one")
lvl_map = {}
for c in CONCEPTS:
    lvl_map[c] = {raw: int(l) for raw, l in zip(pool_mg[c], pool_mg[f"{c}_lvl"])}
off_mg = test_rows.merge(meta[["case_num"] + CONCEPTS], on="case_num", how="left", validate="one_to_one")
C_off = np.column_stack([off_mg[c].map(lvl_map[c]).to_numpy() for c in CONCEPTS])
align_c = bool(np.array_equal(C_off, c_off))
print(f"EvalC alignment: y_match={align_y} c_match={align_c} (n_test_rows={len(test_rows)}, npz={len(y_off)})")

evalC = {"alignment_y_match": align_y, "alignment_concepts_match": align_c}
if align_y and align_c:
    X_off = off["X"].astype(float)
    sc = StandardScaler().fit(X)
    pca = PCA(128, svd_solver="randomized", random_state=0).fit(sc.transform(X))
    Z, Zoff = pca.transform(sc.transform(X)), pca.transform(sc.transform(X_off))
    w_full = prefix_weights(np.arange(len(y)))
    preds = {}
    bb = LogisticRegression(C=0.01, max_iter=1000).fit(Z, y)
    preds["BB"] = bb.predict_proba(Zoff)[:, 1]
    preds["STD-S"] = fit_cbm_soft(Z, C, y, Zoff)
    preds["PD-S"] = fit_cbm_soft(Z, C, y, Zoff, weights=w_full)
    rng = np.random.default_rng(0)
    def boot(p_hi, p_lo, B=2000):
        d = np.empty(B)
        for b in range(B):
            idx = rng.integers(0, len(y_off), len(y_off))
            if len(set(y_off[idx])) < 2:
                d[b] = np.nan; continue
            d[b] = roc_auc_score(y_off[idx], p_hi[idx]) - roc_auc_score(y_off[idx], p_lo[idx])
        return {"point": float(np.nanmean(d)), "ci95_low": float(np.nanpercentile(d, 2.5)),
                "ci95_high": float(np.nanpercentile(d, 97.5))}
    evalC["metrics"] = {c: {"auroc": float(roc_auc_score(y_off, p)),
                            "accuracy": float(accuracy_score(y_off, p >= 0.5)),
                            "logloss": float(log_loss(y_off, np.clip(p, 1e-9, 1 - 1e-9)))}
                        for c, p in preds.items()}
    evalC["PD_minus_STD_bootstrap"] = boot(preds["PD-S"], preds["STD-S"])
    evalC["STD_minus_BB_bootstrap"] = boot(preds["STD-S"], preds["BB"])
    print("EvalC metrics:", json.dumps(evalC["metrics"], indent=1))
    print("EvalC PD-STD:", evalC["PD_minus_STD_bootstrap"])

results = {"session": 34, "title": "PD-CBM prefix-debiased soft CBM + lesion grouping + official-test eval",
           "lesion_groups": {"n_groups": int(n_lesion_groups), "n_multi_case_groups": int((multi > 1).sum()),
                             "n_cases_in_multi_groups": int(multi[multi > 1].sum()),
                             "note": "filename-stem proxy (bis-stripped); NOT patient IDs (none exist in Derm7pt meta)"},
           "evalA_prefix_grouped": {"auroc_mean": {c: float(np.mean(v)) for c, v in repA.items()},
                                    "PD_minus_STD": summarise(diffA)},
           "evalB_lesion_grouped": {"auroc_mean": {c: float(np.mean(v)) for c, v in repB.items()},
                                    "n_repeats": 5},
           "evalC_official_test": evalC,
           "runtime_seconds": round(time.time() - t0, 1)}
(OUT / "results.json").write_text(json.dumps(results, indent=1))
pd.DataFrame([{"scheme": "prefix_grouped", "condition": c, "repeat": i, "auroc": a}
              for c, v in repA.items() for i, a in enumerate(v)] +
             [{"scheme": "lesion_grouped", "condition": c, "repeat": i, "auroc": a}
              for c, v in repB.items() for i, a in enumerate(v)]).to_csv(OUT / "per_repeat_metrics.csv", index=False)
print(f"done in {time.time()-t0:.1f}s -> {OUT}")
