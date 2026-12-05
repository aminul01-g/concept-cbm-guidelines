"""Session 29 — external consistency check of the decomposition on PH².

Protocol: ``research_audit/PROTOCOL_ADDENDUM_S29.md`` (frozen before execution; its sha256 is
recorded in the artifact).

PH² is the only public dermoscopic cohort other than Derm7pt that carries clinician annotations for
dermoscopic criteria. It annotates five of this project's seven concepts, in the vocabulary
A/T/AT/P. This script runs the Session-24 pipeline unchanged on it — same frozen ResNet-50 features,
same projection, same splitter seed, same nested selection — and reports the mediation and rule-head
contrasts with the explicit statement that 40 positive cases cannot test equivalence.

It also applies the Session-27 rough-set census to PH²'s five-concept encoding.

Usage
-----
    .venv/bin/python scripts/session29_external_replication.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.decomposition import PCA
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.preprocessing import StandardScaler
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


s24 = _load("session24_powered_eval", "session24_powered_eval.py")
s27 = _load("session27_consistency_bound", "session27_consistency_bound.py")
from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import features as featmod  # noqa: E402

DATA = ROOT / "data" / "PH2"
MIRROR = DATA / "mirror"
PROTOCOL = ROOT / "research_audit" / "PROTOCOL_ADDENDUM_S29.md"
OUT = ROOT / "reports" / "session29_external_replication"
DERIVATIVES = ROOT / "data" / "features" / "derivatives"

#: PH²'s five annotated criteria, mapped to this project's concept ids (protocol S29-H2).
PH2_CONCEPTS = ["pigment_network", "dots_and_globules", "streaks",
                "regression_structures", "blue_whitish_veil"]
#: A absent, T typical, P present-but-not-atypical, AT atypical (protocol S29-H2).
CODE_TO_LEVEL = {"A": 0, "T": 1, "P": 1, "AT": 2}
#: Declared sensitivity: PH²'s streaks column is binary, so the published threshold (2) can never be
#: reached. The primary head keeps it; the sensitivity head lowers it to 1. Both are reported.
THRESHOLDS_SENS = dict(s24.RULE_THRESHOLD, streaks=1)


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


# --------------------------------------------------------------------------- provenance


def load_metadata() -> pd.DataFrame:
    """Parse the official PH² Browser metadata export (``|| Name || ... ||`` table)."""
    lines = (MIRROR / "PH2_dataset.txt").read_text(errors="replace").splitlines()
    rows = []
    for line in lines[1:]:
        cells = [cell.strip() for cell in line.split("|")]
        if len(cells) < 15 or not cells[2]:
            continue
        rows.append(dict(name=cells[2], clinical=cells[6], pigment_network=cells[9],
                         dots_and_globules=cells[10], streaks=cells[11],
                         regression_structures=cells[12], blue_whitish_veil=cells[13]))
    frame = pd.DataFrame(rows)
    diagnosis = pd.read_csv(MIRROR / "PH2_simple_dataset.csv")
    frame = frame.merge(diagnosis.rename(columns={"image_name": "name", "diagnosis": "diagnosis"}),
                        on="name", how="inner")
    frame["y"] = (frame["diagnosis"].str.lower() == "melanoma").astype(int)
    for concept in PH2_CONCEPTS:
        frame[concept + "_lvl"] = frame[concept].map(CODE_TO_LEVEL).astype(int)
    return frame


def provenance_gate(frame: pd.DataFrame) -> dict:
    images = sorted(p.name for p in (MIRROR / "images").glob("*.jpg"))
    observed = set().union(*[set(frame[c].unique()) for c in PH2_CONCEPTS])
    counts = frame["diagnosis"].value_counts().to_dict()
    checks = dict(
        n_rows=int(len(frame)),
        n_images=len(images),
        names_match=set(frame["name"]) == {Path(p).stem for p in images},
        diagnosis_counts=counts,
        diagnosis_matches_published=(counts.get("Common Nevus") == 80
                                     and counts.get("Atypical Nevus") == 80
                                     and counts.get("Melanoma") == 40),
        codes_are_subset=observed <= set(CODE_TO_LEVEL),
        observed_codes=sorted(observed),
    )
    checks["pass"] = bool(checks["n_rows"] == 200 and checks["n_images"] == 200
                          and checks["names_match"] and checks["diagnosis_matches_published"]
                          and checks["codes_are_subset"])
    checks["files"] = {name: s24.sha256_file(MIRROR / name)
                       for name in ("PH2_dataset.txt", "PH2_simple_dataset.csv")}
    checks["image_digest"] = s27.sha256_file(sorted((MIRROR / "images").glob("*.jpg"))[0])[:16]
    checks["source"] = "github.com/vikaschouhan/PH2-dataset (JPEG re-encode of the official release)"
    return checks


# --------------------------------------------------------------------------- features


def ph2_features(frame: pd.DataFrame) -> np.ndarray:
    """Frozen ResNet-50 features, same transform as the Derm7pt caches (cached, never committed)."""
    DERIVATIVES.mkdir(parents=True, exist_ok=True)
    digest = s24.sha256_file(MIRROR / "PH2_dataset.txt")[:12]
    target = DERIVATIVES / f"ph2_r50_200_{digest}.npz"
    if target.is_file():
        with np.load(target) as handle:
            return handle["X"]

    import torchvision.models as tvm
    import torch.nn as nn

    model = tvm.resnet50(weights=tvm.ResNet50_Weights.IMAGENET1K_V1)
    model.fc = nn.Identity()
    model.eval()
    rows = []
    with torch.no_grad():
        for start in range(0, len(frame), 16):
            batch = frame["name"].iloc[start:start + 16]
            tensors = torch.stack([featmod.TRANSFORM(
                Image.open(MIRROR / "images" / f"{name}.jpg").convert("RGB")) for name in batch])
            rows.append(model(tensors).numpy())
            if start % 64 == 0:
                log(f"features {start}/{len(frame)}")
    array = np.concatenate(rows)
    np.savez_compressed(target, X=array, encoder="torchvision resnet50 IMAGENET1K_V1",
                        source="PH2 mirror", licence="research use (PH2 terms)")
    return array


# --------------------------------------------------------------------------- analysis helpers


def auroc_ci(proba: np.ndarray, y: np.ndarray, n_boot: int = 2000, seed: int = 0) -> dict:
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(n_boot):
        index = rng.integers(0, len(y), len(y))
        if y[index].min() == y[index].max():
            continue
        draws.append(roc_auc_score(y[index], proba[index]))
    draws = np.asarray(draws)
    return dict(point=float(roc_auc_score(y, proba)),
                low=float(np.percentile(draws, 2.5)), high=float(np.percentile(draws, 97.5)),
                se=float(draws.std(ddof=1)))


def contrast(proba_a: np.ndarray, proba_b: np.ndarray, y: np.ndarray) -> dict:
    record = s24_bootstrap(proba_a, proba_b, y)
    sigma = record["sd"] * np.sqrt(len(y))
    record["power"] = dict(
        detectable_at_80pct_power=float((1.959964 + 0.841621) * record["sd"]),
        cases_for_80pct_power_at_delta_0_05=float((1.959964 + 0.841621) ** 2 * sigma ** 2 / 0.05 ** 2),
        observed_cases=int(len(y)))
    return record


def s24_bootstrap(proba_a: np.ndarray, proba_b: np.ndarray, y: np.ndarray) -> dict:
    analysis = _load("session24_analysis", "session24_analysis.py")
    return analysis.bootstrap_difference(proba_a, proba_b, y)


def rule_score_with(probabilities: np.ndarray, bank: list[str], thresholds: dict) -> np.ndarray:
    blocks = probabilities.reshape(len(probabilities), len(bank), s24.LEVELS)
    survival = 1.0 - np.cumsum(blocks, axis=2)
    index = np.array([thresholds[c] - 1 for c in bank])
    credited = np.take_along_axis(survival, index[None, :, None], axis=2)[:, :, 0]
    weights = np.array([s24.RULE_WEIGHTS[c] for c in bank], dtype=float)
    return credited @ weights


# --------------------------------------------------------------------------- main run


def run() -> dict:
    frame = load_metadata()
    gate = provenance_gate(frame)
    log(f"H1 provenance gate {'PASS' if gate['pass'] else 'FAIL'}: "
        f"{gate['n_rows']} rows / {gate['n_images']} images / {gate['diagnosis_counts']}")
    if not gate["pass"]:
        raise SystemExit("provenance gate failed; refusing to compute (protocol S29-H1)")

    features = ph2_features(frame)
    y = frame["y"].to_numpy()
    levels = frame[[c + "_lvl" for c in PH2_CONCEPTS]].to_numpy()
    log(f"features {features.shape}; melanoma {int(y.sum())}/{len(y)} ({y.mean():.3f})")

    # --- the census function is validated on the Derm7pt pool before it is applied here --------
    pool_frame = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    pool_census = s27.census(pool_frame, [c + "_lvl" for c in s24.CONCEPT_IDS])
    census_check = dict(pool_inconsistent=int(pool_census["n_inconsistent_profiles"]),
                        pool_ceiling=float(pool_census["ceiling"]),
                        expected="0 inconsistent profiles and ceiling 1.0 on the Session-27 pool")

    census = s27.census(frame, [c + "_lvl" for c in PH2_CONCEPTS])

    bank_idx = list(range(len(PH2_CONCEPTS)))
    splitter = RepeatedStratifiedKFold(n_splits=5, n_repeats=10,
                                       random_state=s24.FOLD_SEED_BASE)
    conditions = ["BB", "C1L5", "C1S5", "R5", "R5sens", "OR5"]
    oof = {f"{name}__r{r}": np.zeros(len(y)) for name in conditions for r in range(10)}
    concept_accuracy: dict[str, list[float]] = {f"C1L5__r{r}": [] for r in range(10)}

    started = time.time()
    for k, (tr, te) in enumerate(splitter.split(features, y)):
        repeat, fold = divmod(k, 5)
        x_tr, x_te = features[tr], features[te]
        lv_tr, lv_te, y_tr = levels[tr], levels[te], y[tr]

        scaler = StandardScaler().fit(x_tr)
        n_comp = min(s24.N_PCA, x_tr.shape[0] - 1, x_tr.shape[1])
        pca = PCA(n_components=n_comp, random_state=0).fit(scaler.transform(x_tr))
        z_tr, z_te = pca.transform(scaler.transform(x_tr)), pca.transform(scaler.transform(x_te))

        c_bb = s24.tune_label_c_inner(z_tr, y_tr)
        from sklearn.linear_model import LogisticRegression
        bb = LogisticRegression(C=c_bb, max_iter=5000).fit(z_tr, y_tr)
        oof[f"BB__r{repeat}"][te] = bb.predict_proba(z_te)[:, 1]

        linear = s24.fit_linear_bottleneck(z_tr, lv_tr, y_tr, z_te, bank_idx)
        oof[f"C1L5__r{repeat}"][te] = linear["proba"]
        concept_accuracy[f"C1L5__r{repeat}"].append(float(
            (linear["p_te"].reshape(len(te), len(PH2_CONCEPTS), s24.LEVELS).argmax(axis=2)
             == lv_te).mean()))

        soft = s24.fit_soft_bottleneck(z_tr, lv_tr, y_tr, z_te, bank_idx)
        oof[f"C1S5__r{repeat}"][te] = soft["proba"]

        scores = s24.rule_score(linear["p_tr"], PH2_CONCEPTS)
        a, b = s24.fit_monotone_rule_head(scores, y_tr)
        oof[f"R5__r{repeat}"][te] = s24.rule_head_proba(
            s24.rule_score(linear["p_te"], PH2_CONCEPTS), a, b)

        scores_sens = rule_score_with(linear["p_tr"], PH2_CONCEPTS, THRESHOLDS_SENS)
        a_s, b_s = s24.fit_monotone_rule_head(scores_sens, y_tr)
        oof[f"R5sens__r{repeat}"][te] = s24.rule_head_proba(
            rule_score_with(linear["p_te"], PH2_CONCEPTS, THRESHOLDS_SENS), a_s, b_s)

        oof[f"OR5__r{repeat}"][te] = s24.fit_oracle(lv_tr, y_tr, lv_te, bank_idx)
        if fold == 4:
            log(f"repeat {repeat + 1}/10 done ({time.time() - started:.0f}s)")

    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "oof_predictions_ph2.npz", **oof)
    (OUT / "concept_accuracy.json").write_text(cfgmod.dump_json(
        {k: float(np.mean(v)) for k, v in concept_accuracy.items()}))
    log(f"wrote out-of-fold predictions in {time.time() - started:.0f}s; analysing")
    payload = report()
    payload["census_function_check"].update(census_check)
    payload["concept_accuracy"] = {k: float(np.mean(v)) for k, v in concept_accuracy.items()}
    payload["runtime_seconds"] = round(time.time() - started, 1)
    (OUT / "ph2_replication.json").write_text(cfgmod.dump_json(payload))
    return payload


def external_verdict(record: dict, reference_point: float) -> str:
    """The decision rule declared in protocol S29-H3, applied mechanically.

    ``reference_point`` is the Derm7pt estimate for the same contrast. A contradiction requires the
    interval to exclude the whole ±0.10 band *and* the point estimate to have the opposite sign;
    an interval that merely excludes zero is not a contradiction, because the Derm7pt claim is an
    equivalence claim at 0.05, not an equality claim.
    """
    low, high, point = record["low"], record["high"], record["point"]
    if (low > 0.10 or high < -0.10) and np.sign(point) != np.sign(reference_point):
        return "contradiction"
    if abs(point) <= 0.05:
        return "consistent"
    return "uninformative"


def report() -> dict:
    """All analysis, read back from the saved out-of-fold predictions (fast, re-runnable)."""
    frame = load_metadata()
    gate = provenance_gate(frame)
    y = frame["y"].to_numpy()
    levels = frame[[c + "_lvl" for c in PH2_CONCEPTS]].to_numpy()
    pool_frame = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    pool_census = s27.census(pool_frame, [c + "_lvl" for c in s24.CONCEPT_IDS])
    census = s27.census(frame, [c + "_lvl" for c in PH2_CONCEPTS])

    with np.load(OUT / "oof_predictions_ph2.npz") as handle:
        oof = {key: handle[key] for key in handle.files}
    names = sorted({key.split("__r")[0] for key in oof})
    averaged = {name: np.mean([oof[f"{name}__r{r}"] for r in range(10)], axis=0) for name in names}
    per_repeat = {name: [float(roc_auc_score(y, oof[f"{name}__r{r}"])) for r in range(10)]
                  for name in names}
    summary = {name: dict(auroc=auroc_ci(averaged[name], y),
                          auroc_sd_across_repeats=float(np.std(per_repeat[name], ddof=1)),
                          accuracy_at_half=float(((averaged[name] >= 0.5).astype(int) == y).mean()))
               for name in names}
    declared = {
        "C1L5_minus_BB": contrast(averaged["C1L5"], averaged["BB"], y),
        "C1S5_minus_BB": contrast(averaged["C1S5"], averaged["BB"], y),
        "R5_minus_C1L5": contrast(averaged["R5"], averaged["C1L5"], y),
        "R5sens_minus_C1L5": contrast(averaged["R5sens"], averaged["C1L5"], y),
        "OR5_minus_C1L5": contrast(averaged["OR5"], averaged["C1L5"], y),
    }
    references = {"C1L5_minus_BB": 0.0041, "C1S5_minus_BB": 0.0094,
                  "R5_minus_C1L5": -0.0046, "R5sens_minus_C1L5": None,
                  "OR5_minus_C1L5": 0.150}
    verdicts = {name: (external_verdict(record, references[name])
                       if references[name] is not None else "descriptive")
                for name, record in declared.items()}

    payload = dict(
        protocol_sha256=s24.sha256_file(PROTOCOL),
        provenance=gate, census=census,
        census_function_check=dict(
            pool_inconsistent=int(pool_census["n_inconsistent_profiles"]),
            pool_ceiling=float(pool_census["ceiling"]),
            expected="0 inconsistent profiles and ceiling 1.0 on the Session-27 pool"),
        n_cases=int(len(y)), prevalence=float(y.mean()),
        concept_mapping=CODE_TO_LEVEL, concepts=PH2_CONCEPTS,
        rule_thresholds_primary={c: s24.RULE_THRESHOLD[c] for c in PH2_CONCEPTS},
        rule_thresholds_sensitivity={c: THRESHOLDS_SENS[c] for c in PH2_CONCEPTS},
        conditions=summary, contrasts=declared, verdicts=verdicts,
        derm7pt_reference=references,
        concept_accuracy=json.loads((OUT / "concept_accuracy.json").read_text())
        if (OUT / "concept_accuracy.json").is_file() else None,
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ph2_replication.json").write_text(cfgmod.dump_json(payload))
    return payload


def main() -> int:
    import sys as _sys
    payload = report() if "--report" in _sys.argv else run()
    for name, record in payload["conditions"].items():
        a = record["auroc"]
        print(f"  {name:8s} AUROC {a['point']:.4f} [{a['low']:.4f}, {a['high']:.4f}] "
              f"(repeat SD {record['auroc_sd_across_repeats']:.4f})")
    for name, record in payload["contrasts"].items():
        print(f"  {name:18s} {record['point']:+.4f} [{record['low']:+.4f}, {record['high']:+.4f}] "
              f"detectable {record['power']['detectable_at_80pct_power']:.3f}")
    print(f"  census: {payload['census']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
