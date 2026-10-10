"""Split integrity, concept encoding, and the missing-label guard (Sec. 5.5, 6.3, 12)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from concept_cbm import data
from concept_cbm.data import (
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
            ("present", 1), ("arborizing", 1),
        ],
    )
    def test_encode_level(self, raw, expected):
        assert encode_level(raw) == expected

    def test_levels_stay_within_declared_range(self, meta):
        for column in [c + "_lvl" for c in data.concept_ids()]:
            assert set(np.unique(meta[column])) <= {0, 1, 2}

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
