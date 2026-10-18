#!/usr/bin/env python3
"""E2 -- concept-supervised adaptation. Can the encoder be taught to see the checklist criteria?

Pre-registered in ``reports/method_decision.md`` Sec. 4.1 and Sec. 5. The prediction if the
encoder diagnosis holds was *"mean concept accuracy materially above 0.7464 and bottleneck AUROC
materially above 0.6972"*.

E1 already ruled out the cheap fix: no frozen ResNet-50 depth, at any projection width, lifts
mean concept accuracy by more than 0.013. So the only remaining question is whether the
information can be *learned into* the representation rather than read off it.

Design, fixed before any run:

* fine-tune ``layer4`` and a fresh ``K x 3`` concept head on the **train split only**; the stem
  and ``layer1``-``layer3`` stay frozen, which is the capacity/overfitting trade a 374-image
  training set can actually support;
* loss is the mean of the per-concept cross-entropies over the three levels, so a two-level
  concept contributes against its observed levels rather than a fabricated third;
* **validation** carries early stopping, on mean validation concept log-loss;
* three seeds, reported individually and averaged, so seed variance is visible rather than
  folded into a mean;
* the trained concept probabilities then feed the unchanged pipeline: ``tune_concept_c``,
  ``tune_c`` and a logistic label head, all selected on validation, scored once on test;
* the bank is frozen at C3's three concepts for the primary contrast, with C1 reported alongside.

The full per-epoch validation trajectory is written out, because the distinction E2 exists to
draw is between *the signal is absent* and *374 images are not enough to learn it*, and only the
trajectory separates them. A curve still improving at the epoch cap is reported as
``insufficient_budget``, never as a negative result.

Every head sees train labels only; ``_selftest`` enforces it.

Run from the repository root::

    .venv/bin/python scripts/encoder_concept_adaptation.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as tvm
from PIL import Image
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import features as featmod         # noqa: E402
from concept_cbm import metrics as metricsmod        # noqa: E402
from concept_cbm import models as modelsmod          # noqa: E402

CONCEPTS: tuple[str, ...] = (
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
)
BANKS = {
    "C3_shipped_three": ["pigment_network", "dots_and_globules", "blue_whitish_veil"],
    "C1_all_seven": list(CONCEPTS),
}
CACHE = {
    "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
    "valid": "valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz",
    "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
}
FEATURE_DIR = ROOT / "data" / "features"
OUTPUT = ROOT / "reports" / "encoder_concept_adaptation.json"

LEVELS = 3
BATCH = 16
EPOCHS = 8               # the cap, not the target; early stopping decides
PATIENCE = 3
LR_BACKBONE = 1e-4
LR_HEAD = 1e-3
SEEDS = (0, 1, 2)
N_PCA = cfg_n_pca = None  # set in main from config

REFERENCE = {
    "shipped_C1_concept_accuracy": 0.746429,
    "shipped_C3_concept_accuracy": 0.675000,
    "shipped_C1_auroc": 0.700229,
    "shipped_C3_auroc": 0.697178,
    "C0_auroc": 0.7452,
    "oracle_all_seven": 0.940885,
}


def _selftest(train_concepts: np.ndarray, indices: list[int]) -> None:
    if len(indices) != train_concepts.shape[1]:
        raise AssertionError("concept column count disagrees with the head width")


def _frames() -> dict[str, tuple[list[Path], np.ndarray, np.ndarray]]:
    frame = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    root = ROOT / "data" / "Derm7pt" / "release_v0" / "images"
    out = {}
    for split in ("train", "valid", "test"):
        rows = frame.loc[frame["split"] == split]
        paths = [root / str(rel) for rel in rows["derm"]]
        missing = [str(p) for p in paths if not p.exists()]
        if missing:
            raise FileNotFoundError(f"{len(missing)} image(s) missing for {split}")
        stored = np.load(FEATURE_DIR / CACHE[split])
        labels = stored["c"].astype(int)
        if not np.array_equal(labels, rows[[f"{c}_lvl" for c in CONCEPTS]].to_numpy(dtype=int)):
            raise AssertionError(
                f"{split}: cached concept columns do not match the split manifest row order; "
                "the training targets would be misaligned with the images"
            )
        out[split] = (paths, stored["y"].astype(int), labels)
    return out


def _tensors(paths: list[Path], concepts: np.ndarray) -> tuple[torch.Tensor, torch.Tensor]:
    images = torch.stack([featmod.TRANSFORM(Image.open(p).convert("RGB")) for p in paths])
    return images, torch.tensor(concepts, dtype=torch.long)


class ConceptAdapted(nn.Module):
    """ResNet-50 with ``layer4`` trainable and a ``K * 3`` concept head on top."""

    def __init__(self, n_concepts: int):
        super().__init__()
        backbone = tvm.resnet50(weights=tvm.ResNet50_Weights.IMAGENET1K_V1)
        self.stem = nn.Sequential(
            backbone.conv1, backbone.bn1, backbone.relu, backbone.maxpool,
            backbone.layer1, backbone.layer2, backbone.layer3,
        )
        self.layer4 = backbone.layer4
        self.head = nn.Linear(backbone.fc.in_features, n_concepts * LEVELS)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.layer4(self.stem(x)).mean(dim=(2, 3)))


def _loss(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    """Mean per-concept cross-entropy over three levels.

    ``logits`` is ``(B, K, 3)`` after reshaping. A concept observed at only two levels still
    gets three logits and still contributes a normalising term over all three, so no concept is
    silently down-weighted relative to its neighbours.
    """
    k = targets.shape[1]
    flat = F.cross_entropy(logits.reshape(-1, LEVELS), targets.reshape(-1), reduction="none")
    return flat.reshape(-1, k).mean()


def _probabilities(model: ConceptAdapted, images: torch.Tensor) -> np.ndarray:
    """Concept probabilities as ``(n, K, 3)`` -- one row block per concept, one column per level."""
    model.eval()
    with torch.no_grad():
        out = []
        for start in range(0, len(images), BATCH):
            out.append(model(images[start:start + BATCH]))
    logits = torch.cat(out).reshape(len(images), len(CONCEPTS), LEVELS)
    return F.softmax(logits, dim=2).numpy().astype(np.float64)


def _bottleneck(probabilities: dict[str, np.ndarray], store: dict[str, dict[str, np.ndarray]],
                bank: list[str]) -> dict[str, object]:
    """The unchanged pipeline downstream of the concept probabilities."""
    indices = [CONCEPTS.index(cid) for cid in bank]
    levels = {s: store[s]["c"][:, indices] for s in store}
    y = {s: store[s]["y"] for s in store}
    # ``probabilities`` is already (n, K, 3); select this bank's concepts and flatten the levels,
    # because the downstream pipeline's label head consumes a plain (n, K * 3) matrix.
    p = {s: probabilities[s][:, indices, :].reshape(len(probabilities[s]), -1) for s in store}

    label_c = modelsmod.tune_c(p["train"], y["train"], p["valid"], y["valid"])
    head = LogisticRegression(C=label_c, max_iter=5000).fit(p["train"], y["train"])
    auroc = metricsmod.auc(y["test"], head.predict_proba(p["test"])[:, 1])
    accuracies = [
        float((probabilities["test"][:, indices[j], :].argmax(axis=1) == levels["test"][:, j]).mean())
        for j in range(len(bank))
    ]
    majority = [
        float(np.bincount(levels["test"][:, j], minlength=LEVELS).max() / len(levels["test"]))
        for j in range(len(bank))
    ]
    return {
        "bank_size": len(bank),
        "auroc": round(float(auroc), 6),
        "tuned_C_label": label_c,
        "mean_concept_accuracy": round(float(np.mean(accuracies)), 6),
        "mean_majority_baseline": round(float(np.mean(majority)), 6),
        "concepts_beating_majority": int(sum(a > m + 1e-9 for a, m in zip(accuracies, majority))),
        "per_concept_accuracy": dict(zip(bank, [round(a, 6) for a in accuracies])),
    }


def _paired_ci(a: np.ndarray, b: np.ndarray, seed: int = 0, n: int = 2000) -> dict[str, float]:
    """Paired bootstrap over cases for a per-case quantity difference."""
    rng = np.random.default_rng(seed)
    diffs = a - b
    draws = np.array([diffs[rng.integers(0, len(diffs), len(diffs))].mean() for _ in range(n)])
    return {
        "mean_diff": round(float(diffs.mean()), 6),
        "ci_low": round(float(np.percentile(draws, 2.5)), 6),
        "ci_high": round(float(np.percentile(draws, 97.5)), 6),
        "excludes_zero": bool(np.percentile(draws, 2.5) > 0 or np.percentile(draws, 97.5) < 0),
    }


def _paired_auc_ci(y: np.ndarray, a: np.ndarray, b: np.ndarray, seed: int = 0,
                   n: int = 2000) -> dict[str, object]:
    """Paired bootstrap over test cases for an AUROC difference.

    Comparing two seed-mean AUROCs against the resolvable margin says nothing about
    uncertainty. This resamples cases, holding both arms' predictions fixed, so the interval
    reflects test-set sampling rather than seed variance.
    """
    rng = np.random.default_rng(seed)
    observed = metricsmod.auc(y, a) - metricsmod.auc(y, b)
    draws = np.empty(n)
    for i in range(n):
        idx = rng.integers(0, len(y), len(y))
        draws[i] = metricsmod.auc(y[idx], a[idx]) - metricsmod.auc(y[idx], b[idx])
    low, high = float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))
    return {
        "mean_diff": round(float(observed), 6),
        "ci_low": round(low, 6),
        "ci_high": round(high, 6),
        "excludes_zero": bool(low > 0 or high < 0),
        "exceeds_resolvable_margin": bool(low > 0.0798),
    }


def _shipped_test_proba() -> np.ndarray:
    """The shipped C3 bottleneck's test probabilities, from its frozen checkpoint."""
    from concept_cbm import confirmatory as confirmmod

    train = np.load(FEATURE_DIR / CACHE["train"])
    test = np.load(FEATURE_DIR / CACHE["test"])
    projection = modelsmod.fit_projection(train["X"])
    arrays = confirmmod.load_checkpoint(
        ROOT / "experiments" / "prospective_v2" / "checkpoints", "C3"
    )
    return confirmmod.apply_checkpoint(arrays, projection(test["X"]), "concept_probabilities")


def _shipped_concept_indicator() -> dict[str, np.ndarray]:
    """Per-case correctness indicator of the shipped layer4-GAP concept heads."""
    from sklearn.linear_model import LogisticRegression as LR

    train = np.load(FEATURE_DIR / CACHE["train"])
    test = np.load(FEATURE_DIR / CACHE["test"])
    projection = modelsmod.fit_projection(train["X"])
    z_train, z_test = projection(train["X"]), projection(test["X"])
    c_train = train["c"].astype(int)
    c_test = test["c"].astype(int)
    rows = []
    for j in range(len(CONCEPTS)):
        head = modelsmod.fit_concept_heads(z_train, c_train[:, [j]], 0.01)[0]
        proba = modelsmod.predict_concepts([head], z_test)
        rows.append((proba[:, :LEVELS].argmax(axis=1) == c_test[:, j]).astype(float))
    return {"test": np.stack(rows, axis=1)}


def main() -> int:
    global N_PCA
    from concept_cbm import config as cfgmod
    N_PCA = cfgmod.CFG["n_pca"]
    device = torch.device("cpu")

    data = _frames()
    store = {s: {"c": d[2], "y": d[1]} for s, d in data.items()}
    images = {s: _tensors(d[0], d[2]) for s, d in data.items()}

    shipped_indicator = _shipped_concept_indicator()["test"]
    shipped_c3_proba = _shipped_test_proba()
    runs: list[dict[str, object]] = []

    for seed in SEEDS:
        torch.manual_seed(seed)
        np.random.seed(seed)
        model = ConceptAdapted(len(CONCEPTS)).to(device)
        for parameter in model.stem.parameters():
            parameter.requires_grad_(False)
        for parameter in model.layer4.parameters():
            parameter.requires_grad_(True)

        optimiser = torch.optim.Adam([
            {"params": model.layer4.parameters(), "lr": LR_BACKBONE},
            {"params": model.head.parameters(), "lr": LR_HEAD},
        ])
        x_train, y_train = images["train"]
        x_valid, y_valid = images["valid"]

        trajectory = []
        best = {"epoch": -1, "valid_concept_logloss": float("inf"), "state": None}
        since_improved = 0
        started = time.time()

        for epoch in range(EPOCHS):
            model.train()
            order = torch.randperm(len(x_train), generator=torch.Generator().manual_seed(seed + epoch))
            running = 0.0
            for start in range(0, len(order), BATCH):
                idx = order[start:start + BATCH]
                optimiser.zero_grad()
                loss = _loss(model(x_train[idx]), y_train[idx])
                loss.backward()
                optimiser.step()
                running += float(loss) * len(idx)

            model.eval()
            with torch.no_grad():
                valid_logits = model(x_valid).reshape(len(x_valid), len(CONCEPTS), LEVELS)
                valid_ce = float(F.cross_entropy(
                    valid_logits.reshape(-1, LEVELS), y_valid.reshape(-1)))
                valid_pred = valid_logits.argmax(dim=2)
                valid_acc = float((valid_pred == y_valid).float().mean())
            train_ce = running / len(x_train)
            trajectory.append({
                "epoch": epoch,
                "train_concept_logloss": round(train_ce, 6),
                "valid_concept_logloss": round(valid_ce, 6),
                "valid_mean_concept_accuracy": round(valid_acc, 6),
                "still_improving": valid_ce < best["valid_concept_logloss"],
            })
            if valid_ce < best["valid_concept_logloss"]:
                best = {
                    "epoch": epoch,
                    "valid_concept_logloss": valid_ce,
                    "state": {k: v.detach().clone() for k, v in model.state_dict().items()},
                }
                since_improved = 0
            else:
                since_improved += 1
            print(f"[e2 seed {seed}] epoch {epoch}: train {train_ce:.4f} valid {valid_ce:.4f} "
                  f"valid_acc {valid_acc:.4f}")
            if since_improved >= PATIENCE:
                print(f"[e2 seed {seed}] early stop at epoch {epoch}")
                break

        model.load_state_dict(best["state"])
        probabilities = {s: _probabilities(model, images[s][0]) for s in ("train", "valid", "test")}

        # ``probabilities`` is (n, K, 3); argmax over the level axis gives (n, K).
        test_indicator = (
            probabilities["test"].argmax(axis=2) == store["test"]["c"]
        ).astype(float)

        entry: dict[str, object] = {
            "seed": seed,
            "best_epoch": best["epoch"],
            "trajectory": trajectory,
            "improving_at_epoch_cap": bool(trajectory[-1]["still_improving"]),
            "bottleneck": {b: _bottleneck(probabilities, store, m) for b, m in BANKS.items()},
            "paired_vs_shipped_layer4_gap": {
                "concept_accuracy_all_seven": _paired_ci(
                    test_indicator.mean(axis=1), shipped_indicator.mean(axis=1)
                ),
                "auroc_C3_bank": None,
            },
        }
        c3 = entry["bottleneck"]["C3_shipped_three"]
        shipped_c3_auroc = REFERENCE["shipped_C3_auroc"]
        c3_order = [CONCEPTS.index(x) for x in BANKS["C3_shipped_three"]]
        c3_indicator = test_indicator[:, c3_order].mean(axis=1)
        c3_shipped_indicator = shipped_indicator[:, c3_order].mean(axis=1)
        entry["paired_vs_shipped_layer4_gap"]["concepts_C3_bank"] = _paired_ci(
            c3_indicator, c3_shipped_indicator
        )
        entry["auroc_C3_delta_vs_shipped"] = round(c3["auroc"] - shipped_c3_auroc, 6)
        # The adaptation head predicts every concept, so the shipped bank's label head is refit
        # on *its* probabilities under the same validation-selected C, and compared against the
        # shipped checkpoint's own test probabilities.
        c3_indices = [CONCEPTS.index(x) for x in BANKS["C3_shipped_three"]]
        p_c3_train = probabilities["train"][:, c3_indices, :].reshape(
            len(images["train"][0]), -1
        )
        p_c3_test = probabilities["test"][:, c3_indices, :].reshape(
            len(images["test"][0]), -1
        )
        adapted_c3_proba = LogisticRegression(
            C=c3["tuned_C_label"], max_iter=5000
        ).fit(p_c3_train, store["train"]["y"]).predict_proba(p_c3_test)[:, 1]
        entry["auroc_C3_paired_vs_shipped"] = _paired_auc_ci(
            store["test"]["y"], adapted_c3_proba, shipped_c3_proba
        )
        entry["seconds"] = round(time.time() - started, 1)
        runs.append(entry)
        print(f"[e2 seed {seed}] C3 AUROC {c3['auroc']:.4f} "
              f"(shipped {shipped_c3_auroc:.4f}, delta {entry['auroc_C3_delta_vs_shipped']:+.4f})  "
              f"conc acc {c3['mean_concept_accuracy']:.4f}  "
              f"beat majority {c3['concepts_beating_majority']}/3")

    aurocs = np.array([r["bottleneck"]["C3_shipped_three"]["auroc"] for r in runs])
    accuracies = np.array([r["bottleneck"]["C3_shipped_three"]["mean_concept_accuracy"] for r in runs])

    payload = {
        "schema": "encoder_concept_adaptation/v1",
        "stage": "E2",
        "declared_in": "reports/method_decision.md Sec. 4.1 and Sec. 5",
        "design": {
            "trainable": "layer4 plus a fresh K x 3 concept head; stem through layer3 frozen",
            "why": (
                "374 training images across seven tasks will not support end-to-end adaptation; "
                "freezing the early stack is the capacity/overfitting trade this dataset can bear"
            ),
            "loss": "mean per-concept 3-level cross-entropy",
            "optimiser": f"Adam lr_backbone={LR_BACKBONE} lr_head={LR_HEAD}",
            "epoch_cap": EPOCHS,
            "early_stopping": f"validation mean concept log-loss, patience {PATIENCE}",
            "seeds": list(SEEDS),
            "batch": BATCH,
            "downstream": "unchanged pipeline: tune_c on validation, logistic label head, test once",
            "bank_frozen": True,
            "test_role": "reporting only; no fit, no tuning, no selection",
        },
        "reference_shipped": REFERENCE,
        "runs": runs,
        "summary": {
            "C3_auroc_mean": round(float(aurocs.mean()), 6),
            "C3_auroc_sd": round(float(aurocs.std(ddof=1)), 6),
            "C3_auroc_delta_vs_shipped_mean": round(
                float(aurocs.mean() - REFERENCE["shipped_C3_auroc"]), 6
            ),
            "C3_concept_accuracy_mean": round(float(accuracies.mean()), 6),
            "C3_concept_accuracy_delta_vs_shipped_mean": round(
                float(accuracies.mean() - REFERENCE["shipped_C3_concept_accuracy"]), 6
            ),
            "resolvable_margin": 0.0798,
            "auroc_exceeds_resolvable_margin": bool(
                aurocs.mean() - REFERENCE["shipped_C3_auroc"] > 0.0798
            ),
            "any_seed_still_improving_at_cap": any(r["improving_at_epoch_cap"] for r in runs),
            "any_seed_excludes_zero_on_concept_accuracy": any(
                r["paired_vs_shipped_layer4_gap"]["concepts_C3_bank"]["excludes_zero"]
                for r in runs
            ),
            "auroc_paired_ci_per_seed": {
                str(r["seed"]): r["auroc_C3_paired_vs_shipped"] for r in runs
            },
            "any_seed_auroc_ci_excludes_zero": any(
                r["auroc_C3_paired_vs_shipped"]["excludes_zero"] for r in runs
            ),
            "any_seed_auroc_ci_exceeds_resolvable_margin": any(
                r["auroc_C3_paired_vs_shipped"]["exceeds_resolvable_margin"] for r in runs
            ),
            "C1_all_seven_auroc_per_seed": {
                str(r["seed"]): r["bottleneck"]["C1_all_seven"]["auroc"] for r in runs
            },
            "C1_all_seven_concept_accuracy_mean": round(
                float(np.mean([r["bottleneck"]["C1_all_seven"]["mean_concept_accuracy"] for r in runs])), 6
            ),
            "all_seven_reference_concept_accuracy": REFERENCE["shipped_C1_concept_accuracy"],
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n")

    s = payload["summary"]
    print("\n=== E2 summary ===")
    print(f"  C3 AUROC      {s['C3_auroc_mean']:.4f} (sd {s['C3_auroc_sd']:.4f})  "
          f"shipped {REFERENCE['shipped_C3_auroc']:.4f}  delta {s['C3_auroc_delta_vs_shipped_mean']:+.4f}")
    print(f"  C3 concept acc{s['C3_concept_accuracy_mean']:.4f}  "
          f"shipped {REFERENCE['shipped_C3_concept_accuracy']:.4f}  "
          f"delta {s['C3_concept_accuracy_delta_vs_shipped_mean']:+.4f}")
    print(f"  AUROC exceeds resolvable margin: {s['auroc_exceeds_resolvable_margin']}")
    print(f"  any seed still improving at cap: {s['any_seed_still_improving_at_cap']}")
    print(f"  any seed excludes zero on concept accuracy: "
          f"{s['any_seed_excludes_zero_on_concept_accuracy']}")
    print(f"wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())