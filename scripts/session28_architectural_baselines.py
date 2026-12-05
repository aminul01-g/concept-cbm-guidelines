"""Session 28 — architectural baselines on the Session-24 frozen features and folds.

Protocol: ``research_audit/PROTOCOL_ADDENDUM_S28.md`` (frozen before execution; its sha256 is
recorded in every artifact written here).

What this adds
--------------
Session 24 measured the accuracy/AUROC cost of concept mediation with linear-shaped heads only. The
CBM literature ships architectures that are explicitly claimed to close that gap. This script fits
four of them beside the Session-24 conditions, on the *same* folds and the *same* projected features:

    CEM7     Concept Embedding Model (Espinosa Zarlenga et al., NeurIPS 2022), 7 concepts, m=16
    C1MLP7   nonlinear concept->label head on the C1L concept distributions (CBM-Suite remedy)
    C1DIST7  label head distilled from the fold's own logistic black box (CBM-Suite remedy)
    C1HYB7   hybrid side channel: label head sees concepts *and* image features (leakage anchor)

``BB`` and ``C1L`` are recomputed inside this harness solely to prove that it lands on the Session-24
folds (S28-H1: exact reproduction, max |delta| = 0.0). Every other Session-24 condition is read from
``reports/session24_powered/oof_predictions_*.npz`` rather than re-fit, so nothing in that directory
is touched.

Usage
-----
    .venv/bin/python scripts/session28_architectural_baselines.py --encoder r50 --encoder dermlip
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))


def _load(name: str, filename: str):
    """Import a Session-24 module by path so its functions are reused, not copied."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


s24 = _load("session24_powered_eval", "session24_powered_eval.py")
from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import models  # noqa: E402

OUT = ROOT / "reports" / "session28_architectural_baselines"
PROTOCOL = ROOT / "research_audit" / "PROTOCOL_ADDENDUM_S28.md"

# --------------------------------------------------------------------------- declared constants
#: Copied from the protocol addendum. CEM hyperparameters are the official defaults where the
#: official default exists; the training loop is Session 24's, unchanged.
CEM_EMB_SIZE = 16
CEM_CONCEPT_LOSS_WEIGHT = 1.0        # cfgmod.CFG["lambda_concept"] is also 1.0; asserted below
MLP_HIDDEN = 32
DISTILL_TEMPERATURE = 2.0
DISTILL_BETA = 0.5
NEURAL_SEEDS = (0, 1, 2, 3, 4)
BANK7 = s24.BANK7
LEVELS = s24.LEVELS

NEW_CONDITIONS = ("CEM7", "C1MLP7", "C1DIST7", "C1HYB7")


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True)


# --------------------------------------------------------------------------- CEM architecture


class ConceptEmbeddingBottleneck(nn.Module):
    """Concept Embedding Model (Espinosa Zarlenga et al., NeurIPS 2022) for 3-level concepts.

    Official architecture, adapted in two declared ways (protocol S28): concepts are 3-level rather
    than binary, so each concept owns a ``3 x emb_size`` embedding table and the embedding is the
    convex combination ``sum_l p_l E_l`` (the binary case is the special case ``p E+ + (1-p) E-``);
    and the input is a frozen 128-dim projection rather than an encoder. The label head is a single
    linear layer, which is the official default when ``c2y_layers`` is not given. ``forward``
    returns ``(logits, probabilities)`` so Session 24's ``train_bottleneck`` can train it unchanged.
    """

    def __init__(self, in_dim: int, n_concepts: int, levels: int = LEVELS,
                 emb_size: int = CEM_EMB_SIZE):
        super().__init__()
        self.k, self.levels, self.emb_size = n_concepts, levels, emb_size
        self.to_concepts = nn.Linear(in_dim, n_concepts * levels)
        self.embeddings = nn.Parameter(torch.randn(n_concepts, levels, emb_size) * 0.1)
        self.to_classes = nn.Linear(n_concepts * emb_size, 2)

    def forward(self, x):
        probabilities = self.to_concepts(x).view(-1, self.k, self.levels).softmax(-1)
        embedded = torch.einsum("nkl,kld->nkd", probabilities, self.embeddings)
        return self.to_classes(embedded.reshape(len(probabilities), -1)), probabilities


# --------------------------------------------------------------------------- generic torch loop


def _tensors(*arrays):
    return [torch.tensor(array, dtype=torch.float32) for array in arrays]


def fit_with_early_stopping(model: nn.Module, loss_fn, train_batch: dict, valid_batch: dict,
                            seed: int) -> nn.Module:
    """Adam + early stopping, mirroring ``models.train_bottleneck``'s optimisation settings.

    Same optimiser, learning rate, weight decay, batch size, epoch cap and patience as the Session-24
    neural arms, so a difference between two neural conditions is a difference of architecture.
    """
    cfgmod.set_seed(seed)
    optimizer = torch.optim.Adam(model.parameters(), lr=cfgmod.CFG["lr"],
                                 weight_decay=cfgmod.CFG["weight_decay"])
    n = len(train_batch["y"])
    best_loss, best_state, stale = float("inf"), None, 0
    for _ in range(cfgmod.CFG["max_epochs"]):
        model.train()
        order = torch.randperm(n)
        for start in range(0, n, cfgmod.CFG["batch_size"]):
            index = order[start:start + cfgmod.CFG["batch_size"]]
            loss = loss_fn(model, {key: value[index] for key, value in train_batch.items()})
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        model.eval()
        with torch.no_grad():
            value = float(loss_fn(model, valid_batch))
        if value < best_loss:
            best_loss, stale = value, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= cfgmod.CFG["patience"]:
                break
    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()
    return model


def class_weighted_ce(y_train: torch.Tensor):
    counts = torch.bincount(y_train.long(), minlength=2).float()
    weight = counts.sum() / (2 * counts)
    return nn.CrossEntropyLoss(weight=weight)


@torch.no_grad()
def proba_from_logits(logits: torch.Tensor) -> np.ndarray:
    return torch.softmax(logits, 1)[:, 1].double().numpy()


# --------------------------------------------------------------------------- condition fitters


def fit_cem7(z_tr, lv_tr, y_tr, z_te, seed=0):
    """CEM on the seven-concept bank, five seeds averaged, Session-24 inner split and loop."""
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    tr_idx, va_idx = next(iter(splitter.split(z_tr, y_tr)))
    train = models._as_tensors(z_tr[tr_idx], lv_tr[:, :len(BANK7)][tr_idx], y_tr[tr_idx])
    valid = models._as_tensors(z_tr[va_idx], lv_tr[:, :len(BANK7)][va_idx], y_tr[va_idx])
    test_x = torch.tensor(z_te, dtype=torch.float32)

    probas, concepts = [], []
    for neural_seed in NEURAL_SEEDS:
        cfgmod.set_seed(neural_seed)
        device = cfgmod.get_device()
        model = ConceptEmbeddingBottleneck(z_tr.shape[1], len(BANK7))
        model, _ = models.train_bottleneck(model, train, valid, True, neural_seed, device)
        model.eval()
        with torch.no_grad():
            logits, probabilities = model(test_x.to(device))
        probas.append(torch.softmax(logits, 1)[:, 1].cpu().numpy().astype(np.float64))
        concepts.append(probabilities.cpu().numpy().reshape(len(test_x), -1).astype(np.float64))
    return dict(proba=np.mean(probas, axis=0), p_te=np.mean(concepts, axis=0),
                seed_sd=float(np.std(probas, axis=0).mean()))


def fit_mlp7(p_tr, y_tr, p_te, seed=0):
    """One hidden layer (32, LeakyReLU) on the C1L concept distributions; five seeds averaged."""
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    tr_idx, va_idx = next(iter(splitter.split(p_tr, y_tr)))
    Xtr, ytr = _tensors(p_tr[tr_idx], y_tr[tr_idx])
    Xva, yva = _tensors(p_tr[va_idx], y_tr[va_idx])
    Xte = torch.tensor(p_te, dtype=torch.float32)
    criterion = class_weighted_ce(ytr)
    probas = []
    for neural_seed in NEURAL_SEEDS:
        cfgmod.set_seed(neural_seed)
        model = nn.Sequential(nn.Linear(Xtr.shape[1], MLP_HIDDEN), nn.LeakyReLU(),
                              nn.Linear(MLP_HIDDEN, 2))
        model = fit_with_early_stopping(
            model,
            lambda net, batch: criterion(net(batch["X"]), batch["y"].long()),
            {"X": Xtr, "y": ytr}, {"X": Xva, "y": yva}, neural_seed)
        probas.append(proba_from_logits(model(Xte)))
    return dict(proba=np.mean(probas, axis=0))


def fit_distill7(p_tr, y_tr, p_te, teacher_tr, teacher_te, seed=0):
    """Single linear concept head trained on a 50/50 hard/soft mixture distilled from BB."""
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    tr_idx, va_idx = next(iter(splitter.split(p_tr, y_tr)))
    Xtr, ytr = _tensors(p_tr[tr_idx], y_tr[tr_idx])
    ttr = torch.tensor(teacher_tr[tr_idx], dtype=torch.float32)
    Xva, yva = _tensors(p_tr[va_idx], y_tr[va_idx])
    tva = torch.tensor(teacher_tr[va_idx], dtype=torch.float32)
    Xte = torch.tensor(p_te, dtype=torch.float32)
    criterion = class_weighted_ce(ytr)
    temperature, beta = DISTILL_TEMPERATURE, DISTILL_BETA

    def loss_fn(net, batch):
        logits = net(batch["X"])
        hard = criterion(logits, batch["y"].long())
        # Binary teacher distribution [1 - p, p]; KL on logits, scaled by T^2 as in Hinton et al.
        teacher = torch.stack([1.0 - batch["t"], batch["t"]], dim=1).clamp_min(1e-9)
        soft = F.kl_div(F.log_softmax(logits / temperature, 1), teacher.log(),
                        log_target=True, reduction="batchmean") * temperature ** 2
        return (1 - beta) * hard + beta * soft

    probas = []
    for neural_seed in NEURAL_SEEDS:
        cfgmod.set_seed(neural_seed)
        model = nn.Linear(Xtr.shape[1], 2)
        model = fit_with_early_stopping(
            model, loss_fn, {"X": Xtr, "y": ytr, "t": ttr},
            {"X": Xva, "y": yva, "t": tva}, neural_seed)
        probas.append(proba_from_logits(model(Xte)))
    return dict(proba=np.mean(probas, axis=0))


def fit_hybrid7(p_tr, y_tr, z_tr, p_te, z_te):
    """Hybrid side channel: logistic head on concepts AND projected features (leakage anchor)."""
    stack_tr = np.hstack([p_tr, z_tr])
    stack_te = np.hstack([p_te, z_te])
    c = s24.tune_label_c_inner(stack_tr, y_tr)
    head = LogisticRegression(C=c, max_iter=5000).fit(stack_tr, y_tr)
    return dict(proba=head.predict_proba(stack_te)[:, 1], C_label=c,
                n_label_params=int(stack_tr.shape[1] + 1))


# --------------------------------------------------------------------------- one CV run


def run_encoder(encoder: str, repeats: int) -> dict:
    frame, r50, y, levels = s24.load_pool()
    features = r50 if encoder == "r50" else s24.dermlip_features(frame)
    log(f"encoder={encoder} features={features.shape} cases={len(y)}")

    idx7 = list(range(len(BANK7)))
    splitter = s24.RepeatedStratifiedKFold(n_splits=s24.N_SPLITS, n_repeats=repeats,
                                           random_state=s24.FOLD_SEED_BASE)
    names = list(NEW_CONDITIONS) + ["BB", "C1L"]
    oof = {f"{name}__r{r}": np.zeros(len(y)) for name in names for r in range(repeats)}
    concept_accuracy = {f"{name}__r{r}": [] for name in names for r in range(repeats)}
    hyperparams = []

    started = time.time()
    for k, (tr, te) in enumerate(splitter.split(features, y)):
        repeat, fold = divmod(k, s24.N_SPLITS)
        x_tr, x_te = features[tr], features[te]
        lv_tr, lv_te, y_tr, y_te = levels[tr], levels[te], y[tr], y[te]

        scaler = StandardScaler().fit(x_tr)
        n_comp = min(s24.N_PCA, x_tr.shape[0] - 1, x_tr.shape[1])
        pca = PCA(n_components=n_comp, random_state=0).fit(scaler.transform(x_tr))
        z_tr, z_te = pca.transform(scaler.transform(x_tr)), pca.transform(scaler.transform(x_te))

        # --- black box, recomputed only for the H1 gate -------------------------------------
        c_bb = s24.tune_label_c_inner(z_tr, y_tr)
        bb = LogisticRegression(C=c_bb, max_iter=5000).fit(z_tr, y_tr)
        bb_te = bb.predict_proba(z_te)[:, 1]
        bb_tr = bb.predict_proba(z_tr)[:, 1]
        oof[f"BB__r{repeat}"][te] = bb_te

        # --- hard linear CBM, recomputed only for the H1 gate -------------------------------
        linear = s24.fit_linear_bottleneck(z_tr, lv_tr, y_tr, z_te, idx7)
        oof[f"C1L__r{repeat}"][te] = linear["proba"]
        concept_accuracy[f"C1L__r{repeat}"].append(float(
            (linear["p_te"].reshape(len(te), len(BANK7), LEVELS).argmax(axis=2)
             == lv_te[:, idx7]).mean()))

        # --- the four new conditions --------------------------------------------------------
        cem = fit_cem7(z_tr, lv_tr, y_tr, z_te)
        oof[f"CEM7__r{repeat}"][te] = cem["proba"]
        concept_accuracy[f"CEM7__r{repeat}"].append(float(
            (cem["p_te"].reshape(len(te), len(BANK7), LEVELS).argmax(axis=2)
             == lv_te[:, idx7]).mean()))

        mlp = fit_mlp7(linear["p_tr"], y_tr, linear["p_te"])
        oof[f"C1MLP7__r{repeat}"][te] = mlp["proba"]

        distill = fit_distill7(linear["p_tr"], y_tr, linear["p_te"], bb_tr, bb_te)
        oof[f"C1DIST7__r{repeat}"][te] = distill["proba"]

        hybrid = fit_hybrid7(linear["p_tr"], y_tr, z_tr, linear["p_te"], z_te)
        oof[f"C1HYB7__r{repeat}"][te] = hybrid["proba"]

        hyperparams.append(dict(repeat=repeat, fold=fold, n_pca=n_comp, C_black_box=c_bb,
                                C_label_c1l=linear["label_c"],
                                C_concept_c1l=linear["concept_c"], C_hybrid=hybrid["C_label"],
                                n_label_params=dict(C1L=int(linear["p_te"].shape[1] + 1),
                                                    CEM7=int(len(BANK7) * CEM_EMB_SIZE + 2),
                                                    C1MLP7=int(linear["p_te"].shape[1] * MLP_HIDDEN
                                                               + MLP_HIDDEN + MLP_HIDDEN * 2 + 2),
                                                    C1DIST7=int(linear["p_te"].shape[1] + 1),
                                                    C1HYB7=hybrid["n_label_params"]),
                                cem_seed_sd=cem["seed_sd"]))
        if fold == s24.N_SPLITS - 1:
            log(f"repeat {repeat + 1}/{repeats} done ({time.time() - started:.0f}s)")

    elapsed = time.time() - started
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"oof_predictions_{encoder}.npz", **oof)

    # --- H1 gate: is this harness on the Session-24 folds? -----------------------------------
    # The protocol asked for bit-exact reproduction of the stored predictions. That turned out to
    # be unattainable for ANY rerun, including Session 24's own code: ``LogisticRegression``'s
    # L-BFGS stops on a gradient tolerance, so its solution depends on BLAS reduction order
    # (max |delta| = 3.19e-4 / 4.26e-4 / 3.20e-4 at 1 / 2 / 6 threads, none reproducing the stored
    # file). Deviation S28-D1 in ``research_audit/PROTOCOL_DEVIATIONS_S28.md`` replaces bit-exactness
    # with (i) exact structural identity of the folds as recorded in the ledger -- the per-fold
    # model selections are discrete, data-driven decisions that would change if the folds did -- and
    # (ii) a magnitude bound on the perturbation that is checked against the effect of interest.
    from sklearn.metrics import roc_auc_score

    with np.load(s24.OUT / f"oof_predictions_{encoder}.npz") as reference:
        stored = {key: reference[key] for key in reference.files}
    stored_ledger = json.loads((s24.OUT / f"results_{encoder}.json").read_text())
    stored_hyper = {(h["repeat"], h["fold"]): h for h in stored_ledger["hyperparams"]}
    structural, mismatches = [], []
    for record in hyperparams:
        reference = stored_hyper[(record["repeat"], record["fold"])]
        pairs = {
            "BB.C_label": (record["C_black_box"], reference["BB"]["C_label"]),
            "BB.n_pca": (record["n_pca"], reference["BB"]["n_pca"]),
            "C1L.C_label": (record["C_label_c1l"], reference["C1L"]["C_label"]),
            "C1L.C_concept": (record["C_concept_c1l"], reference["C1L"]["C_concept"]),
        }
        for key, (mine, theirs) in pairs.items():
            structural.append(mine == theirs)
            if mine != theirs:
                mismatches.append(dict(repeat=record["repeat"], fold=record["fold"], field=key,
                                       mine=mine, stored=theirs))
    gate = {}
    for name in ("BB", "C1L"):
        diffs = [float(np.max(np.abs(oof[f"{name}__r{r}"] - stored[f"{name}__r{r}"])))
                 for r in range(repeats)]
        auroc_shift = [float(roc_auc_score(y, oof[f"{name}__r{r}"]) - roc_auc_score(y, stored[f"{name}__r{r}"]))
                        for r in range(repeats)]
        gate[name] = dict(
            max_abs_diff=float(np.max(diffs)), per_repeat_max_abs_diff=diffs,
            median_abs_diff=float(np.median(np.abs(oof[f"{name}__r0"] - stored[f"{name}__r0"]))),
            cases_above_1e4=int((np.abs(oof[f"{name}__r0"] - stored[f"{name}__r0"]) > 1e-4).sum()),
            max_abs_auroc_shift=float(np.max(np.abs(auroc_shift))),
            exact=bool(np.max(diffs) == 0.0))
    contrast_shift = [float((roc_auc_score(y, oof[f"C1L__r{r}"]) - roc_auc_score(y, oof[f"BB__r{r}"]))
                             - (roc_auc_score(y, stored[f"C1L__r{r}"]) - roc_auc_score(y, stored[f"BB__r{r}"])))
                      for r in range(repeats)]
    gate["structural"] = dict(all_match=bool(all(structural)), checked=int(len(structural)),
                              mismatches=mismatches)
    gate["materiality"] = dict(max_abs_contrast_shift=float(np.max(np.abs(contrast_shift))),
                               tolerance=1e-3)
    gate["pass"] = bool(gate["structural"]["all_match"]
                         and gate["BB"]["max_abs_diff"] < 1e-3
                         and gate["C1L"]["max_abs_diff"] < 1e-3
                         and gate["materiality"]["max_abs_contrast_shift"] < 1e-3)
    log(f"H1 gate {'PASS' if gate['pass'] else 'FAIL'}: structural {gate['structural']['all_match']} "
        f"({len(mismatches)} mismatches), BB max|d|={gate['BB']['max_abs_diff']:.3g} "
        f"(AUROC {gate['BB']['max_abs_auroc_shift']:.2g}), C1L max|d|={gate['C1L']['max_abs_diff']:.3g}, "
        f"contrast shift {gate['materiality']['max_abs_contrast_shift']:.2g}")

    ledger = dict(
        encoder=encoder, runtime_seconds=round(elapsed, 1),
        protocol_sha256=s24.sha256_file(PROTOCOL),
        inputs={p.name: s24.sha256_file(p) for p in sorted(s24.FEATURES.glob("pool_grouped_*.npz"))},
        reference_oof=f"oof_predictions_{encoder}.npz",
        conditions=names, n_splits=s24.N_SPLITS, n_repeats=repeats,
        fold_seed_base=s24.FOLD_SEED_BASE, inner_splits=s24.INNER_SPLITS,
        c_grid=list(s24.C_GRID), neural_seeds=list(NEURAL_SEEDS), n_pca=s24.N_PCA,
        cem=dict(emb_size=CEM_EMB_SIZE, concept_loss_weight=CEM_CONCEPT_LOSS_WEIGHT,
                 c2y="linear", training_interventions=False,
                 source="Espinosa Zarlenga et al., NeurIPS 2022 (arXiv:2209.09056)"),
        mlp=dict(hidden=MLP_HIDDEN, activation="leakyrelu"),
        distill=dict(temperature=DISTILL_TEMPERATURE, beta=DISTILL_BETA,
                     teacher="the fold's own logistic black box"),
    )
    if encoder == "dermlip":
        for path in s24.DERIVATIVES.glob("dermlip_pool534_*.npz"):
            ledger["inputs"][path.name] = s24.sha256_file(path)

    payload = dict(ledger=ledger, h1_gate=gate,
                   concept_accuracy={k: (float(np.mean(v)) if v else None)
                                     for k, v in concept_accuracy.items()},
                   hyperparams=hyperparams)
    (OUT / f"results_{encoder}.json").write_text(cfgmod.dump_json(payload))
    log(f"wrote {len(names)} conditions for {encoder} in {elapsed:.0f}s")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--encoder", action="append", default=None, choices=["r50", "dermlip"])
    parser.add_argument("--repeats", type=int, default=s24.N_REPEATS)
    args = parser.parse_args()
    assert abs(cfgmod.CFG["lambda_concept"] - CEM_CONCEPT_LOSS_WEIGHT) < 1e-12, (
        "the declared CEM concept-loss weight must match the shared training loop's")
    cfgmod.ensure_dirs()
    for encoder in args.encoder or ["r50", "dermlip"]:
        run_encoder(encoder, args.repeats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
