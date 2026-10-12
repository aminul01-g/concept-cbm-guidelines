# Result Set Comparison — v1, prospective_v1, prospective_v2

**Generated:** 2026-10-12T23:14:58 · **Session:** 8

**No set was overwritten to produce this table.** All three remain where they were: `reports/results_test.csv` (v1, superseded), `reports/prospective_v1/` (Sessions 4–7), `reports/prospective_v2/` (Session 8). The ledger digests the first two before and after every writing stage and fails the run if either changes.

## 1. Why there are three

| set | case set | status |
|---|---|---|
| **v1** | mis-derived: `*_indexes.csv` read as case numbers instead of row offsets (PD-02), and the nine clinical-image cases (PD-06) present | **superseded**. 438 of 527 primary cases changed membership, so these numbers describe a different case set, not a marginally different one |
| **prospective_v1** | corrected: 374 / 80 / 80, PD-06 excluded inside split construction | historical. The Session 4–7 result, retained unmodified |
| **prospective_v2** | identical to prospective_v1 — same config values, same seeds | current. Same protocol executed a second time, plus the two analyses that had never run |

## 2. Test AUROC by condition

| condition | v1 (superseded) | prospective_v1 (Sessions 4-7) | prospective_v2 (Session 8) | Δ v2 − v1-prospective |
|---|---|---|---|---|
| `C-Rule` | 0.9730 | 0.9443 | 0.9443 | +0.0000 |
| `oracle` | 0.9660 | 0.9416 | 0.9416 | +0.0000 |
| `C0` | 0.7500 | 0.7452 | 0.7452 | +0.0000 |
| `C1` | 0.7700 | 0.7002 | 0.7002 | +0.0000 |
| `C2` | 0.7190 | — | — | — |
| `C3` | 0.7190 | 0.6972 | 0.6972 | +0.0000 |
| `C4` | 0.7380 | 0.7002 | 0.7002 | +0.0000 |
| `X1` | — | 0.6972 | 0.6972 | +0.0000 |
| `X2` | — | 0.6972 | 0.6972 | +0.0000 |

## 3. What the comparison establishes

**Every linear condition reproduces exactly.** `prospective_v2` agrees with `prospective_v1` to the last printed digit on every AUROC above, which is what a second execution of the same frozen protocol should do: `configs/prospective_v2.json` carries every value over from `configs/prospective_v1.json` unchanged.

## 4. What the comparison does not establish

- **Not a correctness claim.** Two runs agreeing shows the pipeline is deterministic; it says nothing about whether either run is right. The v1 → prospective_v1 change is a correction of a defect, and agreement between v1 and prospective_v1 would not have made v1 correct.
- **Not a claim about the v1 numbers' error size.** The PD-02 correction moved 438 of 527 cases, so there is no subset on which the two case sets can be compared like for like.
- **Not a replication.** The same code, config and banks were run twice on one host. The independent variable was never touched in either run.

## 5. Provenance of each set

| set | artifact digests |
|---|---|
| v1 (superseded) | `reports/results_test.csv` sha256 `f1da16950bf50a3a…` |
| prospective_v1 (Sessions 4-7) | `reports/prospective_v1/results_test.csv` sha256 `9d6b53bce4596533…` |
| prospective_v2 (Session 8) | `reports/prospective_v2/results_test.csv` sha256 `5a5782470b32a07a…` |

Bank id for the rerun: `d99493a887b8f189…`, expected `d99493a887b8f189…`, match: **True**. Agent calls made: **0**.

