"""Split integrity, concept encoding, and the missing-label guard (Sec. 5.5, 6.3, 12)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from concept_cbm import data, features
from concept_cbm.data import (
    ENCODING_TABLE,
    assert_no_missing_concepts,
    assert_splits_disjoint,
    encode_level,
    stratified_split,
)


class TestEncoding:
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("absent", 0), ("Absent", 0),
            ("typical", 1), ("regular", 1), ("diffuse regular", 1), ("localized regular", 1),
            ("atypical", 2), ("irregular", 2), ("diffuse irregular", 2), ("localized irregular", 2),
            # checklist regression types are presence, not level
            ("blue areas", 1), ("white areas", 1), ("combinations", 1),
            # binary concepts
            ("present", 1),
        ],
    )
    def test_encode_level(self, raw, expected):
        assert encode_level(raw) == expected

    @pytest.mark.parametrize(
        "raw,expected",
        [
            # Audit F1: the dataset credits `dotted` +2. The old substring rule gave it 0.
            ("dotted", 2),
            ("linear irregular", 2),
            # ...and never credits arborizing, though the schema once called it atypical.
            ("arborizing", 1),
            ("comma", 1),
            ("hairpin", 1),
            ("wreath", 1),
            ("within regression", 1),
            ("absent", 0),
        ],
    )
    def test_vascular_encoding_matches_the_published_score(self, raw, expected):
        """Sec. 5.1: the mapping is fixed against the dataset's own score, not guessed."""
        assert encode_level(raw, "vascular_structures") == expected

    def test_ambiguous_value_without_a_concept_is_rejected(self):
        """Every concept shares 'absent'; anything else must resolve unambiguously."""
        with pytest.raises(ValueError, match="not in the audited encoding table"):
            encode_level("globular", "vascular_structures")

    def test_unmapped_value_raises_instead_of_defaulting(self):
        """A silent default is how `dotted` was mis-levelled. Never guess."""
        with pytest.raises(ValueError, match="not in the audited encoding table"):
            encode_level("punctate", "vascular_structures")

    def test_unknown_concept_raises(self):
        with pytest.raises(ValueError, match="no encoding table for concept"):
            encode_level("absent", "not_a_concept")

    def test_encoding_table_covers_the_whole_observed_vocabulary(self, meta):
        """The table must be complete against the data, or encoding raises mid-run."""
        for concept, table in ENCODING_TABLE.items():
            observed = set(meta[concept].astype(str).str.lower().unique())
            assert observed <= set(table), (
                f"{concept}: unmapped vocabulary {sorted(observed - set(table))}"
            )

    def test_levels_stay_within_declared_range(self, meta):
        for column in [c + "_lvl" for c in data.concept_ids()]:
            assert set(np.unique(meta[column])) <= {0, 1, 2}

    def test_encoded_levels_reconstruct_the_published_seven_point_score(self, meta):
        """Audit F1 regression guard.

        Reconstruct the seven-point score from the encoded levels alone and require it to
        match the dataset's own ``seven_point_score`` field. This was 94.8% before the fix;
        every failure was a ``dotted`` case under-counted by exactly 2.
        """
        ids = data.concept_ids()
        level = meta[[c + "_lvl" for c in ids]].to_numpy(dtype=int)
        index = {cid: j for j, cid in enumerate(ids)}
        score = (
            2 * (level[:, index["pigment_network"]] == 2)      # major: 2 points
            + 2 * (level[:, index["blue_whitish_veil"]] == 1)  # major: presence, 2 points
            + 2 * (level[:, index["vascular_structures"]] == 2)  # major: atypical, 2 points
            + (level[:, index["streaks"]] == 2)                # minor: 1 point
            + (level[:, index["pigmentation"]] == 2)           # minor: 1 point
            + (level[:, index["dots_and_globules"]] == 2)      # minor: 1 point
            + (level[:, index["regression_structures"]] > 0)   # minor: presence, 1 point
        )
        published = pd.to_numeric(meta["seven_point_score"], errors="coerce").to_numpy()
        finite = np.isfinite(published)
        agree = score[finite] == published[finite]
        assert agree.mean() >= 0.99, (
            f"encoded levels reconstruct the published score on only "
            f"{agree.mean():.1%} of cases; offenders: "
            f"{sorted(set(meta.loc[finite, 'case_num'][~agree]))[:5]}"
        )

    def test_missing_labels_are_not_silently_negative(self):
        """Sec. 6.3: a missing cell must raise, not encode as 'absent'.

        ``encode_level`` maps a missing value to 0, which is only sound while no cell is
        missing. This test pins that guard so it cannot be dropped.
        """
        for missing in (np.nan, None, "nan", ""):
            frame = pd.DataFrame({"pigment_network": ["typical", missing]})
            with pytest.raises(ValueError, match="missing concept labels"):
                assert_no_missing_concepts(frame, ["pigment_network"])

    def test_guard_catches_nan_under_pandas_string_dtype(self):
        """Regression: astype(str) leaves NaN as NaN under pandas 3, so a string
        comparison would pass on genuinely missing data and defeat the guard."""
        frame = pd.DataFrame({"pigment_network": pd.Series(["typical", None], dtype="string")})
        with pytest.raises(ValueError, match="missing concept labels"):
            assert_no_missing_concepts(frame, ["pigment_network"])

    def test_guard_rejects_absent_column(self):
        with pytest.raises(ValueError, match="absent from the metadata frame"):
            assert_no_missing_concepts(pd.DataFrame({"other": ["a"]}), ["pigment_network"])

    def test_guard_passes_on_real_metadata(self, meta):
        assert_no_missing_concepts(meta)

    def test_guard_is_deterministic(self, meta):
        assert_no_missing_concepts(meta)
        assert_no_missing_concepts(meta)


class TestSplits:
    def test_splits_are_disjoint(self, split_frame):
        assert_splits_disjoint(split_frame)

    def test_splits_cover_the_whole_pool(self, split_frame, meta):
        pool = meta[meta["official_split"].isin(("train", "valid"))]
        assert len(split_frame) == len(pool)
        assert set(split_frame["case_num"]) == set(pool["case_num"])

    def test_no_case_in_two_splits(self, split_frame):
        groups = {s: set(split_frame.loc[split_frame["split"] == s, "case_num"])
                  for s in split_frame["split"].unique()}
        names = sorted(groups)
        for i, left in enumerate(names):
            for right in names[i + 1:]:
                assert not (groups[left] & groups[right])

    def test_official_test_is_excluded_from_the_primary_pool(self, split_frame):
        official_test = set(split_frame.loc[split_frame["official_split"] == "test", "case_num"])
        assert not (set(split_frame["case_num"]) & official_test)

    def test_split_is_stratified(self, split_frame):
        prevalence = split_frame["y"].mean()
        for name in split_frame["split"].unique():
            subgroup = split_frame.loc[split_frame["split"] == name, "y"].mean()
            assert abs(subgroup - prevalence) < 0.05, f"{name} prevalence drifted"

    def test_split_is_deterministic(self, meta):
        a = stratified_split(meta, (0.7, 0.15, 0.15), 123)
        b = stratified_split(meta, (0.7, 0.15, 0.15), 123)
        assert a["split"].tolist() == b["split"].tolist()

    def test_different_seeds_give_different_splits(self, meta):
        a = stratified_split(meta, (0.7, 0.15, 0.15), 1)
        b = stratified_split(meta, (0.7, 0.15, 0.15), 2)
        assert a["split"].tolist() != b["split"].tolist()

    def test_bad_fractions_rejected(self, meta):
        with pytest.raises(ValueError, match="must sum to 1"):
            stratified_split(meta, (0.5, 0.3, 0.3), 1)

    def test_disjoint_check_catches_overlap(self):
        frame = pd.DataFrame({"case_num": [1, 2, 3, 4],
                              "split": ["train", "train", "test", "test"]})
        frame.loc[frame["case_num"] == 3, "split"] = "train"
        frame.loc[frame["case_num"] == 4, "split"] = "train"
        bad = pd.DataFrame({"case_num": [1, 2], "split": ["train", "test"]})
        bad.loc[bad["case_num"] == 1, "split"] = "train"
        bad.loc[bad["case_num"] == 2, "split"] = "train"
        # construct an actual overlap
        overlap = pd.DataFrame({"case_num": [1, 1], "split": ["train", "test"]})
        with pytest.raises(AssertionError):
            assert_splits_disjoint(overlap)
        assert_splits_disjoint(frame)


class TestFeatureCacheKey:
    """Audit F1/R4: the feature cache must invalidate on an encoding change.

    The `.npz` files store the encoded concept array ``c``. The old key was
    ``{split}_{digest}_{backbone}_lvl{n_levels}``, where ``digest`` covers split membership
    only and ``n_levels`` is always 3 — so correcting `encode_level` reused stale concept
    labels and the study re-ran on old data while appearing to succeed.
    """

    def test_encoding_version_changes_the_cache_path(self):
        shipped = {"absent": 0, "dotted": 1, "irregular": 2}
        corrected = {"absent": 0, "dotted": 2, "irregular": 2}
        assert features.encoding_digest(shipped) != features.encoding_digest(corrected)
        assert features.cache_path("test", "abc123", "resnet50", 3, "aaa") != \
               features.cache_path("test", "abc123", "resnet50", 3, "bbb")

    def test_same_split_and_encoding_gives_the_same_path(self):
        table = dict(ENCODING_TABLE)
        digest = features.split_digest([3, 1, 2], "train")
        first = features.cache_path("train", digest, "resnet50", 3, features.encoding_digest(table))
        second = features.cache_path("train", digest, "resnet50", 3, features.encoding_digest(table))
        assert first == second

    def test_live_digest_tracks_the_live_encoding_table(self):
        """The default digest must be derived from the table the code actually encodes with."""
        assert features.encoding_digest() == features.encoding_digest(dict(ENCODING_TABLE))

    def test_cache_path_embeds_the_encoding_version(self):
        path = features.cache_path("test", "abc123", "resnet50", 3, "deadbeef")
        assert "deadbeef" in path.name
        assert path.suffix == ".npz"

    def test_split_digest_tracks_membership(self):
        assert features.split_digest([1, 2, 3], "train") != features.split_digest([1, 2, 4], "train")
        # order must not matter
        assert features.split_digest([3, 1, 2], "train") == features.split_digest([1, 2, 3], "train")

    def test_stale_cache_is_rejected_by_level_validation(self):
        with pytest.raises(ValueError, match="exceed concept_levels"):
            features.validate_levels(np.array([[0, 3, 1]]), "unit-test", 3)
