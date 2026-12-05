"""Session 36b — licence-clean CLIP encoder evaluation (grouped CV + Derm7pt->PH2 transfer).

Comparator references (Session 30 v2 grouped, 10x5): R50 BB 0.7673 / CBM3-S 0.7630;
DermLIP BB 0.8752 / CBM3-S 0.8821. Transfer refs (Session 31, R50): BB 0.8081 / CBM5-S 0.8100.
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CONCEPTS = ["pigment_network", "streaks", "pigmentation", "regression_structures",
            "dots_and_globules", "blue_whitish_veil", "vascular_structures"]
CBM3 = [0, 4, 5]
SHARED = ["pigment_network", "dots_and_globules", "streaks", "regression_structures", "blue_whitish_veil"]
t0 = time.time()

splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
clip = np.load(OUT / "clip_pool534.npz")
X, y = clip["X"].astype(float), splits["y"].to_numpy()
C = splits[[f"{c}_lvl" for c in CONCEPTS]].to_numpy()
groups = splits["derm"].str.split("/").str[0].str.upper().to_numpy()
assert np.array_equal(y, clip["y"])

def aligned_proba(m, X_):
    p = m.predict_proba(X_); full = np.zeros((len(X_), 3))
    for j, cls in enumerate(m.classes_):
        full[:, int(cls)] = p[:, j]
    return full

def fit_eval(Ztr, Ctr, ytr, Zte, idxs, hard=False):
    soft_tr, soft_te = [], []
    for ci in idxs:
        h = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, Ctr[:, ci])
        ptr, pte = aligned_proba(h, Ztr), aligned_proba(h, Zte)
        if hard:
            ptr = np.eye(3)[ptr.argmax(1)]; pte = np.eye(3)[pte.argmax(1)]
        soft_tr.append(ptr); soft_te.append(pte)
    lh = LogisticRegression(C=1.0, max_iter=1000).fit(np.hstack(soft_tr), ytr)
    return lh.predict_proba(np.hstack(soft_te))[:, 1]

# grouped CV 10x5 (S30 protocol)
reps = {c: [] for c in ["BB", "CBM3-S", "CBM3-L"]}
for r in range(10):
    folds = StratifiedGroupKFold(5, shuffle=True, random_state=777000 + r).split(np.zeros(len(y)), y, groups)
    oof = {c: np.full(len(y), np.nan) for c in reps}
    for tr, te in folds:
        sc = StandardScaler().fit(X[tr])
        pca = PCA(128, svd_solver="randomized", random_state=r).fit(sc.transform(X[tr]))
        Ztr, Zte = pca.transform(sc.transform(X[tr])), pca.transform(sc.transform(X[te]))
        bb = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, y[tr])
        oof["BB"][te] = bb.predict_proba(Zte)[:, 1]
        oof["CBM3-S"][te] = fit_eval(Ztr, C[tr], y[tr], Zte, CBM3, hard=False)
        oof["CBM3-L"][te] = fit_eval(Ztr, C[tr], y[tr], Zte, CBM3, hard=True)
    for c in reps:
        reps[c].append(float(roc_auc_score(y, oof[c])))
    print(f"repeat {r}: " + " ".join(f"{c}={reps[c][-1]:.4f}" for c in reps), flush=True)

grouped = {c: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1))} for c, v in reps.items()}
refs_grouped = {"r50": {"BB": 0.7673, "CBM3-S": 0.7630}, "dermlip": {"BB": 0.8752, "CBM3-S": 0.8821}}
print("grouped CLIP:", grouped); print("refs:", refs_grouped)

# cross-dataset Derm7pt -> PH2 (binary, 5 shared concepts, S31 protocol)
POSITIVE = {"pigment_network": {"atypical"}, "streaks": {"irregular"},
            "regression_structures": {"blue areas", "white areas", "combinations"},
            "dots_and_globules": {"irregular"}, "blue_whitish_veil": {"present"}}
meta = pd.read_csv(ROOT / "data/Derm7pt/release_v0/meta/meta.csv")
mg = splits.merge(meta[["case_num"] + list(POSITIVE)], on="case_num", how="left", validate="one_to_one")
derm_bin = np.column_stack([mg[c].isin(POSITIVE[c]).to_numpy().astype(int) for c in SHARED])
simple = pd.read_csv(ROOT / "data/PH2/mirror/PH2_simple_dataset.csv")
diag = dict(zip(simple["image_name"], simple["diagnosis"]))
rows = []
for line in (ROOT / "data/PH2/mirror/PH2_dataset.txt").read_text().splitlines():
    parts = [p.strip() for p in line.replace("||", "|").split("|")]
    if parts and parts[0] == "":
        parts = parts[1:]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    if len(parts) >= 9 and parts[0].startswith("IMD"):
        rows.append({"name": parts[0], "pigment_network": parts[4], "dots_and_globules": parts[5],
                     "streaks": parts[6], "regression_structures": parts[7], "blue_whitish_veil": parts[8]})
ph2 = pd.DataFrame(rows)
ph2["y"] = ph2["name"].map(lambda n: int("melanoma" in diag[n].lower()))
PH2_POS = {"pigment_network": {"AT"}, "dots_and_globules": {"AT"}, "streaks": {"P"},
           "regression_structures": {"P"}, "blue_whitish_veil": {"P"}}
ph2_bin = np.column_stack([ph2[c].isin(PH2_POS[c]).to_numpy().astype(int) for c in SHARED])
clip_ph2 = np.load(OUT / "clip_ph2_200.npz")
assert list(clip_ph2["names"]) == list(ph2["name"]), "PH2 order mismatch"
X_ph2, y_ph2 = clip_ph2["X"].astype(float), ph2["y"].to_numpy()

sc = StandardScaler().fit(X)
pca = PCA(128, svd_solver="randomized", random_state=0).fit(sc.transform(X))
Z, Zph2 = pca.transform(sc.transform(X)), pca.transform(sc.transform(X_ph2))
# binary concept heads: reuse 3-slot alignment helper via binary logistic
def fit_binary_cbm(Ztr, Ctr, ytr, Zte, hard=False):
    s_tr, s_te = [], []
    for ci in range(Ctr.shape[1]):
        h = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, Ctr[:, ci])
        ptr = h.predict_proba(Ztr)[:, 1:2]; pte = h.predict_proba(Zte)[:, 1:2]
        if hard:
            ptr = (ptr >= 0.5).astype(float); pte = (pte >= 0.5).astype(float)
        s_tr.append(ptr); s_te.append(pte)
    lh = LogisticRegression(C=1.0, max_iter=1000).fit(np.hstack(s_tr), ytr)
    return lh.predict_proba(np.hstack(s_te))[:, 1]

bb = LogisticRegression(C=0.01, max_iter=1000).fit(Z, y)
transfer = {"BB": float(roc_auc_score(y_ph2, bb.predict_proba(Zph2)[:, 1])),
            "CBM5-S": float(roc_auc_score(y_ph2, fit_binary_cbm(Z, derm_bin, y, Zph2, hard=False))),
            "CBM5-L": float(roc_auc_score(y_ph2, fit_binary_cbm(Z, derm_bin, y, Zph2, hard=True)))}
print("transfer Derm->PH2 CLIP:", transfer, "| S31 R50 refs: BB 0.8081 CBM5-S 0.8100 CBM5-L 0.7389")

res = {"session": 36, "title": "Licence-clean CLIP ViT-B/16 encoder substitution evaluation",
       "encoder": "open_clip ViT-B-16 pretrained=openai force_quick_gelu=True (open_clip 4.2.2, torch 2.15.0+cpu)",
       "grouped_cv_10x5": grouped, "refs_grouped_s30v2": refs_grouped,
       "transfer_derm_to_ph2": transfer, "refs_transfer_s31_r50": {"BB": 0.8081, "CBM5-S": 0.8100, "CBM5-L": 0.7389},
       "runtime_seconds": round(time.time() - t0, 1)}
(OUT / "results.json").write_text(json.dumps(res, indent=1))
print(f"done -> {OUT}")
