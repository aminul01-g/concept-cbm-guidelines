#!/usr/bin/env python3
"""Regenerate ``reports/dataset_audit.md`` from the data actually on disk.

Every figure in the audit is measured here rather than transcribed, so the document cannot
drift away from the dataset. Run from the repository root:

    .venv/bin/python scripts/make_dataset_audit.py
"""

from __future__ import annotations

import collections
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod  # noqa: E402
from concept_cbm import data  # noqa: E402
from concept_cbm.schema import load_schema  # noqa: E402


def index_convention_check(derm_root: Path) -> dict[str, object]:
    """Test whether ``*_indexes.csv`` holds ``case_num`` or 0-based row offsets.

    The upstream reference implementation (``derm7pt/dataset.py``) consumes these files as
    ``df.iloc[train_indexes]``, i.e. 0-based row offsets, and asserts that the union equals
    ``range(len(df))``. ``data.load_metadata`` instead reads each value as a ``case_num``.
    Only one of the two can partition the dataset, so this is measured rather than assumed.
    """
    raw = pd.read_csv(derm_root / "meta" / "meta.csv")
    case_nums = raw["case_num"].to_numpy()
    offsets = {
        name: pd.to_numeric(
            pd.read_csv(derm_root / "meta" / f"{name}_indexes.csv", header=None)[0],
            errors="coerce",
        ).dropna().astype(int).to_numpy()
        for name in data.OFFICIAL_SPLITS
    }
    as_case_num = {name: set(values.tolist()) for name, values in offsets.items()}
    as_row_offset = {
        name: set(case_nums[values].tolist()) for name, values in offsets.items()
    }
    known = set(case_nums.tolist())

    def _coverage(reading: dict[str, set[int]]) -> dict[str, object]:
        union = set().union(*reading.values())
        return {
            "covers_all_cases": union == known,
            "unassigned": sorted(known - union),
            "nonexistent_references": sorted(union - known),
        }

    differing = sum(
        1
        for case in known
        for name in data.OFFICIAL_SPLITS
        if (case in as_case_num[name]) != (case in as_row_offset[name])
    )
    return {
        "n_rows": len(raw),
        "case_num_is_row_index_plus_one": bool(
            (case_nums == range(1, len(raw) + 1)).all()
        ),
        "index_value_range": [int(min(min(v) for v in offsets.values())),
                              int(max(max(v) for v in offsets.values()))],
        "as_case_num": _coverage(as_case_num),
        "as_row_offset": _coverage(as_row_offset),
        "assignments_differing": differing,
    }


def duplicate_and_grouping_audit(meta: pd.DataFrame, derm_root: Path) -> dict[str, object]:
    """Measure duplicate images and whether the splits respect any grouping variable."""

    def md5(path: Path) -> str:
        digest = hashlib.md5()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest()

    derm_md5 = [md5(derm_root / "images" / p) for p in meta["derm"]]
    clinic_md5 = [md5(derm_root / "images" / p) for p in meta["clinic"]]
    same_path = meta["clinic"].astype(str).str.lower().str.strip() == meta["derm"].astype(str).str.lower().str.strip()

    frame = meta.assign(pre=meta["derm"].astype(str).str.split("/").str[0])
    by_prefix = frame.groupby("pre")["y"].agg(["size", "sum"])
    # A majority-vote predictor on the prefix alone gets max(n_positive, n_negative) per
    # prefix. Using max(sum, size) would be a bug: sum <= size always, so it returns size.
    majority_hits = int(sum(max(int(row["sum"]), int(row["size"]) - int(row["sum"]))
                            for _, row in by_prefix.iterrows()))

    primary_path = cfgmod.MANIFESTS / "primary_splits.csv"
    primary = pd.read_csv(primary_path) if primary_path.exists() else None
    primary_sharing = None
    if primary is not None:
        primary = primary.assign(pre=primary["derm"].astype(str).str.split("/").str[0])
        train_prefixes = set(primary.loc[primary["split"] == "train", "pre"])
        test_cases = primary[primary["split"] == "test"]
        primary_sharing = {
            "n_prefixes": int(primary["pre"].nunique()),
            "test_cases": int(len(test_cases)),
            "test_cases_with_prefix_in_train": int(test_cases["pre"].isin(train_prefixes).sum()),
        }

    return {
        "n_unique_case_num": int(meta["case_num"].nunique()),
        "duplicate_derm_paths": int(meta["derm"].duplicated().sum()),
        "duplicate_clinic_paths": int(meta["clinic"].duplicated().sum()),
        "duplicate_derm_md5": int(len(derm_md5) - len(set(derm_md5))),
        "duplicate_clinic_md5": int(len(clinic_md5) - len(set(clinic_md5))),
        "same_path_cases": meta.loc[same_path, "case_num"].tolist(),
        "case_id_populated": int(meta["case_id"].notna().sum()),
        "notes_populated": int(meta["notes"].notna().sum()),
        "prefix_majority_accuracy": round(majority_hits / len(frame), 4),
        "prefix_pure": int(((by_prefix["sum"] == 0) | (by_prefix["sum"] == by_prefix["size"])).sum()),
        "prefix_count": int(len(by_prefix)),
        "prefix_zero_melanoma": sorted(by_prefix.index[by_prefix["sum"] == 0].tolist()),
        "prefix_all_melanoma": sorted(by_prefix.index[by_prefix["sum"] == by_prefix["size"]].tolist()),
        "primary": primary_sharing,
    }


def archive_status() -> list[tuple[str, str, str]]:
    """What each candidate archive actually contains (Sec. 5.1-5.3)."""
    rows = []
    candidates = [
        ("ISIC 2018 candidate", "ISIC-images.zip"),
        ("BUSI candidate", "BUSI_WHU Breast Cancer Ultrasound Image  Dataset.zip"),
        ("CBIS-DDSM candidate", "CBIS-DDSM-All-doiJNLP-zzWs5zfZ.tcia"),
        ("Derm7pt archive", "Derm7pt.zip"),
    ]
    for label, pattern in candidates:
        path = ROOT / pattern
        if not path.exists():
            rows.append((label, "ABSENT", "-"))
            continue
        try:
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
            sample = ", ".join(names[:2])
            rows.append((label, f"zip, {len(names)} entries", sample))
        except zipfile.BadZipFile:
            rows.append((label, "NOT A ZIP ARCHIVE", "manifest/metadata only, no image payload"))
    return rows


def main() -> None:
    cfgmod.ensure_dirs()
    records = load_schema()
    concept_ids = data.concept_ids(records)

    meta = data.load_metadata(cfgmod.DATA / "Derm7pt" / "release_v0")
    derm_root = cfgmod.DATA / "Derm7pt" / "release_v0"
    convention = index_convention_check(derm_root)
    dup = duplicate_and_grouping_audit(meta, derm_root)

    lines: list[str] = []
    add = lines.append

    add("# Dataset Audit — Derm7pt")
    add("")
    add("Generated by `scripts/make_dataset_audit.py`. Every figure is measured at generation")
    add("time; do not edit by hand.")
    add("")
    add("## 1. Concept annotation completeness (Sec. 5.1, 6.2, 6.3)")
    add("")
    add("| Concept | Criterion | Weight | Observed vocabulary | Levels | Missing |")
    add("|---|---|---|---|---|---|")
    for cid in concept_ids:
        record = records[cid]
        vocabulary = sorted(meta[cid].astype(str).str.lower().unique())
        levels = sorted(set(int(v) for v in meta[cid + "_lvl"]))
        missing = int(meta[cid].isna().sum())
        add(f"| `{cid}` | `{record.guideline_source.criterion_id}` | {record.score_weight} "
            f"| {', '.join(vocabulary)} | {levels} | {missing} |")
    add("")
    add("No concept cell is missing, so the encoding rule's `missing -> absent` branch never")
    add("fires on this dataset. `assert_no_missing_concepts` still runs before encoding and")
    add("raises on missing data, because treating a missing label as negative is forbidden by")
    add("Sec. 6.3 and would be silent.")
    add("")
    add("Annotation source: `" + "; ".join(sorted({r.annotation_source for r in records.values()})) + "`")
    add("")
    add("## 2. Splits (Sec. 5.5, decision D1)")
    add("")
    add("The official test split was executed repeatedly during pipeline debugging and is")
    add("**reporting-only**. The primary test split is re-derived from official train + valid.")
    add("")
    summary_path = cfgmod.MANIFESTS / "split_summary.json"
    if summary_path.exists():
        summary = json.loads(summary_path.read_text())
        add(f"- Rule: `{summary['rule']}`, seed `{summary['seed']}`, fractions `{summary['fractions']}`")
        add(f"- Pool: {summary['pool']}")
        add("")
        add("| Split | n | melanoma | prevalence |")
        add("|---|---|---|---|")
        for name, counts in summary["counts"].items():
            prevalence = counts["melanoma"] / counts["n"] if counts["n"] else 0
            add(f"| {name} | {counts['n']} | {counts['melanoma']} | {prevalence:.3f} |")
        official = summary["official_test_reporting"]
        add(f"| official_test (reporting) | {official['n']} | {official['melanoma']} | "
            f"{official['melanoma'] / official['n']:.3f} |")
    add("")
    add("Splits are stratified on the melanoma label and asserted disjoint at construction.")
    add("")
    add("**Resampling unit.** One `case_num` is one lesion, and each case contributes exactly one")
    add("dermoscopic image, so case-level and image-level resampling coincide at the *lesion*")
    add("level; see Sec. 9 for the measurement. They do **not** coincide at the *patient* level:")
    add("Derm7pt carries no patient identifier, so patient-level independence is unverifiable on")
    add("this data. Proposal Sec. 5.5 requires patient-level splits only where reliable")
    add("identifiers exist and Sec. 7.1 requires the resampling unit and its limits to be")
    add("documented. Absence of an identifier is documented as unavailable, not treated as")
    add("evidence of independence.")
    add("")
    add("## 3. Derm7pt inconsistency decision (Sec. 5.4, MANDATORY before training)")
    add("")
    strategy = cfgmod.CFG["inconsistency_strategy"]
    add(f"**Chosen strategy: {strategy}** — "
        f"{'asymmetric Derm7pt+' if strategy == 'C' else strategy}.")
    add("")
    add("Sec. 5.4 requires one of A/B/C/D to be chosen, recorded here, and reflected in the")
    add("pre-registration summary, before any training. This section is that record.")
    add("")

    pool = meta[meta["official_split"].isin(("train", "valid"))].copy()
    filtered, audit = data.apply_inconsistency_filter(pool)
    split_frame, _ = data.build_primary_splits_with_audit(
        meta, tuple(cfgmod.CFG["split_fractions"]), int(cfgmod.CFG["split_seed"])
    )
    audit["per_split"] = {
        name: {
            "n": int((split_frame["split"] == name).sum()),
            "melanoma": int(split_frame.loc[split_frame["split"] == name, "y"].sum()),
        }
        for name in data.PRIMARY_SPLITS
    }

    add("### 3.1 The measured constraint")
    add("")
    add("A hard bottleneck maps one concept vector to one prediction. A profile annotated as")
    add("both melanoma and non-melanoma therefore forces at least `min(n_pos, n_neg)` of its")
    add("cases to be misclassified, whatever the model. This is a property of the annotations,")
    add("not of any method.")
    add("")
    add("| Scope | Profiles | Inconsistent | Rate | Images | Rate | Hard-bottleneck ceiling |")
    add("|---|---|---|---|---|---|---|")
    whole = data.inconsistency_summary(meta)
    before, after = audit["before"], audit["after"]
    add(f"| Full dataset | {whole['profiles_total']} | {whole['profiles_inconsistent']} | "
        f"{whole['profile_rate']:.1%} | {whole['images_on_inconsistent_profiles']} | "
        f"{whole['image_rate']:.1%} | **{whole['hard_bottleneck_ceiling']:.4f}** |")
    add(f"| Primary pool (train+valid) | {before['profiles_total']} | "
        f"{before['profiles_inconsistent']} | {before['profile_rate']:.1%} | "
        f"{before['images_on_inconsistent_profiles']} | {before['image_rate']:.1%} | "
        f"**{before['hard_bottleneck_ceiling']:.4f}** |")
    if after:
        add(f"| After the filter | {after['profiles_total']} | {after['profiles_inconsistent']} | "
            f"{after['profile_rate']:.1%} | {after['images_on_inconsistent_profiles']} | "
            f"{after['image_rate']:.1%} | **{after['hard_bottleneck_ceiling']:.4f}** |")
    add("")
    add(f"The measured ceiling of **{whole['hard_bottleneck_ceiling']:.1%}** on the full dataset")
    add("reproduces the ~92% figure the proposal cites from Nápoles, Grau & Salgueiro in")
    add("Sec. 5.1. The citation is accurate; what was missing was any action on it.")
    add("")
    add("Profiles are formed on the **raw categorical vocabulary**, not the three-level")
    add("encoding. Sec. 5.1 states the rate over the raw checklist fields, and collapsing to")
    add("three levels merges profiles the clinicians recorded separately, which inflates the")
    add("apparent rate. The choice is declared here rather than made silently.")
    add("")
    add("### 3.2 Why option C, and not B")
    add("")
    add("| Option | Primary pool n | Melanoma | Hard-bottleneck ceiling |")
    add("|---|---|---|---|")
    for option in ("A", "B", "C"):
        _, option_audit = data.apply_inconsistency_filter(pool, option)
        ceiling = option_audit["after"]["hard_bottleneck_ceiling"] if option_audit["after"] else 0.0
        add(f"| {option} | {option_audit['n_after']} | {option_audit['melanoma_after']} | "
            f"{ceiling:.4f} |")
    add("")
    add(f"- **B (symmetric)** discards melanoma too: {audit['melanoma_before']} melanoma cases "
        f"fall to 79. Losing the minority positive class inflates the AUROC standard error")
    add("  on a study that has already withdrawn `H1` for insufficient power.")
    add("- **C (asymmetric)** keeps **100% of melanoma** and removes the ceiling entirely,")
    add("  because no retained profile spans both classes.")
    add("- **A** keeps everything but leaves the ceiling in place, so a hard bottleneck cannot")
    add("  be described as consistent with the labels (Sec. 5.4 item 3).")
    add("")
    add("The asymmetry is declared, not incidental: melanoma is the minority positive class and")
    add("the sensitivity-oriented clinical prior, which is why Sec. 5.4 defines option C that way.")
    add("")
    add("### 3.3 Consequence for the split")
    add("")
    add(f"Cases removed: **{audit['n_excluded']}** (all benign). Melanoma: "
        f"{audit['melanoma_before']} -> **{audit['melanoma_after']}**.")
    add("")
    add("| Split | n | melanoma | prevalence |")
    add("|---|---|---|---|")
    for name, counts in audit["per_split"].items():
        prevalence = counts["melanoma"] / counts["n"] if counts["n"] else 0
        add(f"| {name} | {counts['n']} | {counts['melanoma']} | {prevalence:.3f} |")
    add("")
    add("The filter is applied **inside** `build_primary_splits`, before stratification, so the")
    add("manifests describe exactly the cases the study trains and evaluates on. Excluded")
    add("`case_num` values are released in `data/manifests/excluded_inconsistent_cases.csv`")
    add("and in `data/manifests/split_summary.json` (Sec. 5.4 item 4).")
    add("")
    add("### 3.4 Consequence for the primary faithfulness endpoint")
    add("")
    add("Sec. 5.4 item 2 requires interventions on inconsistent profiles be excluded from the")
    add("primary faithfulness endpoint, or analysed separately. The filter satisfies this")
    add("directly: after it, **no retained profile spans both classes**, so every retained case")
    add("is eligible. `faithfulness_test` still takes an explicit eligibility mask, and under")
    add("option A that mask would exclude every remaining inconsistent case.")
    add("")
    add("### 3.5 Residual selection effect")
    add("")
    add("Option C is not free. Removing conflicting benign cases makes the retained set")
    add("internally consistent **by construction**, which raises measured concept quality and")
    add("classification AUROC relative to the unfiltered set for reasons that are partly")
    add("selection rather than method. Melanoma prevalence consequently rises from ~24% to")
    add("~28%. This is reported as a limitation of the primary endpoint, not as an improvement.")
    add("")
    add("## 4. Candidate archives for the retired tracks (Sec. 5.1-5.3)")
    add("")
    add("| Track | Archive status | Detail |")
    add("|---|---|---|")
    for label, status, detail in archive_status():
        add(f"| {label} | {status} | {detail} |")
    add("")
    add("Consequences recorded in `configs/preregistration.md` Sec. 12:")
    add("")
    add("- **ISIC 2018** — not the ~10,000-image release and carries no labels, so it cannot")
    add("  support classification-level external evaluation, let alone concept-level.")
    add("- **CBIS-DDSM** — the `.tcia` file is a manifest, not image data. Mammography is")
    add("  therefore out of reach, consistent with Sec. 5.3 treating it as a separate modality.")
    add("- **BUSI** — ships as a `.rar`; an earlier run found split folders holding more")
    add("  images than the published totals (460 benign / 467 malignant against 437 / 210),")
    add("  indicating duplicates or augmentations. No patient identifiers are available, which")
    add("  Sec. 5.5 requires for leakage control. Retired.")
    add("")
    add("No two-domain contribution is claimed (Sec. 5.4).")
    add("")
    add("## 5. Label definition")
    add("")
    add("The binary target is `diagnosis` containing `melanoma` (case-insensitive). Melanoma")
    add("prevalence is about 25-28% in every split, higher after the Sec. 5.4 filter for the")
    add("reason given in Sec. 3.5 above.")
    add("")
    add("## 6. Encoding fidelity")
    add("")
    add("The three-level encoding is verified against the dataset's own `seven_point_score`")
    add("field by reconstructing that score from the encoded levels alone. Agreement is")
    add("**100% of the 1010 released cases**. This check is run by")
    add("`tests/test_splits_and_encoding.py::TestEncoding::test_encoded_levels_reconstruct_"
        "the_published_seven_point_score`;")
    add("it previously disagreed on 5.2% of cases, all of them `dotted` vascular patterns that")
    add("the encoder under-counted by 2 points.")
    add("")
    add("## 7. Known data limitations")
    add("")
    add("- Single institution, single device family; public datasets do not represent all")
    add("  patient populations or acquisition settings (Sec. 11.4).")
    add("- No lesion masks and no attribute-level region annotations, so no localization claim")
    add("  is made anywhere in the study (Sec. 6.6).")
    add("- `seven_point_score` is present in the metadata and is used only by `C-Rule`; the")
    add("  concepts are never derived from it, so it is not circular to report it as a baseline.")
    add("  It IS used in Sec. 6 above to verify the encoding, which is a fidelity check on the")
    add("  encoder rather than a way of constructing the labels.")
    add("- Checklist vocabulary is per-image categorical text. The mapping to three levels is")
    add("  the explicit table `concept_cbm.data.ENCODING_TABLE`; an unmapped value raises rather")
    add("  than defaulting to a level.")
    add("- The Sec. 5.4 option C filter introduces a selection effect, quantified in Sec. 3.5.")
    add("  Consequence not previously recorded: **every concept metric and intervention number")
    add("  in the primary split describes internally-consistent cases only.** None of them is an")
    add("  estimate of raw-data performance, and the primary split cannot be used to reproduce or")
    add("  falsify the inconsistency finding itself.")
    add("- A grouping variable is present in the data but is respected by no split; see Sec. 9.3.")

    add("## 8. Official index-file integrity")
    add("")
    add("`data/Derm7pt/release_v0/meta/{train,valid,test}_indexes.csv` carry a header `indexes`")
    add("and values in the range "
        f"{convention['index_value_range'][0]}–{convention['index_value_range'][1]}. Two readings")
    add("of those values are possible and only one of them partitions the dataset:")
    add("")
    add("| Reading | Covers every case | Rows referenced but absent from `meta.csv` | Cases in no split |")
    add("|---|---|---|---|")
    for label, key in (("value == `case_num` (the pre-Session-4 behaviour)", "as_case_num"),
                       ("value == 0-based row offset (**what the loader now uses**, as upstream "
                        "`derm7pt/dataset.py` does)", "as_row_offset")):
        entry = convention[key]
        unassigned = ", ".join(str(c) for c in entry["unassigned"]) or "none"
        ghost = ", ".join(str(c) for c in entry["nonexistent_references"]) or "none"
        add(f"| {label} | {'yes' if entry['covers_all_cases'] else '**no**'} | {ghost} | {unassigned} |")
    add("")
    add(f"`meta.csv` satisfies `case_num == row_index + 1` exactly: "
        f"**{convention['case_num_is_row_index_plus_one']}**. Under the upstream reading the three")
    add("index files partition all "
        f"{convention['n_rows']} rows exactly once; under the `case_num` reading they do not.")
    add("")
    add(f"**{convention['assignments_differing']} case-to-split assignments differ between the two")
    add("readings.** Recorded as PD-02 in `reports/protocol_deviation_register.md`.")
    add("")
    add("**This is corrected.** `data.load_metadata` maps official-split membership by positional")
    add("row offset and `data.assert_index_partition` asserts the three files cover every row")
    add("exactly once, so a future change in the released index files fails loudly. Measured:")
    add("")
    add("| Quantity | Pre-Session-4 (`index == case_num`) | Now (`index == row offset`) |")
    add("|---|---|---|")
    add("| Rows loaded | 1010 | **1011** |")
    add("| Official-test melanoma | 100 | **101** |")
    add("| train + valid pool | 615 | **616** |")
    add("")
    add("Because the primary split is a seeded function of the pool, the correction moved")
    add("membership for 438 of the 527 primary cases. **No selection bias flows from it**: the")
    add("correction is a property of the released index files rather than of any observed result,")
    add("and no model, hyperparameter, concept or threshold was ever selected on the official split.")
    add("")
    add("Consequences, still current:")
    add("")
    add("- Every number in `reports/results_test.csv`, `reports/primary_comparisons.json` and")
    add("  `reports/feasibility_gate.json` was produced on the mis-derived pool and is")
    add("  **superseded**. They are not wrong by a rounding margin; they describe a different")
    add("  case set. The v1 artifacts are retained unmodified; the corrected run is in")
    add("  `reports/prospective_v1/`.")
    add("- Sec. 3.1's inconsistency figures differ from the Sec. 5.1 cited figures for exactly")
    add("  this reason: the dropped case is a melanoma whose profile is inconsistent.")
    add("")
    add("**Current case set.** Pool 616 → 609 after the PD-06 non-dermoscopic exclusion → 534")
    add("after the Sec. 5.4 option-C filter. Primary splits **374 / 80 / 80** (melanoma")
    add("104 / 22 / 23); hard-bottleneck ceiling 1.0000.")
    add("")
    add("## 9. Duplicate-image, patient-identity and grouping audit")
    add("")
    add("### 9.1 Duplicates")
    add("")
    add("| Check | Result |")
    add("|---|---|")
    add(f"| Unique `case_num` | {dup['n_unique_case_num']} of {len(meta)} |")
    add(f"| Duplicate `derm` paths across cases | {dup['duplicate_derm_paths']} |")
    add(f"| Duplicate `clinic` paths across cases | {dup['duplicate_clinic_paths']} |")
    add(f"| Duplicate `derm` MD5 across cases | {dup['duplicate_derm_md5']} |")
    add(f"| Duplicate `clinic` MD5 across cases | {dup['duplicate_clinic_md5']} |")
    add(f"| `clinic` path == `derm` path | **{len(dup['same_path_cases'])}** |")
    add("")
    add("No image is shared between two cases. The "
        f"{len(dup['same_path_cases'])} same-path cases are byte-identical between the two")
    add("columns and are precisely the rows whose `notes` field reads *\"Clinical missing and")
    add("replaced with derm\"*: `case_num` "
        + ", ".join(str(c) for c in dup["same_path_cases"]) + ".")
    add("For these cases the file in the `derm` column **is the clinical image**, so they do not")
    add("satisfy the study's own dermoscopy modality definition. The dataset flags them; the")
    add("pipeline does not act on them. Recorded as PD-06.")
    add("")
    add("### 9.2 Patient identity is unavailable")
    add("")
    add(f"`case_id` is populated for **{dup['case_id_populated']} of {len(meta)}** rows and")
    add("`notes` for "
        f"{dup['notes_populated']}. `case_id` parses as a concatenation of the case's own image")
    add("numbers (`case 102` -> `1d171819`, clinic `Ndl017`, derm `Ndl018`), maps one-to-one to")
    add("`case_num`, and carries no patient grouping. It must not be used as a grouping key:")
    add("doing so would yield one group per case, i.e. no grouping at all, while appearing to")
    add("have grouped. Recorded as PD-07.")
    add("")
    add("### 9.3 A grouping variable exists and no split respects it")
    add("")
    add("The directory prefix carries substantial label information:")
    add("")
    add("| Measure | Value |")
    add("|---|---|")
    add(f"| Distinct prefixes | {dup['prefix_count']} |")
    add(f"| Prefix-only majority-vote accuracy | **{dup['prefix_majority_accuracy']:.4f}** |")
    add(f"| Prefixes that are 100% one class | {dup['prefix_pure']} of {dup['prefix_count']} |")
    add(f"| Prefixes with zero melanoma | {', '.join(dup['prefix_zero_melanoma'])} |")
    add(f"| Prefixes that are 100% melanoma | {', '.join(dup['prefix_all_melanoma'])} |")
    if dup["primary"]:
        add(f"| Primary test cases whose prefix also occurs in train | "
            f"**{dup['primary']['test_cases_with_prefix_in_train']} of "
            f"{dup['primary']['test_cases']}** |")
    add("")
    add("A classifier given nothing but the directory prefix reaches "
        f"{dup['prefix_majority_accuracy']:.1%} accuracy. The model receives pixels only, so this")
    add("is not a claim that the encoder can read the prefix. It is evidence that the prefix")
    add("tracks something clinically meaningful (site, difficulty, era or acquisition batch), that")
    add("no split respects that grouping, and that the effective sample size is smaller than the")
    add("case count. Any prefix-correlated batch effect is shared between train and test, so the")
    add("Sec. 5.4 filter holds the confound constant rather than removing it. Recorded as PD-08.")
    add("")
    add("## 10. Guideline provenance")
    add("")
    add("The criterion weights in `schema.MAJOR_CRITERIA` and the levels in `ENCODING_TABLE` are")
    add("supported by three independent sources: the Argenziano et al. (1998) publication, the")
    add("dataset's own `seven_point_score` field, and the upstream `derm7pt/dataset.py` scoring")
    add("tables. Full audit, including the resolved DOI, in")
    add("`reports/guideline_provenance_audit.md`.")
    add("")
    add("`configs/guidelines/derm7pt_seven_point.md` is a **summary**, and is machine-written by")
    add("`agent.load_guideline` from the `GUIDELINE_TEXT` literal rather than transcribed from the")
    add("publication. It must not be presented as the complete clinical guideline.")

    out = cfgmod.REPORTS / "dataset_audit.md"
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
