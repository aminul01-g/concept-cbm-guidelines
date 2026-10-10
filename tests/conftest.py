"""Shared fixtures. Makes the ``src`` layout importable without an install step."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@pytest.fixture(scope="session")
def project_root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def records():
    from concept_cbm.schema import load_schema

    return load_schema()


@pytest.fixture(scope="session")
def derm_root() -> Path:
    return ROOT / "data" / "Derm7pt" / "release_v0"


@pytest.fixture(scope="session")
def meta(derm_root):
    from concept_cbm.data import load_metadata

    return load_metadata(derm_root)


@pytest.fixture(scope="session")
def split_frame(meta):
    from concept_cbm.config import CFG
    from concept_cbm.data import build_primary_splits

    return build_primary_splits(meta, tuple(CFG["split_fractions"]), int(CFG["split_seed"]))
