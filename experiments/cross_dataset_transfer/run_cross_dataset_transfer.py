"""Session 31 — cross-dataset transfer Derm7pt <-> PH2 (preregistered; binary encoding, R50)."""
import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SHARED = ["pigment_network", "dots_and_globules", "streaks", "regression_structures", "blue_whitish_veil"]
C_BB, C_CONCEPT, C_LABEL = 0.01, 0.01, 1.0
WEIGHTS = {"pigment_network": 2, "blue_whitish_veil": 2, "dots_and_globules": 1,
           "streaks": 1, "regression_structures": 1}
t0 = time.time()

# ---- Derm7pt pool (binary concepts per Session-30 POSITIVE semantics, 5 shared) ----
POSITIVE = {"pigment_network": {"atypical"}, "streaks": {"irregular"},
            "regression_structures": {"blue areas", "white areas", "combinations"},
            "dots_and_globules": {"irregular"}, "blue_whitish_veil": {"present"}}
splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
meta = pd.read_csv(ROOT / "data/Derm7pt/release_v0/meta/meta.csv")
merged = splits.merge(meta[["case_num"] + list(POSITIVE)], on="case_num", how="left", validate="one_to_one")
derm_bin = np.column_stack([merged[c].isin(POSITIVE[c]).to_numpy().astype(int) for c in SHARED])
r50 = np.load(ROOT / "data/features/pool_grouped_2f96901420cb_resnet50_lvl3_af9820c4.npz")
X_derm, y_derm = r50["X"].astype(float), splits["y"].to_numpy()
assert np.array_equal(y_derm, r50["y"])

# ---- PH2: parse PH2_dataset.txt; labels from PH2_simple_dataset.csv ----
simple = pd.read_csv(ROOT / "data/PH2/mirror/PH2_simple_dataset.csv")
diag = dict(zip(simple["image_name"], simple["diagnosis"]))
rows = []
for line in (ROOT / "data/PH2/mirror/PH2_dataset.txt").read_text().splitlines():
    parts = [p.strip() for p in line.replace("||", "|").split("|")]
    if parts and parts[0] == "":
        parts = parts[1:]
    if parts and parts[-1] == "":
        parts = parts[:-1]
    if len(parts) < 9 or not parts[0].startswith("IMD"):
        continue
    # Name, HistDx, ClinDx, Asymmetry, PigmentNetwork, DotsGlobules, Streaks, Regression, BWV, Colors...
    rows.append({"name": parts[0], "pigment_network": parts[4], "dots_and_globules": parts[5],
                 "streaks": parts[6], "regression_structures": parts[7], "blue_whitish_veil": parts[8]})
ph2 = pd.DataFrame(rows)
assert len(ph2) == 200, len(ph2)
assert set(ph2["name"]) == set(simple["image_name"])
ph2["y"] = ph2["name"].map(lambda n: int("melanoma" in diag[n].lower()))
print("PH2 label counts (melanoma, total):", int(ph2["y"].sum()), len(ph2),
      "| diagnoses:", pd.Series(diag).value_counts().to_dict())
PH2_POS = {"pigment_network": {"AT"}, "dots_and_globules": {"AT"}, "streaks": {"P"},
           "regression_structures": {"P"}, "blue_whitish_veil": {"P"}}
ph2_bin = np.column_stack([ph2[c].isin(PH2_POS[c]).to_numpy().astype(int) for c in SHARED])
ph2_feats = np.load(ROOT / "data/features/derivatives/ph2_r50_200_2cc2fdc28eb2.npz")
X_ph2, y_ph2 = ph2_feats["X"].astype(float), ph2["y"].to_numpy()
assert X_ph2.shape[0] == 200

def transform_fit(Xtr):
    sc = StandardScaler().fit(Xtr)
    pca = PCA(128, svd_solver="randomized", random_state=0).fit(sc.transform(Xtr))
    return sc, pca

def transform(sc, pca, X):
    return pca.transform(sc.transform(X))

def fit_predict(Xtr, ytr, ctr, Xte, cte_true_for_oracle):
    sc, pca = transform_fit(Xtr)
    Ztr, Zte = transform(sc, pca, Xtr), transform(sc, pca, Xte)
    out = {}
    bb = LogisticRegression(C=C_BB, max_iter=1000).fit(Ztr, ytr)
    out["BB"] = bb.predict_proba(Zte)[:, 1]
    soft_tr, soft_te, hard_tr, hard_te = [], [], [], []
    for ci in range(5):
        h = LogisticRegression(C=C_CONCEPT, max_iter=1000).fit(Ztr, ctr[:, ci])
        ptr = h.predict_proba(Ztr)[:, 1:2]; pte = h.predict_proba(Zte)[:, 1:2]
        soft_tr.append(ptr); soft_te.append(pte)
        hard_tr.append((ptr >= 0.5).astype(float)); hard_te.append((pte >= 0.5).astype(float))
    for tag, Xtr_c, Xte_c in (("CBM5-S", np.hstack(soft_tr), np.hstack(soft_te)),
                              ("CBM5-L", np.hstack(hard_tr), np.hstack(hard_te))):
        lh = LogisticRegression(C=C_LABEL, max_iter=1000).fit(Xtr_c, ytr)
        out[tag] = lh.predict_proba(Xte_c)[:, 1]
    oh = LogisticRegression(C=C_LABEL, max_iter=1000).fit(ctr, ytr)
    out["OR5"] = oh.predict_proba(cte_true_for_oracle)[:, 1]
    w = np.array([WEIGHTS[c] for c in SHARED], dtype=float)
    out["RULE5"] = cte_true_for_oracle @ w / w.sum()
    return out

# ---- alignment gates: within-PH2 CV must replicate S29 levels ----
gate = {}
oof = {c: np.full(200, np.nan) for c in ["BB", "OR5"]}
for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(X_ph2, y_ph2):
    p = fit_predict(X_ph2[tr], y_ph2[tr], ph2_bin[tr], X_ph2[te], ph2_bin[te])
    oof["BB"][te] = p["BB"]; oof["OR5"][te] = p["OR5"]
gate = {"within_PH2_BB_auroc": float(roc_auc_score(y_ph2, oof["BB"])),
        "within_PH2_OR5_auroc": float(roc_auc_score(y_ph2, oof["OR5"])),
        "thresholds": {"BB": 0.90, "OR5": 0.88}}
print("GATE:", gate)
if gate["within_PH2_BB_auroc"] < 0.90 or gate["within_PH2_OR5_auroc"] < 0.88:
    (OUT / "results.json").write_text(json.dumps(
        {"session": 31, "gate_FAILED_alignment_suspect_ABORTED": True, "gate": gate}, indent=1))
    print("ABORT: alignment gate failed — no transfer results computed.")
    sys.exit(2)

def calib_slope(p, yv):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    logit = np.log(p / (1 - p)).reshape(-1, 1)
    m = LogisticRegression(C=1e6, max_iter=1000).fit(logit, yv)
    return float(m.coef_[0][0])

def evaluate(direction, Xtr, ytr, ctr, Xte, yte, cte):
    preds = fit_predict(Xtr, ytr, ctr, Xte, cte)
    rows = []
    for cond, p in preds.items():
        pc = np.clip(p, 1e-9, 1 - 1e-9) if cond != "RULE5" else np.clip(p / max(p.max(), 1e-9), 1e-9, 1 - 1e-9)
        rows.append({"direction": direction, "condition": cond,
                     "auroc": float(roc_auc_score(yte, p)),
                     "accuracy_at_half_of_score": float(accuracy_score(yte, (p >= (3/11 if cond == "RULE5" else 0.5)))),
                     "logloss": float(log_loss(yte, pc)) if cond != "RULE5" else None,
                     "calib_slope": calib_slope(pc, yte) if cond != "RULE5" else None})
    return preds, rows

preds_a, rows_a = evaluate("Derm7pt->PH2", X_derm, y_derm, derm_bin, X_ph2, y_ph2, ph2_bin)
preds_b, rows_b = evaluate("PH2->Derm7pt", X_ph2, y_ph2, ph2_bin, X_derm, y_derm, derm_bin)
metrics = pd.DataFrame(rows_a + rows_b)
metrics.to_csv(OUT / "condition_metrics.csv", index=False)

rng = np.random.default_rng(0)
def boot_diff(p_hi, p_lo, yv, B=2000):
    d = np.empty(B)
    for b in range(B):
        idx = rng.integers(0, len(yv), len(yv))
        if len(set(yv[idx])) < 2:
            d[b] = np.nan; continue
        d[b] = roc_auc_score(yv[idx], p_hi[idx]) - roc_auc_score(yv[idx], p_lo[idx])
    return {"point": float(np.nanmean(d)), "ci95_low": float(np.nanpercentile(d, 2.5)),
            "ci95_high": float(np.nanpercentile(d, 97.5))}

contrasts = {}
for direction, preds, yv in (("Derm7pt->PH2", preds_a, y_ph2), ("PH2->Derm7pt", preds_b, y_derm)):
    for cond in ("CBM5-L", "CBM5-S"):
        contrasts[f"{direction} {cond} minus BB"] = boot_diff(preds[cond], preds["BB"], yv)

results = {"session": 31, "title": "Cross-dataset transfer Derm7pt <-> PH2 (binary encoding, ResNet-50)",
           "gate": gate, "gate_passed": True,
           "n_derm_pool": int(len(y_derm)), "n_ph2": int(len(y_ph2)), "n_ph2_melanoma": int(y_ph2.sum()),
           "metrics": metrics.round(4).to_dict("records"), "contrasts_case_bootstrap": contrasts,
           "runtime_seconds": round(time.time() - t0, 1)}
(OUT / "results.json").write_text(json.dumps(results, indent=1))
print(metrics.round(4).to_string(index=False))
print(json.dumps(contrasts, indent=1))

fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, direction in zip(axes, ("Derm7pt->PH2", "PH2->Derm7pt")):
    sub = metrics[metrics.direction == direction]
    ax.bar(sub["condition"], sub["auroc"], color="#3a6ea5", edgecolor="white")
    for x_, v in zip(sub["condition"], sub["auroc"]):
        ax.text(x_, v + 0.012, f"{v:.3f}", ha="center", fontsize=9)
    ax.set_title(direction); ax.set_ylim(0.5, 1.05); ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
axes[0].set_ylabel("AUROC on target cohort")
fig.suptitle("Session 31 — cross-dataset transfer (binary concepts, ResNet-50)")
fig.tight_layout(); fig.savefig(OUT / "fig_cross_dataset_transfer.png", dpi=150)
print(f"done in {time.time()-t0:.1f}s -> {OUT}")
