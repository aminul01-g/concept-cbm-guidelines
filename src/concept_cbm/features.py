"""Frozen image feature extraction with a cache keyed by split identity.

The earlier cache was keyed by ``{dataset}_{split}_{backbone}.npz``, which silently reused a
stale concept array when the encoding or the split membership changed. The key now includes
the concept scheme, a digest of the split's case identifiers, **and** a digest of the
encoding mapping table, so a changed split or a changed encoding always re-extracts.

``n_levels`` alone does not encode the *meaning* of a level. Changing what
``data.encode_level`` maps a raw checklist value to leaves ``CFG['concept_levels']`` at 3, so
without the encoding digest a corrected encoder would silently re-use concept arrays built
under the old mapping and the whole study would re-run on stale labels while appearing to
succeed. That failure mode is real: six orphaned pre-digest ``.npz`` files were present in
``data/features/`` when this was found. Loaded concept arrays are additionally validated
against the declared level set before use.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Sequence

import numpy as np
import torch
import torch.nn as nn
import torchvision.models as tvm
import torchvision.transforms as T
from PIL import Image
from torch.utils.data import DataLoader

from . import config as cfgmod

TRANSFORM = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])

FEAT_DIR = cfgmod.DATA / "features"


class ImageItems(torch.utils.data.Dataset):
    def __init__(self, paths: Sequence[str], labels: Sequence[int], concepts: np.ndarray):
        self.paths = list(paths)
        self.labels = list(labels)
        self.concepts = concepts

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, index: int):
        image = TRANSFORM(Image.open(self.paths[index]).convert("RGB"))
        return image, self.labels[index], torch.tensor(self.concepts[index], dtype=torch.long)


def build_backbone(name: str, device: torch.device) -> tuple[nn.Module, int]:
    """Frozen encoder.

    Deviation from Sec. 6.3: the proposal asks for a frozen vision-language encoder. ResNet-50
    is used instead; the deviation is recorded in ``reports/dataset_audit.md`` and in the run
    manifest.
    """
    if name != "resnet50":
        raise ValueError(f"unsupported backbone {name}; Sec. 6.3 requires recording any change")
    model = tvm.resnet50(weights=tvm.ResNet50_Weights.IMAGENET1K_V1)
    model.fc = nn.Identity()
    return model.eval().to(device), cfgmod.FEAT_DIM


def split_digest(case_numbers: Sequence[int], name: str) -> str:
    """Stable digest of a split's membership, so re-splitting invalidates the cache."""
    payload = f"{name}:" + ",".join(str(c) for c in sorted(int(c) for c in case_numbers))
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


def encoding_digest(mapping: dict[str, int] | None = None) -> str:
    """Digest of the raw-value -> level mapping, so an encoding change invalidates the cache.

    ``mapping`` defaults to :data:`concept_cbm.data.ENCODING_TABLE`. The digest covers the
    *semantics* of the encoding, which ``concept_levels`` cannot: both the shipped mapping
    and a corrected one declare three levels.
    """
    from .data import ENCODING_TABLE

    table = ENCODING_TABLE if mapping is None else mapping
    payload = ";".join(f"{key}={table[key]}" for key in sorted(table))
    return hashlib.sha256(payload.encode()).hexdigest()[:8]


def cache_path(
    split_name: str,
    digest: str,
    backbone: str,
    levels: int,
    encoding_version: str | None = None,
) -> Path:
    """Cache key. ``encoding_version`` defaults to the live encoding digest."""
    version = encoding_digest() if encoding_version is None else encoding_version
    return FEAT_DIR / f"{split_name}_{digest}_{backbone}_lvl{levels}_{version}.npz"


def validate_levels(levels: np.ndarray, context: str, n_levels: int) -> None:
    """Fail loudly if a cached concept array does not match the declared encoding."""
    observed = set(np.unique(levels).tolist())
    if not observed <= set(range(n_levels)):
        raise ValueError(
            f"{context}: concept levels {observed} exceed concept_levels={n_levels}; "
            "the cache is stale, delete data/features and rerun"
        )


def extract(
    paths: Sequence[str],
    labels: Sequence[int],
    levels: np.ndarray,
    backbone: nn.Module,
    device: torch.device,
    split_name: str,
    digest: str,
    backbone_name: str,
    n_levels: int,
) -> dict[str, np.ndarray]:
    """Extract (or load) frozen features and concept levels for one split."""
    path = cache_path(split_name, digest, backbone_name, n_levels)
    if path.exists():
        stored = np.load(path)
        validate_levels(stored["c"], path.name, n_levels)
        return {k: stored[k] for k in stored.files}

    dataset = ImageItems(paths, labels, levels)
    loader = DataLoader(dataset, batch_size=64, shuffle=False, num_workers=2)
    xs, ys, cs = [], [], []
    with torch.no_grad():
        for images, batch_y, batch_c in loader:
            xs.append(backbone(images.to(device)).cpu().numpy())
            ys.append(batch_y.numpy())
            cs.append(batch_c.numpy())
    out = {
        "X": np.concatenate(xs),
        "y": np.concatenate(ys).astype(int),
        "c": np.concatenate(cs).astype(int),
    }
    validate_levels(out["c"], split_name, n_levels)
    FEAT_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(path, **out)
    return out
