# Summary 21 — Faithfulness Evaluation of the Committed C3 Explanations (Session 21)

**Session outcome: the preregistered faithfulness evaluation was executed and the shipped C3
explanation arithmetic closes exactly.** The rebuilt model — production fitting path, train/valid
caches, the test split's feature matrix once and nothing else — equals the committed checkpoint
**bit-for-bit** (all coefficient diffs 0.0; 80/80 trace levels and classes exact; max |Δlogit|
8.88e-16), and the falsification fixtures all fail loudly, so the harness demonstrably can fail.
**Zero test outcome labels, zero test concept annotations, zero split-manifest reads from disk.**
HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008` and branch `main` are unchanged; no commit,
amend, tag, branch, reset, stash, or revert was performed. The two living documents
(`reports/final_research_verdict.md`, `reports/experiment_status_table.md`) remain staged
mid-edit — byte-for-byte as found, hashes pinned in the ledger. Additions only.

## Source artifacts for this summary

| File | Role | SHA-256 (short) |
|---|---|---|
| `reports/session21_faithfulness_results.md` | Full results report (gate, P1/P2, S1–S3, verification, limitations) | bookkeeping |
| `reports/session21_faithfulness_results.json` | Machine-readable endpoints (byte-identical to `experiments/session21_faithfulness/endpoints.json`) | `604848682b8b…` |
| `experiments/session21_faithfulness/preregistration.md` | Frozen protocol: endpoints, tolerances, seeds, controls, out-of-scope declarations | `3cb26bbf716d…` |
| `experiments/session21_faithfulness/` | Gate JSON, endpoints JSON, seven raw CSVs (640/240/80/80/80/8080/80 rows) | in ledger |
| `scripts/session21_faithfulness.py` | Execution: gate-first, dry-run writes nothing, aborts before any endpoint if the gate fails | `8c3465e7c874…` |
| `scripts/session21_faithfulness_verify.py` | Read-only 60-check re-derivation of every endpoint from the raw CSVs | `043e5762495f…` |
| `tests/test_session21_faithfulness.py` | Pins gate, fixtures, P1 algebra, P2/S1/S2/S3 recomputations, access counters, results copy | `eeace41f2ba6…` |
| `reports/session21_hash_ledger.json` | Ledger, schema `session21_hash_ledger/v1` — 15 artifacts, 12 evidence inputs, living docs as found | bookkeeping |
| this `summary21.md` | Narrative summary (bookkeeping; same convention as `summary17.md`–`summary20.md`) | — |

## Headline findings

- **P1 — mechanism closure closes exactly.** The trace's own claim convention
  (`w_j[ℓ] + b/K − c_ij`) equals the measured logit change under tensor intervention for
  **640/640** substitution pairs (max residual 6.66e-16), 240/240 mask-to-neutral pairs
  (7.77e-16) and 80/80 correction counterfactuals (5.55e-16). The displayed arithmetic **is** the
  trained computation.
- **P2 — displayed fields alone underdetermine the output** (a measurement: no threshold was
  registered). One-hot reconstruction at the displayed level moves the logit by mean |Δ| 0.489
  (~half the between-case spread) and flips 4/80 classifications; confidence-scaled
  reconstruction is ~3× closer but still flips 2/80.
- **S1 — contribution values do not rank anything.** Top-1 agreement with mask effects is 2/80
  vs a 32.9% relabeling null (τ −0.533); displayed-vs-display-effect τ −0.033. Recorded as a
  presentational property, not a mechanism violation.
- **S2 — real dependence, real bottleneck.** Permuting concepts across cases moves the logit by
  1.147 on average (above the 1.04 SD spread) and flips 25.4% of cases; all-neutral collapse
  leaves mean ≈ 0 but median +0.314 and 12/80 flips; the label head consumes exactly the 3K
  concept tensor.
- **S3 — unedited-bank twin.** C4's shared blocks are **bit-identical** to C3's; pruned concepts
  contribute −0.685 on average, largely offset by the C4 head's +0.577 shared divergence, netting
  −0.108 and 1/80 flips. Consistent with the earlier sensitivity context (E3/A15), which is not
  a faithfulness claim.
- **Identity controls pinned:** X1 ≡ C3 byte-identical; X2's label head equals C3's under the
  registered block permutation to 1.44e-15.

## Verification

| Check | Result |
|---|---|
| `scripts/session21_faithfulness_verify.py` | **60/60 checks passed** (read-only by construction) |
| `tests/test_session21_faithfulness.py` | **11 passed** |
| Full test suite | **786 passed** (775 before this session's 11 new tests) |
| Ledger artifact hashes | 15/15 recompute on disk |
| Ledger evidence-input digests | 12/12 recompute on disk |
| Living documents as found | hashes unchanged (`final_research_verdict.md` `35049392653d…`, `experiment_status_table.md` `fcea126f103c…`) |
| Access counters | test features 1 (X only) · test labels 0 · test annotations 0 · manifests 0 |
| Session-21 repository footprint | untracked additions only, exactly the declared files |

## Scope statements (as registered)

- Neural conditions are excluded: no single fitted checkpoint exists and training is not
  thread-deterministic, so a frozen-model audit is not definable for them.
- Plausibility is not measured (no human study); nothing here speaks to clinical validity; all
  interventions are tensor-level — no image-edit machinery exists in this repository.
- The C4 correction counterfactual is out of scope (needs annotations of pruned concepts, which
  exist only in files carrying test labels); declared, not approximated.
- Prefix-cluster sensitivity is not computable under the zero-read rule; declared, not
  approximated.

## Next actions

1. **For the paper:** the faithfulness section can cite Session 21 directly — exact closure
   (P1) plus the registered P2/S1–S3 measurements — with the identity controls and the gate as
   the provenance proof; do not cite S1 as a ranking or S3 as a sensitivity test.
2. **If a correction-faithfulness extension is wanted:** register a protocol that estimates or
   removes the pruned-concept annotation dependence upstream, so the C4 correction
   counterfactual becomes computable without new test-label reads.
3. **Do not** reuse these numbers as plausibility or clinical evidence; they bound what the
   shipped artifact computes, which is what faithfulness means here.
