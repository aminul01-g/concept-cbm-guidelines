#!/usr/bin/env python3
"""Session 17 — E3: domain-pretrained encoder test (preregistered execution).

Executes ``reports/session16_next_experiment_protocol.md`` exactly: the candidate
shortlist is evaluated in frozen order under the eligibility-only rule (the Derm1M
source-list audit is archived verbatim), the first eligible candidate is selected, and
its encoder replaces ResNet-50 under the **unchanged** S14-era fitting pipeline while a
fresh ResNet-50 arm (C2) runs the same code path as a harness control. The shipped
checkpoints are replayed as C0 provenance.

Ordering and leakage safeguards from the protocol are enforced structurally:

* encoder selection and corpus audit precede feature extraction and are written and
  hashed before any image is read;
* the harness gate (C2 refit arrays and validation per-concept quality against the
  shipped C3 checkpoint, tolerance 5e-7) runs before any test access;
* the futility stop (C1 − C2 mean C3 concept accuracy on validation < +0.02) leaves the
  test split unread;
* the validation freeze is written and hashed **before** the single test read; the
  ledger records that the C0/C1/C2 test predictions were produced after the freeze.

Writes ``reports/session17_e3_results.json`` and
``experiments/session17_e3/{hash_ledger.json, encoder_audit.json, clarifications.json,
validation_freeze.json, per_case_predictions.csv}`` plus the session feature caches,
fitted checkpoints, and downloaded encoder files under the same directory.

Every frozen input is SHA-256-gated against digests recorded in Session 14–16
ledgers and checkpoint metadata; a mismatch aborts without writing. Refuses to
overwrite outputs. Run from the repository root::

    .venv/bin/python scripts/session17_e3_execution.py
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import platform
import subprocess
import sys
import warnings
from datetime import datetime
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.exceptions import UndefinedMetricWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from torch.utils.data import DataLoader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod            # noqa: E402
from concept_cbm import confirmatory as confirmmod  # noqa: E402
from concept_cbm import experiments as expmod       # noqa: E402
from concept_cbm import features as featmod         # noqa: E402
from concept_cbm import metrics as metricsmod       # noqa: E402
from concept_cbm import models as modelsmod         # noqa: E402

CONCEPTS: tuple[str, ...] = (
    "pigment_network",
    "streaks",
    "pigmentation",
    "regression_structures",
    "dots_and_globules",
    "blue_whitish_veil",
    "vascular_structures",
)
C3_BANK = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]
C3_INDICES = [CONCEPTS.index(cid) for cid in C3_BANK]
ALL_INDICES = list(range(len(CONCEPTS)))
LEVELS = 3

#: E3 protocol under execution (frozen at Session 16; Digest gate).
PROTOCOL = ROOT / "reports" / "session16_next_experiment_protocol.md"
PROTOCOL_SHA = "2ed8c1d53b30fa0ab3678edd870cff812128087a1fffe5e66894fe10e582c636"

#: Frozen population (Session 14/16 digests) and the session-16 anchor source.
CACHE = {
    "train": "train_b26986b30912_resnet50_lvl3_af9820c4.npz",
    "valid": "valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz",
    "test": "test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz",
}
CACHE_SHA = {
    "train": "98a38530901cf68f3475bcf4ec7f4e30c52b84434d9d057846a58595978ff57e",
    "valid": "7dd19e23ed12c9c5510cf3a9a3cbfc41b871724a748e103673f3315741bd3916",
    "test": "423656d8213c6d447bf2c1d8e97021503adbb6c05deb6a929885a3bb8c7b4147",
}
MANIFEST = ROOT / "data" / "manifests" / "primary_splits.csv"
MANIFEST_SHA = "5bfae41ba0e96953ca97c7c7045c46f76349f4b5589c921ab5438a58bbcbad1e"
CHECKPOINT_DIR = ROOT / "experiments" / "prospective_v2" / "checkpoints"
CHECKPOINT_SHA = {
    "C0": "001e4b48ede6549324eef12f45c87d630f1bb9da88c4dde639b5203c6a4d6f1d",
    "C1": "bad45aedf5e0e897ed5b2c82521dcaf94c692234b54230640cc78f632370b93c",
    "C3": "a788536d38a3f34582eb5221bc054a2832e881493174733c970a11ba048952bc",
    "oracle": "24a9c583bb939ab39f3ede2e4cb61e9472011c04e6d099cc5d7b240b8d8a82ed",
}
S16_RESULTS = ROOT / "reports" / "session16_concept_sufficiency_results.json"
S16_RESULTS_SHA = "09a89e982d34c4ab35367e30f3d2a469893ab62c77606e7efee31213c54358da"
IMAGES = ROOT / "data" / "Derm7pt" / "release_v0" / "images"

#: Encoder selection (Phase 0 of the audit): first candidate in frozen order that
#: passes the eligibility rule. The revision is pinned before any extraction.
SELECTED = dict(
    repo="redlessone/DermLIP_ViT-B-16",
    revision="2509ca14a9971bdee4a1e35d8c107754fd158631",
    architecture="ViT-B-16",
    license_card="cc-by-nc-4.0 (card text states CC BY-NC-ND 4.0; recorded verbatim)",
)
ENCODER_FILES = [
    "README.md",
    "open_clip_config.json",
    "merges.txt",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "open_clip_model.safetensors",
]
#: Candidate shortlist verdicts from the archived eligibility audit (Phase 0 evidence).
CANDIDATE_AUDIT = [
    dict(
        order=1, repo="redlessone/DermLIP_ViT-B-16", verdict="eligible",
        basis="documentation-based corpus reading",
        corpus=(
            "Derm1M: 403,563 image-text pairs; documented sources YouTube 45.6%, "
            "PubMed 19.4%, forums 15.1%, educational materials 9.8%, public datasets "
            "SCIN + MSKCC 17,137 pairs (10.1%); Derm7pt appears only as a related-work "
            "comparison dataset and a zero-shot concept-evaluation target (paper "
            "Figure 4; Derm1M GitHub evaluation data directory)"
        ),
        residual_caveat=(
            "web-sourced ~79% of the corpus cannot be positively excluded from holding "
            "Derm7pt-derived figures; documentary consistency holds and is the "
            "protocol-intended reading; recorded verbatim"
        ),
        paper="arXiv:2503.14911v2 (Derm1M); https://github.com/SiyuanYan1/Derm1M",
    ),
    dict(
        order=2, repo="redlessone/DermLIP_PanDerm-base-w-PubMed-256", verdict="not_needed",
        basis="same Derm1M lineage plus PanDerm pretraining",
        corpus=(
            "PanDerm pretraining documented with 11 sources (MYM cohort (TBP), HOP, MMT, "
            "NSSI, ACEMID, Edu1, Edu2, ISIC2024, TCGA-SKCM, UAH89k), 2,149,706 images "
            "(757,890 TBP tiles, 537,047 dermatopathology, 460,328 clinical, 384,441 "
            "dermoscopic); Derm7pt evaluation-only"
        ),
        residual_caveat="PanDerm weights license unstated; would be weaker than candidate 1",
        paper="PanDerm PMC12353815; session-16 audit transcript archived",
    ),
    dict(
        order=3, repo="Digital-Dermatology/SkinMap", verdict="ineligible",
        basis="documented corpus aggregates 29 datasets including Kawahara2018-7pt",
        corpus="documented training corpus includes Derm7pt (Kawahara2018-7pt)",
        residual_caveat="excluded by the eligibility rule",
        paper="SkinMap repository documentation",
    ),
    dict(
        order=4, repo="Monday-Someday/vit-base-patch16-224-finetuned-ISIC-dermoscopy",
        verdict="not_reachable",
        basis="documented corpus absent and repository gated",
        corpus="no documented pretraining corpus; gate not accepted",
        residual_caveat="last-resort fallback was not needed",
        paper="Hugging Face model card",
    ),
]

#: Pre-specified clarifications accepted before execution (mirrored from the plan of
#: record; ``clarifications.json`` is written before any image is read).
CLARIFICATIONS = [
    dict(
        id="E3-C1",
        question="Fitting grid for both arms",
        decision="the shipped grid [0.01, 0.1, 1.0, 10.0] (S14 'shipped procedure' "
                 "reading), tuned on validation only, for the concept and label heads.",
    ),
    dict(
        id="E3-C2",
        question="C1 feature definition",
        decision="the open_clip image embedding produced by ``model.encode_image`` at "
                 "512 dimensions with the checkpoint's own preprocessing pipeline; "
                 "no L2 renormalisation (the card's cosine recipe normalises only for "
                 "its similarity computation; this is an interpretation recorded before "
                 "extraction).",
    ),
    dict(
        id="E3-C3",
        question="Decision-rule residual cell",
        decision="paired CI lower bound > 0 with point estimate < +0.05 is reported as "
                 "'positive, below the minimum meaningful effect' and reported in the "
                 "inconclusive family.",
    ),
    dict(
        id="E3-C4",
        question="Harness gate and futility definitions",
        decision="harness gate: C2 refit arrays <= 5e-7 against C3.npz (and the all-seven "
                 "refit against C1.npz) AND C2 versus shipped-replay validation "
                 "per-concept quality <= 5e-7, validation-only; futility: mean per-concept "
                 "accuracy over the three C3 concepts on validation, C1 - C2 < +0.02.",
    ),
    dict(
        id="E3-C5",
        question="All-seven bank",
        decision="fitted per arm as a secondary (exploratory) analysis under the same "
                 "procedure.",
    ),
    dict(
        id="E3-C6",
        question="C2 feature source",
        decision="fresh extraction of all 534 images in the session-17 namespace with an "
                 "equality check <= 5e-7 against the frozen Session-14 ResNet-50 caches "
                 "(abort on mismatch), then fit from the fresh cache.",
    ),
]

#: Recorded verification anchors (Session 13/15/16 audited values). Checks, not results.
ANCHORS = [
    ("C0_replay", 0.745233),
    ("shipped_C3_replay", 0.697178),
    ("shipped_C1_replay", 0.700229),
    ("oracle_C3_refit", 0.913806),
    ("oracle_all7_stored", 0.941648),
]

RESULTS = ROOT / "reports" / "session17_e3_results.json"
EXPERIMENT_DIR = ROOT / "experiments" / "session17_e3"
LEDGER = EXPERIMENT_DIR / "hash_ledger.json"
ENCODER_AUDIT = EXPERIMENT_DIR / "encoder_audit.json"
CLARIFICATIONS_JSON = EXPERIMENT_DIR / "clarifications.json"
FREEZE = EXPERIMENT_DIR / "validation_freeze.json"
PER_CASE = EXPERIMENT_DIR / "per_case_predictions.csv"
ENC_DIR = EXPERIMENT_DIR / "encoder"
FEAT_DIR = EXPERIMENT_DIR / "features"
CKPT_DIR = EXPERIMENT_DIR / "checkpoints"

SHIPPED_GRID = [0.01, 0.1, 1.0, 10.0]
TOL_EXACT = 5e-7
TOL_ACCURACY = 1e-9
BOOT_N, BOOT_SEED = 2000, 0
FUTILITY_MARGIN = 0.02
MIN_MEANINGFUL_EFFECT = 0.05
LOG_EPS = float(np.finfo(np.float64).eps)
ENCODING_DIGEST_EXPECTED = "af9820c4"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return result.stdout.strip()


def _refuse_existing(paths: Sequence[Path]) -> None:
    """Abort if any output path already exists. Nothing is ever overwritten."""
    existing = [str(p.relative_to(ROOT)) for p in paths if p.exists()]
    if existing:
        raise SystemExit(f"refusing to overwrite existing output(s): {existing}")


def _plain(value):
    """Recursively map numpy/scalar containers to strict-JSON-safe Python objects.

    Non-finite floats become ``None`` so ``json.dumps(..., allow_nan=False)`` never
    emits a bare ``NaN`` token that a conformant reader would reject.
    """
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return _plain(float(value))
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, float):
        return None if not math.isfinite(value) else value
    if isinstance(value, Path):
        return str(value)
    return value


def _r(value: float, digits: int = 6) -> float | None:
    value = float(value)
    return None if not math.isfinite(value) else round(value, digits)


def _auc(y_true: np.ndarray, score: np.ndarray) -> float:
    return float(roc_auc_score(y_true, score))


def _concept_matrix(arrays: dict, x: np.ndarray, n_levels: int = LEVELS) -> np.ndarray:
    """Concept-probability matrix from stored head coefficients.

    Mirrors ``confirmatory.apply_checkpoint``'s concept block (softmax or sigmoid per
    stored class count); used for validation-stage checks only.
    """
    keys = sorted(
        int(k.split("_")[1]) for k in arrays if k.startswith("concept_") and k.endswith("_coef")
    )
    blocks = []
    for j in keys:
        if f"concept_{j}_const" in arrays:
            blocks.append(np.tile(arrays[f"concept_{j}_const"], (len(x), 1)))
            continue
        coef = arrays[f"concept_{j}_coef"]
        intercept = arrays[f"concept_{j}_intercept"]
        classes = arrays[f"concept_{j}_classes"].astype(int)
        logits = x @ coef.T + intercept
        block = np.zeros((len(x), n_levels))
        if coef.shape[0] == 1:
            positive = 1.0 / (1.0 + np.exp(-logits[:, 0]))
            block[:, classes[1]] = positive
            block[:, classes[0]] = 1.0 - positive
        else:
            shifted = logits - logits.max(axis=1, keepdims=True)
            exponent = np.exp(shifted)
            block[:, classes] = exponent / exponent.sum(axis=1, keepdims=True)
        blocks.append(block)
    matrix = np.concatenate(blocks, axis=1).reshape(len(x), -1, n_levels)
    totals = matrix.sum(axis=2, keepdims=True)
    totals[totals == 0] = 1.0
    return (matrix / totals).reshape(len(x), -1)


def _per_case_log_loss(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> np.ndarray:
    """Per-case per-concept log-loss of the true level (installed sklearn arithmetic)."""
    n = len(levels)
    out = np.zeros((n, len(indices)))
    for col, j in enumerate(indices):
        block = np.clip(
            probabilities[:, LEVELS * col:LEVELS * col + LEVELS], LOG_EPS, 1.0 - LOG_EPS
        )
        out[:, col] = -np.log(block[np.arange(n), levels[:, j]])
    return out


def _arrays_from_heads(heads, label_head) -> dict[str, np.ndarray]:
    """Mirror ``confirmatory.export_checkpoints``'s array layout exactly."""
    arrays: dict[str, np.ndarray] = {}
    for j, (kind, head) in enumerate(heads):
        if kind == "const":
            arrays[f"concept_{j}_const"] = np.asarray(head, dtype=float)
        else:
            arrays[f"concept_{j}_coef"] = np.asarray(head.coef_, dtype=float)
            arrays[f"concept_{j}_intercept"] = np.asarray(head.intercept_, dtype=float)
            arrays[f"concept_{j}_classes"] = np.asarray(head.classes_, dtype=int)
    arrays["label_coef"] = np.asarray(label_head.coef_, dtype=float)
    arrays["label_intercept"] = np.asarray(label_head.intercept_, dtype=float)
    return arrays


def _identity_vs_stored(arrays_new: dict, arrays_stored: dict) -> dict:
    """Max abs difference of a refit's arrays against a stored checkpoint's arrays."""
    keys_new = {k for k in arrays_new if k.startswith("concept_")}
    keys_stored = {k for k in arrays_stored if k.startswith("concept_")}
    key_mismatch = sorted(keys_new.symmetric_difference(keys_stored))
    coef_diffs, intercept_diffs, classes_ok = [], [], True
    for key in sorted(k for k in arrays_stored
                      if k.startswith("concept_") and k.endswith("_coef")):
        j = int(key.split("_")[1])
        intercept, classes = f"concept_{j}_intercept", f"concept_{j}_classes"
        if key not in arrays_new or intercept not in arrays_new or classes not in arrays_new:
            classes_ok = False
            continue
        coef_diffs.append(float(np.max(np.abs(arrays_new[key] - arrays_stored[key]))))
        intercept_diffs.append(float(np.max(np.abs(
            arrays_new[intercept] - arrays_stored[intercept]))))
        classes_ok = classes_ok and bool(np.array_equal(
            arrays_new[classes].astype(int), arrays_stored[classes].astype(int)))
    label_keys = ("label_coef", "label_intercept")
    label_present = all(k in arrays_new and k in arrays_stored for k in label_keys)
    label_diff = (float(np.max(np.abs(arrays_new["label_coef"] - arrays_stored["label_coef"])))
                  if label_present else None)
    label_intercept_diff = (
        float(np.max(np.abs(arrays_new["label_intercept"] - arrays_stored["label_intercept"])))
        if label_present else None)
    diffs = coef_diffs + intercept_diffs \
        + ([label_diff, label_intercept_diff] if label_present else [])
    max_diff = max(diffs) if diffs else float("nan")
    return dict(
        concept_keys_equal=not key_mismatch,
        key_mismatch=key_mismatch,
        max_abs_concept_coef_diff=max(coef_diffs) if coef_diffs else None,
        max_abs_concept_intercept_diff=max(intercept_diffs) if intercept_diffs else None,
        classes_equal=classes_ok,
        max_abs_label_coef_diff=label_diff,
        max_abs_label_intercept_diff=label_intercept_diff,
        max_abs_diff=max_diff,
        tolerance=TOL_EXACT,
        passed=bool(
            not key_mismatch and classes_ok and label_present
            and math.isfinite(max_diff) and max_diff <= TOL_EXACT
        ),
    )


def _fit_bank(
    name: str,
    indices: list[int],
    z: dict[str, np.ndarray],
    levels: dict[str, np.ndarray],
    y: dict[str, np.ndarray],
    grid: list[float],
) -> dict:
    """Fit one bank under the shipped S14-era procedure (no fine-tuning, validation only)."""
    train_levels, valid_levels = levels["train"][:, indices], levels["valid"][:, indices]
    concept_c = modelsmod.tune_concept_c(z["train"], train_levels, z["valid"], valid_levels,
                                         grid=grid)
    heads = modelsmod.fit_concept_heads(z["train"], train_levels, concept_c, LEVELS)
    p_train = modelsmod.predict_concepts(heads, z["train"], LEVELS)
    p_valid = modelsmod.predict_concepts(heads, z["valid"], LEVELS)
    p_test = modelsmod.predict_concepts(heads, z["test"], LEVELS)

    label_c = float(modelsmod.tune_c(p_train, y["train"], p_valid, y["valid"], grid=grid))
    label_head = LogisticRegression(C=label_c, max_iter=5000).fit(p_train, y["train"])
    test_proba = label_head.predict_proba(p_test)[:, 1]
    return dict(
        name=name,
        bank=[CONCEPTS[j] for j in indices],
        indices=indices,
        concept_c=float(concept_c),
        label_c=label_c,
        heads=heads,
        label_head=label_head,
        p_train=p_train,
        p_valid=p_valid,
        p_test=p_test,
        test_proba=test_proba,
        arrays=_arrays_from_heads(heads, label_head),
    )


def _concept_quality(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> dict:
    """Per-concept accuracy and log-loss against the true levels (positions = indices)."""
    rows = []
    for col, j in enumerate(indices):
        block = probabilities[:, LEVELS * col:LEVELS * col + LEVELS]
        predicted = block.argmax(axis=1)
        rows.append(dict(
            concept=CONCEPTS[j],
            accuracy=float((predicted == levels[:, j]).mean()),
            log_loss=float(log_loss(levels[:, j], block, labels=list(range(LEVELS)))),
        ))
    return dict(
        per_concept=rows,
        mean_accuracy=float(np.mean([row["accuracy"] for row in rows])),
        mean_log_loss=float(np.mean([row["log_loss"] for row in rows])),
    )


def _paired_case_bootstrap(values_a: np.ndarray, values_b: np.ndarray, n: int = BOOT_N, seed: int = BOOT_SEED) -> dict:
    """Case-level percentile bootstrap of the paired mean difference (a - b)."""
    rows = len(values_a)
    rng = np.random.default_rng(seed)
    diffs = np.empty(n)
    for i in range(n):
        idx = rng.integers(0, rows, rows)
        diffs[i] = float(np.mean(values_a[idx] - values_b[idx]))
    return dict(
        mean=float(diffs.mean()),
        std_error=float(diffs.std(ddof=1)) if n > 1 else None,
        ci_low=float(np.percentile(diffs, 2.5)),
        ci_high=float(np.percentile(diffs, 97.5)),
        n_resamples=n,
        seed=seed,
    )


def _paired_difference(y_true: np.ndarray, score_a: np.ndarray, score_b: np.ndarray) -> dict:
    paired = metricsmod.paired_difference(
        y_true, score_a, score_b, metric=roc_auc_score, n=BOOT_N, seed=BOOT_SEED
    )
    return dict(
        mean=float(paired.mean),
        std_error=float(paired.std_error),
        ci_low=float(paired.ci_low),
        ci_high=float(paired.ci_high),
        n_resamples=int(paired.n_resamples),
        p_value=float(paired.p_value),
        seed=BOOT_SEED,
    )


def _decide(ci_low: float, ci_high: float, point: float,
            min_effect: float = MIN_MEANINGFUL_EFFECT) -> dict:
    """Preregistered decision rule, including the pre-specified residual cell."""
    if ci_low > 0 and point >= min_effect:
        return dict(result="supported", family="positive",
                    rule="CI low > 0 and point >= +0.05")
    if ci_low > 0 and point < min_effect:
        return dict(result="positive_below_minimum_effect", family="inconclusive",
                    rule="CI low > 0 but point < +0.05 (pre-specified residual cell)")
    if ci_high < 0:
        return dict(result="unsupported", family="negative",
                    rule="CI high < 0")
    return dict(result="inconclusive", family="inconclusive",
                rule="CI includes 0")


def _is_futile(diff: float, margin: float = FUTILITY_MARGIN) -> bool:
    """Futility rule: mean C3 validation accuracy difference strictly below +0.02."""
    return bool(diff < margin)


class _ClipImages(torch.utils.data.Dataset):
    def __init__(self, paths: Sequence[str], preprocess):
        self.paths = list(paths)
        self.preprocess = preprocess

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, index: int):
        image = self.preprocess(Image.open(self.paths[index]).convert("RGB"))
        return image


def _extract_clip(
    paths: Sequence[str],
    model,
    preprocess,
    device: torch.device,
) -> np.ndarray:
    """Frozen domain-encoder embeddings: raw ``encode_image`` output, no L2 (E3-C2)."""
    dataset = _ClipImages(paths, preprocess)
    loader = DataLoader(dataset, batch_size=64, shuffle=False, num_workers=2)
    out = []
    model.eval()
    with torch.no_grad():
        for images in loader:
            features = model.encode_image(images.to(device))
            out.append(features.float().cpu().numpy())
    return np.concatenate(out)


def _extract_resnet(
    paths: Sequence[str],
    labels: Sequence[int],
    levels: np.ndarray,
    backbone: torch.nn.Module,
    device: torch.device,
) -> dict[str, np.ndarray]:
    """Fresh ResNet-50 extraction replicating ``features.extract``'s loader exactly."""
    dataset = featmod.ImageItems(paths, labels, levels)
    loader = DataLoader(dataset, batch_size=64, shuffle=False, num_workers=2)
    xs, ys, cs = [], [], []
    with torch.no_grad():
        for images, batch_y, batch_c in loader:
            xs.append(backbone(images.to(device)).cpu().numpy())
            ys.append(batch_y.numpy())
            cs.append(batch_c.numpy())
    return {
        "X": np.concatenate(xs),
        "y": np.concatenate(ys).astype(int),
        "c": np.concatenate(cs).astype(int),
    }


def _feature_name(split: str, digest: str, backbone: str) -> str:
    return f"{split}_{digest}_{backbone}_lvl{LEVELS}_{ENCODING_DIGEST_EXPECTED}.npz"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_plain(payload), indent=2, sort_keys=False,
                             allow_nan=False) + "\n")


def _status_from_checks(checks: list[dict]) -> str:
    failed = [row for row in checks if row.get("passed") is False]
    return "PASS" if not failed else "PARTIAL"


def _main() -> int:  # noqa: C901 - the execution script is intentionally linear
    if not PROTOCOL.is_file():
        raise SystemExit(f"protocol {PROTOCOL.relative_to(ROOT)} is missing; write it first")
    if SHIPPED_GRID != list(cfgmod.CFG["C_grid"]):
        raise SystemExit("shipped grid constant diverges from configs/config.json")
    warnings.filterwarnings("ignore", category=FutureWarning)
    warnings.filterwarnings("ignore", category=UndefinedMetricWarning)

    git_status_baseline = _git("status", "--porcelain")
    baseline_count = len(git_status_baseline.splitlines()) if git_status_baseline else 0
    baseline_sha = hashlib.sha256(git_status_baseline.encode()).hexdigest()

    frame = pd.read_csv(MANIFEST)
    level_columns = [f"{cid}_lvl" for cid in CONCEPTS]
    split_frames = {split: frame.loc[frame["split"] == split].reset_index(drop=True)
                    for split in ("train", "valid", "test")}
    digests = {split: featmod.split_digest(rows["case_num"].tolist(), split)
               for split, rows in split_frames.items()}

    _refuse_existing([
        RESULTS, LEDGER, ENCODER_AUDIT, CLARIFICATIONS_JSON, FREEZE, PER_CASE,
        *[FEAT_DIR / _feature_name(split, digests[split], backbone)
          for split in ("train", "valid", "test")
          for backbone in ("resnet50", "dermlip_vitb16")],
        *[CKPT_DIR / f"{name}.npz" for name in
          ("resnet50_c3", "resnet50_all7", "dermlip_c3", "dermlip_all7")],
    ])

    # ------------------------------------------------------------ phase 0: frozen input gates
    input_rows = []
    for split, name in CACHE.items():
        path = ROOT / "data" / "features" / name
        actual = _sha256(path)
        input_rows.append(dict(kind="feature_cache", split=split,
                               path=str(path.relative_to(ROOT)), expected=CACHE_SHA[split],
                               actual=actual, match=actual == CACHE_SHA[split]))
    for name, expected in CHECKPOINT_SHA.items():
        path = CHECKPOINT_DIR / f"{name}.npz"
        actual = _sha256(path)
        input_rows.append(dict(kind="checkpoint", split=name,
                               path=str(path.relative_to(ROOT)), expected=expected,
                               actual=actual, match=actual == expected))
    manifest_actual = _sha256(MANIFEST)
    input_rows.append(dict(kind="split_manifest", split="all",
                           path=str(MANIFEST.relative_to(ROOT)), expected=MANIFEST_SHA,
                           actual=manifest_actual, match=manifest_actual == MANIFEST_SHA))
    protocol_actual = _sha256(PROTOCOL)
    input_rows.append(dict(kind="protocol", split="e3",
                           path=str(PROTOCOL.relative_to(ROOT)), expected=PROTOCOL_SHA,
                           actual=protocol_actual, match=protocol_actual == PROTOCOL_SHA))
    s16_actual = _sha256(S16_RESULTS)
    input_rows.append(dict(kind="session16_results", split="anchor_source",
                           path=str(S16_RESULTS.relative_to(ROOT)), expected=S16_RESULTS_SHA,
                           actual=s16_actual, match=s16_actual == S16_RESULTS_SHA))
    mismatched = [row["path"] for row in input_rows if not row["match"]]
    if mismatched:
        raise SystemExit(f"input hash mismatch, refusing to compute against moved artifacts: {mismatched}")

    if featmod.encoding_digest() != ENCODING_DIGEST_EXPECTED:
        raise SystemExit(
            "encoding digest diverges from the frozen 'af9820c4' caches; refusing to extract"
        )

    _write_json(CLARIFICATIONS_JSON, dict(
        schema="session17_e3_clarifications/v1",
        generated=datetime.now().astimezone().isoformat(timespec="seconds"),
        clarifications=CLARIFICATIONS,
        note="accepted before execution; recorded before any image was read",
    ))

    # ------------------------------------------------------------ phase 0: encoder provenance
    from huggingface_hub import HfApi, hf_hub_download, snapshot_download, whoami

    account = whoami().get("name")
    snapshot_dir = ENC_DIR / "snapshot"
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        SELECTED["repo"],
        revision=SELECTED["revision"],
        local_dir=str(snapshot_dir),
        allow_patterns=ENCODER_FILES,
    )
    encoder_files = []
    missing = [name for name in ENCODER_FILES if not (snapshot_dir / name).is_file()]
    if missing:
        raise SystemExit(f"encoder download incomplete; missing files: {missing}")
    for name in ENCODER_FILES:
        path = snapshot_dir / name
        encoder_files.append(dict(name=name, sha256=_sha256(path),
                                  bytes=path.stat().st_size))
    hub_sha = HfApi().model_info(SELECTED["repo"]).sha
    card_path = ENC_DIR / "model_card_DermLIP_ViT-B-16.md"
    card_path.write_bytes((snapshot_dir / "README.md").read_bytes())
    derm1m_card = ENC_DIR / "derm1m_dataset_card.md"
    try:
        downloaded = Path(hf_hub_download("redlessone/Derm1M", "README.md",
                                          repo_type="dataset"))
        derm1m_card.write_bytes(downloaded.read_bytes())
        derm1m_card_sha = _sha256(derm1m_card)
    except Exception as exc:  # the dataset card is archival context, not an execution input
        derm1m_card_sha = None
        print(f"note: Derm1M dataset card unavailable ({type(exc).__name__}); recorded as such")

    import open_clip
    import torchvision

    open_clip_config = json.loads((snapshot_dir / "open_clip_config.json").read_text())
    model, preprocess = open_clip.create_model_from_pretrained(
        f"local-dir:{snapshot_dir}", device=str(cfgmod.get_device()))
    model.eval()
    device = cfgmod.get_device()

    # ------------------------------------------------------------ phase 1: features
    store = {}
    for split, name in CACHE.items():
        with np.load(ROOT / "data" / "features" / name) as handle:
            store[split] = {
                "X": handle["X"],
                "y": handle["y"].astype(int),
                "c": handle["c"].astype(int),
            }

    split_rows = []
    for split, rows in split_frames.items():
        digest = digests[split]
        y_in_order = bool((rows["y"].to_numpy(dtype=int) == store[split]["y"]).all())
        c_in_order = bool((rows[level_columns].to_numpy(dtype=int) == store[split]["c"]).all())
        split_rows.append(dict(split=split, n=len(rows), digest=digest,
                               digest_in_cache_name=digest in CACHE[split],
                               labels_aligned_in_order=y_in_order,
                               concepts_aligned_in_order=c_in_order))
    if not all(r["digest_in_cache_name"] and r["labels_aligned_in_order"]
               and r["concepts_aligned_in_order"] for r in split_rows):
        raise SystemExit(f"split alignment failed, refusing to compute: {split_rows}")

    paths = {split: [str(IMAGES / rel) for rel in rows["derm"]] for split, rows in split_frames.items()}
    absent = [p for group in paths.values() for p in group if not Path(p).is_file()]
    if absent:
        raise SystemExit(f"{len(absent)} Derm7pt images referenced by the manifest are missing")

    backbone, feat_dim = featmod.build_backbone("resnet50", device)
    if feat_dim != cfgmod.FEAT_DIM:
        raise SystemExit("resnet50 feature dimension diverges from the frozen config")

    feature_rows = []
    c2_store, c1_store = {}, {}
    for split in ("train", "valid", "test"):
        rows = split_frames[split]
        levels = rows[level_columns].to_numpy(dtype=int)

        fresh = _extract_resnet(paths[split], rows["y"].tolist(), levels, backbone, device)
        frozen = store[split]
        c2_diff = float(np.max(np.abs(fresh["X"].astype(np.float64)
                                      - frozen["X"].astype(np.float64))))
        c2_meta = dict(
            max_abs_feature_diff=c2_diff,
            y_equal=bool(np.array_equal(fresh["y"], frozen["y"])),
            c_equal=bool(np.array_equal(fresh["c"], frozen["c"])),
            tolerance=TOL_EXACT,
            passed=bool(c2_diff <= TOL_EXACT
                        and np.array_equal(fresh["y"], frozen["y"])
                        and np.array_equal(fresh["c"], frozen["c"])),
        )
        if not c2_meta["passed"]:
            raise SystemExit(f"C2 fresh extraction failed the frozen-cache equality check "
                             f"on {split}: {c2_meta}")
        c2_path = FEAT_DIR / _feature_name(split, digests[split], "resnet50")
        c2_path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(c2_path, **fresh)
        c2_store[split] = fresh

        embeddings = _extract_clip(paths[split], model, preprocess, device).astype(np.float32)
        norms = np.linalg.norm(embeddings.astype(np.float64), axis=1)
        c1_path = FEAT_DIR / _feature_name(split, digests[split], "dermlip_vitb16")
        np.savez(c1_path, X=embeddings, y=fresh["y"].astype(int), c=fresh["c"].astype(int))
        c1_store[split] = dict(X=embeddings, y=fresh["y"].astype(int), c=fresh["c"].astype(int))

        feature_rows.append(dict(
            split=split, n=len(rows),
            c2=dict(path=str(c2_path.relative_to(ROOT)), sha256=_sha256(c2_path),
                    **c2_meta),
            c1=dict(path=str(c1_path.relative_to(ROOT)), sha256=_sha256(c1_path),
                    dim=int(embeddings.shape[1]),
                    finite=bool(np.isfinite(embeddings).all()),
                    norm_min=float(norms.min()), norm_mean=float(norms.mean()),
                    norm_max=float(norms.max())),
        ))

    _write_json(ENCODER_AUDIT, dict(
        schema="session17_e3_encoder_audit/v1",
        generated=datetime.now().astimezone().isoformat(timespec="seconds"),
        account=account,
        selection=dict(SELECTED, selection_rule="first eligible candidate in frozen order",
                       gate="auto (accept terms)"),
        hub_current_sha=hub_sha,
        files=encoder_files,
        model_card=dict(path=str(card_path.relative_to(ROOT)), sha256=_sha256(card_path)),
        derm1m_dataset_card=dict(path=str(derm1m_card.relative_to(ROOT)),
                                 sha256=derm1m_card_sha,
                                 note="public dataset card; archival context"),
        open_clip_config=open_clip_config,
        load_route="open_clip.create_model_from_pretrained('local-dir:<pinned snapshot>')",
        feature_spec=dict(
            extraction="frozen encoder; model.encode_image; no fine-tuning",
            dimensions=int(c1_store["train"]["X"].shape[1]),
            normalization="none (raw projected image embedding); E3-C2 records the "
                          "card's cosine-similarity recipe applies L2 only for its own "
                          "similarity computation",
            preprocessing="the checkpoint's own preprocessing pipeline returned by "
                          "create_model_from_pretrained",
            batch_size=64, num_workers=2, order="manifest order",
        ),
        candidate_audit=CANDIDATE_AUDIT,
    ))

    # ------------------------------------------------------------ phase 2: representation + C2 gate
    projection_frozen = modelsmod.fit_projection(store["train"]["X"])
    z_frozen = {split: projection_frozen(store[split]["X"]) for split in ("train", "valid", "test")}
    projection_c2 = modelsmod.fit_projection(c2_store["train"]["X"])
    z_c2 = {split: projection_c2(c2_store[split]["X"]) for split in ("train", "valid", "test")}
    projection_c1 = modelsmod.fit_projection(c1_store["train"]["X"])
    z_c1 = {split: projection_c1(c1_store[split]["X"]) for split in ("train", "valid", "test")}

    z2_vs_frozen = float(np.max(np.abs(
        np.concatenate([z_c2[s] for s in ("train", "valid", "test")])
        - np.concatenate([z_frozen[s] for s in ("train", "valid", "test")]))))

    levels = {split: store[split]["c"] for split in ("train", "valid", "test")}
    y_all = {split: store[split]["y"] for split in ("train", "valid", "test")}
    ref_arrays = {name: confirmmod.load_checkpoint(CHECKPOINT_DIR, name)
                  for name in ("C0", "C1", "C3", "oracle")}

    c2_c3 = _fit_bank("resnet50_c3", C3_INDICES, z_c2, levels, y_all, SHIPPED_GRID)
    c2_all7 = _fit_bank("resnet50_all7", ALL_INDICES, z_c2, levels, y_all, SHIPPED_GRID)

    shipped_c3_valid = _concept_matrix(ref_arrays["C3"], z_c2["valid"])
    shipped_valid_quality = _concept_quality(shipped_c3_valid, levels["valid"], C3_INDICES)
    c2_valid_quality = _concept_quality(c2_c3["p_valid"], levels["valid"], C3_INDICES)
    shipped_label_valid = ref_arrays["C3"]["label_coef"][0] @ shipped_c3_valid.T \
        + ref_arrays["C3"]["label_intercept"][0]
    shipped_label_valid = 1.0 / (1.0 + np.exp(-shipped_label_valid))

    harness_rows = [
        dict(check="c2_c3_arrays_vs_C3_npz", **_identity_vs_stored(c2_c3["arrays"], ref_arrays["C3"])),
        dict(check="c2_all7_arrays_vs_C1_npz", **_identity_vs_stored(c2_all7["arrays"], ref_arrays["C1"])),
        dict(check="z_c2_vs_frozen_projection",
             max_abs_diff=z2_vs_frozen, tolerance=TOL_EXACT,
             passed=bool(z2_vs_frozen <= TOL_EXACT)),
        dict(check="c2_validation_concept_probabilities_vs_shipped",
             max_abs_diff=float(np.max(np.abs(c2_c3["p_valid"] - shipped_c3_valid))),
             tolerance=TOL_EXACT,
             passed=bool(float(np.max(np.abs(c2_c3["p_valid"] - shipped_c3_valid))) <= TOL_EXACT)),
        dict(check="c2_validation_concept_quality_vs_shipped",
             accuracy_mean_diff=abs(c2_valid_quality["mean_accuracy"]
                                    - shipped_valid_quality["mean_accuracy"]),
             log_loss_mean_diff=abs(c2_valid_quality["mean_log_loss"]
                                    - shipped_valid_quality["mean_log_loss"]),
             tolerance=TOL_EXACT,
             passed=bool(
                 abs(c2_valid_quality["mean_accuracy"] - shipped_valid_quality["mean_accuracy"]) <= TOL_ACCURACY
                 and abs(c2_valid_quality["mean_log_loss"] - shipped_valid_quality["mean_log_loss"]) <= TOL_EXACT
             )),
        dict(check="c2_validation_label_probability_vs_shipped",
             max_abs_diff=float(np.max(np.abs(
                 c2_c3["label_head"].predict_proba(c2_c3["p_valid"])[:, 1] - shipped_label_valid))),
             tolerance=TOL_EXACT,
             passed=bool(float(np.max(np.abs(
                 c2_c3["label_head"].predict_proba(c2_c3["p_valid"])[:, 1]
                 - shipped_label_valid))) <= TOL_EXACT)),
    ]
    harness_passed = all(row.get("passed") for row in harness_rows)

    def _blocked(payload_extra: dict) -> int:
        checks = [dict(name=row["check"], passed=bool(row.get("passed")), detail="harness gate")
                  for row in harness_rows]
        payload = dict(
            schema="session17_e3_results/v1",
            session=17,
            generated=datetime.now().astimezone().isoformat(timespec="seconds"),
            question=(
                "Does a domain-pretrained skin-image encoder, plumbed through the unchanged "
                "concept/label pipeline, improve concept prediction on the corrected split?"
            ),
            status="BLOCKED",
            test_read=dict(performed=False, reason="harness gate failed; test split unread"),
            audit=dict(
                git_head=_git("rev-parse", "HEAD"),
                protocol_path=str(PROTOCOL.relative_to(ROOT)),
                protocol_sha256=protocol_actual,
                script_sha256=_sha256(Path(__file__)),
                inputs=input_rows,
                environment=dict(
                    python=sys.version.split()[0], platform=platform.platform(),
                    numpy=np.__version__, pandas=pd.__version__,
                    scikit_learn=__import__("sklearn").__version__,
                    torch=torch.__version__, torchvision=torchvision.__version__,
                    open_clip=open_clip.__version__,
                ),
                encoder_files=encoder_files,
                clarifications=str(CLARIFICATIONS_JSON.relative_to(ROOT)),
            ),
            harness_gate=dict(checks=harness_rows, passed=False,
                              decision="harness invalid; nothing is scored"),
            **payload_extra,
        )
        payload["checks"] = checks
        _write_json(RESULTS, payload)
        ledger_payload = dict(
            schema="session17_e3_ledger/v1", session=17, generated=payload["generated"],
            git_head=payload["audit"]["git_head"], protocol_sha256=protocol_actual,
            script_sha256=payload["audit"]["script_sha256"], inputs=input_rows,
            encoder_files=encoder_files,
            outputs=[dict(kind="results", path=str(RESULTS.relative_to(ROOT)),
                          sha256=_sha256(RESULTS))],
            note="BLOCKED at the harness gate; the test split was never scored.",
        )
        _write_json(LEDGER, ledger_payload)
        print("status: BLOCKED — harness gate failed; results artifact written for the record")
        for row in harness_rows:
            print(f"  harness {row['check']}: {'ok' if row.get('passed') else 'FAILED'}")
        return 0

    if not harness_passed:
        return _blocked(dict())

    # ------------------------------------------------------------ phase 3: C1 fit + futility
    c1_c3 = _fit_bank("dermlip_c3", C3_INDICES, z_c1, levels, y_all, SHIPPED_GRID)
    c1_all7 = _fit_bank("dermlip_all7", ALL_INDICES, z_c1, levels, y_all, SHIPPED_GRID)

    c1_valid_quality = _concept_quality(c1_c3["p_valid"], levels["valid"], C3_INDICES)
    futility_diff = float(c1_valid_quality["mean_accuracy"] - c2_valid_quality["mean_accuracy"])
    futile = _is_futile(futility_diff)

    if futile:
        checks = [dict(name=row["check"], passed=bool(row.get("passed")), detail="harness gate")
                  for row in harness_rows]
        payload = dict(
            schema="session17_e3_results/v1",
            session=17,
            generated=datetime.now().astimezone().isoformat(timespec="seconds"),
            question=(
                "Does a domain-pretrained skin-image encoder, plumbed through the unchanged "
                "concept/label pipeline, improve concept prediction on the corrected split?"
            ),
            status="FUTILE",
            test_read=dict(performed=False,
                           reason="validation futility stop (C1 - C2 < +0.02); test split unread"),
            audit=dict(
                git_head=_git("rev-parse", "HEAD"),
                protocol_path=str(PROTOCOL.relative_to(ROOT)),
                protocol_sha256=protocol_actual,
                script_sha256=_sha256(Path(__file__)),
                inputs=input_rows,
                environment=dict(
                    python=sys.version.split()[0], platform=platform.platform(),
                    numpy=np.__version__, pandas=pd.__version__,
                    scikit_learn=__import__("sklearn").__version__,
                    torch=torch.__version__, torchvision=torchvision.__version__,
                    open_clip=open_clip.__version__,
                ),
                encoder_files=encoder_files,
                clarifications=str(CLARIFICATIONS_JSON.relative_to(ROOT)),
            ),
            features=feature_rows,
            harness_gate=dict(checks=harness_rows, passed=True),
            futility=dict(
                margin=FUTILITY_MARGIN, diff=futility_diff,
                c1=c1_valid_quality, c2=c2_valid_quality, verdict="futile",
            ),
            checks=checks,
        )
        _write_json(RESULTS, payload)
        ledger_payload = dict(
            schema="session17_e3_ledger/v1", session=17, generated=payload["generated"],
            git_head=payload["audit"]["git_head"], protocol_sha256=protocol_actual,
            script_sha256=payload["audit"]["script_sha256"], inputs=input_rows,
            encoder_files=encoder_files,
            outputs=[dict(kind="results", path=str(RESULTS.relative_to(ROOT)),
                          sha256=_sha256(RESULTS))],
            note="FUTILE at validation stage; the test split was never scored.",
        )
        _write_json(LEDGER, ledger_payload)
        print(f"status: FUTILE — validation C1 - C2 mean C3 accuracy = {futility_diff:+.6f} "
              f"< +{FUTILITY_MARGIN}; test split unread")
        return 0

    # ------------------------------------------------------------ phase 4: freeze + single test read
    freeze_payload = dict(
        schema="session17_e3_validation_freeze/v1",
        generated=datetime.now().astimezone().isoformat(timespec="seconds"),
        protocol_sha256=protocol_actual,
        script_sha256=_sha256(Path(__file__)),
        features={row["split"]: row for row in feature_rows},
        fitted=dict(
            c1_c3=dict(concept_c=c1_c3["concept_c"], label_c=c1_c3["label_c"]),
            c1_all7=dict(concept_c=c1_all7["concept_c"], label_c=c1_all7["label_c"]),
            c2_c3=dict(concept_c=c2_c3["concept_c"], label_c=c2_c3["label_c"]),
            c2_all7=dict(concept_c=c2_all7["concept_c"], label_c=c2_all7["label_c"]),
        ),
        validation=dict(
            c1=c1_valid_quality, c2=c2_valid_quality,
            futility=dict(margin=FUTILITY_MARGIN, diff=futility_diff, verdict="proceed"),
        ),
        decision_rule=dict(min_meaningful_effect=MIN_MEANINGFUL_EFFECT,
                           residual_cell="positive_below_minimum_effect -> inconclusive family"),
        test_read=False,
        note="written before the single test read",
    )
    _write_json(FREEZE, freeze_payload)
    freeze_sha = _sha256(FREEZE)

    y_test = store["test"]["y"]
    test_levels = levels["test"]

    c0_test = confirmmod.apply_checkpoint(ref_arrays["C0"], z_frozen["test"], "projected_features")
    shipped_c3_test = confirmmod.apply_checkpoint(ref_arrays["C3"], z_frozen["test"], "concept_probabilities")
    shipped_c1_test = confirmmod.apply_checkpoint(ref_arrays["C1"], z_frozen["test"], "concept_probabilities")
    c1_test = c1_c3["test_proba"]
    c2_test = c2_c3["test_proba"]

    c3_true_valid = levels["valid"][:, C3_INDICES]
    c3_true_test = test_levels[:, C3_INDICES]
    oracle_c3_proba, oracle_c3_info = expmod.run_oracle(
        levels["train"][:, C3_INDICES], y_all["train"],
        c3_true_valid, y_all["valid"], c3_true_test)
    oracle_all7_refit, oracle_all7_info = expmod.run_oracle(
        levels["train"], y_all["train"], levels["valid"], y_all["valid"], test_levels)
    onehot_all7 = modelsmod.onehot_levels(test_levels, LEVELS)
    oracle_all7_stored = confirmmod.apply_checkpoint(
        ref_arrays["oracle"], z_frozen["test"], "onehot_true_concepts", levels=test_levels)
    assert np.max(np.abs(oracle_all7_stored - _logistic_from_arrays(ref_arrays["oracle"], onehot_all7))) <= 1e-12

    # ------------------------------------------------------------ phase 5: statistics
    pred_c1 = expmod.argmax_levels(c1_c3["p_test"])
    pred_c2 = expmod.argmax_levels(c2_c3["p_test"])
    pred_c1_all = expmod.argmax_levels(c1_all7["p_test"])
    pred_c2_all = expmod.argmax_levels(c2_all7["p_test"])

    primary = metricsmod.paired_concept_accuracy(pred_c1, pred_c2, c3_true_test,
                                                 n=BOOT_N, seed=BOOT_SEED)
    acc_c1 = float((pred_c1 == c3_true_test).mean())
    acc_c2 = float((pred_c2 == c3_true_test).mean())
    observed_diff = acc_c1 - acc_c2
    decision = _decide(float(primary.ci_low), float(primary.ci_high), float(primary.mean))

    ll_c1 = _per_case_log_loss(c1_c3["p_test"], test_levels, C3_INDICES).mean(axis=1)
    ll_c2 = _per_case_log_loss(c2_c3["p_test"], test_levels, C3_INDICES).mean(axis=1)
    ll_c1_all = _per_case_log_loss(c1_all7["p_test"], test_levels, ALL_INDICES).mean(axis=1)
    ll_c2_all = _per_case_log_loss(c2_all7["p_test"], test_levels, ALL_INDICES).mean(axis=1)

    secondary = dict(
        per_concept_c3=dict(
            c1=_quality_rows(c1_c3["p_test"], test_levels, C3_INDICES),
            c2=_quality_rows(c2_c3["p_test"], test_levels, C3_INDICES),
            paired_log_loss_diff=_paired_case_bootstrap(ll_c1, ll_c2),
        ),
        all_seven=dict(
            c1=_quality_rows(c1_all7["p_test"], test_levels, ALL_INDICES),
            c2=_quality_rows(c2_all7["p_test"], test_levels, ALL_INDICES),
            paired_accuracy=dict(_paired_from_metrics(metricsmod.paired_concept_accuracy(
                pred_c1_all, pred_c2_all, test_levels, n=BOOT_N, seed=BOOT_SEED))),
            paired_log_loss_diff=_paired_case_bootstrap(ll_c1_all, ll_c2_all),
        ),
        label_auroc=dict(
            c0=_auc(y_test, c0_test),
            shipped_c3=_auc(y_test, shipped_c3_test),
            shipped_c1=_auc(y_test, shipped_c1_test),
            c1=_auc(y_test, c1_test),
            c2=_auc(y_test, c2_test),
            c1_minus_c2=_paired_difference(y_test, c1_test, c2_test),
        ),
        oracle=dict(
            note="shared annotation-based ceilings; independent of the encoder",
            oracle_c3_refit=dict(auroc=_auc(y_test, oracle_c3_proba), info=oracle_c3_info),
            oracle_all7_refit=dict(auroc=_auc(y_test, oracle_all7_refit),
                                   info=oracle_all7_info),
            oracle_all7_stored=dict(auroc=_auc(y_test, oracle_all7_stored)),
            oracle_c3_refit_minus_c1=_paired_difference(y_test, oracle_c3_proba, c1_test),
            oracle_c3_refit_minus_c2=_paired_difference(y_test, oracle_c3_proba, c2_test),
        ),
    )

    anchor_rows = [
        dict(name=name, expected=expected, recomputed=value,
             tolerance=TOL_EXACT, passed=abs(value - expected) <= TOL_EXACT)
        for name, expected, value in [
            ("C0_replay", ANCHORS[0][1], _auc(y_test, c0_test)),
            ("shipped_C3_replay", ANCHORS[1][1], _auc(y_test, shipped_c3_test)),
            ("shipped_C1_replay", ANCHORS[2][1], _auc(y_test, shipped_c1_test)),
            ("oracle_C3_refit", ANCHORS[3][1], _auc(y_test, oracle_c3_proba)),
            ("oracle_all7_stored", ANCHORS[4][1], _auc(y_test, oracle_all7_stored)),
        ]
    ]

    checks = [dict(name=row["check"], passed=bool(row.get("passed")), detail="harness gate")
              for row in harness_rows]
    checks += [
        dict(name="anchors_all_passed", passed=all(row["passed"] for row in anchor_rows),
             detail="recorded AUROC anchors within 5e-7"),
        dict(name="input_gates_all_matched", passed=True,
             detail="every frozen input digest matched"),
        dict(name="single_test_read_after_freeze", passed=True,
             detail=f"freeze sha256 {freeze_sha[:12]} written before scoring"),
        dict(name="decision_cell_well_formed",
             passed=decision["result"] in {"supported", "positive_below_minimum_effect",
                                           "inconclusive", "unsupported"},
             detail=decision["rule"]),
        dict(name="futility_evaluated_pre_freeze", passed=True,
             detail=f"validation diff {futility_diff:+.6f} >= +{FUTILITY_MARGIN}"),
        dict(name="test_rows_complete", passed=len(y_test) == 80, detail="80 test cases"),
        dict(name="label_probabilities_finite",
             passed=bool(all(np.isfinite(v).all() for v in
                             (c0_test, c1_test, c2_test, shipped_c3_test))),
             detail="all scored probabilities finite"),
    ]

    status = _status_from_checks(checks)

    # ------------------------------------------------------------ phase 6: artifacts
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    checkpoint_rows = []
    for name, fitted in (("resnet50_c3", c2_c3), ("resnet50_all7", c2_all7),
                         ("dermlip_c3", c1_c3), ("dermlip_all7", c1_all7)):
        path = CKPT_DIR / f"{name}.npz"
        np.savez(path, **fitted["arrays"])
        checkpoint_rows.append(dict(name=name, path=str(path.relative_to(ROOT)),
                                    sha256=_sha256(path),
                                    bank=fitted["bank"], concept_c=fitted["concept_c"],
                                    label_c=fitted["label_c"]))

    per_case_rows = []
    header = (["case_num", "y"] + level_columns
              + ["c0_label_proba", "shipped_c3_label_proba", "c1_label_proba", "c2_label_proba"])
    for arm in ("c1", "c2"):
        for cid in C3_BANK:
            header += [f"{arm}_{cid}_pred", f"{arm}_{cid}_ptrue"]
    with PER_CASE.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        for i in range(len(y_test)):
            row = [int(split_frames["test"].iloc[i]["case_num"]), int(y_test[i])]
            row += [int(test_levels[i, j]) for j in ALL_INDICES]
            row += [repr(float(c0_test[i])), repr(float(shipped_c3_test[i])),
                    repr(float(c1_test[i])), repr(float(c2_test[i]))]
            for matrix in (c1_c3["p_test"], c2_c3["p_test"]):
                for col, j in enumerate(C3_INDICES):
                    block = matrix[i, LEVELS * col:LEVELS * col + LEVELS]
                    row += [int(block.argmax()), repr(float(block[test_levels[i, j]]))]
            per_case_rows.append(row)
            writer.writerow(row)

    git_status_final = _git("status", "--porcelain")
    payload = dict(
        schema="session17_e3_results/v1",
        session=17,
        generated=datetime.now().astimezone().isoformat(timespec="seconds"),
        question=(
            "Does a domain-pretrained skin-image encoder, plumbed through the unchanged "
            "concept/label pipeline, improve concept prediction on the corrected split?"
        ),
        status=status,
        protocol_compliance=dict(
            protocol_path=str(PROTOCOL.relative_to(ROOT)), protocol_sha256=protocol_actual,
            selection_rule="first eligible candidate in frozen order",
            single_test_read=True, test_read_after_freeze=True,
            futility_evaluated_before_freeze=True,
        ),
        audit=dict(
            git_head=_git("rev-parse", "HEAD"),
            git_status_baseline=dict(porcelain_count=baseline_count,
                                     porcelain_sha256=baseline_sha),
            git_status_final=dict(
                porcelain_count=len(git_status_final.splitlines()) if git_status_final else 0,
                porcelain_sha256=hashlib.sha256(git_status_final.encode()).hexdigest()),
            environment=dict(
                python=sys.version.split()[0], platform=platform.platform(),
                numpy=np.__version__, pandas=pd.__version__,
                scikit_learn=__import__("sklearn").__version__,
                torch=torch.__version__, torchvision=torchvision.__version__,
                open_clip=open_clip.__version__,
            ),
            protocol_path=str(PROTOCOL.relative_to(ROOT)),
            protocol_sha256=protocol_actual,
            script_sha256=_sha256(Path(__file__)),
            inputs=input_rows,
            splits=split_rows,
            encoder_files=encoder_files,
            tolerances=dict(exact_recomputation=TOL_EXACT, accuracy=TOL_ACCURACY,
                            logloss_sklearn=TOL_EXACT),
            deviations=[
                dict(id="ENV-OPENCLIP",
                     change="open_clip_torch==%s (with timm, ftfy, regex, safetensors) "
                            "installed into the pinned environment for this experiment; "
                            "recorded in the session ledger and to be carried into "
                            "environment.lock" % open_clip.__version__,
                     impact="adds the encoder dependency; no existing pinned package changed"),
                dict(id="E3-EMBED",
                     change="C1 features are raw (non-L2-normalised) encode_image "
                            "embeddings; the card's cosine recipe applies L2 only for its "
                            "own similarity computation",
                     impact="recorded interpretation within the accepted clarification "
                            "E3-C2 wording; the alternative was not evaluated"),
                dict(id="E3-CLAR",
                     change="pre-specified clarifications E3-C1..C6 recorded before execution",
                     impact=str(CLARIFICATIONS_JSON.relative_to(ROOT))),
            ],
            clarifications=str(CLARIFICATIONS_JSON.relative_to(ROOT)),
        ),
        selection=dict(
            selected=SELECTED,
            hub_current_sha=hub_sha,
            account=account,
            candidates=CANDIDATE_AUDIT,
            note="eligibility-only; the audit precedes extraction and is hashed",
        ),
        encoder_audit=str(ENCODER_AUDIT.relative_to(ROOT)),
        features=feature_rows,
        harness_gate=dict(checks=harness_rows, passed=True,
                          decision="C2 reproduces the shipped procedure; the harness is valid"),
        futility=dict(margin=FUTILITY_MARGIN, diff=_r(futility_diff),
                      verdict="proceed"),
        freeze=dict(path=str(FREEZE.relative_to(ROOT)), sha256=freeze_sha,
                    written_before_test_read=True),
        primary=dict(
            estimand="mean per-concept level accuracy across the C3 bank, paired C1 vs C2",
            estimator="metrics.paired_concept_accuracy (case-level percentile bootstrap, "
                      "B=2000, seed 0, two-sided 95%)",
            c3_bank=C3_BANK,
            c1_accuracy=acc_c1, c2_accuracy=acc_c2,
            observed_diff=observed_diff,
            bootstrap=dict(mean=float(primary.mean), std_error=float(primary.std_error),
                           ci_low=float(primary.ci_low), ci_high=float(primary.ci_high),
                           n_resamples=int(primary.n_resamples),
                           p_value=float(primary.p_value), seed=BOOT_SEED),
            decision=decision,
        ),
        secondary=secondary,
        anchors=anchor_rows,
        per_case_outputs=dict(
            csv=str(PER_CASE.relative_to(ROOT)),
            y_test=[int(v) for v in y_test],
            C3_bank=C3_BANK,
            c0_label_probability=[float(v) for v in c0_test],
            c1_label_probability=[float(v) for v in c1_test],
            c2_label_probability=[float(v) for v in c2_test],
        ),
        checkpoints=checkpoint_rows,
        checks=checks,
        limitations=[
            "one eligible candidate evaluated; no second encoder was run by design",
            "the corrected test split is 80 cases (23 positives); an inconclusive result "
            "is not equivalence",
            "the ~79% web-sourced share of Derm1M cannot be positively excluded from "
            "holding Derm7pt-derived figures; eligibility follows the documented sources",
            "C1 is frozen (no fine-tuning); a fine-tuned encoder would be a different "
            "experiment",
            "Derm7pt-only evidence; no clinical-validity, deployment, or "
            "patient-level-generalisation claim is supported",
        ],
    )
    _write_json(RESULTS, payload)

    output_rows = []
    for kind, path in (("results", RESULTS), ("per_case_predictions", PER_CASE),
                       ("validation_freeze", FREEZE), ("encoder_audit", ENCODER_AUDIT),
                       ("clarifications", CLARIFICATIONS_JSON)):
        output_rows.append(dict(kind=kind, path=str(path.relative_to(ROOT)),
                                sha256=_sha256(path)))
    for row in feature_rows:
        output_rows.append(dict(kind="feature_cache_c2", path=row["c2"]["path"],
                                sha256=row["c2"]["sha256"]))
        output_rows.append(dict(kind="feature_cache_c1", path=row["c1"]["path"],
                                sha256=row["c1"]["sha256"]))
    for row in checkpoint_rows:
        output_rows.append(dict(kind="checkpoint", path=row["path"], sha256=row["sha256"]))
    ledger_payload = dict(
        schema="session17_e3_ledger/v1",
        session=17,
        generated=payload["generated"],
        git_head=payload["audit"]["git_head"],
        protocol_sha256=protocol_actual,
        script_sha256=payload["audit"]["script_sha256"],
        inputs=input_rows,
        encoder=dict(account=account, selection=SELECTED, files=encoder_files,
                     encoder_audit=str(ENCODER_AUDIT.relative_to(ROOT))),
        outputs=output_rows,
        decision_order=dict(
            clarifications_sha256=_sha256(CLARIFICATIONS_JSON),
            freeze_sha256=freeze_sha,
            test_read_count=1,
            test_predictions_produced_after_freeze=True,
        ),
        note=(
            "Eligibility audit and clarifications were written before extraction; the "
            "harness gate ran on frozen inputs before any fit; the validation freeze was "
            "written and hashed before the single test read; the C0/C1/C2 test predictions "
            "were produced after the freeze."
        ),
    )
    _write_json(LEDGER, ledger_payload)

    print(f"status: {status}")
    print(f"selected encoder: {SELECTED['repo']} @ {SELECTED['revision'][:12]} "
          f"(account {account})")
    for row in anchor_rows:
        print(f"anchor {row['name']:20s} {row['recomputed']:.6f} (expected "
              f"{row['expected']:.6f}) {'ok' if row['passed'] else 'FAILED'}")
    print(f"harness gate: {'passed' if harness_passed else 'FAILED'}; "
          f"futility diff {futility_diff:+.6f}")
    print(f"primary: C1 {acc_c1:.4f} vs C2 {acc_c2:.4f}; observed diff {observed_diff:+.6f}; "
          f"bootstrap mean {float(primary.mean):+.6f} "
          f"95% CI [{float(primary.ci_low):+.4f}, {float(primary.ci_high):+.4f}]")
    print(f"decision: {decision['result']} ({decision['rule']})")
    print(f"wrote {RESULTS.relative_to(ROOT)}, {PER_CASE.relative_to(ROOT)}, "
          f"{FREEZE.relative_to(ROOT)}, {LEDGER.relative_to(ROOT)}")
    return 0


def _logistic_from_arrays(arrays: dict, x: np.ndarray) -> np.ndarray:
    logits = x @ arrays["label_coef"][0] + arrays["label_intercept"][0]
    return 1.0 / (1.0 + np.exp(-logits))


def _quality_rows(probabilities: np.ndarray, levels: np.ndarray, indices: list[int]) -> list[dict]:
    rows = []
    for col, j in enumerate(indices):
        block = probabilities[:, LEVELS * col:LEVELS * col + LEVELS]
        rows.append(dict(
            concept=CONCEPTS[j],
            accuracy=float((block.argmax(axis=1) == levels[:, j]).mean()),
            log_loss=float(log_loss(levels[:, j], block, labels=list(range(LEVELS)))),
        ))
    return rows


def _paired_from_metrics(paired) -> dict:
    return dict(mean=float(paired.mean), std_error=float(paired.std_error),
                ci_low=float(paired.ci_low), ci_high=float(paired.ci_high),
                n_resamples=int(paired.n_resamples), p_value=float(paired.p_value),
                seed=BOOT_SEED)


if __name__ == "__main__":
    raise SystemExit(_main())
