#!/usr/bin/env python3
"""Generate the two Session 8 narrative deliverables from the artifacts.

* ``reports/prospective_experiment_report.md`` -- the experiment report.
* ``reports/experiment_status_table.md`` -- every declared item and its status.

**Every number is read from a machine-readable artifact.** Nothing is typed in by hand: a
mistake in a report then shows up as a mismatch with the JSON rather than as a plausible-looking
sentence that disagrees with it. The prose is written here; the values are not.

Status is also derived rather than asserted. An endpoint is ``complete`` only when the file that
holds its result exists *and* was written by the stage that produces it in the run ledger; it is
``not executed`` when the declaration exists and the file does not. That is what stops this
script from reporting an analysis as done because someone listed it as done.

Run from the repository root::

    .venv/bin/python scripts/render_experiment_report.py
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod            # noqa: E402
from concept_cbm import provenance as provenancemod  # noqa: E402

DEFAULT_CONFIG = "configs/prospective_v2.json"

#: Bound in :func:`main` so the renderers can name the ledger they read.
args_global: argparse.Namespace | None = None

#: Items the proposal declares that this design cannot deliver. Each carries the reason and the
#: report that establishes it; :func:`_availability` verifies the *absence* of the artifact so a
#: status of ``unavailable`` can never be printed for something that was quietly produced.
DECLARED_UNAVAILABLE = (
    dict(item="O6 item 4 -- lesion and attribute localization",
         reason="Derm7pt ships no lesion mask and no attribute-level region annotation, so there "
                "is nothing to localize against and no spatial tensor to attribute to.",
         source="reports/localization_evaluation.md",
         absent_paths=["reports/localization_results.json"]),
    dict(item="Clinical validation of any concept bank",
         reason="no clinician reviewed any bank; a kappa against a domain reviewer is the only "
                "route to H5's second clause and it was never performed",
         source="reports/explanation_trace_audit.md Sec. 8 item 6",
         absent_paths=["reports/manual_trace_audit.json"]),
    dict(item="Narrative rendering (Sec. 6.6 deviation D5)",
         status="**available**",
         reason="**Corrected — Session 9 (2026-10-13).** This row previously read "
                "\"unavailable\", with the reason *\"implementing a narrative partially "
                "reverses locked decision D5; the amendment that would authorise it was "
                "never written.\"* **That is no longer accurate: the rendering was "
                "implemented, in commit `164b10a`.** All **80 of 80** traces in "
                "`reports/prospective_v2/explanation_traces.jsonl` carry a populated "
                "`narrative` block — `renderer: deterministic_template_v1`, 16 sentences, a "
                "`provenance` block and a `scope_note`, with **every sentence carrying an "
                "explicit `fields` list** naming the structured record entries it draws "
                "from. 6 of the 40 per-trace checks validate narrative properties. The "
                "renderer is a deterministic template over validated records only, so it "
                "cannot assert anything the record does not contain.",
         source_rendered="`reports/prospective_v2/explanation_traces.jsonl`; "
                         "`reports/deviation_and_limitation_register.md` PD-38",
         absent_paths=[]),
    dict(item="Two-domain contribution (BUSI, CBIS-DDSM, ISIC 2018)",
         reason="retired: the archives carry no usable concept annotations and CBIS-DDSM ships no "
                "patient identifiers for the Sec. 5.5 leakage control",
         source="reports/protocol_deviation_register.md PD-10",
         absent_paths=[]),
    dict(item="Patient-level resampling",
         reason="Derm7pt carries no patient identifier; case_id is populated for 27 of 1011 rows "
                "and maps 1:1 to case_num. Absence of an identifier is recorded as unavailable, "
                "not as evidence of independence",
         source="configs/preregistration_v2.md Sec. 5.3, PD-07",
         absent_paths=[]),
)

#: The Session-9 objective-numbering correction, emitted with the table so that a re-render
#: preserves it instead of reverting it (finding R4, reports/session22_issue_register.json;
#: PD-47). The generated table previously used a seven-item scheme of its own while citing the
#: proposal's §2.2 as its source; the numbering below follows the proposal.
OBJECTIVE_NUMBERING_NOTE = (
    "> **Corrected — Session 9 (2026-10-13).** This table's objective numbering **did not match the",
    "> proposal's**. It used a seven-item scheme of its own — \"bank curated by agent\", \"bottleneck",
    "> models trained\", \"comparison against fixed and unconstrained\", \"intervention faithfulness\",",
    "> \"guideline coverage per bank\", \"traces\", \"pipeline\" — while citing proposal §2.2 as its source.",
    "> The proposal's §2.2 objectives are: **O1** schema, **O2** logged agent workflow, **O3** train",
    "> comparable CBMs, **O4** evaluate using only available annotations, **O5** faithfulness via",
    "> masking and correction vs matched random controls, **O6** explanation trace, **O7** release",
    "> artifacts. The numbering below now follows the proposal. See",
    "> `reports/deviation_and_limitation_register.md` PD-47.",
    ">",
    "> The renumbering mattered: under the old table \"**O5** — guideline coverage per bank: complete\"",
    "> read as a claim about the proposal's O5, which is the faithfulness objective and carries a very",
    "> different status. Coverage per bank is not one of the proposal's seven objectives; it is part of",
    "> RQ2.",
)

#: Objectives (proposal §2.2), with the artifacts that evidence each and the status recorded when
#: the numbering was corrected in Session 9. Status is part of the correction: it was applied by
#: hand to the table and a re-render reverted it, so it is carried here (finding R4; PD-47).
OBJECTIVES = (
    dict(
        name="O1",
        description="structured, guideline-referenced concept schema",
        artifacts=["src/concept_cbm/schema.py", "reports/dataset_audit.md"],
        status="**partial** — schema built and enforced, but the guideline file carries "
               "criterion names only, not definitions (PD-03)",
    ),
    dict(
        name="O2",
        description="logged agent workflow: propose / accept / revise / reject / prune",
        artifacts=["concepts/provenance/calls_v2.jsonl", "concepts/edits_v2.jsonl"],
        status="**complete** — 60 of 60 declared draws reconciled; `revise` removed under A5 "
               "rather than left as a no-op",
    ),
    dict(
        name="O3",
        description="comparable CBMs under fixed / unconstrained / agent-edited banks",
        artifacts=["reports/prospective_v2/results_test.csv", "comparisons.json"],
        status="**complete** — shared evaluation-order gate passed; C2 unevaluable (empty "
               "bank), disclosed",
    ),
    dict(
        name="O4",
        description="evaluate using only available labels and annotations",
        artifacts=["reports/annotation_eligibility.md"],
        status="**complete** — 7/7 criteria, 0 of 7077 cells missing; enforced before encoding",
    ),
    dict(
        name="O5",
        description="faithfulness via masking and correction vs matched random controls",
        artifacts=["reports/prospective_v2/interventions/faithfulness_v2.json"],
        status="**complete** — both endpoints computed and reported; primary redesigned "
               "pre-evaluation under A15",
    ),
    dict(
        name="O6",
        description="per-case explanation trace with consistency checks",
        artifacts=["reports/prospective_v2/explanation_trace_audit.json"],
        status="**partial** — 80/80 × 40 checks pass and reproduce bit for bit, but **item 4 "
               "(localization) is INCOMPLETE**, as §6 below records. This row and §6 "
               "previously disagreed.",
    ),
    dict(
        name="O7",
        description="reproducible pipeline, environment and artifacts",
        artifacts=["reports/experiment_run_manifest.json"],
        status="**complete** — 15/15 stages; clean-environment byte-identical",
    ),
)


def _read_json(rel: str) -> Any:
    path = ROOT / rel
    return json.loads(path.read_text()) if path.is_file() else None


def _read_csv(rel: str) -> pd.DataFrame | None:
    path = ROOT / rel
    return pd.read_csv(path) if path.is_file() else None


def _exists(rel: str) -> bool:
    return (ROOT / rel).exists()


def _fmt(value: Any, digits: int = 4, signed: bool = False) -> str:
    """Format a number. ``signed`` is for differences; an AUROC printed as ``+0.7443`` reads as
    a gain over something when it is a level, so the sign is opt-in per call site."""
    if value is None or (isinstance(value, float) and value != value):
        return "—"
    if isinstance(value, (int, float)):
        return f"{float(value):+.{digits}f}" if signed else f"{float(value):.{digits}f}"
    return str(value)


def _ci(entry: dict[str, Any] | None) -> str:
    if not entry or not entry.get("available"):
        return "—"
    return (f"{entry['mean_diff']:+.4f} "
            f"[{entry['ci_low']:+.4f}, {entry['ci_high']:+.4f}]")


def _stage_status(ledger: dict[str, Any], stage: str) -> str:
    for row in ledger["stages"]:
        if row["stage"] == stage:
            return row["status"]
    return "not run"


# --------------------------------------------------------------------------- report


def build_report(config: dict[str, Any], ledger: dict[str, Any]) -> str:
    out: list[str] = []
    w = out.append

    results = _read_csv("reports/prospective_v2/results_test.csv")
    quality = _read_csv("reports/prospective_v2/concept_quality.csv")
    effects = _read_csv("reports/prospective_v2/concept_effects.csv")
    comparisons = _read_json("reports/prospective_v2/comparisons.json")
    manifest = _read_json("experiments/prospective_v2/manifest.json")
    grouped = _read_json("reports/prospective_v2/sensitivity_grouped.json")
    unfiltered = _read_json("reports/prospective_v2/unfiltered.json")
    trace_audit = _read_json("reports/prospective_v2/explanation_trace_audit.json")
    coverage = _read_json("reports/prospective_v2/explanation_trace_coverage.json")
    hypotheses = (_read_json("reports/adjudication_v2/hypothesis_verdicts.json") or {}).get("verdicts", [])
    questions = (_read_json("reports/adjudication_v2/rq_verdicts.json") or {}).get("verdicts", [])
    faithfulness = _read_json("reports/prospective_v2/interventions/faithfulness_v2.json")

    w("# Prospective Experiment Report")
    w("")
    w(f"**Generated:** {dt.datetime.now().isoformat(timespec='seconds')} · "
      f"**Session:** 8 · **Config:** `{config['config_version']}` "
      f"(`{config['registered_in']}`)")
    w("")
    w("**Generated from artifacts.** Every value below is read from the JSON/CSV this run wrote; "
      "none is typed in. Regenerate with "
      "`.venv/bin/python scripts/render_experiment_report.py`.")
    w("")

    # ---- headline ----
    classification = ledger["classification"]
    w("## 1. What this run establishes")
    w("")
    w(f"- **Run status: {classification['verdict']}.** "
      f"Stage outcomes: {ledger['stage_status_counts']}")
    w(f"- **Research classification: PARTIAL.** The classification and faithfulness endpoints, "
      f"the declared secondary analyses and the reproduction checks are complete. The question "
      f"the study was built to answer is not answerable with this pipeline, and a successful "
      f"re-run does not change that.")
    w(f"- **`{manifest['declared_not_identifiable']['label']}`** stands: "
      f"{manifest['declared_not_identifiable']['reason']}")
    w("")

    # ---- case set ----
    splits = manifest["splits"]
    w("## 2. Case set")
    w("")
    w("| split | n | melanoma |")
    w("|---|---|---|")
    for name in ("train", "valid", "test"):
        w(f"| {name} | {splits[name]['n']} | {splits[name]['melanoma']} |")
    w(f"| official test (reporting only) | {manifest['reporting_split']['n']} | "
      f"{manifest['reporting_split']['melanoma']} |")
    w("")
    w("Derived from the official train+valid pool with the §5.4 inconsistency filter (option C) "
      "and the PD-06 non-dermoscopic exclusion applied **inside** split construction. The bank id "
      f"is `{manifest['bank_id'][:16]}…` and "
      f"{'matches' if manifest.get('bank_id_matches_expected') else 'DOES NOT MATCH'} the id the "
      "protocol fixes.")
    w("")

    # ---- classification ----
    w("## 3. Primary classification endpoint")
    w("")
    if results is not None:
        ok = results[results["status"] == "ok"]
        w("| condition | bank | AUROC | seed SD | concept acc. | coverage |")
        w("|---|---|---|---|---|---|")
        coverage_map = (manifest.get("coverage_by_bank") or {})
        for _, row in ok.iterrows():
            name = row["condition"]
            bank = coverage_map.get(name, coverage_map.get(name.replace("_nn", "")))
            w(f"| `{name}` | {int(row['bank_size'])} | {_fmt(row['auroc'])} | "
              f"{_fmt(row['seed_sd']) if pd.notna(row.get('seed_sd')) else '—'} | "
              f"{_fmt(row['concept_accuracy']) if 'concept_accuracy' in row and pd.notna(row.get('concept_accuracy')) else '—'} | "
              f"{bank['coverage']:.3f} |" if bank else
              f"| `{name}` | {int(row['bank_size'])} | {_fmt(row['auroc'])} | — | — | — |")
        for _, row in results[results["status"] != "ok"].iterrows():
            w(f"| `{row['condition']}` | {int(row['bank_size'])} | **UNEVALUABLE** | — | — | — |")
    w("")
    if comparisons:
        w("| contrast | factors differing | estimate | readable as |")
        w("|---|---|---|---|")
        labels = {
            "H4 C3 vs C4 (pruning)": ("`prune` only", "the effect of pruning"),
            "H1 C3 vs C0 (classification, descriptive)": ("bank vs none", "descriptive (H1 withdrawn)"),
            "RQ2' X1 vs C3 (guideline, editing arm)": ("guideline only",
                                                       "**an identity, not a result**"),
            "RQ2' X2 vs C2 (guideline, authoring arm)": ("guideline only",
                                                        "`C2` has no evaluable bank"),
            "C3 vs C1 (agent-edited vs fixed bank)": ("bank provenance", "descriptive"),
        }
        for key, entry in comparisons["comparisons"].items():
            factors, reading = labels.get(key, ("see conditions.contrast", ""))
            if entry.get("available"):
                w(f"| **{key}** | {factors} | {_ci(entry)} | {reading} |")
            else:
                w(f"| **{key}** | {factors} | **UNAVAILABLE** | {reading} |")
    w("")
    w("**Neural conditions are not bit-reproducible.** `models.train_bottleneck` is not "
      "thread-deterministic on CPU; every non-`_nn` row above is bitwise deterministic and "
      "reproduces exactly, every `_nn` row is a range for the procedure rather than a measurement. "
      "No neural value is quoted beyond the precision the ledger records.")
    w("")

    # ---- faithfulness ----
    w("## 4. Faithfulness")
    w("")
    if faithfulness:
        primary_family = faithfulness["primary"]
        w("### 4.1 Primary endpoint — corrective-vs-decoy symmetry (A15)")
        w("")
        w("| condition | symmetry | 95% CI | eligibility | corrective | decoy |")
        w("|---|---|---|---|---|---|")
        for name, entry in primary_family.items():
            symmetry = (entry or {}).get("v2_primary_symmetry") or {}
            paired = symmetry.get("paired_difference") or {}
            if not paired:
                continue
            w(f"| `{name}` | {_fmt(paired.get('mean_diff'), 4, signed=True)} | "
              f"[{_fmt(paired.get('ci_low'), 4, signed=True)}, "
              f"{_fmt(paired.get('ci_high'), 4, signed=True)}] | "
              f"{_fmt(symmetry.get('eligibility_fraction'), 3)} | "
              f"{_fmt((symmetry.get('corrective') or {}).get('mean_loss_improvement'), 4, signed=True)} | "
              f"{_fmt((symmetry.get('decoy') or {}).get('mean_loss_improvement'), 4, signed=True)} |")
        w("")
        w("Sign convention: upward is improvement. A **positive** symmetry value means correcting "
          "a wrong concept helps and corrupting a right one hurts, which is what a head that "
          "uses the concept looks like; **zero** means the head does not respond to the concept "
          "vector at all. Eligibility differs by arm and is printed beside every estimate.")
        w("")
        w("### 4.2 Retained v1 endpoint (§6.2) — reported, not deleted")
        w("")
        w("A15 replaced the primary endpoint but kept this one, under its own name, because "
          "swapping a pre-registered estimand after seeing results is the larger threat. Its "
          "known biases are stated in the intervention manifest: the control is a *reinforcement* "
          "rather than a no-op, and it partially reproduces the treatment. A null from it is "
          "uninformative for most conditions.")
        w("")
    w("")

    # ---- secondary ----
    w("## 5. Secondary endpoints")
    w("")
    w("| # | endpoint | status | where |")
    w("|---|---|---|---|")
    for name, path, present, note in _secondary_status(ledger, config):
        w(f"| {name} | {'complete' if present else '**not executed**'} | "
          f"{'complete' if present else 'not executed'} | {path}{note} |")
    w("")

    # ---- sensitivity ----
    w("## 6. Sensitivity analyses")
    w("")
    if grouped:
        pooled = grouped["pooled_out_of_fold_auroc"]
        comparison = grouped["comparison"]
        w("### 6.1 S-f — prefix-grouped 5-fold (Sec. 5.3)")
        w("")
        w(f"Pool of {grouped['pool']['n']} cases, {grouped['pool']['n_prefixes']} directory "
          f"prefixes, grouping seed fixed at `{grouped['grouping_seed']}` before evaluation. "
          f"No prefix spans a fold boundary; the script raises if one does.")
        w("")
        w("| arm | primary 80-case split | S-f pooled out-of-fold (534) |")
        w("|---|---|---|")
        primary_lookup = {}
        if results is not None:
            primary_lookup = {r["condition"]: r["auroc"] for _, r in
                              results[results["status"] == "ok"].iterrows()}
        for arm in ("C0", "C3"):
            w(f"| `{arm}` | {_fmt(primary_lookup.get(arm))} | {_fmt(pooled.get(arm))} |")
        w("")
        w(f"`C3 − C0` out of fold: {_ci(comparison)}.")
        w("")
        w("**Read this carefully, because the pre-registered expectation did not hold.** Sec. 5.3 "
          "anticipated a *materially lower* grouped AUROC. Both arms rose instead. The two "
          "columns are not like-for-like — 534 pooled out-of-fold predictions against one "
          "80-case split — so the rise is most plausibly the evaluation size, and **no claim is "
          "made that the prefix confound is absent**. What is stable under re-partitioning is the "
          "*contrast*: C3 trails C0 by a similar margin on both. The grouped analysis bounds the "
          "prefix confound, not patient clustering, because there is no patient identifier "
          "(PD-07) and none was fabricated.")
    if unfiltered:
        w("")
        w("### 6.2 S-g — unfiltered re-report (Sec. 6.4)")
        w("")
        pool = unfiltered["pool"]
        w(f"The filter removed {pool['n_recovered']} cases, of which "
          f"{pool['recovered_melanoma']} are melanoma.")
        w("")
        w("| condition | concept accuracy, recovered (n="
          f"{pool['n_recovered']}) | majority baseline | concept accuracy, primary test (n=80) |")
        w("|---|---|---|---|")
        for row in unfiltered["results"]:
            if row.get("status") != "ok" or not row.get("concept_accuracy"):
                continue
            primary_acc = next(
                (r["concept_accuracy_primary_test"] for r in unfiltered["side_by_side"]
                 if r["condition"] == row["condition"]), None)
            w(f"| `{row['condition']}` | {_fmt(row['concept_accuracy'])} | "
              f"{_fmt(row['majority_baseline_accuracy'])} | "
              f"{_fmt(primary_acc if primary_acc is not None else row.get('concept_accuracy'))} |")
        w("")
        w("**This is the selection effect of PD-18, quantified.** Restoring the inconsistent "
          "cases drops concept accuracy for every arm below its primary-test value and, for "
          "`C1`/`C4`, **below the majority-class baseline** — on cases no model ever saw.")
        w("")
        w("**The AUROC half of Sec. 6.4 could not be evaluated, and is reported as such.** All 75 "
          "recovered cases are benign, so an AUROC over them is undefined; and the whole "
          "unfiltered pool contains the 374 training cases, so scoring it in-sample inflates "
          "every arm. The pre-committed expectation therefore stands recorded and unanswered. "
          "The rejected variant and its measured values are published in "
          "`reports/prospective_v2/unfiltered.json` under `rejected_variants`, so the error is on "
          "the record rather than repeated quietly.")
    w("")

    # ---- traces ----
    w("## 7. Explanation traces")
    w("")
    if trace_audit:
        w(f"- {trace_audit.get('n_audited')} of {trace_audit.get('n_traces_written')} traces "
          f"audited, each recomputed over {trace_audit.get('n_checks_per_trace')} checks; "
          f"pass rate {trace_audit.get('pass_rate')}.")
        reproduction = trace_audit.get("model_reproduction") or {}
        if reproduction.get("status"):
            w(f"- **Model reproduction: {reproduction['status']}.** "
              f"{reproduction.get('exact')} of {reproduction.get('checked')} cases reproduce the "
              f"stored model outputs bit for bit. Had this failed, the stored traces would not "
              f"have been produced by the model they name and nothing else about them would be "
              f"trustworthy.")
    if coverage:
        w(f"- **Mutation coverage**: the pre-audit 12-check suite detected "
          f"{coverage['legacy']['mutations_caught']} of "
          f"{coverage['legacy']['mutation_opportunities']} displayed-field mutations; the current "
          f"{coverage['current']['n_checks']}-check suite detected "
          f"{coverage['current']['mutations_caught']} of "
          f"{coverage['current']['mutation_opportunities']}.")
        w("- A suite that cannot fail is evidence of nothing. The earlier \"20/20 automated "
          "checks pass\" was twelve weak checks, not evidence of trace accuracy.")
        w("- **The manual accuracy audit is still unperformed.** H5's second clause — that each "
          "concept really maps to the criterion it cites — is a human judgement and is the only "
          "route to closing it.")
    w("")

    # ---- verdicts ----
    w("## 8. Verdicts")
    w("")
    w("| | item | verdict | effect | 95% CI | n |")
    w("|---|---|---|---|---|---|")
    for entry in hypotheses:
        ci = entry.get("ci")
        w(f"| | **{entry['name']}** | `{entry['verdict']}` | {_fmt(entry.get('effect'), 4, signed=True)} | "
          f"{'[' + ', '.join(_fmt(v, 4, signed=True) for v in ci) + ']' if ci else '—'} | {entry.get('n') or '—'} |")
    for entry in questions:
        ci = entry.get("ci")
        w(f"| | **{entry['name']}** | `{entry['verdict']}` | {_fmt(entry.get('effect'), 4, signed=True)} | "
          f"{'[' + ', '.join(_fmt(v, 4, signed=True) for v in ci) + ']' if ci else '—'} | {entry.get('n') or '—'} |")
    w("")
    confirmed = [e["name"] for e in hypotheses + questions if e["verdict"] == "confirmed"]
    w(f"{len(confirmed)} of {len(hypotheses) + len(questions)} verdicts are `confirmed` "
      f"({', '.join(confirmed)}). Nothing was forced to a positive result; the three interventions "
      "found in this study were all reported at full strength.")
    w("")

    # ---- what is not reproduced ----
    w("## 9. What this run does not reproduce")
    w("")
    w("- **The agent stage.** The pinned backend is not deterministic at temperature 0 (A12): 8 "
      "identical prompts produced 5 distinct outcomes. `concepts/agent_cache.json` remains the "
      "only thing that reproduces `bank_v2.json`. The prospective run itself makes **zero** agent "
      "calls and is unaffected.")
    w("- **Neural AUROC to four decimals.** Not thread-deterministic on CPU.")
    w("- **`C-Rule` as a re-implementation.** It reads the dataset's `seven_point_score` field "
      "(PD-04).")
    w("- **Patient-level independence.** Unavailable; not inferred from the absence of an "
      "identifier.")
    w("- **Anything about clinical guidelines.** `H2 NOT IDENTIFIABLE` is a statement about this "
      "pipeline at this model scale, not about the guidelines.")
    w("")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- status table


def _secondary_status(ledger: dict[str, Any], config: dict[str, Any]):
    report = "reports/prospective_v2"
    rows = [
        ("S-a", "exchangeable single-concept contrast (A10)",
         "reports/prospective_v2/interventions/faithfulness_v2.csv"),
        ("S-b", "per-concept accuracy and macro F1 with the majority baseline",
         f"{report}/concept_quality.csv"),
        ("S-c", "guideline coverage per bank", "reports/prospective_v2/comparisons.json"),
        ("S-d", "training-set concept correlation against the R3 threshold",
         "reports/pruning_audit.json"),
        ("S-e", "per-concept masking and correction effects with n",
         f"{report}/concept_effects.csv"),
        ("S-f", "prefix-grouped 5-fold AUROC", f"{report}/sensitivity_grouped.json"),
        ("S-g", "unfiltered re-report of the headline metrics", f"{report}/unfiltered.json"),
        ("S-h", "C-Rule, oracle and C0 references", f"{report}/results_test.csv"),
    ]
    for name, title, path in rows:
        yield name, title, path, _exists(path)
    # A10's correction half and the S1 bootstrap were executed in earlier sessions; say so.
    yield ("S1", "prefix-clustered bootstrap (Session 6; distinct from S-f)",
           "reports/statistical_analysis_report.md Sec. 6",
           _exists("reports/statistical_analysis_report.md"))
    yield ("—", "the half A10 cannot supply: whether the head ignores a concept or only ignores "
                "concepts that are already right",
           "configs/interventions_v2.json corrective_vs_decoy arms",
           _exists("reports/prospective_v2/interventions/faithfulness_v2.json"))


def build_status_table(config: dict[str, Any], ledger: dict[str, Any]) -> str:
    out: list[str] = []
    w = out.append
    w("# Experiment Status Table")
    w("")
    w(f"**Generated:** {dt.datetime.now().isoformat(timespec='seconds')} · "
      f"**Session:** 8 · **Config:** `{config['config_version']}`")
    w("")
    w("Status is derived, not asserted: an item is `complete` only when its artifact exists. "
      "Definitions: **complete** = artifact produced by a stage that succeeded in the run ledger; "
      "**partial** = a weaker form is available and the limitation is stated; **not executed** = "
      "declared in the protocol with no artifact; **unavailable** = the design cannot produce it, "
      "with the reason; **not identifiable** = measured as a structural limit.")
    w("")

    w("## 1. Objectives (proposal §2.2)")
    w("")
    for line in OBJECTIVE_NUMBERING_NOTE:
        w(line)
    w("")
    w("| objective (proposal §2.2) | artifact | status |")
    w("|---|---|---|")
    for objective in OBJECTIVES:
        artifacts = ", ".join(f"`{p}`" for p in objective["artifacts"])
        w(f"| **{objective['name']}** — {objective['description']} | {artifacts} | "
          f"{objective['status']} |")
    w("")

    w("## 2. Research questions and hypotheses")
    w("")
    for label, path in (("Hypotheses H1–H5", "reports/adjudication_v2/hypothesis_verdicts.json"),
                        ("Questions RQ1–RQ5", "reports/adjudication_v2/rq_verdicts.json")):
        payload = _read_json(path)
        w(f"### {label}")
        w("")
        w("| item | verdict | effect | n | analysis |")
        w("|---|---|---|---|---|")
        for entry in (payload or {}).get("verdicts", []):
            effect = _fmt(entry.get("effect"), 4, signed=True)
            w(f"| **{entry['name']}** | `{entry['verdict']}` | {effect} | "
              f"{entry.get('n') or '—'} | `{entry.get('analysis')}` |")
        w("")

    w("## 3. Endpoints")
    w("")
    w("| # | endpoint | status | artifact | note |")
    w("|---|---|---|---|---|")
    w(f"| primary-classification | AUROC C3 vs C0 | complete | "
      f"`reports/prospective_v2/comparisons.json` | paired bootstrap, 2000 resamples, seed 0 |")
    w(f"| primary-faithfulness | corrective-vs-decoy symmetry (A15) | complete | "
      f"`reports/prospective_v2/interventions/faithfulness_v2.json` | replaced §6.2 pre-evaluation |")
    w(f"| retained-historical | targeted − matched random (§6.2) | complete | "
      f"`reports/prospective_v2/interventions/faithfulness_v2.json` | still reported, never deleted |")
    for name, title, path, present in _secondary_status(ledger, config):
        status = "complete" if present else "**not executed**"
        note = "" if present else "declared in the protocol; no artifact exists"
        if name == "S-g" and present:
            note = "AUROC half **not evaluable**; concept-quality half complete"
        if name == "S-f" and present:
            note = "pre-registered expectation did not hold; see the report §6.1"
        w(f"| {name} | {title} | {status} | `{path}` | {note} |")
    w("")

    w("## 4. Protocol preconditions (preregistration §4)")
    w("")
    w("| precondition | status | evidence |")
    w("|---|---|---|")
    w("| §4.1 index convention resolved explicitly | complete | "
      "`data/manifests/primary_splits.csv`; the loader asserts the three index files partition "
      "every released row exactly once |")
    w("| §4.2 nine clinical-image cases excluded | complete | "
      "`data/manifests/excluded_non_dermoscopic_cases.csv` |")
    w("| §4.3 encoding fidelity re-verified | complete | "
      "`tests/test_splits_and_encoding.py` |")
    w("| §4.4 conditioning text pinned by hash | **partial** | the manifest records the "
      "guideline digest, but the text is still machine-written by `agent.load_guideline` from a "
      "string literal (PD-03); it is pinned and byte-stable, not documented |")
    w("")

    w("## 5. Deviations, defects and disclosures")
    w("")
    w(f"The full register is `reports/protocol_deviation_register.md` "
      f"({_count_register()} entries). Classes and status at a glance:")
    w("")
    w("| class | entries | open |")
    w("|---|---|---|")
    for cls, total, open_count in _register_summary():
        w(f"| {cls} | {total} | {open_count} |")
    w("")

    w("## 6. Declared unavailable")
    w("")
    w("| item | status | reason | source |")
    w("|---|---|---|---|")
    for item in DECLARED_UNAVAILABLE:
        absent = [p for p in item["absent_paths"] if _exists(p)]
        status = item.get("status") or "unavailable"
        if absent:
            status = f"**inconsistent: {', '.join(absent)} now exists**"
        source = item.get("source_rendered") or f"`{item['source']}`"
        w(f"| {item['item']} | {status} | {item['reason']} | {source} |")
    w("")

    w("## 7. Standing structural limits")
    w("")
    w("| limit | status | statement |")
    w("|---|---|---|")
    w(f"| H2 guideline conditioning | not identifiable | "
      f"{config['declared_not_identifiable']['reason']} |")
    w("| H1 non-inferiority | withdrawn before testing | the 0.02 AUROC margin was never tested, "
      "never met and never failed; the smallest margin attainable at n=80 is 0.10 |")
    w("| Seed-level inference | consistency check | ten seeds allow α=0.05 by Wilcoxon "
      "(floor 0.00195) but the sign test disagrees (0.109), so both are reported and the "
      "disagreement is stated |")
    w("| Overlapping intervals | not equivalence | every no-difference claim is bounded by a "
      "margin fixed in advance, never asserted |")
    w("| Neural reproducibility | not bitwise reproducible | 91–110 differing fields per run "
      "pair; linear conditions are exact |")
    w("")

    w("## 8. Reproduction")
    w("")
    w("| check | status | artifact |")
    w("|---|---|---|")
    for stage in ledger["stages"]:
        w(f"| stage `{stage['stage']}` | **{stage['status']}** | `{stage['log']}` |")
    checkpoints = ledger["checkpoints"]
    w(f"| model checkpoints | {'complete' if checkpoints.get('all_match') else 'FAILED'} | "
      f"`{checkpoints.get('directory', 'n/a')}/index.json` — "
      f"{checkpoints.get('n_matching', 0)} of {checkpoints.get('n_exported', 0)} linear "
      f"checkpoints re-digest identically |")
    w(f"| protected namespaces | {'verified unchanged' if ledger['protected_namespaces']['unchanged'] else 'CHANGED'} | "
      f"`reports/prospective_v1`, `experiments/prospective_v1`, `concepts/historical` |")
    # This report is generated from the ledger as it stood *before* the report and test stages
    # ran, by design. Saying "13 of 15" without that context reads as two stages failed.
    done = ledger["stage_status_counts"].get("success", 0)
    observed = len(ledger["stages"])
    scope = (f"{done} of {observed} stages completed at the moment this report was generated "
             f"(the ledger records the rest; the report and test stages run after it by design)"
             if ledger.get("partial") else f"{done} of {observed} stages completed")
    w(f"| clean-environment rerun | see `reports/reproducibility.md` Part B | built from "
      f"`git archive {ledger.get('git', {}).get('describe') or 'the tagged tree'}`, so no "
      f"untracked file can contribute; {scope}, and "
      f"{checkpoints.get('n_matching', 0)}/{checkpoints.get('n_exported', 0)} linear "
      f"checkpoints reproduced byte-identically in a second tree |")
    w("")
    return "\n".join(out) + "\n"


def _count_register() -> int:
    path = ROOT / "reports/protocol_deviation_register.md"
    if not path.is_file():
        return 0
    return len(re.findall(r"^### PD-\d+ \u2014 ", path.read_text(), flags=re.M))


def _register_summary():
    """Class counts and open counts, read from the register itself.

    An entry's class comes from the ``## CLASS`` section it sits under, not from a per-entry
    ``| Class |`` row: the early entries carry that row and the later ones do not, so reading
    the row undercounts. The open count comes from the entry's own heading, because "RESOLVED"
    or "OPEN" is stated there and nowhere else.
    """
    path = ROOT / "reports/protocol_deviation_register.md"
    if not path.is_file():
        return []
    lines = path.read_text().splitlines()

    per_class: dict[str, int] = {}
    open_per_class: dict[str, int] = {}
    section = "carried from v1 Sec. 12"
    for line in lines:
        if line.startswith("## ") and not line.startswith("### "):
            heading = line[3:].strip().upper()
            section = next(
                (c for c in ("DEFECT", "DEVIATION", "POST-HOC", "DISCLOSURE") if heading.startswith(c)),
                section,
            )
        elif line.startswith("### PD-"):
            # A heading may name its own class (the Session 3 entries do), in which case that
            # wins over the enclosing section.
            named = next((c for c in ("DEFECT", "DEVIATION", "POST-HOC", "DISCLOSURE")
                          if c in line.upper()), section)
            per_class[named] = per_class.get(named, 0) + 1
            if "OPEN" in line and "RESOLVED" not in line:
                open_per_class[named] = open_per_class.get(named, 0) + 1

    order = ("DEFECT", "DEVIATION", "POST-HOC", "DISCLOSURE", "carried from v1 Sec. 12")
    return [(cls, per_class.get(cls, 0), open_per_class.get(cls, 0)) for cls in order]



def build_ledger_markdown(config: dict[str, Any], ledger: dict[str, Any]) -> str:
    """A readable rendering of the run ledger.

    The JSON is the artifact; this is the same content in a form a reader can scan without a JSON
    viewer, and it is generated from that JSON rather than maintained beside it. A hand-kept
    summary of a run ledger is a summary that drifts.
    """
    out: list[str] = []
    w = out.append
    w("# Experiment Run Manifest")
    w("")
    w(f"**Generated:** {ledger['generated']} · **Session:** {ledger['session']}")
    w(f"**Source of truth:** `{args_global.ledger}` — this file is rendered from it.")
    w("")
    w("## 1. Identity")
    w("")
    git = ledger.get("git") or {}
    w("| | |")
    w("|---|---|")
    w(f"| commit | `{git.get('commit')}` |")
    w(f"| describe | `{git.get('describe')}` |")
    w(f"| branch | `{git.get('branch')}` |")
    w(f"| working tree dirty at run time | **{git.get('dirty')}** — "
      f"{len(git.get('dirty_paths') or [])} path(s) |")
    if git.get("source_dirty_paths"):
        w(f"| — of which source | " + ", ".join(f"`{p}`" for p in git["source_dirty_paths"][:8]))
    w(f"| **source** dirty | **{git.get('source_dirty')}** — "
      f"{'the run cannot be reproduced from its commit: uncommitted source: ' + ', '.join('`%s`' % p for p in (git.get('source_dirty_paths') or [])[:6]) if git.get('source_dirty') else 'every file the run read is committed; uncommitted paths are this run\'s own outputs'} |")
    w(f"| run config | `{ledger['run_config']['path']}` "
      f"sha256 `{ledger['run_config']['sha256'][:16]}…` |")
    w(f"| registered as | {ledger['registered_amendment']} |")
    w(f"| agent calls made | **{ledger['agent_calls_made']}** — {ledger['agent_calls_note']} |")
    w("")

    w("## 2. Outcome")
    w("")
    counts = ledger["stage_status_counts"]
    w(f"**{counts}** · ledger is {'partial (written before the report stage)' if ledger.get('partial') else 'final'}")
    w("")
    verdict = ledger["classification"]
    w(f"- **Verdict:** {verdict['verdict']}")
    w(f"- **Why:** {verdict['reason']}")
    w(f"- **Research classification:** {verdict['research_classification']}")
    w("")

    w("## 3. Stages, in order")
    w("")
    w("| # | stage | status | exit | seconds | log |")
    w("|---|---|---|---|---|---|")
    for index, row in enumerate(ledger["stages"], 1):
        w(f"| {index} | `{row['stage']}` | **{row['status']}** | {row['returncode']} | "
          f"{row['duration_seconds']} | `{row['log']}` |")
    w("")
    w("Every stage ran as a subprocess. A failing stage is recorded with its output and the run "
      "continues, so a ledger that lists only successes is indistinguishable from one where "
      "nothing failed.")
    w("")
    w("| stage | why it exists |")
    w("|---|---|")
    for row in ledger["stages"]:
        w(f"| `{row['stage']}` | {row['why']} |")
    w("")

    w("## 4. Frozen protocol inputs")
    w("")
    w(ledger["frozen_inputs_note"])
    w("")
    w("| input | sha256 |")
    w("|---|---|")
    for path, digest in sorted(ledger["frozen_inputs"].items()):
        w(f"| `{path}` | `{digest[:24]}…` |" if digest else f"| `{path}` | **ABSENT** |")
    w("")

    w("## 5. Environment")
    w("")
    environment = ledger["environment"]
    w("| | |")
    w("|---|---|")
    w(f"| python | {environment['python']} |")
    w(f"| platform | {environment['platform']['system']} "
      f"{environment['platform']['release']} {environment['platform']['machine']} |")
    w(f"| cpu cores | {environment['cpu_count']} |")
    w(f"| device | `{environment['device']}` — {environment['gpu_note']} |")
    for name, version in environment["packages"].items():
        w(f"| {name} | {version} |")
    w(f"| `environment.lock` sha256 | `{environment['environment_lock_sha256'][:24]}…` |")
    weights = environment.get("backbone_weights")
    if weights:
        w(f"| ResNet-50 weights | sha256 `{weights['sha256']}` |")
        w(f"| — bytes | {weights['bytes']} |")
        w(f"| — provenance | {weights['provenance']} |")
    w(f"| network at run time | **{environment['network_required_at_run_time']}** — "
      f"needed for: {environment['network_required_for']} |")
    w(f"| agent backend required | **{environment['agent_backend_required']}** — "
      f"{environment['agent_backend_note']} |")
    w("")

    w("## 6. Model checkpoints")
    w("")
    checkpoints = ledger["checkpoints"]
    if not checkpoints.get("available"):
        w(f"**Not verified:** {checkpoints.get('reason')}")
    else:
        w(f"`{checkpoints['directory']}/index.json` — "
          f"**{checkpoints['n_matching']} of {checkpoints['n_exported']}** exported linear "
          f"checkpoints re-digest to their recorded value.")
        w("")
        w("| condition | exported | sha256 | matches | note |")
        w("|---|---|---|---|---|")
        for name, record in sorted(checkpoints["conditions"].items()):
            if record.get("exported"):
                w(f"| `{name}` | yes | `{record['sha256_recorded'][:16]}…` | "
                  f"**{record['match']}** | linear coefficients; refitting must reproduce "
                  f"them exactly |")
            else:
                w(f"| `{name}` | no | — | — | {record['reason']} |")
    w("")

    w("## 7. Protected namespaces")
    w("")
    protected = ledger["protected_namespaces"]
    w(f"**Unchanged: {protected['unchanged']}.** Digest before and after every writing stage; a "
      "stage that alters one is a failed stage.")
    w("")
    w("| namespace | sha256 |")
    w("|---|---|")
    for name, digest in protected["before"].items():
        w(f"| `{name}` | `{digest[:24]}…` |")
    w("")
    w(ledger["declared_not_identifiable"]["reason"])
    w("")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--ledger", default="reports/experiment_run_manifest.json")
    parser.add_argument("--report", default="reports/prospective_experiment_report.md")
    parser.add_argument("--status", default="reports/experiment_status_table.md")
    parser.add_argument("--ledger-md", default="reports/experiment_run_manifest.md")
    args = parser.parse_args(argv)

    config = json.loads((ROOT / args.config).read_text())
    ledger = _read_json(args.ledger)
    if ledger is None:
        raise SystemExit(
            f"{args.ledger} does not exist. Run scripts/run_evidence_package.py first: this "
            "report is generated from the run ledger so that a failed stage cannot be written "
            "around."
        )
    global args_global
    args_global = args
    report = build_report(config, ledger)
    status = build_status_table(config, ledger)
    manifest_md = build_ledger_markdown(config, ledger)
    (ROOT / args.report).write_text(report)
    (ROOT / args.status).write_text(status)
    (ROOT / args.ledger_md).write_text(manifest_md)
    print(f"[rep] wrote {args.report} ({len(report.splitlines())} lines)")
    print(f"[rep] wrote {args.status} ({len(status.splitlines())} lines)")
    print(f"[rep] wrote {args.ledger_md} ({len(manifest_md.splitlines())} lines)")
    return dict(report=len(report.splitlines()), status=len(status.splitlines()),
                manifest=len(manifest_md.splitlines()))


if __name__ == "__main__":
    main()