#!/usr/bin/env python3
"""Read-only verifier for the Session 22 final robustness and reproducibility audit.

Every check re-derives its claim from files already in the tree. Nothing is written and no
model is fitted; the heavy re-derivations (refits, the isolated 15-stage rerun, the S-f
instrumented rerun) live in the session log and their outputs are cited by hash in
``reports/session22_hash_ledger.json``.

Exit code 0: every check passed. Exit code 1: at least one check failed (details on stdout).

Run from the repository root::

    .venv/bin/python scripts/session22_audit_verify.py
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FINDINGS: list[dict[str, object]] = []


def _record(name: str, passed: bool, detail: str) -> None:
    FINDINGS.append({"check": name, "passed": bool(passed), "detail": detail})


#: Registered in-place edits to living documents. A pin whose file changed is still a failure unless
#: the new digest is listed here with the digest it replaced and the record that authorises it. This
#: keeps the check's purpose (detect *silent* drift) while allowing deliberate, registered revisions.
AUTHORISED_REVISIONS = {
    "README.md": [
        {
            "from": "a97a2dcf66ecf606d72bea3eb585b9dcab22ee189da41864fccb30c1dd97d05a",
            "to": "81241f38afcd0e41990569764a2a44285f031f2a80f866e2fafa7c64ecf272ac",
            "reason": ("revision 2.0: headline table, short answer, repository map, quick-start "
                       "targets and citation updated to the powered re-evaluation"),
            "registered_in": "reports/session24_corrections.json",
        },
        {
            "from": "81241f38afcd0e41990569764a2a44285f031f2a80f866e2fafa7c64ecf272ac",
            "to": "eb532486c6bcfbca7ea2fde1b0de30b15dd638538e6a2a044b020d82d9cafc64",
            "reason": ("revision 2.1: encoding bound, corrected inconsistency figure, findings table, "
                       "correction count and session-27 report added; registered as S27-C6"),
            "registered_in": "reports/session24_corrections.json",
        },
        {
            "from": "eb532486c6bcfbca7ea2fde1b0de30b15dd638538e6a2a044b020d82d9cafc64",
            "to": "c7f36360362952ed3b9371cf1963585a0088cf18ff4bfe1e9137e89f114fa5dc",
            "reason": ("revision 2.2: architecture-control rows, external-cohort rows, correction "
                       "count and session-28/29 report directories added; registered as S29-C4"),
            "registered_in": "reports/session24_corrections.json",
        },
    ],
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_json(rel: str):
    return json.loads((ROOT / rel).read_text())


ENTRY_HASHES = {
    "reports/final_research_verdict.md":
        "35049392653df54dedf1ebcb111f58da8da060d9a14ef2a61a8d94ded3d33c55",
    "reports/experiment_status_table.md":
        "fcea126f103ccb18e66db02a98a7bb548e123a57261e6cdb83b422978fcc3b78",
    "environment.lock":
        "1017473f771127cd99624a0a5a8283a69beb1634f0efce98ede17595aa315f21",
    "README.md":
        "a97a2dcf66ecf606d72bea3eb585b9dcab22ee189da41864fccb30c1dd97d05a",
    "reports/session20_gate_assessment.json":
        "90c940f02ec167bbe320b267dd6e0c82da07083fc2460d5e1be3093148c4f5a3",
    "reports/session21_faithfulness_results.json":
        "604848682b8b0cdedfd97acd5a15a0eecfa563626db5b80b019480cffa9b1b7c",
}


def _registered_successor(rel: str, current: str) -> dict | None:
    """Return the registered revision record if ``current`` is an authorised successor digest."""
    for record in AUTHORISED_REVISIONS.get(rel, []):
        if record["to"] == current:
            return record
    return None


def check_entry_hashes() -> None:
    bad, revised = [], []
    for rel, want in ENTRY_HASHES.items():
        current = _sha256(ROOT / rel)
        if current == want:
            continue
        record = _registered_successor(rel, current)
        if record is None:
            bad.append(rel)
        else:
            revised.append({"file": rel, "from": record["from"], "to": current,
                            "registered_in": record["registered_in"]})
    _record(
        "entry_hashes",
        not bad,
        "all 6 pinned entry-state files unchanged"
        if not bad and not revised
        else (f"changed since session-22 entry state: {bad}" if bad
              else f"registered revisions applied: {revised}"),
    )


def check_environment_lock() -> None:
    lines = [
        line
        for line in (ROOT / "environment.lock").read_text().splitlines()
        if line.strip() and not line.strip().startswith("#") and "==" in line
    ]
    _record(
        "environment_lock_pins",
        len(lines) == 134,
        f"{len(lines)} pinned distributions (expected 134)",
    )


def check_endpoints() -> None:
    comps = _load_json("reports/prospective_v2/comparisons.json")["comparisons"]
    h1 = comps["H1 C3 vs C0 (classification, descriptive)"]
    h4 = comps["H4 C3 vs C4 (pruning)"]
    c1 = comps["C3 vs C1 (agent-edited vs fixed bank)"]
    ok = (
        (h1["mean_diff"], h1["ci_low"], h1["ci_high"], h1["p_value"]) == (-0.0477, -0.119, 0.0107, 0.126)
        and (h4["mean_diff"], h4["ci_low"], h4["ci_high"], h4["p_value"]) == (-0.0034, -0.0489, 0.0377, 0.895)
        and c1["mean_diff"] == h4["mean_diff"]
        and h1["n_resamples"] == 2000
    )
    _record(
        "recorded_endpoints_H1_H4",
        ok,
        f"H1 {h1['mean_diff']} [{h1['ci_low']},{h1['ci_high']}] p={h1['p_value']}; "
        f"H4 {h4['mean_diff']} [{h4['ci_low']},{h4['ci_high']}] p={h4['p_value']}",
    )


def check_verdicts() -> None:
    rows = list(csv.DictReader(open(ROOT / "reports/adjudication_v2/verdicts.csv")))
    h3 = [r for r in rows if r["name"] == "H3"]
    h4 = [r for r in rows if r["name"] == "H4"]
    h2 = [r for r in rows if r["name"] == "H2"]
    ok = (
        len(h3) == 1 and h3[0]["verdict"] == "confirmed"
        and float(h3[0]["effect"]) == 0.2816 and float(h3[0]["ci_low"]) == 0.1622
        and len(h4) == 1 and h4[0]["verdict"] == "confirmed"
        and float(h4[0]["effect"]) == -0.0034
        and len(h2) == 1 and h2[0]["verdict"] == "not_identifiable"
    )
    _record(
        "verdicts_H2_H3_H4",
        ok,
        "H3 confirmed 0.2816 [0.1622,0.4042]; H4 confirmed -0.0034; H2 not_identifiable",
    )


def check_e3_freeze() -> None:
    e3 = _load_json("reports/session17_e3_results.json")["primary"]
    freeze = _load_json("experiments/session17_e3/validation_freeze.json")
    ledger = _load_json("experiments/session17_e3/hash_ledger.json")
    boot = e3["bootstrap"]
    order = ledger.get("decision_order", {})
    ok = (
        e3["c1_accuracy"] == 0.7791666666666667
        and e3["c2_accuracy"] == 0.675
        and abs(e3["observed_diff"] - 0.10416666666666663) < 1e-15
        and boot["ci_low"] == 0.05416666666666667
        and boot["ci_high"] == 0.1625
        and boot["seed"] == 0 and boot["n_resamples"] == 2000
        and freeze["test_read"] is False
        and order.get("test_read_count") == 1
        and order.get("test_predictions_produced_after_freeze") is True
    )
    _record(
        "e3_freeze_ordering",
        ok,
        "E3 0.7791667 vs 0.6750, diff 0.1041667 CI [0.054167,0.1625]; freeze before single test read",
    )


def check_checkpoint_identities() -> None:
    cp = ROOT / "experiments/prospective_v2/checkpoints"
    c1 = _sha256(cp / "C1.npz")
    c3 = _sha256(cp / "C3.npz")
    ok = c1 == _sha256(cp / "C4.npz") and c3 == _sha256(cp / "X1.npz") and c1 != c3
    _record(
        "checkpoint_identities",
        ok,
        "C1==C4 and C3==X1 byte-identical (independently re-hashed)",
    )


def check_redundancy_defect_condition() -> None:
    b3 = _load_json("reports/adjudication_v2/h2_analysis.json")
    rows = None
    for key in ("B3_coverage_redundancy", "coverage_redundancy", "B3"):
        if key in b3:
            rows = b3[key]["rows"] if isinstance(b3[key], dict) else b3[key]
            break
    if rows is None:
        _record("redundancy_defect_condition", False, "B3 block not found in h2_analysis.json")
        return
    by_bank = {r["bank"]: r["mean_abs_redundancy"] for r in rows}
    c2u, c3, c1 = by_bank["C2_unpruned"], by_bank["C3"], by_bank["C1"]
    ok = (c2u, c3, c1) == (0.0334, 0.1338, 0.1095) and c3 > c1
    _record(
        "redundancy_defect_condition",
        ok,
        f"C2u {c2u} < C1 {c1} < C3 {c3}: the recorded values violate the generated "
        "'both below the full bank' clause (audit finding R1)",
    )


def check_sf_selfcontradiction() -> None:
    s = _load_json("reports/prospective_v2/sensitivity_grouped.json")
    pooled = s["pooled_out_of_fold_auroc"]
    comp = s["comparison"]
    ok = (
        pooled["C3"] > pooled["C0"]
        and comp["mean_diff"] < 0
        and comp["mean_diff"] == -0.0304
        and comp["ci_low"] == -0.065
        and comp["ci_high"] == 0.0043
    )
    _record(
        "sf_selfcontradiction",
        ok,
        f"pooled C3 {pooled['C3']} > C0 {pooled['C0']} while paired mean_diff "
        f"{comp['mean_diff']}: fold-order/pool-order misalignment signature (finding R6)",
    )


def check_s20_blocked() -> None:
    g = _load_json("reports/session20_gate_assessment.json")
    ex = g["execution"]
    ok = (
        g["verdict"] == "blocked"
        and ex["agent_calls_made"] == 0
        and ex["agent_edits_generated"] == 0
        and ex["test_reads"] == 0
        and ex["files_modified"] == 0
        and ex["git_mutations"] == 0
    )
    _record("s20_gate_blocked", ok, "blocked; all execution counters zero")


def check_s21_counters() -> None:
    r = _load_json("reports/session21_faithfulness_results.json")
    ac = r["access_counters"]
    ok = (
        ac["test_label_reads"] == 0
        and ac["test_concept_reads"] == 0
        and ac["test_feature_reads"] == 1
        and r["gate"]["reproduction"]["passed"] is True
        and r["gate"]["reproduction"]["max_abs_logit"] < 1e-12
    )
    _record(
        "s21_counters",
        ok,
        "gate passed; zero label/concept reads on test; one feature read",
    )


def check_provenance_git_heads() -> None:
    bad = []
    for session in (13, 14, 15, 16, 17):
        data = _load_json(f"reports/session{session}_" +
                          {"13": "oracle_bottleneck_results",
                           "14": "concept_head_regularization_results",
                           "15": "oracle_gap_results",
                           "16": "concept_sufficiency_results",
                           "17": "e3_results"}[str(session)] + ".json")
        head = data.get("audit", {}).get("git_head")
        if head != "21d444e53e61efef712be9ecb38cc0cb3335c008":
            bad.append(f"session{session}: {head}")
    m = _load_json("reports/experiment_run_manifest.json")
    if m["git"]["commit"] != "bca0ca3b218e8d26e29c6be6e9b4df285e269178" or not m["git"]["dirty"]:
        bad.append(f"run manifest git: {m['git']['commit']} dirty={m['git']['dirty']}")
    _record("provenance_git_heads", not bad, "S13-S17 at 21d444e; S8 run manifest at bca0ca3 (dirty)" if not bad else str(bad))


def check_agent_logs() -> None:
    calls = len((ROOT / "concepts/provenance/calls_v2.jsonl").read_text().splitlines())
    edits = len((ROOT / "concepts/edits_v2.jsonl").read_text().splitlines())
    _record("agent_log_counts", calls == 53 and edits == 737, f"{calls} calls, {edits} edits")


DOCUMENTED_LOCK_DRIFT = (
    "environment.lock",
    "1017473f771127cd99624a0a5a8283a69beb1634f0efce98ede17595aa315f21",
)


def check_frozen_inputs() -> None:
    m = _load_json("reports/experiment_run_manifest.json")
    frozen = m["frozen_inputs"]
    bad = [
        rel
        for rel, want in frozen.items()
        if rel != DOCUMENTED_LOCK_DRIFT[0] and _sha256(ROOT / rel) != want
    ]
    lock_ok = _sha256(ROOT / DOCUMENTED_LOCK_DRIFT[0]) == DOCUMENTED_LOCK_DRIFT[1]
    _record(
        "frozen_inputs_23",
        len(frozen) == 23 and not bad and lock_ok,
        f"{len(frozen)} frozen inputs; 22 byte-identical; environment.lock carries the "
        "documented ENV-OPENCLIP drift as the recorded working-tree value"
        if lock_ok and not bad
        else f"unexpected mismatches: {bad} (lock_ok={lock_ok})",
    )


def check_agent_calls_zero() -> None:
    m = _load_json("reports/experiment_run_manifest.json")
    _record(
        "prospective_run_agent_calls",
        m.get("agent_calls_made") == 0,
        f"agent_calls_made == {m.get('agent_calls_made')}",
    )


def check_session22_additions() -> None:
    required = [
        "reports/session22_final_robustness_reproducibility_audit.md",
        "reports/session22_issue_register.json",
        "reports/session22_hash_ledger.json",
        "scripts/session22_audit_verify.py",
        "tests/test_session22_audit.py",
        "summary22.md",
    ]
    missing = [rel for rel in required if not (ROOT / rel).exists()]
    _record(
        "session22_additions_present",
        not missing,
        "all session-22 deliverables present" if not missing else f"missing: {missing}",
    )


CHECKS = [
    check_entry_hashes,
    check_environment_lock,
    check_endpoints,
    check_verdicts,
    check_e3_freeze,
    check_checkpoint_identities,
    check_redundancy_defect_condition,
    check_sf_selfcontradiction,
    check_s20_blocked,
    check_s21_counters,
    check_provenance_git_heads,
    check_agent_logs,
    check_frozen_inputs,
    check_agent_calls_zero,
    check_session22_additions,
]


def main() -> int:
    for check in CHECKS:
        try:
            check()
        except Exception as exc:  # noqa: BLE001 - a verifier must report, not crash
            _record(check.__name__, False, f"raised {type(exc).__name__}: {exc}")
    failed = [f for f in FINDINGS if not f["passed"]]
    print(json.dumps({"checks": FINDINGS, "passed": len(FINDINGS) - len(failed),
                      "failed": len(failed)}, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
