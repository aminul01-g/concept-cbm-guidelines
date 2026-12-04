#!/usr/bin/env python
"""Session 18 consolidation verifier (read-only).

Independently re-checks the evidence backing reports/session18_final_research_verdict_consolidation.md
and reports/session18_experiment_status_consolidation.md against the frozen Session 17 artifacts.
Computes every comparable number from the stored per-case predictions and the frozen caches.
Writes nothing. Exit code 0 iff every check passes.

Usage: .venv/bin/python scripts/session18_consolidation_verify.py
"""

from __future__ import annotations

import csv
import hashlib
import importlib.metadata
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

REPO_ROOT = Path(__file__).resolve().parents[1]
LEDGER = REPO_ROOT / "experiments/session17_e3/hash_ledger.json"
RESULTS = REPO_ROOT / "reports/session17_e3_results.json"
PER_CASE = REPO_ROOT / "experiments/session17_e3/per_case_predictions.csv"
FREEZE = REPO_ROOT / "experiments/session17_e3/validation_freeze.json"
PROTOCOL = REPO_ROOT / "reports/session16_next_experiment_protocol.md"
S16_RESULTS = REPO_ROOT / "reports/session16_concept_sufficiency_results.json"
METRICS = REPO_ROOT / "src/concept_cbm/metrics.py"
ENV_LOCK = REPO_ROOT / "environment.lock"

C3_BANK = ["pigment_network", "dots_and_globules", "blue_whitish_veil"]
LEVELS = 3
LOG_EPS = float(np.finfo(np.float64).eps)
TOL = 5e-9

EXPECTED_HEAD = "21d444e53e61efef712be9ecb38cc0cb3335c008"
EXPECTED_PROTOCOL_SHA = "2ed8c1d53b30fa0ab3678edd870cff812128087a1fffe5e66894fe10e582c636"
EXPECTED_SCRIPT_SHA = "774ed326ad5bb557308bab8c113b506a3f140cbd0d87d438f7871d757588cf29"
EXPECTED_RESULTS_SHA = "d338b1f8b0c359f63c52d37d9ddcef0b838887c859f0f716201c5612ad654bc9"
EXPECTED_FREEZE_SHA = "cb15024506e3bd524d406357b7fc2373545a5e2bc4752bc0ef49bdf57630bdca"
EXPECTED_S16_SHA = "09a89e982d34c4ab35367e30f3d2a469893ab62c77606e7efee31213c54358da"
EXPECTED_C1_ACC = 187 / 240
EXPECTED_C2_ACC = 162 / 240
EXPECTED_DIFF = EXPECTED_C1_ACC - EXPECTED_C2_ACC
EXPECTED_CI = (0.05416666666666667, 0.1625)
EXPECTED_C1_AUROC = 0.9054157131960336
EXPECTED_C2_AUROC = 0.6971777269260107
EXPECTED_LL_OBSERVED = -0.3464303580892202
EXPECTED_LL_BOOTSTRAP_MEAN = -0.34510393587802896
EXPECTED_LL_CI = (-0.49481902796220595, -0.20854177092929943)
EXPECTED_ALL7_DIFF = 0.06244732142857143
EXPECTED_ORACLE_MINUS_C1 = 0.008589999091079846
EXPECTED_P_FLOOR = 1e-12
FROZEN_CACHES = {
    "data/features/train_b26986b30912_resnet50_lvl3_af9820c4.npz": "98a38530901cf68f3475bcf4ec7f4e30c52b84434d9d057846a58595978ff57e",
    "data/features/valid_c3e788dd308c_resnet50_lvl3_af9820c4.npz": "7dd19e23ed12c9c5510cf3a9a3cbfc41b871724a748e103673f3315741bd3916",
    "data/features/test_c864f17f6f8d_resnet50_lvl3_af9820c4.npz": "423656d8213c6d447bf2c1d8e97021503adbb6c05deb6a929885a3bb8c7b4147",
}
OPENCLIP_PINS = ["ftfy", "open-clip-torch", "regex", "safetensors", "timm"]
ANCHORS = [
    ("C0_replay", 0.745233),
    ("shipped_C3_replay", 0.697178),
    ("shipped_C1_replay", 0.700229),
    ("oracle_C3_refit", 0.913806),
    ("oracle_all7_stored", 0.941648),
]

RESULTS_HASH_COUNT = 15
INPUT_GATE_COUNT = 10

_failures: list[str] = []
_checks = 0


def check(name: str, passed: bool, detail: str = "") -> None:
    global _checks
    _checks += 1
    status = "ok" if passed else "FAIL"
    print(f"[{status}] {name}" + (f" | {detail}" if detail else ""))
    if not passed:
        _failures.append(name)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def deep_find_number(obj, target: float, tol: float = 5e-7) -> bool:
    if isinstance(obj, dict):
        return any(deep_find_number(v, target, tol) for v in obj.values())
    if isinstance(obj, list):
        return any(deep_find_number(v, target, tol) for v in obj)
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        return abs(float(obj) - target) <= tol
    return False


def git_head() -> str:
    out = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.strip()


def parse_lock(path: Path) -> dict[str, str]:
    pins: dict[str, str] = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "==" not in line:
            continue
        name, _, version = line.partition("==")
        pins[name.strip()] = version.strip()
    return pins


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _is_descendant(ancestor: str, descendant: str) -> bool:
    """True when *descendant* is *ancestor* or a later commit on its history.

    The ledger pins the HEAD at which the Session 18 evidence was produced.  Later
    commits (documentation, manuscript, defence materials) do not invalidate that
    evidence, so the check must accept a descendant while still refusing a tree that
    has moved to an unrelated history or has uncommitted evidence changes.
    """
    if descendant == ancestor:
        return True
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", ancestor, descendant],
        cwd=REPO_ROOT,
        capture_output=True,
    )
    return result.returncode == 0


def main() -> int:
    ledger = json.loads(LEDGER.read_text())
    results = json.loads(RESULTS.read_text())
    freeze = json.loads(FREEZE.read_text())

    print("== frozen-artifact integrity ==")
    check(
        "git HEAD is the ledger HEAD or a descendant",
        _is_descendant(EXPECTED_HEAD, git_head()),
        f"HEAD={git_head()[:12]}",
    )
    check("ledger records the Session 18 HEAD", ledger["git_head"] == EXPECTED_HEAD)
    check("protocol sha256", sha256(PROTOCOL) == EXPECTED_PROTOCOL_SHA == ledger["protocol_sha256"])
    check(
        "script sha256",
        sha256(REPO_ROOT / "scripts/session17_e3_execution.py") == EXPECTED_SCRIPT_SHA == ledger["script_sha256"],
    )
    check("results json sha256", sha256(RESULTS) == EXPECTED_RESULTS_SHA)
    check("freeze file sha256", sha256(FREEZE) == EXPECTED_FREEZE_SHA)
    check("freeze hash recorded in results", results["freeze"]["sha256"] == EXPECTED_FREEZE_SHA)
    check("freeze has test_read=false", freeze.get("test_read") is False)
    check("results status PASS", results["status"] == "PASS")

    output_ok, input_ok = 0, 0
    for entry in ledger["outputs"]:
        if sha256(REPO_ROOT / entry["path"]) == entry["sha256"]:
            output_ok += 1
    for entry in ledger["inputs"]:
        if sha256(REPO_ROOT / entry["path"]) == entry["expected"] == entry["actual"]:
            input_ok += 1
    check(
        f"ledger outputs on disk ({output_ok}/{len(ledger['outputs'])})",
        output_ok == len(ledger["outputs"]) == RESULTS_HASH_COUNT,
    )
    check(
        f"ledger input digests ({input_ok}/{len(ledger['inputs'])})",
        input_ok == len(ledger["inputs"]) == INPUT_GATE_COUNT,
    )
    for path, digest in FROZEN_CACHES.items():
        check(f"frozen cache bit-identical {Path(path).name[:24]}...", sha256(REPO_ROOT / path) == digest)

    print("== anchor chain ==")
    check("all recorded anchors passed", all(a["passed"] for a in results["anchors"]))
    check("all recorded checks passed", all(c["passed"] for c in results["checks"]))
    check("anchor set complete", {a["name"] for a in results["anchors"]} == {n for n, _ in ANCHORS})
    s16 = json.loads(S16_RESULTS.read_text())
    check("session16 results sha256", sha256(S16_RESULTS) == EXPECTED_S16_SHA)
    for name, value in ANCHORS:
        check(f"S16 anchor {name}={value}", deep_find_number(s16, value))

    print("== recomputation from per-case predictions ==")
    with PER_CASE.open() as fh:
        rows = list(csv.DictReader(fh))
    check("per-case rows == 80", len(rows) == 80)
    y = np.array([int(r["y"]) for r in rows])
    check("test positives == 23", int(y.sum()) == 23)

    accs = {}
    correct = {}
    ll = {}
    for arm in ("c1", "c2"):
        per_concept = []
        for concept in C3_BANK:
            pred = np.array([int(r[f"{arm}_{concept}_pred"]) for r in rows])
            true = np.array([int(r[f"{concept}_lvl"]) for r in rows])
            per_concept.append(float(np.mean(pred == true)))
            correct.setdefault(arm, 0)
            correct[arm] += int(np.sum(pred == true))
        accs[arm] = float(np.mean(per_concept))
        ptrue = np.column_stack(
            [np.clip([float(r[f"{arm}_{c}_ptrue"]) for r in rows], LOG_EPS, 1 - LOG_EPS) for c in C3_BANK]
        )
        ll[arm] = -np.log(ptrue).mean(axis=1)
    check(f"C1 C3-bank accuracy == 187/240 = {EXPECTED_C1_ACC:.6f}", abs(accs["c1"] - EXPECTED_C1_ACC) < TOL, f"recomputed {accs['c1']:.10f}")
    check(f"C2 C3-bank accuracy == 162/240 = {EXPECTED_C2_ACC:.6f}", abs(accs["c2"] - EXPECTED_C2_ACC) < TOL, f"recomputed {accs['c2']:.10f}")
    check("C1 correct == 187", correct["c1"] == 187, f"recomputed {correct['c1']}")
    check("C2 correct == 162", correct["c2"] == 162, f"recomputed {correct['c2']}")
    obs_diff = accs["c1"] - accs["c2"]
    check("observed diff == recorded primary", abs(obs_diff - results["primary"]["observed_diff"]) < TOL, f"{obs_diff:.10f}")
    check("recorded primary matches expected", abs(results["primary"]["observed_diff"] - EXPECTED_DIFF) < TOL)

    ci_low, ci_high = results["primary"]["bootstrap"]["ci_low"], results["primary"]["bootstrap"]["ci_high"]
    check("CI == recorded", (ci_low, ci_high) == EXPECTED_CI, f"[{ci_low}, {ci_high}]")
    decision = results["primary"]["decision"]
    check(
        "decision rule arithmetic",
        decision["result"] == ("supported" if (ci_low > 0 and obs_diff >= 0.05) else "not_supported"),
        decision["result"],
    )
    check(
        "p-value is the floor value",
        results["primary"]["bootstrap"]["p_value"] == EXPECTED_P_FLOOR
        and re.search(r"^P_VALUE_FLOOR = 1e-12$", METRICS.read_text(), re.M) is not None,
    )

    auroc_c1 = float(roc_auc_score(y, [float(r["c1_label_proba"]) for r in rows]))
    auroc_c2 = float(roc_auc_score(y, [float(r["c2_label_proba"]) for r in rows]))
    check("C1 AUROC == 0.905416", abs(auroc_c1 - EXPECTED_C1_AUROC) < TOL, f"recomputed {auroc_c1:.10f}")
    check("C2 AUROC == 0.697178", abs(auroc_c2 - EXPECTED_C2_AUROC) < TOL, f"recomputed {auroc_c2:.10f}")
    check("recorded label_auroc matches recomputation", abs(results["secondary"]["label_auroc"]["c1"] - auroc_c1) < TOL)

    ll_diff = float(np.mean(ll["c1"] - ll["c2"]))
    ll_recorded = results["secondary"]["per_concept_c3"]["paired_log_loss_diff"]
    check("observed paired log-loss diff == -0.346430", abs(ll_diff - EXPECTED_LL_OBSERVED) < TOL, f"recomputed {ll_diff:.10f}")
    check(
        "recorded bootstrap mean == -0.345104 (resample mean, not observed)",
        abs(ll_recorded["mean"] - EXPECTED_LL_BOOTSTRAP_MEAN) < TOL,
        f"recorded {ll_recorded['mean']:.10f}",
    )
    check("bootstrap mean within 0.01 of observed", abs(ll_recorded["mean"] - ll_diff) < 0.01)
    check(
        "log-loss CI matches and brackets observed",
        (ll_recorded["ci_low"], ll_recorded["ci_high"]) == EXPECTED_LL_CI
        and ll_recorded["ci_low"] < ll_diff < ll_recorded["ci_high"],
    )

    c3_c1 = [row["accuracy"] for row in results["secondary"]["per_concept_c3"]["c1"]]
    c3_c2 = [row["accuracy"] for row in results["secondary"]["per_concept_c3"]["c2"]]
    check("secondary C3 means == primary accuracies", abs(float(np.mean(c3_c1)) - EXPECTED_C1_ACC) < TOL and abs(float(np.mean(c3_c2)) - EXPECTED_C2_ACC) < TOL)
    check(
        "all-seven secondary diff == +0.062447",
        abs(results["secondary"]["all_seven"]["paired_accuracy"]["mean"] - EXPECTED_ALL7_DIFF) < TOL,
    )
    check(
        "oracle refit minus C1 == +0.008590",
        abs(results["secondary"]["oracle"]["oracle_c3_refit_minus_c1"]["mean"] - EXPECTED_ORACLE_MINUS_C1) < TOL,
    )

    print("== environment lock ==")
    pins = parse_lock(ENV_LOCK)
    check("open-clip pins present in lock", all(p in pins for p in OPENCLIP_PINS), ", ".join(sorted(OPENCLIP_PINS)))
    installed_ok, installed_bad = 0, []
    for name, version in pins.items():
        try:
            installed = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            installed_bad.append(f"{name}: not installed")
            continue
        if installed == version or installed.split("+")[0] == version.split("+")[0]:
            installed_ok += 1
        else:
            installed_bad.append(f"{name}: lock {version} vs installed {installed}")
    check(f"installed versions match lock ({installed_ok}/{len(pins)})", not installed_bad, "; ".join(installed_bad[:5]))
    metadata = importlib.metadata.metadata("open-clip-torch")
    requires = {norm(re.split(r"[\s<>=;\[\(]", r)[0]) for r in (metadata.get_all("Requires-Dist") or [])}
    check(
        "open-clip-torch declares ftfy, regex, safetensors, timm",
        {"ftfy", "regex", "safetensors", "timm"} <= requires,
        ", ".join(sorted(requires)),
    )

    print()
    if _failures:
        print(f"{_checks} checks, {len(_failures)} FAILED: {', '.join(_failures)}")
        return 1
    print(f"{_checks} checks, all passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
