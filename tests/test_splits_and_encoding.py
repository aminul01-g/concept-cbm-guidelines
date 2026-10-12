"""Split integrity, concept encoding, and the missing-label guard (Sec. 5.5, 6.3, 12)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from concept_cbm import config as cfg, data, features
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
        """Every *retained* pool case is in exactly one split (Sec. 5.4, 5.5).

        The pool is no longer the whole official train+valid set: the PD-06 non-dermoscopic
        exclusion removes the nine clinical-image cases (Sec. 4.2), then strategy C removes
        conflicting benign cases before stratification, so the split frame is a subset of the
        pool, not equal to it.
        """
        pool = meta[meta["official_split"].isin(("train", "valid"))]
        retained, _ = data.apply_non_dermoscopic_filter(pool)
        retained, _ = data.apply_inconsistency_filter(retained)
        assert len(split_frame) == len(retained)
        assert set(split_frame["case_num"]) == set(retained["case_num"])
        assert set(split_frame["case_num"]) <= set(pool["case_num"])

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


class TestInconsistencyGate:
    """Proposal Sec. 5.4: the mandatory inconsistency decision (audit F2, Critical).

    Sec. 5.4 states the decision is "required before any training". These tests pin that it
    is chosen, valid, recorded, and applied inside split construction rather than downstream.
    """

    @staticmethod
    def pool(meta):
        return meta[meta["official_split"].isin(("train", "valid"))]

    def test_strategy_must_be_one_of_the_four_permitted_options(self, meta):
        with pytest.raises(ValueError, match="is not one of"):
            data.apply_inconsistency_filter(self.pool(meta), strategy="E")

    def test_strategy_must_match_its_declared_filter(self, meta):
        """Declaring C with a symmetric filter would misdescribe what was applied."""
        with pytest.raises(ValueError, match="asymmetric Derm7pt\\+"):
            data.apply_inconsistency_filter(self.pool(meta), strategy="C", filter_kind="symmetric")

    def test_unknown_filter_kind_is_rejected(self, meta):
        with pytest.raises(ValueError, match="not a recognised filter kind"):
            data.apply_inconsistency_filter(self.pool(meta), strategy="C", filter_kind="whatever")

    def test_option_c_retains_every_melanoma_case(self, meta):
        """The whole point of option C: 100% of melanoma survives, in every split."""
        kept, audit = data.apply_inconsistency_filter(self.pool(meta), "C")
        assert audit["melanoma_after"] == audit["melanoma_before"] == int(self.pool(meta)["y"].sum())
        assert audit["strategy"] == "C"

    def test_option_c_drops_only_benign_cases(self, meta):
        kept, audit = data.apply_inconsistency_filter(self.pool(meta), "C")
        dropped = set(audit["excluded_case_ids"])
        assert dropped
        assert dropped <= set(self.pool(meta).loc[self.pool(meta)["y"] == 0, "case_num"])

    def test_option_c_removes_the_hard_bottleneck_ceiling(self, meta):
        """After filtering, no retained profile spans both classes."""
        kept, audit = data.apply_inconsistency_filter(self.pool(meta), "C")
        assert audit["before"]["profiles_inconsistent"] > 0
        assert audit["after"]["profiles_inconsistent"] == 0
        assert audit["after"]["hard_bottleneck_ceiling"] == 1.0

    def test_option_a_keeps_everything_and_still_reports_the_rate(self, meta):
        kept, audit = data.apply_inconsistency_filter(self.pool(meta), "A")
        assert len(kept) == len(self.pool(meta))
        assert audit["n_excluded"] == 0
        assert audit["before"]["profiles_inconsistent"] > 0

    def test_option_b_is_symmetric_and_costs_melanoma(self, meta):
        """The reason option C was chosen over B: B discards the minority class.

        Measured: B keeps 79 of 151 melanoma cases, C keeps all 151.
        """
        kept_b, audit_b = data.apply_inconsistency_filter(self.pool(meta), "B")
        kept_c, audit_c = data.apply_inconsistency_filter(self.pool(meta), "C")
        assert audit_b["melanoma_after"] < audit_b["melanoma_before"]
        assert audit_c["melanoma_after"] == audit_c["melanoma_before"]
        assert audit_c["melanoma_after"] > audit_b["melanoma_after"]
        # both arms remove the ceiling for whatever remains
        assert audit_b["after"]["hard_bottleneck_ceiling"] == 1.0

    def test_inconsistent_profiles_are_exactly_the_cross_class_ones(self, meta):
        rows = data.inconsistent_profiles(self.pool(meta))
        assert (rows["profile_n"] > 0).all()
        assert (rows["profile_n_positive"] < rows["profile_n"]).all()

    def test_summary_reproduces_the_published_ceiling(self, meta):
        """Sec. 5.1 cites ~92% for hard bottlenecks on raw data. Measured here: 0.9218.

        The proposal's citation is accurate and the codebase reproduces it; the gap the
        audit found was that the number was never acted on.
        """
        summary = data.inconsistency_summary(meta)
        assert 0.90 <= summary["hard_bottleneck_ceiling"] <= 0.95
        assert summary["profiles_total"] == 305
        assert 0.15 <= summary["profile_rate"] <= 0.17

    def test_eligibility_mask_is_all_true_after_filtering(self, meta):
        """Sec. 5.4 item 2 permits eligibility after filtering. Under C, all survive."""
        kept, _ = data.apply_inconsistency_filter(self.pool(meta), "C")
        assert data.faithfulness_eligible_mask(kept).all()

    def test_eligibility_mask_excludes_inconsistent_cases_under_option_a(self, meta):
        kept, _ = data.apply_inconsistency_filter(self.pool(meta), "A")
        mask = data.faithfulness_eligible_mask(kept)
        assert not mask.all()
        assert mask.sum() == len(kept) - int(data.inconsistent_profiles(kept).shape[0])

    def test_manifest_records_strategy_exclusions_and_rationale(self, meta):
        """Sec. 5.4 item 4 requires all three to be released with the split manifests."""
        frame, audit = data.build_primary_splits_with_audit(
            meta, (0.70, 0.15, 0.15), 20261010
        )
        assert audit["strategy"] in data.INCONSISTENCY_STRATEGIES
        assert audit["rationale"]
        assert len(audit["excluded_case_ids"]) == audit["n_excluded"] > 0
        assert set(audit["excluded_case_ids"]).isdisjoint(set(frame["case_num"]))
        for name in ("train", "valid", "test"):
            assert name in audit["per_split"]

    def test_filter_runs_before_splitting(self, split_frame, meta):
        """Manifest counts must describe the cases actually studied (remediation 3.4).

        Both filters run inside ``build_primary_splits`` -- the PD-06 non-dermoscopic exclusion
        (Sec. 4.2) and the Sec. 5.4 inconsistency filter -- so the split frame is exactly the
        analysed population and the manifests cannot describe a different one.
        """
        pool = meta[meta["official_split"].isin(("train", "valid"))]
        retained, _ = data.apply_non_dermoscopic_filter(pool)
        retained, _ = data.apply_inconsistency_filter(retained)
        assert set(split_frame["case_num"]) == set(retained["case_num"])

    def test_non_dermoscopic_cases_are_absent_from_the_splits(self, split_frame, meta):
        """PD-06: a clinical photograph never enters the analysis population."""
        excluded = set(cfg.CFG["excluded_non_dermoscopic_case_ids"])
        assert not (set(split_frame["case_num"]) & excluded), (
            "a PD-06 clinical-image case entered the primary splits"
        )
        # and the exclusion is documented in the audit that ships with the manifests
        frame, audit = data.build_primary_splits_with_audit(
            meta, (0.70, 0.15, 0.15), 20261010
        )
        assert audit["non_dermoscopic_exclusion"]["n_excluded"] == 7, (
            "seven of the nine PD-06 cases are in the train+valid pool (two are in the official "
            "test split); the audit must record the seven that were removed from the pool"
        )

    def test_all_melanoma_present_in_every_split(self, split_frame):
        for name in ("train", "valid", "test"):
            assert (split_frame.loc[split_frame["split"] == name, "y"] == 1).any()
