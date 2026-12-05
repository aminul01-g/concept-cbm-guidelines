"""Session 34 Eval-C2 — official-test evaluation (amended after alignment investigation).

Deviation from preregistered Eval-C (documented in results.json): the feature file was
extracted after PD-06 non-dermoscopic exclusions, so manifest test rows are filtered by
excluded_non_dermoscopic_cases.csv (case_num 827, 834) before alignment. Post-filter
alignment is exact (y and concept levels), which is the gate.
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score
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
C = splits[[f"{c}_lvl" for c in CONCEPTS]].to_numpy()
prefix = splits["derm"].str.split("/").str[0].str.upper().to_numpy()

def lesion_stem(p):
    s = Path(p).stem.lower()
    return (s[:-3] if s.endswith("bis") else s).upper()

# official test alignment (PD-06 filtered)
off_splits = pd.read_csv(ROOT / "data/manifests/official_splits.csv")
excluded = pd.read_csv(ROOT / "data/manifests/excluded_non_dermoscopic_cases.csv")
test_rows = off_splits[(off_splits["official_split"] == "test") &
                       (~off_splits["case_num"].isin(excluded["case_num"]))].reset_index(drop=True)
off = np.load(ROOT / "data/features/official_test_164d66349b91_resnet50_lvl3_af9820c4.npz")
y_off, c_off, X_off = off["y"], off["c"], off["X"].astype(float)
pool_mg = splits.merge(meta[["case_num"] + CONCEPTS], on="case_num", how="left", validate="one_to_one")
lvl_map = {c: {raw: int(l) for raw, l in zip(pool_mg[c], pool_mg[f"{c}_lvl"])} for c in CONCEPTS}
lvl_map["pigmentation"]["localized regular"] = 1  # Kawahara Table I: regular grouping (level 1); unseen in pool, verified vs npz values
off_mg = test_rows.merge(meta[["case_num"] + CONCEPTS], on="case_num", how="left", validate="one_to_one")
C_off = np.column_stack([off_mg[c].map(lvl_map[c]).to_numpy() for c in CONCEPTS])
align_y = bool(np.array_equal(test_rows["y"].to_numpy(), y_off))
align_c = bool(np.array_equal(C_off, c_off))
pool_stems = {lesion_stem(p) for p in splits["derm"]}
off_stems = {lesion_stem(p) for p in test_rows["derm"]}
overlap = pool_stems & off_stems
print(f"alignment after PD-06 filter: y={align_y} c={align_c} n={len(test_rows)} | "
      f"pool<->official lesion-stem overlap: {len(overlap)} stems {sorted(overlap)[:10]}")
assert align_y and align_c, "alignment still failing — aborting Eval-C2"

def prefix_weights(idx):
    ytr, gtr = y[idx], prefix[idx]
    p_y = ytr.mean(); w = np.empty(len(idx))
    for g in np.unique(gtr):
        m = gtr == g
        p_gy = (ytr[m].sum() + 1) / (m.sum() + 2)
        w[m & (ytr == 1)] = p_y / p_gy
        w[m & (ytr == 0)] = (1 - p_y) / (1 - p_gy)
    return np.clip(w, 0.25, 4.0)

def aligned_proba(model, X_):
    p = model.predict_proba(X_); full = np.zeros((len(X_), 3))
    for j, cls in enumerate(model.classes_):
        full[:, int(cls)] = p[:, j]
    return full

def fit_cbm_soft(Ztr, ctr, ytr, Zte, weights=None):
    s_tr, s_te = [], []
    for ci in CBM3:
        h = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, ctr[:, ci], sample_weight=weights)
        s_tr.append(aligned_proba(h, Ztr)); s_te.append(aligned_proba(h, Zte))
    lh = LogisticRegression(C=1.0, max_iter=1000).fit(np.hstack(s_tr), ytr)
    return lh.predict_proba(np.hstack(s_te))[:, 1]

sc = StandardScaler().fit(X)
pca = PCA(128, svd_solver="randomized", random_state=0).fit(sc.transform(X))
Z, Zoff = pca.transform(sc.transform(X)), pca.transform(sc.transform(X_off))
preds = {}
bb = LogisticRegression(C=0.01, max_iter=1000).fit(Z, y)
preds["BB"] = bb.predict_proba(Zoff)[:, 1]
preds["STD-S"] = fit_cbm_soft(Z, C, y, Zoff)
preds["PD-S"] = fit_cbm_soft(Z, C, y, Zoff, weights=prefix_weights(np.arange(len(y))))
# oracle on official true concepts (train label head on pool true concepts)
oh = LogisticRegression(C=1.0, max_iter=1000).fit(np.eye(3)[C].reshape(len(C), -1), y)
preds["OR7"] = oh.predict_proba(np.eye(3)[c_off].reshape(len(c_off), -1))[:, 1]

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

metrics = {c: {"auroc": float(roc_auc_score(y_off, p)),
               "accuracy": float(accuracy_score(y_off, p >= 0.5)),
               "logloss": float(log_loss(y_off, np.clip(p, 1e-9, 1 - 1e-9)))} for c, p in preds.items()}
print(json.dumps(metrics, indent=1))
res = {"session": 34, "eval": "C2_official_test_amended",
       "deviation": "PD-06-filtered manifest rows (case_num 827/834 excluded) to match feature extraction; post-filter y/c alignment exact",
       "alignment": {"y_match": align_y, "concepts_match": align_c, "n_test": int(len(test_rows)),
                     "n_pool_official_lesion_stem_overlap": int(len(overlap)),
                     "overlap_stems_sample": sorted(overlap)[:20]},
       "metrics": metrics,
       "PD_minus_STD_bootstrap": boot(preds["PD-S"], preds["STD-S"]),
       "STD_minus_BB_bootstrap": boot(preds["STD-S"], preds["BB"]),
       "runtime_seconds": round(time.time() - t0, 1)}
(OUT / "results_evalc2.json").write_text(json.dumps(res, indent=1))
print("PD-STD:", res["PD_minus_STD_bootstrap"]); print("STD-BB:", res["STD_minus_BB_bootstrap"])
