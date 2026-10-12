"""Provenance and dataset-integrity guards added by the Session 2 audit.

These pin four facts, three of which were found to be wrong:

1. ``*_indexes.csv`` are **row offsets**, not ``case_num`` (PD-02). ``data.load_metadata``
   read them as ``case_num``, which dropped ``case_num == 1011`` (a melanoma) and assigned
   every case to the wrong official split. **Corrected in Session 4**: the loader now maps by
   positional row offset and asserts the partition, and the two PD-02 tests below were inverted
   from "assert the defect" to "assert the fix".
2. The guideline text is written by the pipeline, so the file on disk is a build artifact
   (PD-03). A hand-edit is silently reverted, and the file must never be described as a
   transcription of the publication.
3. The Argenziano citation is resolved. If the ``CITATION UNVERIFIED`` marker is ever
   reintroduced it must fail here rather than reach a manuscript.
4. Nine cases carry a clinical image in the dermoscopic column (PD-06), and they are now
   excluded inside split construction.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import agent, data  # noqa: E402
from concept_cbm.schema import load_schema  # noqa: E402

DERM_ROOT = cfgmod.DATA / "Derm7pt" / "release_v0"

#: Resolved 2026-10-11. Argenziano G, Fabbrocini G, Carli P, De Giorgi V, Sammarco E,
#: Delfino M. Arch Dermatol 1998;134(12):1563-1570.
ARGENZIANO_DOI = "10.1001/archderm.134.12.1563"


@pytest.fixture(scope="module")
def raw_meta() -> pd.DataFrame:
    return pd.read_csv(DERM_ROOT / "meta" / "meta.csv")


@pytest.fixture(scope="module")
def index_offsets(raw_meta: pd.DataFrame) -> dict[str, set[int]]:
    return {
        name: set(
            pd.to_numeric(
                pd.read_csv(DERM_ROOT / "meta" / f"{name}_indexes.csv", header=None)[0],
                errors="coerce",
            ).dropna().astype(int).tolist()
        )
        for name in data.OFFICIAL_SPLITS
    }


# --------------------------------------------------------------------------- PD-02


def test_case_num_is_row_index_plus_one(raw_meta: pd.DataFrame) -> None:
    """The premise that makes the row-offset reading correct must hold exactly."""
    assert (raw_meta["case_num"].to_numpy() == range(1, len(raw_meta) + 1)).all(), (
        "meta.csv no longer satisfies case_num == row_index + 1; the index-convention test "
        "below no longer has a determinate answer and must be re-derived."
    )


def test_official_index_files_partition_the_dataset(raw_meta: pd.DataFrame,
                                                   index_offsets: dict[str, set[int]]) -> None:
    """The three index files must be 0-based ROW OFFSETS covering every row exactly once.

    Upstream (``derm7pt/dataset.py``) consumes them as ``df.iloc[train_indexes]`` and asserts
    ``sorted(all_indexes) == range(len(df))``. Read as ``case_num`` instead, they reference a
    nonexistent case and leave the final melanoma case unassigned, so every case lands in the
    wrong official split.
    """
    n = len(raw_meta)
    union = set().union(*index_offsets.values())
    assert union == set(range(n)), (
        f"the official index files must partition 0..{n - 1} exactly; they do not "
        f"(union covers {len(union)} of {n}). Either the files changed or they are being read "
        "with the wrong key."
    )
    for a, b in (("train", "valid"), ("train", "test"), ("valid", "test")):
        assert not index_offsets[a] & index_offsets[b], f"{a} and {b} index files overlap"


def test_loader_assigns_every_case_to_an_official_split(raw_meta: pd.DataFrame) -> None:
    """No case may be silently dropped by ``load_metadata``.

    This was the PD-02 gate: under the ``case_num`` reading the loader returned 1010 of 1011
    rows, dropping ``case_num == 1011`` -- a melanoma -- and mislabelling the rest. The loader
    now reads the index files as row offsets, so every released row is assigned exactly once.
    """
    meta = data.load_metadata(DERM_ROOT)
    loaded = set(meta["case_num"])
    released = set(raw_meta["case_num"])
    assert loaded == released, (
        f"load_metadata dropped {len(released - loaded)} released case(s): "
        f"{sorted(released - loaded)[:10]}. A case absent from every official index is an "
        "index-convention bug, not a filtering decision."
    )


def test_loader_assigns_every_case_exactly_once(raw_meta: pd.DataFrame) -> None:
    """Every case has exactly one official split, and the split sizes are the released ones."""
    meta = data.load_metadata(DERM_ROOT)
    assert meta["official_split"].notna().all(), "a row has no official split"
    assert len(meta) == len(raw_meta), "load_metadata changed the number of released rows"
    assert len(meta) == 1011, f"expected 1011 released cases, got {len(meta)}"


def test_index_convention_is_row_offset_not_case_num(raw_meta: pd.DataFrame,
                                                     index_offsets: dict[str, set[int]]) -> None:
    """Pin the loader to the row-offset reading, so the defect cannot silently return.

    Under the row-offset reading the union of the three index files equals ``range(n_rows)``;
    under the old ``case_num`` reading it does not, because it references a nonexistent case and
    leaves ``case_num == 1011`` unassigned. This asserts the union property so a reintroduction
    of the case_num reading is caught.
    """
    n = len(raw_meta)
    union = set().union(*index_offsets.values())
    # The premise: reading as case_num does NOT cover the case_num set.
    as_case_num_covers = union == set(raw_meta["case_num"].to_numpy())
    assert not as_case_num_covers, (
        "the index files now happen to coincide with case_num; re-derive which reading is "
        "correct before relying on this test"
    )
    # The fix: reading as row offsets DOES partition the rows.
    assert union == set(range(n)), (
        "index files no longer partition 0..n-1 as row offsets; the loader's convention must be "
        "re-derived"
    )


def test_loader_uses_row_offsets(raw_meta: pd.DataFrame, index_offsets: dict[str, set[int]]) -> None:
    """The loader's official-split assignment must match the row-offset reading, case by case.

    For every case, the split ``data.load_metadata`` assigned must equal the split whose index
    file contains that case's row offset. This is the direct assertion that PD-02 is fixed: the
    old ``case_num`` reading produced a different partition for the great majority of cases.
    """
    meta = data.load_metadata(DERM_ROOT)
    raw = pd.read_csv(DERM_ROOT / "meta" / "meta.csv")
    raw["case_num"] = pd.to_numeric(raw["case_num"], errors="coerce")
    raw = raw.dropna(subset=["case_num", "derm"]).reset_index(drop=True)
    raw["case_num"] = raw["case_num"].astype(int)
    expected = {}
    for split in data.OFFICIAL_SPLITS:
        for offset in index_offsets[split]:
            expected[int(raw.iloc[offset]["case_num"])] = split
    observed = dict(zip(meta["case_num"], meta["official_split"]))
    mismatches = {c: (expected.get(c), s) for c, s in observed.items() if expected.get(c) != s}
    assert not mismatches, (
        f"{len(mismatches)} case(s) are in a different official split than the row-offset "
        f"reading requires (first few: {dict(list(mismatches.items())[:5])})"
    )


# --------------------------------------------------------------------------- PD-03


def test_guideline_file_is_generated_not_transcribed() -> None:
    """``configs/guidelines/*.md`` is a build artifact of ``agent.GUIDELINE_TEXT``.

    A hand-edit is reverted on the next run, so the literal -- not the file -- is the object of
    audit. This test makes that property explicit rather than incidental.
    """
    path = cfgmod.GUIDE_DIR / "derm7pt_seven_point.md"
    assert path.is_file(), "the guideline file the agent reads must exist on disk"
    on_disk = path.read_text()
    generated = agent.GUIDELINE_TEXT.strip() + "\n"
    assert on_disk == generated, (
        "configs/guidelines/derm7pt_seven_point.md has been edited by hand. agent.load_guideline "
        "OVERWRITES it from agent.GUIDELINE_TEXT on every run, so the edit will be silently "
        "reverted. Change the literal, and remember that doing so invalidates "
        "concepts/agent_cache.json -- the only reproducibility anchor for the committed banks."
    )


def test_guideline_file_is_labelled_as_a_summary() -> None:
    """The file must never be presentable as the complete clinical guideline (PD-03)."""
    text = (cfgmod.GUIDE_DIR / "derm7pt_seven_point.md").read_text()
    assert "summary" in text.lower(), (
        "the conditioning text must declare itself a summary. It carries criterion NAMES only; "
        "the operational definitions in concept_schema_v1.0.0.json are this study's "
        "construction, not a transcription. See reports/guideline_provenance_audit.md Sec. 4."
    )


def test_condensing_text_does_not_silently_claim_the_vessel_rule() -> None:
    """Pin, rather than assert, that the conditioning text omits the atypical-vessel rule.

    ``vascular_structures`` is scored 0 for arborizing/comma/hairpin/wreath/within-regression
    and 2 for dotted/linear-irregular. That rule is **dataset-derived** -- supported by
    ``seven_point_score`` residual analysis and by upstream ``derm7pt/dataset.py`` -- while the
    published criterion is stated only as a name. A conditioning text that never states the
    rule cannot license the operational definition the schema uses.

    This is recorded, not demanded: adding the rule would improve the conditioning but would
    change the propose-prompt hash and invalidate ``concepts/agent_cache.json``. The fix is
    therefore a coupled change (preregistration v2 Sec. 4.4), and this test is what will
    notice it and require the cache to be regenerated with it.
    """
    text = agent.GUIDELINE_TEXT.lower()
    for term in ("dotted", "linear irregular"):
        assert term not in text, (
            f"the conditioning text now mentions '{term}'. That is an improvement, but it "
            "changes the propose-prompt hash: regenerate concepts/agent_cache.json in the same "
            "change and update reports/guideline_provenance_audit.md Sec. 5."
        )
    assert agent.CITATION_STATE["contains_criterion_definitions"] is False


# --------------------------------------------------------------------------- PD-01


def test_argenziano_citation_is_resolved_and_consistent() -> None:
    """The checklist citation underpins MAJOR_CRITERIA and therefore the C-Rule baseline."""
    report = cfgmod.REPORTS / "citation_verification.json"
    assert report.is_file(), "reports/citation_verification.json is missing"
    import json

    data_ = json.loads(report.read_text())
    entry = next((r for r in data_["results"] if r.get("key") == "Argenziano"), None)
    assert entry is not None, "the Argenziano reference must remain in the verification report"
    assert entry["status"] == "VERIFIED", (
        f"Argenziano is {entry['status']} but the weighting it supports is marked verified in "
        f"schema.py. Entry reason: {entry.get('reason')!r}. DOI: {ARGENZIANO_DOI}"
    )
    assert entry.get("identifiers", {}).get("doi") == ARGENZIANO_DOI

    records = load_schema()
    for cid, record in records.items():
        assert record.guideline_source.verified is True, (
            f"{cid} still carries guideline_source.verified=false; the citation is now "
            "resolved by exact identifier, so every concept's provenance can be marked verified"
        )


def test_no_stale_unverified_marker_outside_the_conditioning_text() -> None:
    """The resolved citation must not still be flagged in docs or provenance records.

    ``agent.GUIDELINE_TEXT`` is deliberately exempt: it is the *conditioning input*, and
    deleting the marker changes the propose-prompt hash, invalidating
    ``concepts/agent_cache.json`` -- the only reproducibility anchor for the committed banks
    (preregistration A12). Its removal is a coupled change, gated by
    :func:`test_conditioning_text_marker_is_gated_not_stale` instead.
    """
    offenders: list[str] = []
    # The guideline provenance audit is not scanned: it quotes the marker because the marker's
    # removal and its coupling to the response cache are precisely what that audit examines.
    targets = [
        ROOT / "src" / "concept_cbm" / "schema.py",
        ROOT / "README.md",
        cfgmod.REPORTS / "dataset_audit.md",
    ]
    for path in targets:
        if not path.is_file():
            continue
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        for lineno, line in enumerate(lines, 1):
            if "CITATION UNVERIFIED" not in line:
                continue
            # Mentioning the marker is legitimate only alongside the resolution. A passage that
            # asserts the citation is still unverified is the failure this guards against. The
            # window is generous because the resolution and the surviving-marker note are often
            # separate paragraphs.
            context = " ".join(lines[max(0, lineno - 12):lineno + 6]).lower()
            if "resolved" not in context and ARGENZIANO_DOI.lower() not in context:
                offenders.append(f"{path.relative_to(ROOT)}:{lineno}")
    assert not offenders, (
        "Argenziano resolved to DOI " + ARGENZIANO_DOI + " on 2026-10-11, but these lines still "
        "present the marker without recording the resolution:\n  " + "\n  ".join(offenders)
    )


def test_resolved_citation_is_recorded_where_it_is_relied_on() -> None:
    """The resolved DOI must be findable in the places that depend on it."""
    for rel in ("README.md", "src/concept_cbm/schema.py"):
        text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        assert ARGENZIANO_DOI in text, (
            f"{rel} relies on the Argenziano weighting but does not record its DOI; a reader "
            "cannot tell the weighting is sourced"
        )


def test_conditioning_text_marker_is_gated_not_stale() -> None:
    """The marker still inside the conditioning text must be declared, with its reason.

    This is the coupling assertion. If the marker is ever removed, this test fails and demands
    that the cache be regenerated in the same change, rather than leaving an unreproducible
    bank behind a tidy-looking diff.
    """
    state = agent.CITATION_STATE
    assert state["verified"] is True
    assert state["doi"] == ARGENZIANO_DOI
    assert state["is_summary"] is True
    assert state["contains_criterion_definitions"] is False, (
        "if criterion definitions have been added to the conditioning text, drop the summary "
        "caveat in reports/guideline_provenance_audit.md Sec. 4"
    )

    marker_present = "CITATION UNVERIFIED" in agent.GUIDELINE_TEXT
    assert state["marker_in_conditioning_text"] == marker_present, (
        "CITATION_STATE.marker_in_conditioning_text disagrees with GUIDELINE_TEXT. If the marker "
        "was removed, concepts/agent_cache.json must be regenerated in the same change, because "
        "the cache keys on sha256(model + prompt) and the prompt embeds this text "
        "(preregistration A12)."
    )
    if marker_present:
        assert "agent_cache.json" in state["marker_removal_requires"], (
            "the record must state what removing the marker costs"
        )


def test_criterion_weights_match_the_published_two_one_weighting() -> None:
    """3 major x 2 points, 4 minor x 1 point, threshold >= 3 (Argenziano et al. 1998)."""
    from concept_cbm.schema import criterion_weight

    major = {"atypical_pigment_network", "blue_whitish_veil", "atypical_vascular_pattern"}
    minor = {"irregular_streaks", "irregular_pigmentation", "irregular_dots_and_globules",
             "regression_structures"}
    assert len(major) == 3 and len(minor) == 4
    for criterion in major:
        assert criterion_weight(criterion) == 2, f"{criterion} is a major criterion (2 points)"
    for criterion in minor:
        assert criterion_weight(criterion) == 1, f"{criterion} is a minor criterion (1 point)"
    assert len({r.guideline_source.criterion_id for r in load_schema().values()}) == 7


# --------------------------------------------------------------------------- PD-06


def test_clinical_images_are_identified_not_silently_trained_on(raw_meta: pd.DataFrame) -> None:
    """Nine cases have clinic == derm byte-for-byte; the study is a dermoscopy study.

    ``notes`` reads "Clinical missing and replaced with derm" for exactly these rows. Session 4
    excludes them inside split construction (preregistration_v2.md Sec. 4.2), so this now
    asserts both that the set is still exactly nine and that the loader's exclusion list covers
    it. If the released dataset changed, the exclusion list must be updated in the same change.
    """
    frame = raw_meta.copy()
    same = (frame["clinic"].astype(str).str.lower().str.strip()
            == frame["derm"].astype(str).str.lower().str.strip())
    offenders = sorted(frame.loc[same, "case_num"].tolist())
    assert len(offenders) == 9, (
        f"expected 9 cases with clinic == derm, found {len(offenders)}: {offenders}. The "
        "exclusion list in configs/preregistration_v2.md Sec. 4.2 must be updated if the "
        "released dataset changed."
    )
    assert frame.loc[same, "notes"].notna().all(), (
        "every same-path case should carry the dataset's own note explaining the substitution"
    )
    assert sorted(cfgmod.CFG["excluded_non_dermoscopic_case_ids"]) == offenders, (
        "config excluded_non_dermoscopic_case_ids must equal the detected clinic==derm set; "
        "a mismatch means the exclusion list and the data have drifted"
    )


def test_non_dermoscopic_exclusion_is_applied_inside_split_construction(raw_meta: pd.DataFrame) -> None:
    """The nine clinical-image cases must not appear in the analysis population (PD-06)."""
    frame = raw_meta.copy()
    same = (frame["clinic"].astype(str).str.lower().str.strip()
            == frame["derm"].astype(str).str.lower().str.strip())
    offenders = set(frame.loc[same, "case_num"].tolist())
    meta = data.load_metadata(DERM_ROOT)
    split_frame = data.build_primary_splits(
        meta, tuple(cfgmod.CFG["split_fractions"]), int(cfgmod.CFG["split_seed"])
    )
    assert not (set(split_frame["case_num"]) & offenders), (
        "a clinical photograph entered the primary analysis population"
    )


def test_melanoma_label_rule_is_consistent_and_pinned(raw_meta: pd.DataFrame) -> None:
    """The binary label is ``diagnosis`` containing 'melanoma'; every row is one of two classes.

    Pins the rule so a future edit cannot silently change the target: ``y == contains('melanoma')``
    for every row, and the melanoma sub-types are exactly the five dataset spellings.
    """
    meta = data.load_metadata(DERM_ROOT)
    recomputed = meta["diagnosis"].astype(str).str.lower().str.contains("melanoma").astype(int)
    assert (meta["y"] == recomputed).all(), "stored y disagrees with the contains-rule"
    subtypes = sorted(meta.loc[meta["y"] == 1, "diagnosis"].unique())
    assert len(subtypes) == 6, f"melanoma sub-types changed: {subtypes}"
    assert meta["y"].sum() == 252, (
        f"total melanoma count changed to {int(meta['y'].sum())} (expected 252 under the "
        "row-offset reading)"
    )
    # 'melanoma metastasis' is a distinct sub-type; it must count as melanoma under this rule.
    n_metastasis = int(meta["diagnosis"].astype(str).str.lower().str.contains("melanoma metastasis").sum())
    assert n_metastasis == 4, f"melanoma-metastasis count changed to {n_metastasis}"


def test_case_id_is_not_used_as_a_patient_grouping_key(raw_meta: pd.DataFrame) -> None:
    """``case_id`` is 27/1011 and maps 1:1 to ``case_num`` -- it groups nothing.

    Grouping on it would yield one group per case while appearing to have grouped (PD-07).
    """
    populated = raw_meta[raw_meta["case_id"].notna()]
    assert len(populated) == 27, f"case_id population changed: {len(populated)}"
    assert populated["case_id"].nunique() == len(populated), (
        "case_id is now non-unique; if it carries real patient grouping this test must be "
        "replaced with a patient-level split, which would materially change the protocol"
    )