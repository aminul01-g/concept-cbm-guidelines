"""Session 33 — agent identifiability: guideline-conditioned (G) vs unconstrained (U) bank authoring.

Preregistered in research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md (Session 33 addendum).
Ollama qwen2.5:3b, temperature 0.7, per-draw seed. Every call logged; abort-don't-fallback.
Downstream: grouped-CV (777000, 5-fold) CBM-L binary encoding, ResNet-50 pool features.
"""
import hashlib
import json
import re
import time
import urllib.request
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
OUT.mkdir(parents=True, exist_ok=True)
MODEL = "qwen2.5:3b"  # exact ollama tag, verified present (the earlier "local/qwen2.5:3b" name was the fallback cause)
TEMP, N_DRAWS, DEADLINE_S = 0.7, 10, 45 * 60

ANNOTATED = ["pigment_network", "streaks", "pigmentation", "regression_structures",
             "dots_and_globules", "blue_whitish_veil", "vascular_structures"]
DISTRACTORS = ["asymmetry", "border_irregularity", "colour_variegation", "diameter",
               "elevation", "ulceration"]
CANDIDATES = ANNOTATED + DISTRACTORS
CRITERION = {"pigment_network": "atypical_pigment_network", "streaks": "irregular_streaks",
             "pigmentation": "irregular_pigmentation", "regression_structures": "regression_structures",
             "dots_and_globules": "irregular_dots_and_globules", "blue_whitish_veil": "blue_whitish_veil",
             "vascular_structures": "atypical_vascular_pattern"}
GUIDELINE = (
    "Clinical guideline — the seven-point checklist for dermoscopic melanoma diagnosis. "
    "Major criteria (score 2 each): atypical pigment network; blue-whitish veil; atypical vascular pattern. "
    "Minor criteria (score 1 each): irregular streaks; irregular dots and globules; irregular pigmentation; "
    "regression structures. A total score of 3 or more indicates melanoma. "
    "Prefer concepts that map onto these criteria, especially the major (score-2) criteria."
)
TASK = (
    "You are curating the concept bank for a concept bottleneck model that classifies dermoscopic "
    "skin lesion images as melanoma vs benign. Candidate concepts (use these exact names): "
    + ", ".join(CANDIDATES) + ". "
    "Select a bank of 3 to 7 concepts from the candidates, ranked by importance for the task. "
    'Reply with JSON only, of the form: {"bank": [{"concept": "<exact name>", "rank": 1, "reason": "<one short line>"}, ...]}'
)

def call_agent(arm, draw, seed):
    prompt = (GUIDELINE + "\n\n" + TASK) if arm == "G" else TASK
    payload = {"model": MODEL, "prompt": prompt, "stream": False,
               "options": {"temperature": TEMP, "seed": seed}}
    t = time.time()
    rec = {"arm": arm, "draw": draw, "seed": seed, "model": MODEL, "temperature": TEMP,
           "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "error": None}
    try:
        req = urllib.request.Request("http://localhost:11434/api/generate",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            resp = json.load(r)
        raw = resp.get("response", "")
        rec["raw_response"] = raw
        rec["runtime_s"] = round(time.time() - t, 1)
        m = re.search(r"\{.*\}", raw, re.S)
        parsed = json.loads(m.group(0)) if m else None
        bank = []
        if parsed and isinstance(parsed.get("bank"), list):
            for item in parsed["bank"]:
                name = item.get("concept") if isinstance(item, dict) else str(item)
                if name in CANDIDATES and name not in bank:
                    bank.append(name)
        rec["parsed_bank"] = bank
        rec["valid"] = bool(3 <= len(bank) <= 7)
        if not rec["valid"]:
            rec["error"] = f"parsed bank size {len(bank)} outside 3..7 or unparseable"
    except Exception as e:  # noqa: BLE001 - logged, counted toward abort rule
        rec["error"] = f"{type(e).__name__}: {e}"
        rec["valid"] = False
        rec["runtime_s"] = round(time.time() - t, 1)
    return rec

t0 = time.time()
records = []
for arm in ("G", "U"):
    for draw in range(N_DRAWS):
        if time.time() - t0 > DEADLINE_S:
            records.append({"arm": arm, "draw": draw, "error": "deadline exceeded", "valid": False})
            print(f"{arm}{draw}: DEADLINE", flush=True)
            continue
        rec = call_agent(arm, draw, 1000 + draw)
        records.append(rec)
        print(f"{arm}{draw}: valid={rec.get('valid')} bank={rec.get('parsed_bank')} "
              f"({rec.get('runtime_s')}s) {rec.get('error') or ''}", flush=True)

(OUT / "calls.jsonl").write_text("\n".join(json.dumps(r) for r in records))
n_err = sum(1 for r in records if not r.get("valid"))
aborted = DEADLINE_S < (time.time() - t0) or n_err > 0.2 * len(records)
print(f"errors: {n_err}/{len(records)} aborted={aborted}")

# ---- downstream grouped-CV evaluation of matched annotated subsets (ResNet-50, binary, CBM-L) ----
POSITIVE = {"pigment_network": {"atypical"}, "streaks": {"irregular"},
            "pigmentation": {"diffuse irregular", "localized irregular"},
            "regression_structures": {"blue areas", "white areas", "combinations"},
            "dots_and_globules": {"irregular"}, "blue_whitish_veil": {"present"},
            "vascular_structures": {"dotted", "linear irregular"}}
splits = pd.read_csv(ROOT / "data/manifests/primary_splits.csv")
meta = pd.read_csv(ROOT / "data/Derm7pt/release_v0/meta/meta.csv")
mg = splits.merge(meta[["case_num"] + ANNOTATED], on="case_num", how="left", validate="one_to_one")
y = splits["y"].to_numpy()
groups = splits["derm"].str.split("/").str[0].str.upper().to_numpy()
cbin = {c: mg[c].isin(POSITIVE[c]).to_numpy().astype(int) for c in ANNOTATED}
X = np.load(ROOT / "data/features/pool_grouped_2f96901420cb_resnet50_lvl3_af9820c4.npz")["X"].astype(float)
folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=777000).split(np.zeros(len(y)), y, groups))

def downstream_auroc(concepts):
    if not concepts:
        return None
    cols = [ANNOTATED.index(c) for c in concepts]
    C = np.column_stack([cbin[c] for c in concepts])
    oof = np.full(len(y), np.nan)
    for tr, te in folds:
        sc = StandardScaler().fit(X[tr])
        pca = PCA(128, svd_solver="randomized", random_state=0).fit(sc.transform(X[tr]))
        Ztr, Zte = pca.transform(sc.transform(X[tr])), pca.transform(sc.transform(X[te]))
        hard_tr, hard_te = [], []
        for ci in cols:
            h = LogisticRegression(C=0.01, max_iter=1000).fit(Ztr, C[tr][:, concepts.index(ANNOTATED[ci])])
            hard_tr.append((h.predict_proba(Ztr)[:, 1:2] >= 0.5).astype(float))
            hard_te.append((h.predict_proba(Zte)[:, 1:2] >= 0.5).astype(float))
        lh = LogisticRegression(C=1.0, max_iter=1000).fit(np.hstack(hard_tr), y[tr])
        oof[te] = lh.predict_proba(np.hstack(hard_te))[:, 1]
    return float(roc_auc_score(y, oof))

def jaccard_dist(a, b):
    A, B = set(a), set(b)
    return 1 - len(A & B) / len(A | B) if (A | B) else 0.0

pairs, n_diverged = [], 0
by = {(r["arm"], r["draw"]): r for r in records}
for draw in range(N_DRAWS):
    g, u = by.get(("G", draw), {}), by.get(("U", draw), {})
    if not (g.get("valid") and u.get("valid")):
        pairs.append({"draw": draw, "valid_pair": False})
        continue
    jd = jaccard_dist(g["parsed_bank"], u["parsed_bank"])
    n_diverged += int(jd > 0)
    row = {"draw": draw, "valid_pair": True, "jaccard_distance": jd,
           "G_bank": g["parsed_bank"], "U_bank": u["parsed_bank"],
           "G_annotated_cov": len(set(g["parsed_bank"]) & set(ANNOTATED)) / 7,
           "U_annotated_cov": len(set(u["parsed_bank"]) & set(ANNOTATED)) / 7,
           "G_criteria_cov": len({CRITERION[c] for c in g["parsed_bank"] if c in CRITERION}) / 7,
           "U_criteria_cov": len({CRITERION[c] for c in u["parsed_bank"] if c in CRITERION}) / 7}
    for arm, rec in (("G", g), ("U", u)):
        matched = [c for c in rec["parsed_bank"] if c in ANNOTATED]
        row[f"{arm}_matched"] = matched
        row[f"{arm}_downstream_auroc"] = downstream_auroc(matched) if matched else None
    pairs.append(row)
    print(f"pair {draw}: J={jd:.2f} G_auroc={row['G_downstream_auroc']} U_auroc={row['U_downstream_auroc']}", flush=True)

diffs = [r["G_downstream_auroc"] - r["U_downstream_auroc"] for r in pairs
         if r.get("valid_pair") and r.get("G_downstream_auroc") is not None and r.get("U_downstream_auroc") is not None]
from scipy.stats import t as tdist
summary = {"mean_diff_G_minus_U": float(np.mean(diffs)) if diffs else None, "n_pairs": len(diffs)}
if len(diffs) >= 2:
    d = np.array(diffs); se = d.std(ddof=1) / np.sqrt(len(d))
    summary["ci95"] = [float(d.mean() - tdist.ppf(0.975, len(d) - 1) * se),
                       float(d.mean() + tdist.ppf(0.975, len(d) - 1) * se)]

results = {"session": 33, "title": "Agent identifiability: guideline (G) vs unconstrained (U) bank authoring",
           "model": MODEL, "temperature": TEMP, "n_draws_per_arm": N_DRAWS,
           "n_errors": n_err, "aborted_per_prereg_rule": bool(aborted),
           "n_diverged_pairs": n_diverged,
           "identifiability_decision_rule": "H2 testable only if >=7/10 pairs diverge (Jaccard>0)",
           "H2_testable": bool(n_diverged >= 7),
           "downstream_G_minus_U": summary, "pairs": pairs,
           "runtime_seconds": round(time.time() - t0, 1)}
(OUT / "results.json").write_text(json.dumps(results, indent=1))
print(json.dumps({k: results[k] for k in ("n_errors", "aborted_per_prereg_rule", "n_diverged_pairs",
                                          "H2_testable", "downstream_G_minus_U", "runtime_seconds")}, indent=1))
