"""Derm7pt loading, three-level concept encoding, and split construction.

Split policy (final proposal Sec. 5.5, and decision D1 in IMPLEMENTATION_PLAN.md):
the primary test split is re-derived from the official train+valid pool and written to
``data/manifests/`` before any model is trained. The official test split is retained as a
reporting-only split and is never used for model selection or concept pruning.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as cfgmod
from .schema import ANNOTATED_CONCEPT_IDS, concept_ids, load_schema

OFFICIAL_SPLITS = ("train", "valid", "test")
PRIMARY_SPLITS = ("train", "valid", "test")


@dataclass
class Dataset:
    """A loaded Derm7pt split with labels and three-level concept targets."""

    name: str
    frame: pd.DataFrame
    paths: list[str]
    y: np.ndarray
    levels: np.ndarray          # (N, K) integer concept levels
    concept_ids: list[str]

    def __len__(self) -> int:
        return len(self.y)

    @property
    def melanoma(self) -> int:
        return int(self.y.sum())


# --------------------------------------------------------------------------- encoding


def list_concept_vocabulary(frame: pd.DataFrame, concepts: list[str] | None = None) -> dict[str, list[str]]:
    """Observed raw vocabulary per concept, so the encoding rule can be audited."""
    concepts = concepts or concept_ids()
    return {c: sorted(frame[c].astype(str).str.lower().unique()) for c in concepts}


#: Explicit raw-value -> level table, per concept. This table is the encoding: it replaces
#: substring matching, which silently mis-levelled ``dotted``.
#:
#: Each entry was fixed against the dataset's own ``seven_point_score`` by residual analysis
#: (proposal Sec. 5.1 / audit F1): the six non-vascular concepts are subtracted out, and the
#: residual the dataset leaves on each vascular subtype is exactly +2 for ``dotted`` (n=53)
#: and ``linear irregular`` (n=18) and exactly 0 for every other subtype. The table therefore
#: reproduces the dataset's own scoring field, and
#: ``tests/test_splits_and_encoding.py`` asserts it reconstructs that field.
#:
#: Two errors are corrected here relative to the previous substring rule:
#:
#: 1. ``dotted`` was mapped to 1. The dataset credits it +2 points, so 53 cases (5.2%) were
#:    under-counted and the derived seven-point rule was 0.009 AUROC below the published one.
#: 2. ``arborizing`` was *described* in ``schema.py`` as atypical (level 2) while being encoded
#:    as 1. The dataset never credits it. The schema text over-claimed; both files now agree
#:    that arborizing vessels are present but not atypical under this checklist.
#:
#: ``regression_structures`` and ``blue_whitish_veil`` are binary: the checklist scores
#: presence, not type, so all present subtypes map to 1. Level 2 is unreachable for them and
#: no spurious level is invented.
ENCODING_TABLE: dict[str, dict[str, int]] = {
    "pigment_network": {"absent": 0, "typical": 1, "atypical": 2},
    "streaks": {"absent": 0, "regular": 1, "irregular": 2},
    "pigmentation": {
        "absent": 0,
        "diffuse regular": 1, "localized regular": 1,
        "diffuse irregular": 2, "localized irregular": 2,
    },
    "regression_structures": {
        "absent": 0, "white areas": 1, "blue areas": 1, "combinations": 1,
    },
    "dots_and_globules": {"absent": 0, "regular": 1, "irregular": 2},
    "blue_whitish_veil": {"absent": 0, "present": 1},
    "vascular_structures": {
        "absent": 0,
        # present but NOT atypical under this checklist: the dataset credits none of these.
        "arborizing": 1, "comma": 1, "hairpin": 1, "wreath": 1, "within regression": 1,
        # atypical: credited +2 by the dataset.
        "dotted": 2, "linear irregular": 2,
    },
}

#: Values that stand in for a missing cell. ``encode_level`` maps them to 0, which is only
#: sound because ``assert_no_missing_concepts`` runs first and raises on real missing data.
_MISSING_TOKENS = frozenset({"nan", ""})


def encode_level(value: object, concept: str | None = None) -> int:
    """Map a raw checklist value to 0 absent / 1 typical-or-regular / 2 atypical-or-irregular.

    Lookup is exact against :data:`ENCODING_TABLE`. An unmapped value raises rather than
    falling back to a default: a silent default is precisely how ``dotted`` was mis-levelled,
    and a checklist vocabulary the table has not been audited against must not be guessed at.

    A missing value encodes as 0. That is a deliberate choice, not an oversight: on Derm7pt no
    checklist cell is missing (verified 0/1011 in all seven columns), and
    ``assert_no_missing_concepts`` guards that. If a future dataset does contain missing cells,
    treating them as "absent" would silently encode a missing label as a negative label, which
    Sec. 6.3 forbids. The guard is what makes the branch safe.

    ``concept`` may be omitted, in which case the value is resolved across every concept's
    table and the lookup must be unambiguous. That is convenient for tests and for
    single-concept probes; encoding a full frame passes the concept id.
    """
    text = str(value).lower().strip()
    if text in _MISSING_TOKENS:
        return 0
    if concept is not None:
        table = ENCODING_TABLE.get(concept)
        if table is None:
            raise ValueError(f"no encoding table for concept {concept!r}")
        if text not in table:
            raise ValueError(
                f"raw value {text!r} is not in the audited encoding table for {concept!r}; "
                "extend ENCODING_TABLE explicitly rather than letting it default to a level"
            )
        return table[text]
    matches = {
        level
        for table in ENCODING_TABLE.values()
        for raw, level in table.items()
        if raw == text
    }
    if not matches:
        raise ValueError(f"raw value {text!r} appears in no concept's encoding table")
    if len(matches) > 1:
        raise ValueError(
            f"raw value {text!r} is ambiguous without a concept id: maps to {sorted(matches)}"
        )
    return matches.pop()


def encode_frame(frame: pd.DataFrame, concepts: list[str] | None = None) -> pd.DataFrame:
    """Add ``{concept}_lvl`` columns to a metadata frame."""
    concepts = concepts or concept_ids()
    out = frame.copy()
    for concept in concepts:
        out[concept + "_lvl"] = [encode_level(v, concept) for v in out[concept]]
    return out


def assert_no_missing_concepts(frame: pd.DataFrame, concepts: list[str] | None = None) -> None:
    """Guard Sec. 6.3: missing concept labels must not be silently treated as negative.

    ``encode_level`` maps a missing cell to 0 (absent). That is only sound when no cell is
    actually missing, so this check must run before encoding.

    ``isna()`` is tested directly rather than by comparing the string form. Under pandas 3
    string dtype, ``astype(str)`` leaves a missing value as ``nan`` instead of the literal
    ``"nan"``, so a string comparison silently passes on real missing data - which would
    defeat the entire guard.
    """
    concepts = concepts or concept_ids()
    offenders: dict[str, int] = {}
    for concept in concepts:
        if concept not in frame.columns:
            raise ValueError(f"concept column {concept!r} is absent from the metadata frame")
        column = frame[concept]
        missing = int(column.isna().sum())
        text = column.astype("string").str.lower().str.strip()
        missing += int((text == "nan").fillna(False).sum())
        missing += int((text == "").fillna(False).sum())
        if missing:
            offenders[concept] = missing
    if offenders:
        raise ValueError(
            f"missing concept labels present ({offenders}); encode_level would map them to "
            "'absent', silently treating a missing label as a negative label (Sec. 6.3). "
            "Handle them explicitly before encoding."
        )


# --------------------------------------------------------------------------- loading


def _read_index(path: Path) -> set[int]:
    values = pd.to_numeric(pd.read_csv(path, header=None)[0], errors="coerce").dropna().astype(int)
    return set(values)


def load_metadata(derm_root: Path) -> pd.DataFrame:
    """Load meta.csv, assign official splits and the binary melanoma target."""
    meta = pd.read_csv(derm_root / "meta" / "meta.csv")
    meta["case_num"] = pd.to_numeric(meta["case_num"], errors="coerce")
    meta = meta.dropna(subset=["case_num", "derm"]).copy()
    meta["case_num"] = meta["case_num"].astype(int)

    index = {s: _read_index(derm_root / "meta" / f"{s}_indexes.csv") for s in OFFICIAL_SPLITS}
    meta["official_split"] = meta["case_num"].map(
        lambda n: next((s for s in OFFICIAL_SPLITS if n in index[s]), None)
    )
    meta = meta[meta["official_split"].notna()].copy()
    meta["y"] = meta["diagnosis"].str.lower().str.contains("melanoma").astype(int)
    meta["seven_point_score"] = pd.to_numeric(meta["seven_point_score"], errors="coerce")

    assert_no_missing_concepts(meta)
    meta = encode_frame(meta)
    return meta


def assert_splits_disjoint(frame: pd.DataFrame, split_column: str = "split") -> None:
    """Fail loudly on overlap between any two splits (Sec. 5.5, App. A)."""
    groups = {s: set(frame.loc[frame[split_column] == s, "case_num"]) for s in frame[split_column].unique()}
    names = sorted(groups)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            overlap = groups[left] & groups[right]
            if overlap:
                raise AssertionError(f"{left} and {right} share {len(overlap)} case(s): {sorted(overlap)[:5]}")


def stratified_split(
    frame: pd.DataFrame,
    fractions: tuple[float, float, float],
    seed: int,
    split_column: str = "split",
) -> pd.DataFrame:
    """Assign a deterministic stratified ``train``/``valid``/``test`` split.

    Stratified on the melanoma label so each split keeps the cohort prevalence, which the
    AUROC estimator depends on.
    """
    if not abs(sum(fractions) - 1.0) < 1e-9:
        raise ValueError(f"split fractions must sum to 1, got {fractions}")
    rng = np.random.default_rng(seed)
    out = frame.copy()
    out[split_column] = ""
    for label, group in out.groupby("y"):
        cases = group["case_num"].to_numpy().copy()
        rng.shuffle(cases)
        n = len(cases)
        n_train = int(round(n * fractions[0]))
        n_valid = int(round(n * fractions[1]))
        boundaries = {
            "train": set(cases[:n_train]),
            "valid": set(cases[n_train:n_train + n_valid]),
            "test": set(cases[n_train + n_valid:]),
        }
        for name, members in boundaries.items():
            out.loc[out["case_num"].isin(members), split_column] = name
    assert_splits_disjoint(out, split_column)
    return out


def build_primary_splits(
    meta: pd.DataFrame,
    fractions: tuple[float, float, float],
    seed: int,
) -> pd.DataFrame:
    """Primary splits (D1): re-derived from the official train+valid pool.

    The official test split is excluded from the pool so it remains available as an
    independent reporting split.
    """
    pool = meta[meta["official_split"].isin(("train", "valid"))].copy()
    return stratified_split(pool, fractions, seed)


def to_dataset(name: str, frame: pd.DataFrame, derm_root: Path, concepts: list[str] | None = None) -> Dataset:
    concepts = concepts or concept_ids()
    level_cols = [c + "_lvl" for c in concepts]
    return Dataset(
        name=name,
        frame=frame.reset_index(drop=True),
        paths=[str(derm_root / "images" / d) for d in frame["derm"]],
        y=frame["y"].to_numpy(dtype=int),
        levels=frame[level_cols].to_numpy(dtype=int),
        concept_ids=list(concepts),
    )


def load_datasets(
    derm_root: Path | None = None,
    manifest_dir: Path | None = None,
) -> tuple[dict[str, Dataset], dict[str, Dataset], pd.DataFrame]:
    """Load the primary splits and the reporting-only official test split.

    Returns ``(primary, reporting, meta)``.
    """
    cfg = cfgmod.CFG
    derm_root = derm_root or (cfgmod.DATA / "Derm7pt" / "release_v0")
    manifest_dir = manifest_dir or cfgmod.MANIFESTS

    meta = load_metadata(derm_root)
    split_frame = build_primary_splits(meta, tuple(cfg["split_fractions"]), int(cfg["split_seed"]))

    primary = {
        s: to_dataset(f"primary_{s}", split_frame[split_frame["split"] == s], derm_root)
        for s in PRIMARY_SPLITS
    }
    reporting = {
        "official_test": to_dataset(
            "official_test", meta[meta["official_split"] == "test"], derm_root
        )
    }
    save_manifests(split_frame, meta, manifest_dir)
    return primary, reporting, meta


def split_summary(datasets: dict[str, Dataset]) -> pd.DataFrame:
    rows = []
    for name, dataset in datasets.items():
        rows.append(
            dict(
                split=name,
                n=len(dataset),
                melanoma=dataset.melanoma,
                benign=int((1 - dataset.y).sum()),
                prevalence=round(float(dataset.y.mean()), 4),
            )
        )
    return pd.DataFrame(rows)


def save_manifests(split_frame: pd.DataFrame, meta: pd.DataFrame, manifest_dir: Path) -> dict[str, Path]:
    """Write split manifests before modelling (Sec. 5.5).

    The manifest records the split rule, the seed, and every case identifier so the split
    can be reproduced without re-running the notebook.
    """
    manifest_dir.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}

    columns = ["case_num", "derm", "diagnosis", "y", "official_split", "split"] + [
        c + "_lvl" for c in concept_ids()
    ]
    split_path = manifest_dir / "primary_splits.csv"
    split_frame[columns].sort_values("case_num").to_csv(split_path, index=False)
    written["primary_splits"] = split_path

    official_path = manifest_dir / "official_splits.csv"
    meta[["case_num", "derm", "diagnosis", "y", "official_split"]].sort_values("case_num").to_csv(
        official_path, index=False
    )
    written["official_splits"] = official_path

    summary = {
        "rule": cfgmod.CFG["split_source"],
        "seed": cfgmod.CFG["split_seed"],
        "fractions": dict(zip(PRIMARY_SPLITS, cfgmod.CFG["split_fractions"])),
        "pool": "official train + valid only; official test held out for reporting",
        "counts": {
            s: {
                "n": int((split_frame["split"] == s).sum()),
                "melanoma": int(split_frame.loc[split_frame["split"] == s, "y"].sum()),
            }
            for s in PRIMARY_SPLITS
        },
        "official_test_reporting": {
            "n": int((meta["official_split"] == "test").sum()),
            "melanoma": int(meta.loc[meta["official_split"] == "test", "y"].sum()),
        },
        "disjoint": True,
        "note": (
            "The official test split was executed repeatedly during pipeline debugging and is "
            "therefore reporting-only. It is never used for model selection or pruning."
        ),
    }
    summary_path = manifest_dir / "split_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2))
    written["summary"] = summary_path
    return written
