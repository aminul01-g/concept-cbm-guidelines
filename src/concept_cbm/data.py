"""Derm7pt loading, three-level concept encoding, and split construction.

Split policy (final proposal Sec. 5.5, and decision D1; see
``configs/preregistration.md`` Sec. 2 and ``experiments/manifest.json`` ``splits`` --
``IMPLEMENTATION_PLAN.md``, which also recorded D1, was deleted in commit 3b6c87c and is
recoverable per ``reports/artifact_recovery_log.md``):
the primary test split is re-derived from the official train+valid pool and written to
``data/manifests/`` before any model is trained. The official test split is retained as a
reporting-only split and is never used for model selection or concept pruning.

Inconsistency policy (final proposal Sec. 5.4, decision D7): option C, asymmetric
``Derm7pt+``. See :func:`inconsistent_profiles`.
"""

from __future__ import annotations

import collections
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from . import config as cfgmod
from .schema import ANNOTATED_CONCEPT_IDS, concept_ids, load_schema

OFFICIAL_SPLITS = ("train", "valid", "test")
PRIMARY_SPLITS = ("train", "valid", "test")

#: The four inconsistency strategies the proposal Sec. 5.4 permits.
INCONSISTENCY_STRATEGIES = ("A", "B", "C", "D")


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
    """Read one ``*_indexes.csv`` file as a set of 0-based ROW OFFSETS into ``meta.csv``.

    Audit PD-02. These files are row offsets, not ``case_num`` values. Upstream
    (``derm7pt/dataset.py``) consumes them as ``df.iloc[train_indexes]`` and asserts
    ``sorted(all_indexes) == range(len(df))``. Reading them as ``case_num`` instead references a
    nonexistent case (``case_num == 0``) and leaves ``case_num == 1011`` -- a melanoma -- assigned
    to no official split, so it is dropped and the primary pool is built from mislabelled rows.

    The loader asserts the row-offset partition holds exactly (see :func:`assert_index_partition`)
    rather than silently coercing, so a change in the released files fails loudly.
    """
    values = pd.to_numeric(pd.read_csv(path, header=None)[0], errors="coerce").dropna().astype(int)
    return set(values)


def assert_index_partition(index: Mapping[str, set[int]], n_rows: int) -> None:
    """The three index files must be 0-based ROW OFFSETS covering every row exactly once (PD-02).

    This is the precondition the loader was previously missing. Under the wrong (``case_num``)
    reading the union does not equal ``range(n_rows)``; under the correct (row-offset) reading it
    does. Asserting it makes the convention explicit and detects a future change in the released
    index files.
    """
    union: set[int] = set()
    for split in OFFICIAL_SPLITS:
        partition = index[split]
        union |= partition
        if not partition <= set(range(n_rows)):
            raise ValueError(
                f"{split}_indexes.csv contains offsets outside range(0, {n_rows}); the index files "
                "are 0-based row offsets into meta.csv (PD-02)"
            )
    for a, b in (("train", "valid"), ("train", "test"), ("valid", "test")):
        overlap = index[a] & index[b]
        if overlap:
            raise ValueError(
                f"{a} and {b} index files overlap on {len(overlap)} row(s); they must partition the "
                "dataset (PD-02)"
            )
    if union != set(range(n_rows)):
        missing = sorted(set(range(n_rows)) - union)
        raise ValueError(
            f"official index files must cover every row of meta.csv exactly once (PD-02); "
            f"{len(union)} of {n_rows} rows covered, {len(missing)} unassigned (e.g. {missing[:5]})"
        )


def load_metadata(derm_root: Path) -> pd.DataFrame:
    """Load meta.csv, assign official splits and the binary melanoma target.

    Official split membership is read from ``*_indexes.csv`` as **0-based row offsets into this
    file's on-disk order** (PD-02, upstream convention), not as ``case_num``. The mapping is
    applied by positional row index, so it survives the ``dropna`` below.
    """
    meta = pd.read_csv(derm_root / "meta" / "meta.csv")
    meta["case_num"] = pd.to_numeric(meta["case_num"], errors="coerce")
    # Positional row index before dropping, so it matches the offsets in the *_indexes.csv files.
    meta["_row_offset"] = np.arange(len(meta))
    meta = meta.dropna(subset=["case_num", "derm"]).copy()
    meta["case_num"] = meta["case_num"].astype(int)

    index = {s: _read_index(derm_root / "meta" / f"{s}_indexes.csv") for s in OFFICIAL_SPLITS}
    assert_index_partition(index, len(meta))
    meta["official_split"] = meta["_row_offset"].map(
        lambda i: next((s for s in OFFICIAL_SPLITS if i in index[s]), None)
    )
    meta = meta[meta["official_split"].notna()].copy()
    meta["y"] = meta["diagnosis"].str.lower().str.contains("melanoma").astype(int)
    meta["seven_point_score"] = pd.to_numeric(meta["seven_point_score"], errors="coerce")

    assert_no_missing_concepts(meta)
    meta = encode_frame(meta)
    return meta.drop(columns=["_row_offset"])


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


# --------------------------------------------------------------------------- Sec. 5.4 gate


def inconsistent_profiles(
    frame: pd.DataFrame,
    concepts: list[str] | None = None,
) -> pd.DataFrame:
    """Cases whose concept profile is shared by both classes (proposal Sec. 5.4).

    A hard bottleneck maps one concept vector to one prediction, so a profile annotated as
    both melanoma and non-melanoma cannot be represented by any thresholding of that profile
    alone: at least ``min(n_positive, n_negative)`` of its cases must be misclassified. That
    is the hard-bottleneck ceiling the Sec. 5.1 citation gives as ~92%, and it is a property
    of the *annotations*, not of any model.

    Profiles are formed from the **raw categorical vocabulary**, not the three-level encoding.
    Sec. 5.1 states the rate over the raw checklist fields, and collapsing to three levels
    merges profiles that the clinicians recorded separately, which inflates the apparent
    inconsistency rate. The choice is declared in ``reports/dataset_audit.md``.

    Returns the rows of ``frame`` that sit on an inconsistent profile, with the profile's
    class counts attached.
    """
    concepts = concepts or concept_ids()
    profiles = [tuple(str(v).lower() for v in row) for row in frame[concepts].to_numpy()]
    labels: dict[tuple, list[int]] = collections.defaultdict(list)
    for profile, label in zip(profiles, frame["y"].to_numpy()):
        labels[profile].append(int(label))
    conflicting = {p for p, v in labels.items() if 0 < sum(v) < len(v)}
    mask = np.array([p in conflicting for p in profiles], dtype=bool)
    out = frame.loc[mask].copy()
    out["profile_n_positive"] = [sum(labels[p]) for p in (profiles[i] for i in np.flatnonzero(mask))]
    out["profile_n"] = [len(labels[p]) for p in (profiles[i] for i in np.flatnonzero(mask))]
    return out


def inconsistency_summary(frame: pd.DataFrame, concepts: list[str] | None = None) -> dict[str, object]:
    """Measured inconsistency rate and the resulting hard-bottleneck ceiling."""
    concepts = concepts or concept_ids()
    profiles = [tuple(str(v).lower() for v in row) for row in frame[concepts].to_numpy()]
    labels: dict[tuple, list[int]] = collections.defaultdict(list)
    for profile, label in zip(profiles, frame["y"].to_numpy()):
        labels[profile].append(int(label))
    conflicting = {p for p, v in labels.items() if 0 < sum(v) < len(v)}
    affected = [i for i, p in enumerate(profiles) if p in conflicting]
    # One prediction per profile, so the forced error is counted once per *profile*, not
    # once per case in it. Summing over affected indices would multiply it by group size.
    forced_wrong = sum(
        min(sum(labels[p]), len(labels[p]) - sum(labels[p])) for p in conflicting
    )
    n = len(frame)
    return {
        "profiles_total": len(labels),
        "profiles_inconsistent": len(conflicting),
        "profile_rate": round(len(conflicting) / len(labels), 4) if labels else 0.0,
        "images_on_inconsistent_profiles": len(affected),
        "image_rate": round(len(affected) / n, 4) if n else 0.0,
        "hard_bottleneck_ceiling": round(1 - forced_wrong / n, 4) if n else 0.0,
        "forced_misclassifications": int(forced_wrong),
    }


def apply_inconsistency_filter(
    frame: pd.DataFrame,
    strategy: str | None = None,
    filter_kind: str | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Apply the pre-registered Sec. 5.4 strategy. Returns ``(kept_frame, audit)``.

    Strategy **C** (asymmetric ``Derm7pt+``, the one taken here) drops every case on an
    inconsistent profile *except* melanoma cases. Melanoma is the positive class: discarding
    it would shrink an already small minority class and inflate the AUROC standard error,
    whereas discarding the benign majority costs statistical power without touching class
    balance. The asymmetry is declared, not incidental.

    Strategy **B** (symmetric) drops all inconsistent cases. Strategy **A** keeps everything
    and requires the rate to be disclosed. Strategy **D** reports both arms. Options B, C
    and D all remove the hard-bottleneck ceiling for the cases that remain, because no
    retained profile is shared across classes.
    """
    strategy = strategy or cfgmod.CFG["inconsistency_strategy"]
    filter_kind = filter_kind or cfgmod.CFG["inconsistency_filter"]
    if strategy not in INCONSISTENCY_STRATEGIES:
        raise ValueError(
            f"inconsistency strategy {strategy!r} is not one of {INCONSISTENCY_STRATEGIES}; "
            "proposal Sec. 5.4 requires an explicit A/B/C/D choice before any training"
        )
    if strategy in ("B", "C", "D") and filter_kind not in ("asymmetric", "symmetric", "dual"):
        raise ValueError(
            f"inconsistency_filter {filter_kind!r} is not a recognised filter kind; the "
            "strategy and the filter must describe the same operation"
        )
    if strategy == "C" and filter_kind != "asymmetric":
        raise ValueError(
            "strategy C is defined as the asymmetric Derm7pt+ filter; declaring it with "
            f"filter {filter_kind!r} would misdescribe what was applied"
        )

    inconsistent = inconsistent_profiles(frame)
    affected = set(inconsistent["case_num"])
    y = frame["y"].to_numpy()

    if strategy == "A":
        kept = frame.copy()
        excluded: list[int] = []
    elif strategy in ("B", "C"):
        if strategy == "B":
            drop = np.array([case in affected for case in frame["case_num"]])
        else:
            drop = np.array([case in affected for case in frame["case_num"]]) & (y == 0)
        excluded = [int(c) for c in frame.loc[drop, "case_num"]]
        kept = frame.loc[~drop].copy()
    else:  # D: dual reporting -- the symmetric arm is carried in the audit record
        drop = np.array([case in affected for case in frame["case_num"]])
        excluded = [int(c) for c in frame.loc[drop, "case_num"]]
        kept = frame.loc[~drop].copy()

    audit = {
        "strategy": strategy,
        "filter": filter_kind,
        "profiles_formed_on": "raw categorical vocabulary (proposal Sec. 5.1 definition)",
        "before": inconsistency_summary(frame),
        "after": inconsistency_summary(kept) if len(kept) else None,
        "n_before": int(len(frame)),
        "n_after": int(len(kept)),
        "melanoma_before": int(y.sum()),
        "melanoma_after": int(kept["y"].sum()),
        "excluded_case_ids": sorted(excluded),
        "n_excluded": len(excluded),
        "rationale": _INCONSISTENCY_RATIONALE[strategy],
    }
    return kept, audit


_INCONSISTENCY_RATIONALE = {
    "A": (
        "Raw data retained with soft concepts. The inconsistency rate must be disclosed "
        "alongside every result, because a hard bottleneck cannot represent a profile "
        "annotated as both classes."
    ),
    "B": (
        "Symmetric Derm7pt+. Every case on an inconsistent profile is dropped. Maximally "
        "symmetric, but it discards melanoma cases too and roughly doubles the AUROC "
        "standard error on an already underpowered test split."
    ),
    "C": (
        "Asymmetric Derm7pt+. Cases on inconsistent profiles are dropped except melanoma. "
        "Removes the hard-bottleneck ceiling entirely while retaining 100% of melanoma cases "
        "in every split. The asymmetry is declared: melanoma is the minority positive class, "
        "and discarding it would cost class balance as well as power."
    ),
    "D": "Both the raw and the filtered arm are reported side by side.",
}


def faithfulness_eligible_mask(frame: pd.DataFrame) -> np.ndarray:
    """Eligibility mask for the primary faithfulness endpoint (Sec. 5.4 item 2).

    Proposal Sec. 5.4 item 2 requires intervention results on inconsistent profiles to be
    excluded from the primary faithfulness endpoint, "or analysed separately as sensitivity
    analyses", and permits this either directly or **after filtering**.

    Under strategies B/C/D the filter has already been applied, so every retained case is
    eligible and this returns all-True. That is not a no-op guard: it is the honest reading,
    because discarding the retained melanoma cases would make option C self-defeating -- the
    strategy exists precisely to keep them. Under strategy A nothing is filtered and this
    mask excludes every case that still sits on an inconsistent profile.
    """
    inconsistent = set(inconsistent_profiles(frame)["case_num"])
    return np.array([case not in inconsistent for case in frame["case_num"]], dtype=bool)


def apply_non_dermoscopic_filter(
    frame: pd.DataFrame,
    excluded_case_ids: Sequence[int] | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Drop cases whose dermoscopic image is a substituted clinical photograph (PD-06).

    Nine released cases have ``clinic == derm`` byte-for-byte and the dataset's own note
    *"Clinical missing and replaced with derm"*. This is a dermoscopy study, so those images are
    not dermoscopic and cannot measure what the study measures. Excluded here rather than
    reported, because a retained clinical image would let a non-dermoscopic appearance contribute
    to concept prediction and label prediction alike.

    Applied inside split construction so the released manifests describe exactly the analysed
    population (proposal Sec. 5.4 item 4, Sec. 5.5). The exclusion is a property of the released
    data, not of any observed result, so no selection bias flows from it.

    The function is safe to call on any frame: it drops the listed cases that are present. A
    listed case *absent* from a sub-frame (e.g. a pool that excludes the official test split) is
    expected and not an error; the guard that the full released set still contains all nine runs
    in the tests.
    """
    excluded = list(cfgmod.CFG["excluded_non_dermoscopic_case_ids"]
                    if excluded_case_ids is None else excluded_case_ids)
    present = sorted(set(excluded) & set(frame["case_num"]))
    drop = frame["case_num"].isin(present)
    kept = frame.loc[~drop].copy()
    y = frame["y"].to_numpy()
    audit = {
        "reason": "clinic == derm byte-for-byte; dataset note 'Clinical missing and replaced with derm'",
        "n_before": int(len(frame)),
        "n_after": int(len(kept)),
        "n_excluded": int(drop.sum()),
        "melanoma_before": int(y.sum()),
        "melanoma_after": int(kept["y"].sum()),
        "excluded_case_ids": present,
        "excluded_melanoma_case_ids": [
            int(c) for c in frame.loc[drop & (frame["y"] == 1), "case_num"]
        ],
    }
    return kept, audit


def build_primary_splits(
    meta: pd.DataFrame,
    fractions: tuple[float, float, float],
    seed: int,
    inconsistency_strategy: str | None = None,
) -> pd.DataFrame:
    """Primary splits (D1): re-derived from the official train+valid pool.

    The official test split is excluded from the pool so it remains available as an
    independent reporting split.

    Two filters run **inside** this function rather than downstream, so the manifest written from
    the returned frame describes exactly the cases the study trained on:

    1. the PD-06 non-dermoscopic exclusion (Sec. 4.2), and
    2. the Sec. 5.4 inconsistency filter.

    Filtering after the manifest would publish a split description that does not match the data.
    """
    pool = meta[meta["official_split"].isin(("train", "valid"))].copy()
    pool, _ = apply_non_dermoscopic_filter(pool)
    if inconsistency_strategy is not False:                # `False` disables, for tests only
        pool, _ = apply_inconsistency_filter(pool, inconsistency_strategy)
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
    split_frame, inconsistency = build_primary_splits_with_audit(
        meta, tuple(cfg["split_fractions"]), int(cfg["split_seed"])
    )

    primary = {
        s: to_dataset(f"primary_{s}", split_frame[split_frame["split"] == s], derm_root)
        for s in PRIMARY_SPLITS
    }
    # The reporting-only official test split carries the same PD-06 exclusion: a clinical
    # photograph is out of scope for a dermoscopy study in every split, not only the primary one.
    official_test, non_derm_reporting = apply_non_dermoscopic_filter(
        meta[meta["official_split"] == "test"]
    )
    reporting = {"official_test": to_dataset("official_test", official_test, derm_root)}
    save_manifests(
        split_frame, meta, manifest_dir, inconsistency=inconsistency,
        non_dermoscopic=inconsistency.get("non_dermoscopic_exclusion"),
    )
    return primary, reporting, meta


def build_primary_splits_with_audit(
    meta: pd.DataFrame,
    fractions: tuple[float, float, float],
    seed: int,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """``build_primary_splits`` plus the Sec. 5.4 audit record the manifests must carry."""
    pool = meta[meta["official_split"].isin(("train", "valid"))].copy()
    pool, non_derm = apply_non_dermoscopic_filter(pool)
    pool, audit = apply_inconsistency_filter(pool)
    split_frame = stratified_split(pool, fractions, seed)
    audit["non_dermoscopic_exclusion"] = non_derm
    audit["per_split"] = {
        s: {
            "n": int((split_frame["split"] == s).sum()),
            "melanoma": int(split_frame.loc[split_frame["split"] == s, "y"].sum()),
        }
        for s in PRIMARY_SPLITS
    }
    return split_frame, audit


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


def save_manifests(
    split_frame: pd.DataFrame,
    meta: pd.DataFrame,
    manifest_dir: Path,
    inconsistency: dict[str, object] | None = None,
    non_dermoscopic: dict[str, object] | None = None,
) -> dict[str, Path]:
    """Write split manifests before modelling (Sec. 5.5).

    The manifest records the split rule, the seed, and every case identifier so the split
    can be reproduced without re-running the notebook.

    Proposal Sec. 5.4 item 4 additionally requires the chosen inconsistency filter, the list
    of excluded image IDs, and the rationale to be released with the split manifests. The
    excluded IDs are written to their own file, because a few hundred of them inline in the
    summary would bury the counts that matter. The PD-06 non-dermoscopic exclusion (Sec. 4.2)
    gets its own file and its own summary block, since it applies to every split including the
    reporting-only official test split.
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

    inconsistency = inconsistency or {}
    if inconsistency.get("excluded_case_ids"):
        excluded_path = manifest_dir / "excluded_inconsistent_cases.csv"
        meta.loc[
            meta["case_num"].isin(set(inconsistency["excluded_case_ids"])),
            ["case_num", "derm", "diagnosis", "y", "official_split"],
        ].sort_values("case_num").to_csv(excluded_path, index=False)
        written["excluded_cases"] = excluded_path

    non_dermoscopic = dict(non_dermoscopic or {})
    # The released exclusion file lists all nine PD-06 cases, wherever they sit, so the manifest
    # documents the full decision rather than only its effect on the primary pool.
    non_dermoscopic.setdefault("all_excluded_case_ids", list(
        cfgmod.CFG["excluded_non_dermoscopic_case_ids"]
    ))
    if non_dermoscopic.get("excluded_case_ids"):
        non_derm_path = manifest_dir / "excluded_non_dermoscopic_cases.csv"
        meta.loc[
            meta["case_num"].isin(set(non_dermoscopic["all_excluded_case_ids"])),
            ["case_num", "derm", "clinic", "diagnosis", "y", "official_split"],
        ].sort_values("case_num").to_csv(non_derm_path, index=False)
        written["excluded_non_dermoscopic_cases"] = non_derm_path

    # The reporting-only official test split is described against the FULL nine-case exclusion, not
    # the pool subset: two of the nine live in the official test split, and dropping them there too
    # is what keeps this a dermoscopy study in every split. Reporting the un-filtered 395 would
    # describe a population the study does not analyse.
    all_excluded = set(cfgmod.CFG["excluded_non_dermoscopic_case_ids"])
    official_test = meta[meta["official_split"] == "test"]
    retained_official_test = official_test[~official_test["case_num"].isin(all_excluded)]
    summary = {
        "rule": cfgmod.CFG["split_source"],
        "seed": cfgmod.CFG["split_seed"],
        "fractions": dict(zip(PRIMARY_SPLITS, cfgmod.CFG["split_fractions"])),
        "pool": "official train + valid only; official test held out for reporting",
        "index_convention": (
            "*_indexes.csv are 0-based row offsets into meta.csv (PD-02, upstream convention); "
            "the loader asserts the three files partition every released row exactly once"
        ),
        "counts": {
            s: {
                "n": int((split_frame["split"] == s).sum()),
                "melanoma": int(split_frame.loc[split_frame["split"] == s, "y"].sum()),
            }
            for s in PRIMARY_SPLITS
        },
        "official_test_reporting": {
            "n": int(len(retained_official_test)),
            "melanoma": int(retained_official_test["y"].sum()),
        },
        "non_dermoscopic_exclusion_pd_06": non_dermoscopic,
        "inconsistency_5_4": inconsistency,
        "disjoint": True,
        "note": (
            "The official test split was executed repeatedly during pipeline debugging and is "
            "therefore reporting-only. It is never used for model selection or pruning. "
            "Proposal Sec. 5.4 option C (asymmetric Derm7pt+) and the PD-06 non-dermoscopic "
            "exclusion are applied inside split construction, so these counts describe the cases "
            "actually studied."
        ),
    }
    summary_path = manifest_dir / "split_summary.json"
    summary_path.write_text(cfgmod.dump_json(summary))
    written["summary"] = summary_path
    return written
