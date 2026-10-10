"""Run-time configuration. Every choice lives here and is written to disk with the results."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

import numpy as np
import torch

#: Frozen-backbone configuration. The final proposal Sec. 6.3 asks for a vision-language
#: encoder; ResNet-50 is used and the deviation is recorded in
#: ``reports/dataset_audit.md``. Sec. 6.3 permits "a specified general-purpose backbone".
BACKBONE = "resnet50"
FEAT_DIM = 2048

CFG: dict[str, Any] = dict(
    # --- reproducibility -------------------------------------------------
    seed=0,
    seeds=[0, 1, 2, 3, 4],          # Sec. 7.1 / App. A: five seeds
    boot_n=2000,                    # Sec. 7.1: 2000 bootstrap resamples
    # --- backbone and projection ----------------------------------------
    backbone=BACKBONE,
    feat_dim=FEAT_DIM,
    concept_levels=3,
    n_pca=128,
    C_grid=[0.01, 0.1, 1.0, 10.0],
    # --- splits (D1) -----------------------------------------------------
    # The official Derm7pt test split was executed repeatedly during pipeline
    # debugging, so the primary test split is re-derived from the official
    # train+valid pool. The official test split is retained as a reporting-only
    # split and is never used for model selection.
    split_source="official_train_valid",
    split_fractions=(0.70, 0.15, 0.15),
    split_seed=20261010,
    # --- Derm7pt inconsistency (final proposal Sec. 5.4, decision D7) ----
    # Sec. 5.4 requires one of A/B/C/D to be chosen and recorded BEFORE any training. The
    # choice here is C (asymmetric Derm7pt+): cases on concept profiles shared by both
    # classes are dropped, except melanoma. That removes the hard-bottleneck ceiling while
    # retaining 100% of melanoma in every split. Rationale and the excluded image IDs are in
    # data/manifests/split_summary.json and reports/dataset_audit.md Sec. 6.
    inconsistency_strategy="C",        # "A" raw + soft | "B" symmetric | "C" asymmetric | "D" dual
    inconsistency_filter="asymmetric",  # how inconsistent profiles are removed
    # --- neural bottleneck ----------------------------------------------
    batch_size=64,
    lr=1e-3,
    weight_decay=1e-4,
    max_epochs=200,
    patience=20,
    lambda_concept=1.0,
    # --- faithfulness (Sec. 6.8) ----------------------------------------
    n_random_controls=100,          # matched random interventions, Sec. 6.8 C
    random_control_seed=7,
    neutral_level="typical_or_regular",  # prespecified reference for categorical concepts
    # --- gate tolerance (Sec. 3.2 of IMPLEMENTATION_PLAN.md) -------------
    # Derived from the MEASURED paired bootstrap SE, not from the abandoned
    # 0.02 non-inferiority margin. Re-measured and written by report.gate().
    gate_tolerance=None,
    # --- scope -----------------------------------------------------------
    use_busi=False,                  # Sec. 5.2: retired, no concept annotations
    use_isic=False,                  # Sec. 5.1: archive has 129 unlabelled images
    use_cbis=False,                  # Sec. 5.3: .tcia file is a manifest, not data
    # --- agent -----------------------------------------------------------
    # Pinned to the local Ollama model for reproducibility (Sec. 10.3: model/version
    # documented, temperature zero). "auto" prefers a hosted key and is available, but a
    # hosted 72B endpoint is neither free nor deterministic enough to pin a study run to.
    agent_backend="ollama",          # "ollama" | "auto" | "hf" | "gemini" | "cache"
    hf_model="Qwen/Qwen2.5-72B-Instruct",
    agent_model="gemini-2.0-flash",
    ollama_url="http://localhost:11434",
    # Pin measured this session: local/qwen2.5:3b returned schema-valid partitions 3/3 at a
    # consistent ~5 s; ornith-1.5:9b returned 0/3 and timed out on every attempt. Sec. 10.3
    # requires the model/version and API settings to be documented and pinned.
    ollama_model="local/qwen2.5:3b",
)

ROOT = Path(".").resolve()
DATA = ROOT / "data"
CONCEPTS = ROOT / "concepts"
CONFIGS = ROOT / "configs"
REPORTS = ROOT / "reports"
EXPERIMENTS = ROOT / "experiments"
MANIFESTS = DATA / "manifests"
GUIDE_DIR = CONFIGS / "guidelines"

DIRS = (DATA, CONCEPTS, CONFIGS, REPORTS, EXPERIMENTS, MANIFESTS, ROOT / "tests", GUIDE_DIR)


def ensure_dirs() -> None:
    for directory in DIRS:
        directory.mkdir(parents=True, exist_ok=True)


def set_seed(seed: int) -> None:
    """Seed every stochastic component."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def write_config(config: dict[str, Any] | None = None) -> Path:
    """Persist the configuration next to the results."""
    CONFIGS.mkdir(parents=True, exist_ok=True)
    path = CONFIGS / "config.json"
    path.write_text(json.dumps(config if config is not None else CFG, indent=2, default=str))
    return path


def load_config() -> dict[str, Any]:
    return json.loads((CONFIGS / "config.json").read_text())
