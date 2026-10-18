#!/usr/bin/env python3
"""Session 20 — gate assessment: read-only re-derivation of the blocker report.

Recomputes every load-bearing fact behind ``reports/session20_gate_assessment.md`` from the
frozen artifacts already on disk: the guideline-source findings (S0-3), the structural
endpoint findings (S0-5), the historical edit-log and sensitivity figures (S0-6), the
reproducibility precondition (P0-1/P0-2), and the no-execution invariants of this session.

It reads files, writes nothing, and exits non-zero if any check fails.

    .venv/bin/python scripts/session20_gate_verify.py
"""

from __future__ import annotations

import hashlib
import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, ok: object, detail: str = "") -> bool:
    passed = bool(ok)
    CHECKS.append((name, passed, detail))
    return passed


def close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(float(a) - float(b)) <= tol


def load_json(rel: str):
    with open(ROOT / rel) as fh:
        return json.load(fh)


def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")


def sha256(rel: str) -> str:
    h = hashlib.sha256()
    with open(ROOT / rel, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def md5(rel: str) -> str:
    h = hashlib.md5()
    with open(ROOT / rel, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


ANNOTATED_CONCEPTS = {
    "pigment_network",
    "streaks",
    "pigmentation",
    "regression_structures",
    "dots_and_globules",
    "blue_whitish_veil",
    "vascular_structures",
}

GUIDELINE_SHA256 = "4690ba6564bdc4c7f101d05cb3cf459b1dba7c0dc681152fc47628760e4945d8"
GUIDELINE_MD5 = "c4a9c272a1506aa5f5ab84dae4a280a6"

# ---------------------------------------------------------------------------
# A. Guideline source (S0-3): it is a machine-written summary, not an extract
# ---------------------------------------------------------------------------
sys.path.insert(0, str(ROOT / "src"))
from concept_cbm import agent as agentmod  # noqa: E402

guideline_rel = "configs/guidelines/derm7pt_seven_point.md"
disk = (ROOT / guideline_rel).read_bytes()
literal_bytes = (agentmod.GUIDELINE_TEXT.strip() + "\n").encode()
check("A1 guideline file is byte-identical to the agent.py string literal", disk == literal_bytes)
check(
    "A2 guideline digests match the audited values",
    sha256(guideline_rel) == GUIDELINE_SHA256 and md5(guideline_rel) == GUIDELINE_MD5,
    f"{sha256(guideline_rel)} / {md5(guideline_rel)}",
)
check(
    "A3 guideline is a 16-line names-only summary with the stale marker in the text",
    len(disk.decode().strip().splitlines()) == 16
    and "CITATION UNVERIFIED" in agentmod.GUIDELINE_TEXT
    and agentmod.CITATION_STATE["is_summary"] is True
    and agentmod.CITATION_STATE["contains_criterion_definitions"] is False
    and agentmod.CITATION_STATE["marker_in_conditioning_text"] is True,
)
load_src = inspect.getsource(agentmod.load_guideline)
check(
    "A4 load_guideline writes the file on every call (build artifact, not source of truth)",
    ("write" + "_text(") in load_src and "def load_guideline" in load_src,
)
pd = read_text("reports/protocol_deviation_register.md")
check(
    "A5 PD-03 is recorded open: guideline conditioning variable is a code artifact",
    "PD-03 — The guideline conditioning variable is a code artifact, not a clinical document · **OPEN"
    in " ".join(pd.split()),
)
gpa = read_text("reports/guideline_provenance_audit.md")
check(
    "A6 G-3/G-4 remediation is declared blocking and unimplemented",
    "**yes for any external claim about the independent variable**" in gpa
    and "**yes, same reason**" in gpa
    and "G-3/G-4 are the only items" in gpa,
)
prereg_v2 = read_text("configs/preregistration_v2.md")
check(
    "A7 preregistration v2 9.1 forbids presenting the summary as the complete guideline",
    "It must never be presented as the complete clinical guideline." in prereg_v2,
)

# ---------------------------------------------------------------------------
# B. Primary endpoint (S0-5): structural non-identifiability
# ---------------------------------------------------------------------------
diag = load_json("reports/encoder_diagnostic.json")
space = diag["A_concept_space"]
ceiling = space["ceiling_on_bank_selection"]
check("B1 all 127 non-empty subsets enumerated (2^7 - 1)", space["n_subsets_evaluated"] == 127)
check(
    "B2 best subset gain +0.033562 below resolvable margin 0.079845 (ceiling_below_resolution)",
    close(ceiling["best_subset_minus_shipped_pruned_bank"], 0.033562)
    and close(ceiling["resolvable_margin_at_this_test_size"], 0.079845)
    and ceiling["ceiling_below_resolution"] is True,
)
pipeline_src = read_text("src/concept_cbm/pipeline.py")
conditions_src = read_text("src/concept_cbm/conditions.py")
check(
    "B3 the evaluation pipeline consumes no definition text or revisions",
    "revisions" not in pipeline_src and "definition" not in pipeline_src,
)
check(
    "B4 revisions exist as logged records in the edit procedure (before/after enforced)",
    "edited.revisions.get(cid, record.definition)" in conditions_src
    and "no_op_revisions" in conditions_src,
)
banks_v2 = load_json("concepts/versions/bank_v2.json")
bank_values = list(banks_v2["banks"].values())
id_only = all(
    isinstance(bank, list) and all(isinstance(cid, str) and cid in ANNOTATED_CONCEPTS for cid in bank)
    for bank in bank_values
)
check("B5 committed banks are ID-only lists over the seven annotated concepts", id_only)

# ---------------------------------------------------------------------------
# C. Historical edit log and sensitivity (S0-6, the measured null)
# ---------------------------------------------------------------------------
edit_rows = [json.loads(line) for line in read_text("concepts/edits_v2.jsonl").splitlines() if line.strip()]
check("C1 edit log has 737 decision rows", len(edit_rows) == 737, str(len(edit_rows)))
actions_by_condition = {
    "C1": {"accept": 7},
    "C2": {"propose": 3, "accept": 3, "prune": 3, "reject": 66},
    "C3": {"accept": 120, "revise": 16, "prune": 39, "reject": 2},
    "C4": {"accept": 120, "revise": 16, "reject": 2},
    "X1": {"accept": 114, "revise": 20, "prune": 37, "reject": 3},
    "X2": {"propose": 63, "accept": 63, "prune": 36, "reject": 4},
}
observed: dict[str, dict[str, int]] = {}
for row in edit_rows:
    observed.setdefault(row["condition"], {}).setdefault(row["action"], 0)
    observed[row["condition"]][row["action"]] += 1
check("C2 per-condition action tallies match the audit table", observed == actions_by_condition, str(observed))

gen = load_json("reports/bank_generation_v2.json")
audit = gen["provenance_audit"]
check(
    "C3 draw provenance audit passed (53 calls / 737 decisions / 6 banks)",
    audit["passed"] is True and audit["n_calls"] == 53 and audit["n_decisions"] == 737 and audit["n_banks"] == 6,
)
c2_counts = [len(dr["unpruned_bank"]) for dr in gen["conditions"]["C2"]["draws"]]
x2_counts = [len(dr["unpruned_bank"]) for dr in gen["conditions"]["X2"]["draws"]]
check(
    "C4 all ten C2 and X2 draws completed ok",
    all(dr["status"] == "ok" for dr in gen["conditions"]["C2"]["draws"] + gen["conditions"]["X2"]["draws"]),
)
check(
    "C5 C2 0.30 vs X2 6.30 concepts per draw, +6.0 in 10 of 10 draws",
    close(sum(c2_counts) / len(c2_counts), 0.30)
    and close(sum(x2_counts) / len(x2_counts), 6.30)
    and all(x > c for x, c in zip(x2_counts, c2_counts)),
)
check("C6 exact Wilcoxon floor for 10 one-sided draws is 0.001953125", close(2 * 0.5**10, 0.001953125))

sens = load_json("reports/agent_sensitivity.json")
findings = sens["findings"]
check(
    "C7 sensitivity: P(real==none)=0.0, distractor=0.4, permuted=0.1, criteria_only=0.3",
    close(findings["p_real_same_as_none"], 0.0)
    and close(findings["p_real_same_as_distractor"], 0.4)
    and close(findings["p_real_same_as_permuted"], 0.1)
    and close(findings["p_real_same_as_criteria_only"], 0.3),
)
check(
    "C8 sensitivity: unstable against themselves; distinct selections by variant 3/5/4/4/4",
    findings["variants_unstable_against_themselves"] is True
    and findings["distinct_selections_by_variant"]
    == {"real": 3, "none": 5, "permuted": 4, "distractor": 4, "criteria_only": 4},
)
check(
    "C9 sensitivity: 10 draws, 10 valid, 0.0 schema-failure rate per variant",
    all(
        sens["variants"][name]["n_draws"] == 10
        and sens["variants"][name]["n_valid"] == 10
        and close(sens["variants"][name]["schema_failure_rate"], 0.0)
        for name in ("real", "none", "permuted", "distractor", "criteria_only")
    ),
)
check(
    "C10 sensitivity conclusion and H2 status pinned",
    findings["conclusion"].startswith("RESPONDS TO SOME GUIDELINE, NOT TO ITS CONTENT")
    and findings["h2_status"].startswith("NOT IDENTIFIABLE")
    and sens["deterministic"] is False,
)
sens_md = " ".join(read_text("reports/agent_sensitivity.md").split())
check(
    "C11 sensitivity report states eight identical prompts produced five distinct outcomes",
    "Eight identical propose prompts produced five distinct outcomes" in sens_md,
)
nondet_blocks = {name: gen["conditions"][name]["nondeterminism"] for name in ("C1", "C2", "C3", "C4", "X1", "X2")}
check(
    "C12 no committed condition meets the determinism bar (all six permitted=false)",
    all(block["determinism_claim_permitted"] is False for block in nondet_blocks.values()),
)
check(
    "C13 nondeterminism repeat structure: C1 x1; C2/C3/C4/X1/X2 x10 with 3/3/3/2/4 distinct",
    nondet_blocks["C1"]["n_repeats"] == 1
    and nondet_blocks["C1"]["n_distinct_outcomes"] == 1
    and [nondet_blocks[name]["n_repeats"] for name in ("C2", "C3", "C4", "X1", "X2")] == [10] * 5
    and [nondet_blocks[name]["n_distinct_outcomes"] for name in ("C2", "C3", "C4", "X1", "X2")] == [3, 3, 3, 2, 4],
)
check(
    "C14 determinism threshold text present (>= 8 independent repeats)",
    ">= 8 independent repeats" in nondet_blocks["C2"]["claim_threshold"],
)

# ---------------------------------------------------------------------------
# D. Banks and variants (what conditioning even produced historically)
# ---------------------------------------------------------------------------
banks = banks_v2["banks"]
check(
    "D1 C1 = all seven annotated; C2 = empty; C3 = the three-concept bank",
    set(banks["C1"]) == ANNOTATED_CONCEPTS
    and banks["C2"] == []
    and banks["C3"] == ["pigment_network", "dots_and_globules", "blue_whitish_veil"],
)
check("D2 X1 bank is exactly the C3 bank (the historical null)", banks["X1"] == banks["C3"])
check(
    "D3 X2 is the C3 set reordered",
    set(banks["X2"]) == set(banks["C3"]) and banks["X2"] != banks["C3"],
)
unpruned = banks_v2["unpruned_banks"]
check(
    "D4 unpruned: C1/C3/C4/X1/X2 are all seven; C2 is one concept; schema is bank_set/v2",
    all(len(unpruned[name]) == 7 for name in ("C1", "C3", "C4", "X1", "X2"))
    and len(unpruned["C2"]) == 1
    and banks_v2["schema"] == "bank_set/v2",
)

# ---------------------------------------------------------------------------
# E. Reproducibility preconditions (P0-1, P0-2)
# ---------------------------------------------------------------------------
repro = read_text("reports/reproducibility.md")
check(
    "E1 pinned model schema-valid 3/3; ornith 0/3 and timed out every attempt",
    "returned schema-valid partitions 3/3" in repro
    and "returned 0/3 and timed out on every attempt" in repro,
)
check(
    "E2 recovery baseline records ornith 0/3 schema-valid",
    "0/3 schema-valid" in read_text("reports/research_recovery_baseline.md"),
)
check(
    "E3 prereg v2 9.3 four lift conditions present",
    "8/8 identical outputs on repeated" in prereg_v2
    and "K ≥ 10 draws per variant" in prereg_v2
    and "P(real == none)" in prereg_v2
    and "within-variant entropy" in prereg_v2
    and "Separation exceeding within-variant spread" in prereg_v2,
)
check(
    "E4 prereg v2 9.2 binding H2 label present",
    "`H2` is NOT IDENTIFIABLE (PD-05) — binding label" in prereg_v2,
)

# ---------------------------------------------------------------------------
# F. Session-20 no-execution invariants and md/json consistency
# ---------------------------------------------------------------------------
s20_dir = ROOT / "experiments" / "session20_agent_editing"
listing = sorted(p.name for p in s20_dir.iterdir()) if s20_dir.is_dir() else []
check(
    "F1 no run artifacts: session20 experiment directory holds only the preregistration draft",
    listing == ["preregistration.md"],
    str(listing),
)
prereg = read_text("experiments/session20_agent_editing/preregistration.md")
check(
    "F2 preregistration draft carries its status banner and all 14 numbered sections",
    "DRAFT — NOT EXECUTED" in prereg
    and "Stage-0 gate failed on 2 of 7 items" in prereg
    and all(f"\n## {i}." in prereg for i in range(1, 15)),
)
gate = load_json("reports/session20_gate_assessment.json")
statuses = [item["status"] for item in gate["stage0_items"]]
tally = gate["stage0_tally"]
check(
    "F3 gate json statuses and tally are consistent",
    gate["schema"] == "session20_gate_assessment/v1"
    and [item["id"] for item in gate["stage0_items"]] == [f"S0-{i}" for i in range(1, 8)]
    and statuses.count("established") == tally["established"] == 4
    and statuses.count("established_with_limit") == tally["established_with_limit"] == 1
    and statuses.count("not_established") == tally["not_established"] == 2,
)
execution = gate["execution"]
check(
    "F4 execution counters are zero (no calls, no edits, no harvest, no test reads)",
    execution["agent_calls_made"] == 0
    and execution["agent_edits_generated"] == 0
    and execution["harvest_started"] is False
    and execution["test_reads"] == 0
    and execution["files_modified"] == 0
    and execution["git_mutations"] == 0,
)
gate_md = read_text("reports/session20_gate_assessment.md")
md_consistent = all(item["id"] in gate_md and item["status"] in gate_md for item in gate["stage0_items"])
md_consistent = md_consistent and all(
    pre["id"] in gate_md and pre["status"] in gate_md for pre in gate["preconditions"]
)
check("F5 blocker report mirrors every gate status of the machine-readable assessment", md_consistent)
check(
    "F6 blocker report verdict is blocked and names both failing items",
    "BLOCKED" in gate_md and "S0-3" in gate_md and "S0-5" in gate_md,
)

# ---------------------------------------------------------------------------
# G. Session-20 ledger integrity
# ---------------------------------------------------------------------------
ledger_rel = "reports/session20_hash_ledger.json"
ledger_names = (
    "G1 ledger schema, head, and branch pinned",
    "G2 evidence input digests recompute on disk",
    "G3 artifact hashes recompute on disk",
    "G4 bookkeeping files are exactly ledger / execution report / summary and carry no self-hash",
    "G5 living documents still match the as-found hashes",
    "G6 ledger verification block records a check count and test evidence",
)
if not (ROOT / ledger_rel).exists():
    for name in ledger_names:
        check(name, False, "ledger missing")
else:
    ledger = load_json(ledger_rel)
    check(
        ledger_names[0],
        ledger["schema"] == "session20_hash_ledger/v1"
        and ledger["git_head"] == "21d444e53e61efef712be9ecb38cc0cb3335c008"
        and ledger["branch"] == "main"
        and "Additions only" in ledger["policy"],
    )
    inputs_ok = all(
        sha256(item["path"]) == item["expected"] and item["match"] is True for item in ledger["evidence_inputs"]
    )
    check(ledger_names[1], inputs_ok, f"{len(ledger['evidence_inputs'])} inputs")
    artifacts_ok = all(sha256(item["path"]) == item["sha256"] for item in ledger["artifacts"])
    check(ledger_names[2], artifacts_ok, f"{len(ledger['artifacts'])} artifacts")
    bookkeeping = ledger["bookkeeping_files_not_self_hashed"]
    check(
        ledger_names[3],
        [item["path"] for item in bookkeeping]
        == ["reports/session20_hash_ledger.json", "reports/session20_execution_report.md", "summary20.md"]
        and all("sha256" not in item for item in bookkeeping),
    )
    living_ok = all(
        (ROOT / item["path"]).exists() and sha256(item["path"]) == item["sha256"]
        for item in ledger["living_documents_as_found"]
    )
    check(ledger_names[4], living_ok, f"{len(ledger['living_documents_as_found'])} living documents")
    verification = ledger["verification"]
    check(
        ledger_names[5],
        bool(re.fullmatch(r"\d+/\d+", verification["verifier_checks_passed"]))
        and {"session20_module", "full_suite"} <= set(verification["test_suites"]),
    )

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
passed = sum(1 for _, ok, _ in CHECKS if ok)
total_checks = len(CHECKS)
print(f"session20_gate_verify: {passed}/{total_checks} checks passed")
for name, ok, detail in CHECKS:
    if not ok:
        print(f"  FAIL {name}" + (f" [{detail}]" if detail else ""))
sys.exit(0 if passed == total_checks else 1)
