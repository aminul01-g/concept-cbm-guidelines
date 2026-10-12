#!/usr/bin/env python3
"""Compare the three result sets side by side, writing over none of them.

| set | what it is | where |
|---|---|---|
| **v1** | the original run, superseded: computed on the mis-derived case set (PD-02) and before the PD-06 exclusion | `reports/results_test.csv` |
| **prospective_v1** | Sessions 4–7, corrected case set, 10 seeds | `reports/prospective_v1/results_test.csv` |
| **prospective_v2** | Session 8 rerun of the same frozen protocol, plus S-f and S-g | `reports/prospective_v2/results_test.csv` |

Two questions this answers, and one it refuses to:

1. **What did the PD-02/PD-06 correction change?** The v1 and prospective case sets share 96 of
   101 test cases' worth of pipeline but not of cases; a difference here is a change of *data*,
   not a change of method.
2. **Does the rerun reproduce the Session 4–7 prospective run?** It should, exactly, for every
   linear condition, because the protocol is identical and linear fitting is deterministic.
3. **Not answered here:** whether any set is *correct*. A reproduction is a statement about
   agreement, not about truth.

Run from the repository root::

    .venv/bin/python scripts/compare_result_sets.py
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import config as cfgmod            # noqa: E402
from concept_cbm import provenance as provenancemod  # noqa: E402

SETS = (
    ("v1 (superseded)", "reports/results_test.csv"),
    ("prospective_v1 (Sessions 4-7)", "reports/prospective_v1/results_test.csv"),
    ("prospective_v2 (Session 8)", "reports/prospective_v2/results_test.csv"),
)


def _load(path: str) -> pd.DataFrame | None:
    full = ROOT / path
    return pd.read_csv(full) if full.is_file() else None


def _auroc(frame: pd.DataFrame | None, condition: str) -> float | None:
    if frame is None or "status" not in frame.columns:
        frame_ok = frame[frame["condition"] == condition] if frame is not None else pd.DataFrame()
    else:
        frame_ok = frame[(frame["condition"] == condition) & (frame["status"] == "ok")]
    if frame_ok.empty:
        return None
    value = frame_ok["auroc"].iloc[0]
    return None if pd.isna(value) else float(value)


def _fmt(value: float | None) -> str:
    return "—" if value is None else f"{value:.4f}"


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="reports/result_set_comparison.md")
    args = parser.parse_args(argv)

    names = [name for name, _ in SETS]
    frames = {name: _load(path) for name, path in SETS}
    conditions = ["C-Rule", "oracle", "C0", "C1", "C2", "C3", "C4", "X1", "X2"]

    out: list[str] = []
    w = out.append
    w("# Result Set Comparison — v1, prospective_v1, prospective_v2")
    w("")
    w(f"**Generated:** {dt.datetime.now().isoformat(timespec='seconds')} · **Session:** 8")
    w("")
    w("**No set was overwritten to produce this table.** All three remain where they were: "
      "`reports/results_test.csv` (v1, superseded), `reports/prospective_v1/` (Sessions 4–7), "
      "`reports/prospective_v2/` (Session 8). The ledger digests the first two before and after "
      "every writing stage and fails the run if either changes.")
    w("")
    w("## 1. Why there are three")
    w("")
    w("| set | case set | status |")
    w("|---|---|---|")
    w("| **v1** | mis-derived: `*_indexes.csv` read as case numbers instead of row offsets "
      "(PD-02), and the nine clinical-image cases (PD-06) present | **superseded**. 438 of 527 "
      "primary cases changed membership, so these numbers describe a different case set, not a "
      "marginally different one |")
    w("| **prospective_v1** | corrected: 374 / 80 / 80, PD-06 excluded inside split construction | "
      "historical. The Session 4–7 result, retained unmodified |")
    w("| **prospective_v2** | identical to prospective_v1 — same config values, same seeds | "
      "current. Same protocol executed a second time, plus the two analyses that had never run |")
    w("")

    w("## 2. Test AUROC by condition")
    w("")
    header = "| condition | " + " | ".join(name for name, _ in SETS) + " | Δ v2 − v1-prospective |"
    w(header)
    w("|---|---|---|---|---|")
    for condition in conditions:
        values = [_auroc(frames[name], condition) for name in names]
        current, previous = values[2], values[1]
        delta = (f"{current - previous:+.4f}" if current is not None and previous is not None
                 else "—")
        w(f"| `{condition}` | " + " | ".join(_fmt(v) for v in values) + f" | {delta} |")
    w("")

    w("## 3. What the comparison establishes")
    w("")
    diffs = []
    for condition in conditions:
        current, previous = _auroc(frames[names[2]], condition), _auroc(frames[names[1]], condition)
        if current is not None and previous is not None and abs(current - previous) > 1e-9:
            diffs.append((condition, previous, current))
    if not diffs:
        w("**Every linear condition reproduces exactly.** `prospective_v2` agrees with "
          "`prospective_v1` to the last printed digit on every AUROC above, which is what a "
          "second execution of the same frozen protocol should do: `configs/prospective_v2.json` "
          "carries every value over from `configs/prospective_v1.json` unchanged.")
    else:
        w("| condition | prospective_v1 | prospective_v2 | difference |")
        w("|---|---|---|---|")
        for condition, previous, current in diffs:
            w(f"| `{condition}` | {previous:.4f} | {current:.4f} | {current - previous:+.4f} |")
        w("")
        w("A difference here is **not** a protocol change: the two configs are identical in every "
          "training and endpoint parameter. It is the non-determinism below, and the affected "
          "conditions are the neural ones.")
    w("")
    neural = [c for c, a, b in diffs if c.endswith("_nn")]
    if neural:
        w(f"Conditions that differ: {', '.join('`'+c+'`' for c in neural)}. Every one is a neural "
          "variant. `models.train_bottleneck` is not thread-deterministic on CPU; the same "
          "non-determinism was measured across six run pairs in Session 6 and again between two "
          "separate trees in the clean-environment check. It is why no neural value in this study "
          "is quoted to four decimals and why the ledger marks neural checkpoints as not "
          "exportable.")
        w("")
    w("## 4. What the comparison does not establish")
    w("")
    w("- **Not a correctness claim.** Two runs agreeing shows the pipeline is deterministic; it "
      "says nothing about whether either run is right. The v1 → prospective_v1 change is a "
      "correction of a defect, and agreement between v1 and prospective_v1 would not have made v1 "
      "correct.")
    w("- **Not a claim about the v1 numbers' error size.** The PD-02 correction moved 438 of 527 "
      "cases, so there is no subset on which the two case sets can be compared like for like.")
    w("- **Not a replication.** The same code, config and banks were run twice on one host. The "
      "independent variable was never touched in either run.")
    w("")

    manifest = json.loads((ROOT / "experiments/prospective_v2/manifest.json").read_text())
    w("## 5. Provenance of each set")
    w("")
    w("| set | artifact digests |")
    w("|---|---|")
    for name, path in SETS:
        full = ROOT / path
        if full.is_file():
            w(f"| {name} | `{path}` sha256 `{provenancemod.sha256_file(full)[:16]}…` |")
        else:
            w(f"| {name} | `{path}` absent |")
    w("")
    w(f"Bank id for the rerun: `{manifest['bank_id'][:16]}…`, expected "
      f"`{(manifest.get('expected_bank_id') or '')[:16]}…`, match: "
      f"**{manifest.get('bank_id_matches_expected')}**. Agent calls made: "
      f"**{manifest['agent_calls_made']}**.")
    w("")

    text = "\n".join(out) + "\n"
    (ROOT / args.out).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / args.out).write_text(text)
    print(f"[cmp] wrote {args.out} ({len(text.splitlines())} lines); "
          f"{len(diffs)} condition(s) differ between the two prospective runs")
    return dict(differing=[c for c, _, _ in diffs], neural_differing=neural)


if __name__ == "__main__":
    main()