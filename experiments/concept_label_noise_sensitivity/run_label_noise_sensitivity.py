"""Session 35 — annotation-noise value-of-information (motivates clinician adjudication).

Prespecified in research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md (Addendum 2).
Grouped 5-fold (seed 777000), ResNet-50, soft CBM3 (S30-v2 settings).
Corrupt TRAIN concept labels at {0,5,10,20}% (test clean); oracle arm corrupts TEST concepts.
"""
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CONCEPTS = ["pigment_network", "streaks", "pigmentation", "regression_structures",
            "dots_and_globules", "blue_whitish_veil", "vascular_structures"]
CBM3 = [0, 4, 5]
RATES = [0.0, 0.05, 0.10, 0.20]
t0 = time.time()

splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
r50 = np.load(ROOT / "data/features/pool_grouped_2f96901420cb_resnet50_lvl3_af9820c4.npz")
X, y = r50["X"].astype(float), splits["y"].to_numpy()
C = splits[[f"{c}_lvl" for c in CONCEPTS]].to_numpy()
groups = splits["derm"].str.split("/").str[0].str.upper().to_numpy()
folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=777000).split(np.zeros(len(y)), y, groups))

def corrupt(Cmat, rate, rng):
    out = Cmat.copy()
    if rate == 0:
        return out
    for ci in CBM3:
        levels = sorted(np.unique(C[:, ci]))
        mask = rng.random(len(out)) < rate
        for i in np.where(mask)[0]:
            others = [v for v in levels if v != out[i, ci]]
            out[i, ci] = rng.choice(others)
    return out

def aligned_proba(model, X_):
    p = model.predict_proba(X_); full = np.zeros((len(X_), 3))
    for j, cls in enumerate(model.classes_):
        full[:, int(cls)] = p[:, j]
    return full

rows = []
for rate in RATES:
    rng = np.random.default_rng(42)
    oof_cbm = np.full(len(y), np.nan); oof_or = np.full(len(y), np.nan)
    conc_acc_clean, conc_acc_noisy = [], []
    for tr, te in folds:
        sc = StandardScaler().fit(X[tr])
        pca = PCA(128, svd_solver="randomized", random_state=0).fit(sc.transform(X[tr]))
        Ztr, Zte = pca.transform(sc.transform(X[tr])), pca.transform(sc.transform(X[te]))
        Ctr_noisy = corrupt(C[tr], rate, rng)
        soft_tr, soft_te = [], []
        for ci in CBM3:
            h = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, Ctr_noisy[:, ci])
            soft_tr.append(aligned_proba(h, Ztr)); soft_te.append(aligned_proba(h, Zte))
            conc_acc_noisy.append(accuracy_score(C[te, ci], aligned_proba(h, Zte).argmax(1)))
        lh = LogisticRegression(C=1.0, max_iter=1000).fit(np.hstack(soft_tr), y[tr])
        oof_cbm[te] = lh.predict_proba(np.hstack(soft_te))[:, 1]
        # concept accuracy of clean-trained heads (reference, computed once per fold at rate applied? use noisy heads' clean-rate counterpart via same fold clean heads)
        # oracle: label head on clean train concepts, test on corrupted test concepts
        oh = LogisticRegression(C=1.0, max_iter=1000).fit(np.eye(3)[C[tr][:, CBM3]].reshape(len(tr), -1), y[tr])
        Cte_noisy = corrupt(C[te], rate, rng)
        oof_or[te] = oh.predict_proba(np.eye(3)[Cte_noisy[:, CBM3]].reshape(len(te), -1))[:, 1]
    rows.append({"noise_rate": rate,
                 "cbm3_soft_auroc_train_noisy": float(roc_auc_score(y, oof_cbm)),
                 "oracle3_auroc_test_noisy": float(roc_auc_score(y, oof_or)),
                 "concept_accuracy_noisy_trained": float(np.mean(conc_acc_noisy))})
    print(rows[-1])

df = pd.DataFrame(rows)
df.to_csv(OUT / "noise_sensitivity.csv", index=False)
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.plot(df.noise_rate * 100, df.cbm3_soft_auroc_train_noisy, "o-", label="Soft CBM3 (train concepts corrupted)")
ax.plot(df.noise_rate * 100, df.oracle3_auroc_test_noisy, "s-", label="Oracle3 (test concepts corrupted)")
ax.set_xlabel("concept-label noise rate (%)"); ax.set_ylabel("AUROC (grouped folds)")
ax.set_title("Session 35 — value of concept adjudication: AUROC vs annotation noise")
ax.grid(linestyle="--", alpha=0.4); ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "fig_noise_sensitivity.png", dpi=150)
res = {"session": 35, "title": "Annotation-noise value-of-information",
       "design": "grouped 5-fold seed777000, ResNet-50, soft CBM3; train-noise (CBM) and test-noise (oracle) arms",
       "rows": df.round(4).to_dict("records"), "runtime_seconds": round(time.time() - t0, 1)}
(OUT / "results.json").write_text(json.dumps(res, indent=1))
print(f"done -> {OUT}")
