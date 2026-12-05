# Protocol deviations — Session 29

**Applies to:** `research_audit/PROTOCOL_ADDENDUM_S29.md` (unchanged; its sha256 is recorded in
`reports/session29_external_replication/ph2_replication.json` as `protocol_sha256`).
**Date:** 2026-12-05, recorded after execution, before any of these numbers entered the manuscript.

---

## S29-D1 — The official distribution point is gone; a mirror had to be used

**Declared in the protocol already** (§S29-H1, "declared provenance deviation"), and recorded here
because it is a real limitation of the evidence: `https://www.fc.up.pt/addi/ph2%20database.html`
returns HTTP 404 (checked 2026-12-05), so the release was obtained from the GitHub mirror
`vikaschouhan/PH2-dataset`, which republishes the official metadata export unchanged and re-encodes
the BMPs as JPEG.

**Consequences, stated plainly.**

- The metadata file is used as published; it parses cleanly (200 rows, codes ⊆ {A, T, AT, P}) and its
  clinical diagnosis reproduces the published 80/80/40 distribution exactly. The provenance gate
  (`ph2_replication.json:provenance`) passes on all four checks, and the file hashes are recorded.
- JPEG re-encoding is a lossy perturbation of pixels. It is applied identically to every condition,
  so it can shift the cohort's AUROC level but cannot manufacture or remove a *contrast between two
  conditions fitted on the same features*.
- No result in S29 may be quoted as "PH² at original resolution".

## S29-D2 — The S29-H3 rule was written for equivalence claims and is uninterpretable for a positive-gap claim

The pre-registered rule ("contradiction iff the interval excludes ±0.10 with the opposite sign;
consistent iff |point| ≤ 0.05") was designed for the two contrasts that assert *no material cost*
(`C1L5 − BB`, `R5 − C1L5`). It was applied mechanically to all five contrasts, including
`OR5 − C1L5`, where the Derm7pt reference is a **positive** finding of +0.150 rather than a claim of
equivalence.

The mechanical output for `OR5 − C1L5` is therefore recorded as `"consistent"` in the artifact,
because +0.0005 lies within ±0.05 — but that label is **not** evidence that the Derm7pt finding
replicates. It is a mismatch between the rule and the claim, not a result. The interpretable
statement, used in the manuscript, is the measured contrast itself:
`OR5 − C1L5 = +0.0005 [−0.0478, +0.0522]` against `OR7 − C1L = +0.0620` (DermLIP) / `+0.1497`
(ResNet-50) on Derm7pt — the Derm7pt gap does not reproduce on this cohort.

**Why the rule is not rewritten.** Rewriting a decision rule after seeing the number it judges is the
defect this project exists to avoid. The rule stays as executed, the mechanical label stays in the
artifact, and the interpretation is stated here with its reason. Recorded as correction entry
`S29-C3`.

## S29-D3 — `R5sens` is a declared sensitivity, not a second primary

Recorded for completeness: `R5sens` lowers the streaks threshold from 2 to 1 because PH²'s streaks
column is binary. It is reported in the artifact with its interval and is not used to choose between
outcomes; the primary `R5` keeps the published threshold even though it cannot credit streaks.
