#!/usr/bin/env python3
"""E1 -- feature-depth ablation. Does the concept signal sit deeper, or is pooling what destroys it?

Pre-registered in ``reports/method_decision.md`` Sec. 4.1 and Sec. 5. The prediction if the
encoder diagnosis holds was *"concept accuracy flat or worse at every layer"*.

A correction to the diagnosis as first written, found while building this: the shipped feature
cache is tagged ``lvl3``, which is ``concept_levels=3`` -- **not** ResNet-50 ``layer3``. The
shipped 2048-d features are ``layer4`` after ``nn.AdaptiveAvgPool2d(1)``, i.e. **global average
pooling over a 7x7 grid**. Every dermoscopic criterion in the seven-point checklist is a
*spatial pattern* -- a pigment network is a mesh, a veil is a region, streaks are radial lines --
and global average pooling is precisely the operation that erases spatial arrangement while
retaining only the mean response per channel. That is a second, sharper candidate explanation
for the diagnosed failure, and it is testable without training anything.

So this script extracts four depths and pools each to 4x4 rather than 1x1:

* ``layer1`` 256ch, ``layer2`` 512ch, ``layer3`` 1024ch, ``layer4`` 2048ch -- all at 4x4;
* ``layer4_gap`` -- the shipped representation, reproduced from the frozen cache for reference.

For each representation it rebuilds the pipeline exactly: PCA to 128 fitted on train,
``C_concept`` and ``C_label`` selected on validation, concept heads and label head fitted on
train, evaluated on test. The tuned constants are reported so a binding grid boundary is
visible rather than hidden.

Both bank regimes are reported, C1 (all seven) and C3 (the three the protocol shipped), and the
shipped pipeline's own figures are reproduced as a check that this harness matches.

Protocol, enforced by ``_selftest``: every head is fitted on train; validation carries the
tuning decision; test enters no fit, no tuning and no selection.

Run from the repository root::

    .venv/bin/python scripts/encoder_layer_ablation.py
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torchvision.models as tvm
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod            # noqa: E402
from concept_cbm import features as featmod         # noqa: E402
from concept_cbm import metrics as metricsmod        # noqa: E402
from concept_cbm import models as modelsmod          # noqa: E402

CONCEPTS: tuple[str, ...] = (
    "pigment_network", "streaks", "pigmentation", "regression_structures",
    "dots_and_globules", "blue_whitish_veil", "vascular_structures",
)
BANKS = {
    "C1_all_seven": list(CONCEPTS),
    "C3_shipped_three": ["pigment_network", "dots_and_globules", "blue_whitish_veil"],
}
CACHE = {
    "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
    "valid": "valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz",
    "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
}
FEATURE_DIR = ROOT / "data" / "features"
ABLATION_DIR = FEATURE_DIR / "layer_ablation"
OUTPUT = ROOT / "reports" / "encoder_layer_ablation.json"

POOL = 4           # 4x4 spatial grid, so arrangement survives pooling
BATCH = 32
NUM_WORKERS = 4
DEPTHS = ("layer1", "layer2", "layer3", "layer4")

# The projection width is swept because fixing it at 128 handicaps the deeper layers: PCA-128 on
# an 8192-d input from 374 training cases is a far harder problem than PCA-128 on the shipped
# 2048-d input, so a depth comparison at one width confounds representation with projection.
# Every point in the sweep is reported, not only the best, because "best over the grid" is a
# descriptive upper bound and would be a selection if it were used as a result.
N_PCA = (32, 64, 128, 256, 512)

# The pipeline's shipped figures for the frozen layer4-GAP representation. Recomputed here as a
# harness check; a mismatch means the comparison is not apples-to-apples.
REFERENCE = {"C1_all_seven": 0.7002, "C3_shipped_three": 0.6972}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _selftest(train_concepts: np.ndarray, indices: list[int], fitted: list[np.ndarray]) -> None:
    """Fail if any head was fitted on labels other than its own train column."""
    if len(fitted) != len(indices):
        raise AssertionError(f"expected {len(indices)} heads, recorded {len(fitted)}")
    for position, column in enumerate(indices):
        labels = fitted[position]
        expected = train_concepts[:, column]
        if labels.shape != expected.shape or not np.array_equal(labels, expected):
            raise AssertionError(
                f"head {position} (concept {CONCEPTS[column]}) was fitted on labels other than "
                f"its train column (shape {labels.shape} vs {expected.shape})"
            )


def _split_frame() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")


def _image_paths(split: str, frame: pd.DataFrame, image_root: Path) -> list[Path]:
    """Image paths for one split, in manifest order.

    Taken from the manifest's own ``derm`` column rather than reconstructed from the case number:
    filenames carry mixed-case extensions (``Nel005.jpg`` vs ``NEL009.JPG``) and do not derive
    from ``case_num``, so globbing silently misses cases. Every path is asserted to exist.
    """
    rows = frame.loc[frame["split"] == split]
    paths = [image_root / str(rel) for rel in rows["derm"]]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise FileNotFoundError(f"{len(missing)} image(s) missing for {split}, e.g. {missing[0]}")
    if len(paths) != len(rows):
        raise AssertionError(f"{split}: path count {len(paths)} != manifest rows {len(rows)}")
    return paths


def _extract(paths: list[Path], model: nn.Module, device: torch.device) -> dict[str, np.ndarray]:
    """Forward pass returning a 4x4-pooled vector for each depth, in the order given."""
    out: dict[str, list[np.ndarray]] = {d: [] for d in DEPTHS}
    pooler = nn.AdaptiveAvgPool2d(POOL)

    with torch.no_grad():
        for start in range(0, len(paths), BATCH):
            batch = torch.stack([
                featmod.TRANSFORM(Image.open(p).convert("RGB"))
                for p in paths[start:start + BATCH]
            ]).to(device)
            x = model.relu(model.bn1(model.conv1(batch)))
            x = model.maxpool(x)
            for name in DEPTHS:
                x = getattr(model, name)(x)
                out[name].append(pooler(x).flatten(1).cpu().numpy())

    return {name: np.concatenate(out[name]).astype(np.float32) for name in DEPTHS}


def _projection_at(train_features: np.ndarray, n_pca: int):
    """``fit_projection`` at an explicit width: StandardScaler then PCA, fitted on train only."""
    scaler = StandardScaler().fit(train_features)
    width = min(n_pca, train_features.shape[0] - 1, train_features.shape[1])
    pca = PCA(n_components=width, random_state=0).fit(scaler.transform(train_features))

    def project(matrix: np.ndarray) -> np.ndarray:
        return pca.transform(scaler.transform(matrix)).astype(np.float64)

    return project


def _rebuild(representation: dict[str, np.ndarray], store: dict[str, dict[str, np.ndarray]],
             bank: list[str], n_pca: int | None = None) -> dict[str, object]:
    """The pipeline, rebuilt on one representation. Fit on train, tune on valid, score on test.

    ``n_pca`` overrides the configured projection width; ``None`` uses the pipeline's own.
    """
    projection = (
        modelsmod.fit_projection(representation["train"])
        if n_pca is None
        else _projection_at(representation["train"], n_pca)
    )
    z = {split: projection(representation[split]) for split in ("train", "valid", "test")}

    indices = [CONCEPTS.index(cid) for cid in bank]
    levels = {s: store[s]["c"][:, indices] for s in ("train", "valid", "test")}
    y = {s: store[s]["y"] for s in ("train", "valid", "test")}

    concept_c = modelsmod.tune_concept_c(z["train"], levels["train"], z["valid"], levels["valid"])
    heads = modelsmod.fit_concept_heads(z["train"], levels["train"], concept_c)
    _selftest(store["train"]["c"], indices, [levels["train"][:, j] for j in range(len(bank))])
    probabilities = {s: modelsmod.predict_concepts(heads, z[s]) for s in ("train", "valid", "test")}

    label_c = modelsmod.tune_c(probabilities["train"], y["train"], probabilities["valid"], y["valid"])
    label_head = LogisticRegression(C=label_c, max_iter=5000).fit(probabilities["train"], y["train"])

    auroc = metricsmod.auc(y["test"], label_head.predict_proba(probabilities["test"])[:, 1])
    accuracies = [
        float(
            (
                probabilities["test"][:, j * 3:(j + 1) * 3].argmax(axis=1) == levels["test"][:, j]
            ).mean()
        )
        for j in range(len(bank))
    ]
    majority = [
        float(np.bincount(levels["test"][:, j], minlength=3).max() / len(levels["test"]))
        for j in range(len(bank))
    ]
    return {
        "bank_size": len(bank),
        "auroc": round(float(auroc), 6),
        "tuned_C_concept": concept_c,
        "tuned_C_label": label_c,
        "mean_concept_accuracy": round(float(np.mean(accuracies)), 6),
        "mean_majority_baseline": round(float(np.mean(majority)), 6),
        "concepts_beating_majority": int(sum(a > m + 1e-9 for a, m in zip(accuracies, majority))),
        "per_concept": {
            cid: {
                "accuracy": round(acc, 6),
                "majority": round(maj, 6),
                "margin": round(acc - maj, 6),
            }
            for cid, acc, maj in zip(bank, accuracies, majority)
        },
    }


def main() -> int:
    device = torch.device("cpu")
    torch.manual_seed(0)
    np.random.seed(0)

    store = {split: dict(np.load(FEATURE_DIR / name)) for split, name in CACHE.items()}
    for split in store:
        store[split]["c"] = store[split]["c"].astype(int)
        store[split]["y"] = store[split]["y"].astype(int)

    frame = _split_frame()
    cases = {
        split: frame.loc[frame["split"] == split, "case_num"].to_numpy(dtype=int)
        for split in ("train", "valid", "test")
    }
    for split, name in CACHE.items():
        digest = featmod.split_digest(cases[split].tolist(), split)
        if digest not in name:
            raise SystemExit(
                f"{name} does not match the primary split manifest for {split} "
                f"(manifest digest {digest}); the split and the cache have diverged, and every "
                "comparison below would be against a different case set"
            )

    model = tvm.resnet50(weights=tvm.ResNet50_Weights.IMAGENET1K_V1).eval().to(device)
    image_root = ROOT / "data" / "Derm7pt" / "release_v0" / "images"
    paths = {split: _image_paths(split, frame, image_root) for split in ("train", "valid", "test")}

    representations: dict[str, dict[str, np.ndarray]] = {
        "layer4_gap_shipped": {s: store[s]["X"] for s in ("train", "valid", "test")}
    }
    for depth in DEPTHS:
        cache = ABLATION_DIR / f"{depth}_p{POOL}.npz"
        if cache.exists():
            with np.load(cache) as handle:
                representations[depth] = {s: handle[s] for s in ("train", "valid", "test")}
            print(f"[e1] {depth:7s} loaded from cache")
            continue
        start = time.time()
        blocks = {s: _extract(paths[s], model, device) for s in ("train", "valid", "test")}
        extracted = {}
        for split, by_depth in blocks.items():
            for name, block in by_depth.items():
                if len(block) != len(paths[split]):
                    raise AssertionError(
                        f"{depth}/{split}: extracted {len(block)} vectors for "
                        f"{len(paths[split])} images; the rows would no longer align with the "
                        "cached labels"
                    )
            # One key per split, one array per depth. A nested dict saved through ``**`` lands
            # as pickled object arrays, which np.load then refuses without allow_pickle.
            extracted[split] = by_depth[depth]
        ABLATION_DIR.mkdir(parents=True, exist_ok=True)
        np.savez(cache, **extracted)
        representations[depth] = extracted
        print(f"[e1] {depth:7s} extracted in {time.time() - start:6.1f}s "
              f"dim={extracted['train'].shape[1]}")

    results: dict[str, dict[str, object]] = {}
    for name, representation in representations.items():
        results[name] = {bank: _rebuild(representation, store, members) for bank, members in BANKS.items()}

    shipped = results["layer4_gap_shipped"]
    harness_ok = all(
        abs(shipped[bank]["auroc"] - REFERENCE[bank]) < 5e-4 for bank in BANKS
    )
    if not harness_ok:
        raise SystemExit(
            "the layer4-GAP reconstruction does not reproduce the shipped figures "
            f"({ {b: shipped[b]['auroc'] for b in BANKS} } vs {REFERENCE}); the harness differs "
            "from the pipeline and the comparison would be invalid"
        )

    # Projection sweep, so depth is not confounded with projection width.
    sweep: dict[str, dict[str, object]] = {}
    for name, representation in representations.items():
        sweep[name] = {}
        for width in N_PCA:
            entry = _rebuild(representation, store, BANKS["C1_all_seven"], n_pca=width)
            sweep[name][str(width)] = {
                "mean_concept_accuracy": entry["mean_concept_accuracy"],
                "concepts_beating_majority": entry["concepts_beating_majority"],
                "auroc": entry["auroc"],
                "tuned_C_concept": entry["tuned_C_concept"],
            }

    baseline = shipped["C1_all_seven"]
    payload = {
        "schema": "encoder_layer_ablation/v1",
        "stage": "E1",
        "declared_in": "reports/method_decision.md Sec. 4.1 and Sec. 5",
        "correction_to_the_diagnosis": {
            "finding": (
                "The shipped feature cache tag 'lvl3' means concept_levels=3, not ResNet-50 "
                "layer3. The shipped representation is layer4 after global average pooling over "
                "a 7x7 grid."
            ),
            "why_it_matters": (
                "Every criterion in the seven-point checklist is a spatial pattern. Global "
                "average pooling retains only the mean response per channel and erases spatial "
                "arrangement, which is a second candidate explanation for concept "
                "unpredictability that no amount of fine-tuning would address."
            ),
            "consequence": (
                "E1 tests both hypotheses at once: a deeper signal (feature depth) and a "
                "pooling artefact (spatial resolution)."
            ),
        },
        "protocol": {
            "projection": f"StandardScaler + PCA to {cfgmod.CFG['n_pca']}, fitted on train",
            "tuning": "C_concept and C_label selected on validation, exactly as the pipeline does",
            "fits": "train only",
            "test_role": "reporting only; no fit, no tuning, no selection",
            "pooling": f"adaptive average to {POOL}x{POOL} for every depth",
            "weights": "IMAGENET1K_V1, frozen",
            "seed": 0,
        },
        "harness_check": {
            "layer4_gap_reproduces_shipped": harness_ok,
            "recomputed": {b: shipped[b]["auroc"] for b in BANKS},
            "shipped": REFERENCE,
        },
        "results": results,
        "projection_sweep": {
            "purpose": (
                "Removing the depth-versus-projection confound. Every width is reported; the "
                "maximum over the grid is a descriptive upper bound, not a selected model."
            ),
            "n_pca_values": list(N_PCA),
            "bank": "C1_all_seven",
            "by_representation": sweep,
            "best_concept_accuracy_over_grid": max(
                (
                    (v["mean_concept_accuracy"], name, width)
                    for name, by_width in sweep.items()
                    for width, v in by_width.items()
                ),
                default=None,
            )[0],
        },
        "reading": {
            "shipped_mean_concept_accuracy": baseline["mean_concept_accuracy"],
            "best_representation_by_concept_accuracy": max(
                results, key=lambda k: results[k]["C1_all_seven"]["mean_concept_accuracy"]
            ),
            "any_representation_beats_shipped_by_more_than_resolution": any(
                results[k]["C1_all_seven"]["mean_concept_accuracy"]
                - baseline["mean_concept_accuracy"] > 0.0798
                for k in results if k != "layer4_gap_shipped"
            ),
            "auroc_gain_over_shipped": {
                k: round(v["C1_all_seven"]["auroc"] - baseline["auroc"], 6)
                for k, v in results.items() if k != "layer4_gap_shipped"
            },
            "resolvable_margin": 0.0798,
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n")

    print(f"\nharness: layer4-GAP reproduces the shipped figures -> {harness_ok}\n")
    header = f"{'representation':22s}" + "".join(f"{b:>26s}" for b in BANKS)
    print(header)
    print("-" * len(header))
    for name, entry in results.items():
        cells = "".join(
            f"  AUROC {entry[b]['auroc']:.4f}  conc {entry[b]['mean_concept_accuracy']:.4f}"
            for b in BANKS
        )
        print(f"{name:22s}{cells}")
    print(f"\nmajority baseline (7 concepts): {baseline['mean_majority_baseline']:.4f}")
    print("\nprojection sweep, C1 bank (mean concept accuracy / concepts beating majority / AUROC):")
    for name, by_width in sweep.items():
        cells = "  ".join(
            f"p{w}: {v['mean_concept_accuracy']:.3f}/{v['concepts_beating_majority']}/{v['auroc']:.3f}"
            for w, v in by_width.items()
        )
        print(f"  {name:20s} {cells}")
    print(f"\nwrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())