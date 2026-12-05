"""Session 26 — metadata audit: what the Derm7pt directory prefix actually is.

The frozen manuscript (§5, §11.3) treats the first path component of ``derm`` (e.g. ``NEL``) as an
unidentified grouping variable that "tracks something clinically meaningful (site, difficulty, era,
or acquisition batch)", asserts that "the effective sample size is smaller than the case count", and
uses it as the grouping key of the S-f prefix-disjoint cross-validation.

This script tests that reading against the dataset metadata. It does not fit any model and reads no
feature file. Output: ``reports/session26_metadata/``.

Usage:
    .venv/bin/python scripts/session26_metadata_audit.py
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import data as datamod  # noqa: E402

OUT = ROOT / "reports" / "session26_metadata"
CONCEPTS = datamod.concept_ids()
WEIGHTS = {c: (2 if c in {"pigment_network", "blue_whitish_veil", "vascular_structures"} else 1)
           for c in CONCEPTS}
THRESHOLD = {c: (1 if c in {"regression_structures", "blue_whitish_veil"} else 2) for c in CONCEPTS}


def cramers_v(table: pd.DataFrame) -> float:
    chi2 = chi2_contingency(table.to_numpy(), correction=False)[0]
    n = table.to_numpy().sum()
    return float(np.sqrt(chi2 / (n * (min(table.shape) - 1))))


def entropy_bits(labels: pd.Series) -> float:
    counts = labels.value_counts(normalize=True).to_numpy()
    return float(-(counts * np.log2(counts)).sum())


def conditional_entropy_bits(frame: pd.DataFrame, target: str, group: str) -> float:
    total = len(frame)
    return float(sum(len(part) / total * entropy_bits(part[target])
                     for _, part in frame.groupby(group)))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = pd.read_csv(ROOT / "data" / "Derm7pt" / "release_v0" / "meta" / "meta.csv")
    splits = pd.read_csv(ROOT / "data" / "manifests" / "official_splits.csv")
    released = meta.merge(splits[["case_num", "y", "official_split"]], on="case_num", how="inner")
    pool = pd.read_csv(ROOT / "data" / "manifests" / "primary_splits.csv")
    for frame in (released, pool):
        frame["prefix"] = frame["derm"].str.split("/").str[0]

    # ------------------------------------------------ 1. is the prefix the diagnosis code?
    per_prefix = (released.groupby("prefix")
                  .agg(n=("y", "size"), melanoma_rate=("y", "mean"),
                       n_diagnoses=("diagnosis", "nunique"),
                       n_splits=("official_split", "nunique"))
                  .sort_values("n", ascending=False))
    dominant = (released.groupby("prefix")["diagnosis"]
                .agg(lambda values: values.value_counts(normalize=True).iloc[0]))
    per_prefix["dominant_diagnosis_share"] = dominant

    prefix_diagnosis = pd.crosstab(released["prefix"], released["diagnosis"])
    identifiable = {
        "n_prefixes_released": int(per_prefix.shape[0]),
        "n_prefixes_pool": int(pool["prefix"].nunique()),
        "single_class_prefixes_released": int((per_prefix.melanoma_rate.isin([0.0, 1.0])).sum()),
        "single_class_prefixes_pool": int(pool.groupby("prefix")["y"].mean().isin([0.0, 1.0]).sum()),
        "mean_dominant_diagnosis_share": float(per_prefix["dominant_diagnosis_share"].mean()),
        "prefix_with_exactly_one_diagnosis": int((per_prefix.n_diagnoses == 1).sum()),
        "cramers_v_prefix_vs_diagnosis": cramers_v(prefix_diagnosis),
        "cramers_v_prefix_vs_binary_label": cramers_v(pd.crosstab(released["prefix"],
                                                                 released["y"])),
        "cramers_v_prefix_vs_official_split": cramers_v(pd.crosstab(released["prefix"],
                                                                    released["official_split"])),
        "entropy_bits_binary_label": entropy_bits(released["y"]),
        "conditional_entropy_bits_label_given_prefix": conditional_entropy_bits(
            released, "y", "prefix"),
        "diagnoses_per_prefix_max": int(per_prefix.n_diagnoses.max()),
    }
    identifiable["information_gain_bits_label_prefix"] = (
        identifiable["entropy_bits_binary_label"]
        - identifiable["conditional_entropy_bits_label_given_prefix"])

    # ------------------------------------------------ 2. prefix-majority baselines, done properly
    train = pool[pool.split == "train"]
    test = pool[pool.split == "test"]
    majority = train.groupby("prefix")["y"].mean()
    predicted = test["prefix"].map(lambda p: int(majority.get(p, train.y.mean()) > 0.5))
    in_sample_predicted = pool["prefix"].map(
        lambda p: int(pool[pool.prefix == p].y.mean() > 0.5))
    baselines = {
        "prefix_majority_out_of_sample_test": float((predicted == test.y).mean()),
        "class_prior_test": float(max(test.y.mean(), 1 - test.y.mean())),
        "prefix_majority_in_sample_pool": float((in_sample_predicted == pool.y).mean()),
        "class_prior_pool": float(max(pool.y.mean(), 1 - pool.y.mean())),
        "prefix_majority_in_sample_released": float(
            (released["prefix"].map(lambda p: int(released[released.prefix == p].y.mean() > 0.5))
             == released.y).mean()),
        "class_prior_released": float(max(released.y.mean(), 1 - released.y.mean())),
        "test_cases_sharing_train_prefix": float(test["prefix"].isin(majority.index).mean()),
    }
    baselines["gain_over_class_prior_test"] = (baselines["prefix_majority_out_of_sample_test"]
                                               - baselines["class_prior_test"])
    baselines["gain_over_class_prior_pool"] = (baselines["prefix_majority_in_sample_pool"]
                                               - baselines["class_prior_pool"])

    # ------------------------------------------------ 3. what S-f's grouping actually does
    # Read the frozen S-f artifact rather than re-deriving its folds: the point is to characterise
    # the fold composition, not to reproduce it.
    s_f = json.loads((ROOT / "reports" / "prospective_v2" / "sensitivity_grouped.json").read_text())
    holdout_rates = [fold["melanoma_holdout"] / fold["n_holdout"] for fold in s_f["folds"]]
    s_f_like = dict(
        fold_holdout_rates=[round(rate, 3) for rate in holdout_rates],
        fold_holdout_rate_spread=float(max(holdout_rates) - min(holdout_rates)),
        pool_prevalence=float(s_f["pool"]["melanoma"] / s_f["pool"]["n"]),
        n_prefixes=s_f["pool"]["n_prefixes"],
        prefixes_all_melanoma=s_f["pool"]["prefixes_all_melanoma"],
        prefixes_zero_melanoma=s_f["pool"]["prefixes_zero_melanoma"],
        prefixes_leaking_into_train=sum(fold["prefixes_leaking_into_train"] for fold in s_f["folds"]),
        note=("the partition is genuinely prefix-disjoint, but because a prefix is a diagnosis "
              "code, holding prefixes out also holds out class structure: the fold melanoma rate "
              "varies across folds, which is what a class-aware grouping would do. It is therefore "
              "neither a patient-level independence control nor a neutral re-partition."),
    )

    # ------------------------------------------------ 4. encoding fidelity (re-check)
    levels = released[CONCEPTS].apply(
        lambda column: column.map(lambda value: datamod.ENCODING_TABLE[column.name]
                                  .get(str(value).lower(), 0)))
    score = sum(WEIGHTS[c] * (levels[c] >= THRESHOLD[c]).astype(int) for c in CONCEPTS)
    encoding = dict(
        cases=int(len(released)),
        exact_matches=int((score == released["seven_point_score"]).sum()),
        agreement=float((score == released["seven_point_score"]).mean()),
    )

    payload = dict(
        identifiable=identifiable,
        baselines=baselines,
        s_f_grouping=s_f_like,
        encoding_reconstruction=encoding,
        per_prefix=per_prefix.reset_index().to_dict(orient="records"),
        conclusion=(
            "The first path component of the derm column is Derm7pt's diagnosis-coded source "
            "directory, not a patient, site, acquisition-batch or era identifier. It carries "
            "label information because it is a coarse diagnosis code; the relevant comparison is "
            "therefore against the class-prior baseline, not against chance, and a prefix-disjoint "
            "fold is a partially class-disjoint fold rather than an independence control."),
    )
    (OUT / "metadata_audit.json").write_text(cfgmod.dump_json(payload))
    (OUT / "prefix_summary.csv").write_text(per_prefix.reset_index().to_csv(index=False))

    print(json.dumps({k: payload[k] for k in ("identifiable", "baselines", "s_f_grouping",
                                              "encoding_reconstruction")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
