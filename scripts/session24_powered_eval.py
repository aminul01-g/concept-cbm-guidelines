"""Session 24 — powered, pre-registered decomposition of the accuracy cost of concept mediation.

This script runs the protocol in ``research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md`` (frozen before
execution). It does **not** touch the v2 confirmatory evidence: every artifact it writes lands in
``reports/session24_powered/`` (plus new feature caches for the DermLIP arm under
``data/features/derivatives/``).

What it does
------------
Repeated stratified 5-fold cross-validation (10 repeats) over the 534-case strategy-C pool, with
**nested** hyper-parameter selection, and the following conditions fitted on identical folds:

    BB       black-box logistic probe on projected features
    C1L, C3L hard linear concept bottlenecks (7 and 3 concepts)
    C1S, C3S soft K x 3 softmax bottlenecks (7 and 3 concepts, 5 seeds averaged)
    R7, R3   rule-structured monotone heads on the linear bottlenecks' predicted concepts
    R3S      rule-structured monotone head on the soft 3-concept bottleneck
    R3perm   the same head with permuted seven-point weights (negative control)
    OR7, OR3 label heads on *true* concept levels (annotation ceilings, not deployable)
    RULE     the dataset's own seven_point_score (no learning)

Two encoders: frozen ResNet-50 (committed caches) and frozen DermLIP ViT-B/16 (pinned local
snapshot; features cached and NOT committed).

Usage
-----
    .venv/bin/python scripts/session24_powered_eval.py --encoder r50
    .venv/bin/python scripts/session24_powered_eval.py --encoder dermlip
    .venv/bin/python scripts/session24_powered_eval.py --encoder r50 --permutation-control
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import models  # noqa: E402

OUT = ROOT / "reports" / "session24_powered"
FEATURES = ROOT / "data" / "features"
DERIVATIVES = FEATURES / "derivatives"

# --------------------------------------------------------------------------- protocol constants
#: Every value here is declared in the pre-execution protocol. Changing one after the first run
#: is a protocol deviation and must be logged in the plan's §10.
N_SPLITS = 5
N_REPEATS = 10
FOLD_SEED_BASE = 20261205
INNER_SPLITS = 3
C_GRID = (0.01, 0.1, 1.0, 10.0)
NEURAL_SEEDS = (0, 1, 2, 3, 4)
LEVELS = 3
N_PCA = 128

CONCEPT_IDS = [
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
]
BANK7 = list(CONCEPT_IDS)
BANK3 = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]

#: Published seven-point-checklist scoring (Argenziano et al. 1998): major criteria 2 points,
#: minor criteria 1 point. The threshold encodes which level triggers a point under the dataset's
#: own scoring; together they reproduce ``seven_point_score`` on 1011/1011 released cases
#: (verified in this session, scripts/session26_metadata_audit.py re-checks it).
MAJOR = {"pigment_network", "blue_whitish_veil", "vascular_structures"}
RULE_WEIGHTS = {c: (2 if c in MAJOR else 1) for c in CONCEPT_IDS}
RULE_THRESHOLD = {c: (1 if c in {"regression_structures", "blue_whitish_veil"} else 2)
                  for c in CONCEPT_IDS}


# --------------------------------------------------------------------------- small utilities


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


def rule_score(probabilities: np.ndarray, bank: list[str]) -> np.ndarray:
    """Expected seven-point score implied by predicted concept distributions.

    ``probabilities`` is the flattened (n, K*LEVELS) concept matrix in ``bank`` order. The score is
    ``sum_j w_j * P(level_j >= threshold_j)``, i.e. the probability that the clinical rule credits
    the criterion, weighted by the published major/minor weights.
    """
    blocks = probabilities.reshape(len(probabilities), len(bank), LEVELS)
    survival = 1.0 - np.cumsum(blocks, axis=2)          # survival[..., l] = P(level > l)
    thresholds = np.array([RULE_THRESHOLD[c] - 1 for c in bank])
    ge = np.take_along_axis(survival, thresholds[None, :, None], axis=2)[:, :, 0]
    weights = np.array([RULE_WEIGHTS[c] for c in bank], dtype=float)
    return ge @ weights


def fit_monotone_rule_head(scores: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Fit ``logit = a * score + b`` with the monotone constraint ``a >= 0`` by maximum likelihood."""
    scores = np.asarray(scores, dtype=float)
    if np.allclose(scores.std(), 0.0):
        rate = float(np.clip(y.mean(), 1e-6, 1 - 1e-6))
        return 0.0, float(np.log(rate / (1 - rate)))

    def nll(theta: np.ndarray) -> float:
        z = theta[0] * scores + theta[1]
        p = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        p = np.clip(p, 1e-9, 1 - 1e-9)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    result = minimize(nll, x0=np.array([1.0, -2.0]), method="L-BFGS-B",
                      bounds=[(0.0, 50.0), (-25.0, 25.0)])
    return float(result.x[0]), float(result.x[1])


def rule_head_proba(scores: np.ndarray, a: float, b: float) -> np.ndarray:
    z = a * np.asarray(scores, dtype=float) + b
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


# --------------------------------------------------------------------------- model fitting


def tune_label_c_inner(z: np.ndarray, y: np.ndarray, seed: int = 0) -> float:
    """Select the label-head C by inner stratified CV on the training fold only."""
    best_c, best_loss = C_GRID[0], np.inf
    splitter = StratifiedKFold(n_splits=INNER_SPLITS, shuffle=True, random_state=seed)
    for c in C_GRID:
        losses = []
        for tr, va in splitter.split(z, y):
            head = LogisticRegression(C=c, max_iter=5000).fit(z[tr], y[tr])
            proba = np.clip(head.predict_proba(z[va])[:, 1], 1e-9, 1 - 1e-9)
            losses.append(log_loss(y[va], proba, labels=[0, 1]))
        value = float(np.mean(losses))
        if value < best_loss:
            best_c, best_loss = c, value
    return best_c


def tune_concept_c_inner(z: np.ndarray, levels: np.ndarray, seed: int = 0) -> float:
    """Select the concept-head C by inner stratified CV on mean per-concept log-loss."""
    best_c, best_loss = C_GRID[0], np.inf
    splitter = StratifiedKFold(n_splits=INNER_SPLITS, shuffle=True, random_state=seed)
    for c in C_GRID:
        losses = []
        for tr, va in splitter.split(z, levels[:, 0]):
            heads = models.fit_concept_heads(z[tr], levels[tr], c)
            predicted = models.predict_concepts(heads, z[va])
            for j in range(levels.shape[1]):
                block = predicted[:, LEVELS * j:LEVELS * j + LEVELS]
                losses.append(log_loss(levels[va, j], np.clip(block, 1e-9, 1), labels=[0, 1, 2]))
        value = float(np.mean(losses))
        if value < best_loss:
            best_c, best_loss = c, value
    return best_c


def fit_linear_bottleneck(z_tr, lv_tr, y_tr, z_te, bank_idx, seed=0):
    """Hard linear CBM: per-concept multinomial heads, then a logistic label head on the blocks."""
    levels_tr = lv_tr[:, bank_idx]
    concept_c = tune_concept_c_inner(z_tr, levels_tr, seed)
    heads = models.fit_concept_heads(z_tr, levels_tr, concept_c)
    p_tr = models.predict_concepts(heads, z_tr)
    p_te = models.predict_concepts(heads, z_te)
    label_c = tune_label_c_inner(p_tr, y_tr, seed)
    head = LogisticRegression(C=label_c, max_iter=5000).fit(p_tr, y_tr)
    return dict(proba=head.predict_proba(p_te)[:, 1], p_tr=p_tr, p_te=p_te,
                concept_c=concept_c, label_c=label_c)


def fit_soft_bottleneck(z_tr, lv_tr, y_tr, z_te, bank_idx, seed=0):
    """Soft K x LEVELS softmax bottleneck averaged over seeds; early stopping on an inner split."""
    levels_tr = lv_tr[:, bank_idx]
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    tr_idx, va_idx = next(iter(splitter.split(z_tr, y_tr)))
    train = models._as_tensors(z_tr[tr_idx], levels_tr[tr_idx], y_tr[tr_idx])
    valid = models._as_tensors(z_tr[va_idx], levels_tr[va_idx], y_tr[va_idx])
    test = models._as_tensors(z_te, np.zeros((len(z_te), len(bank_idx)), dtype=int),
                              np.zeros(len(z_te), dtype=int))
    full_train = models._as_tensors(z_tr, levels_tr, y_tr)
    probas, dists, dists_tr = [], [], []
    for neural_seed in NEURAL_SEEDS:
        cfgmod.set_seed(neural_seed)
        device = cfgmod.get_device()
        model = models.SoftmaxBottleneckModel(z_tr.shape[1], len(bank_idx))
        model, _ = models.train_bottleneck(model, train, valid, True, neural_seed, device)
        head = models.NeuralHead(model, device)
        distributions = models.bottleneck_distributions(model, test, device)
        probas.append(head.proba(distributions))
        dists.append(distributions)
        dists_tr.append(models.bottleneck_distributions(model, full_train, device))
    return dict(proba=np.mean(probas, axis=0), p_te=np.mean(dists, axis=0),
                p_tr=np.mean(dists_tr, axis=0))


def fit_oracle(lv_tr, y_tr, lv_te, bank_idx, seed=0):
    """Annotation ceiling: a label head on the *true* concept levels of the bank."""
    train = models.onehot_levels(lv_tr[:, bank_idx])
    test = models.onehot_levels(lv_te[:, bank_idx])
    c = tune_label_c_inner(train, y_tr, seed)
    head = LogisticRegression(C=c, max_iter=5000).fit(train, y_tr)
    return head.predict_proba(test)[:, 1]


# --------------------------------------------------------------------------- data loading


def load_pool() -> tuple[pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
    frame = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    cache = next(FEATURES.glob("pool_grouped_*.npz"))
    with np.load(cache) as handle:
        features, labels, levels = handle["X"], handle["y"].astype(int), handle["c"].astype(int)
    if not (np.array_equal(labels, frame["y"].to_numpy()) and
            np.array_equal(levels, frame[[c + "_lvl" for c in CONCEPT_IDS]].to_numpy())):
        raise SystemExit("pool cache is not aligned with the manifest; refusing to compute")
    return frame, features, labels, levels


def dermlip_features(frame: pd.DataFrame) -> np.ndarray:
    """Frozen DermLIP ViT-B/16 features for the 534 pool (cached; not committed)."""
    DERIVATIVES.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(",".join(frame["derm"]).encode()).hexdigest()[:16]
    target = DERIVATIVES / f"dermlip_pool534_{digest}.npz"
    if target.is_file():
        with np.load(target) as handle:
            return handle["X"]

    import open_clip
    import torch
    from PIL import Image

    snapshot = ROOT / "experiments" / "session17_e3" / "encoder" / "snapshot"
    model, preprocess = open_clip.create_model_from_pretrained(
        f"local-dir:{snapshot}", device="cpu")
    model.eval()
    images = ROOT / "data" / "Derm7pt" / "release_v0" / "images"
    rows = []
    with torch.no_grad():
        for start in range(0, len(frame), 32):
            batch_paths = frame["derm"].iloc[start:start + 32]
            tensors = torch.stack([preprocess(Image.open(images / p).convert("RGB"))
                                   for p in batch_paths])
            rows.append(model.encode_image(tensors).double().numpy())
            if start % 160 == 0:
                log(f"dermlip features {start}/{len(frame)}")
    features = np.concatenate(rows)
    np.savez(target, X=features, encoder="redlessone/DermLIP_ViT-B_16",
             revision="2509ca14a9971bdee4a1e35d8c107754fd158631", licence="research-use-only")
    return features


# --------------------------------------------------------------------------- one CV run


@dataclass
class FoldResult:
    repeat: int
    fold: int
    test_index: np.ndarray
    predictions: dict[str, np.ndarray] = field(default_factory=dict)
    concept_accuracy: dict[str, float] = field(default_factory=dict)
    hyperparams: dict[str, dict] = field(default_factory=dict)


def run_fold(x_tr, lv_tr, y_tr, x_te, lv_te, y_te, repeat, fold, rng_perm) -> FoldResult:
    scaler = StandardScaler().fit(x_tr)
    n_comp = min(N_PCA, x_tr.shape[0] - 1, x_tr.shape[1])
    pca = PCA(n_components=n_comp, random_state=0).fit(scaler.transform(x_tr))
    z_tr = pca.transform(scaler.transform(x_tr))
    z_te = pca.transform(scaler.transform(x_te))

    result = FoldResult(repeat=repeat, fold=fold, test_index=None)  # filled by caller
    idx7 = list(range(len(CONCEPT_IDS)))
    idx3 = [CONCEPT_IDS.index(c) for c in BANK3]
    c3_p_tr = c3_p_te = None

    # --- black box
    c_bb = tune_label_c_inner(z_tr, y_tr)
    bb = LogisticRegression(C=c_bb, max_iter=5000).fit(z_tr, y_tr)
    result.predictions["BB"] = bb.predict_proba(z_te)[:, 1]
    result.hyperparams["BB"] = dict(C_label=c_bb, n_pca=n_comp)

    # --- hard linear bottlenecks
    for name, idx, bank in (("C1L", idx7, BANK7), ("C3L", idx3, BANK3)):
        fitted = fit_linear_bottleneck(z_tr, lv_tr, y_tr, z_te, idx)
        result.predictions[name] = fitted["proba"]
        result.concept_accuracy[name] = float(
            (fitted["p_te"].reshape(len(z_te), len(bank), LEVELS).argmax(axis=2)
             == lv_te[:, idx]).mean())
        result.hyperparams[name] = dict(C_concept=fitted["concept_c"],
                                        C_label=fitted["label_c"], bank=bank,
                                        n_label_params=fitted["p_te"].shape[1] + 1)
        if name == "C3L":
            c3_p_tr, c3_p_te = fitted["p_tr"], fitted["p_te"]
            scores = rule_score(fitted["p_tr"], bank)
            a, b = fit_monotone_rule_head(scores, y_tr)
            result.predictions["R3"] = rule_head_proba(rule_score(fitted["p_te"], bank), a, b)
            result.hyperparams["R3"] = dict(a=a, b=b, n_label_params=2)
        if name == "C1L":
            scores = rule_score(fitted["p_tr"], BANK7)
            a, b = fit_monotone_rule_head(scores, y_tr)
            result.predictions["R7"] = rule_head_proba(rule_score(fitted["p_te"], BANK7), a, b)
            result.hyperparams["R7"] = dict(a=a, b=b, n_label_params=2)

    # --- permuted-weight control for R3: same concept distributions, same 2-parameter head, but
    # the clinical weights are randomly reassigned to concepts. Ten permutations, averaged.
    permuted = []
    thresholds3 = np.array([RULE_THRESHOLD[c] - 1 for c in BANK3])
    canonical3 = np.array([RULE_WEIGHTS[c] for c in BANK3], dtype=float)

    def crediting(p: np.ndarray) -> np.ndarray:
        blocks = p.reshape(len(p), len(BANK3), LEVELS)
        survival = 1.0 - np.cumsum(blocks, axis=2)
        return np.take_along_axis(survival, thresholds3[None, :, None], axis=2)[:, :, 0]

    if c3_p_tr is not None:
        credit_tr, credit_te = crediting(c3_p_tr), crediting(c3_p_te)
        for _ in range(10):
            weights = canonical3[rng_perm.permutation(len(BANK3))]
            a, b = fit_monotone_rule_head(credit_tr @ weights, y_tr)
            permuted.append(rule_head_proba(credit_te @ weights, a, b))
        result.predictions["R3perm"] = np.mean(permuted, axis=0)
        result.hyperparams["R3perm"] = dict(n_permutations=len(permuted), n_label_params=2)

    # --- soft bottlenecks
    for name, idx, bank in (("C1S", idx7, BANK7), ("C3S", idx3, BANK3)):
        soft = fit_soft_bottleneck(z_tr, lv_tr, y_tr, z_te, idx)
        result.predictions[name] = soft["proba"]
        result.concept_accuracy[name] = float(
            (soft["p_te"].reshape(len(z_te), len(bank), LEVELS).argmax(axis=2)
             == lv_te[:, idx]).mean())
        result.hyperparams[name] = dict(bank=bank, seeds=list(NEURAL_SEEDS))
        if name == "C3S":
            a, b = fit_monotone_rule_head(rule_score(soft["p_tr"], bank), y_tr)
            result.predictions["R3S"] = rule_head_proba(rule_score(soft["p_te"], bank), a, b)
            result.hyperparams["R3S"] = dict(a=a, b=b, n_label_params=2)

    # --- annotation ceilings
    result.predictions["OR7"] = fit_oracle(lv_tr, y_tr, lv_te, idx7)
    result.predictions["OR3"] = fit_oracle(lv_tr, y_tr, lv_te, idx3)
    return result


def run_cv(features, frame, y, levels, seed_offset=0, repeats=N_REPEATS, permutation=False):
    folds_out = []
    rng_perm = np.random.default_rng(12345)
    order = np.arange(len(y))
    splitter = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=repeats,
                                       random_state=FOLD_SEED_BASE + seed_offset)
    for k, (tr, te) in enumerate(splitter.split(features, y)):
        repeat, fold = divmod(k, N_SPLITS)
        result = run_fold(features[tr], levels[tr], y[tr], features[te], levels[te], y[te],
                          repeat, fold, rng_perm)
        result.test_index = te
        folds_out.append(result)
    return folds_out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--encoder", choices=["r50", "dermlip"], default="r50")
    parser.add_argument("--permutation-control", action="store_true")
    parser.add_argument("--repeats", type=int, default=N_REPEATS)
    args = parser.parse_args()

    cfgmod.ensure_dirs()
    OUT.mkdir(parents=True, exist_ok=True)
    frame, r50, y, levels = load_pool()
    features = r50 if args.encoder == "r50" else dermlip_features(frame)
    log(f"encoder={args.encoder} features={features.shape} cases={len(y)}")

    if args.permutation_control:
        record = {"encoder": args.encoder, "repeats": 1, "permutations": []}
        for seed in (9001, 9002, 9003, 9004, 9005):
            rng = np.random.default_rng(seed)
            y_perm = rng.permutation(y)
            folds = run_cv(features, frame, y_perm, levels, seed_offset=seed, repeats=1)
            from sklearn.metrics import roc_auc_score
            per_condition = {}
            for name in folds[0].predictions:
                proba = np.zeros(len(y))
                for f in folds:
                    proba[f.test_index] = f.predictions[name]
                per_condition[name] = float(roc_auc_score(y_perm, proba))
            record["permutations"].append(dict(seed=seed, auroc=per_condition))
            log(f"permutation {seed}: max AUROC {max(per_condition.values()):.3f}")
        path = OUT / f"permutation_control_{args.encoder}.json"
        path.write_text(cfgmod.dump_json(record))
        return 0

    started = time.time()
    folds = run_cv(features, frame, y, levels, repeats=args.repeats)
    elapsed = time.time() - started

    names = sorted(folds[0].predictions)
    oof = {f"{name}__r{repeat}": np.zeros(len(y))
           for name in names for repeat in range(args.repeats)}
    for f in folds:
        for name in names:
            oof[f"{name}__r{f.repeat}"][f.test_index] = f.predictions[name]

    protocol = ROOT / "research_audit" / "EXPERIMENTAL_IMPROVEMENT_PLAN.md"
    ledger = {
        "encoder": args.encoder,
        "runtime_seconds": round(elapsed, 1),
        "protocol_sha256": sha256_file(protocol),
        "inputs": {p.name: sha256_file(p) for p in sorted(FEATURES.glob("pool_grouped_*.npz"))},
        "conditions": names,
        "n_splits": N_SPLITS, "n_repeats": args.repeats,
        "fold_seed_base": FOLD_SEED_BASE, "inner_splits": INNER_SPLITS,
        "c_grid": list(C_GRID), "neural_seeds": list(NEURAL_SEEDS), "n_pca": N_PCA,
    }
    if args.encoder == "dermlip":
        for path in DERIVATIVES.glob("dermlip_pool534_*.npz"):
            ledger["inputs"][path.name] = sha256_file(path)

    np.savez_compressed(OUT / f"oof_predictions_{args.encoder}.npz", **oof)
    (OUT / f"results_{args.encoder}.json").write_text(cfgmod.dump_json(dict(
        ledger=ledger,
        concept_accuracy={f"{name}__r{f.repeat}": f.concept_accuracy[name]
                          for f in folds for name in f.concept_accuracy},
        hyperparams=[dict(repeat=f.repeat, fold=f.fold, **f.hyperparams) for f in folds],
    )))
    log(f"wrote out-of-fold predictions for {len(names)} conditions in {elapsed:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
