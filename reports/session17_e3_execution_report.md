# Session 17 — E3: Domain-Pretrained Encoder Test — Execution Report

**Status: `PASS`** — all ten frozen inputs matched their recorded digests, all five replay anchors
reproduced exactly, the harness gate was green, the validation futility stop was cleared, and the
single post-freeze test read is **supported**: the selected domain-pretrained encoder (DermLIP
ViT-B-16) improved mean per-concept C3 accuracy by **+10.4 pp** over the fresh ResNet-50 harness
control, 95% CI **[+5.4 pp, +16.3 pp]**.

**Run:** `2026-10-17T20:45:22+06:00`, HEAD `21d444e53e61efef712be9ecb38cc0cb3335c008`, protocol
`reports/session16_next_experiment_protocol.md` (sha256 `2ed8c1d5…c636`, matched), script
`scripts/session17_e3_execution.py` (sha256 `774ed326ad5bb557…`). Dirty-tree baseline preserved:
the run added new files only (`git status --porcelain` 79 lines at run start, 80 at run end; no
tracked artifact rewritten), and no output path existed before the run (`_refuse_existing`).

**Machine-readable outputs.** `reports/session17_e3_results.json` (schema
`session17_e3_results/v1`). Experiment namespace `experiments/session17_e3/`:
`hash_ledger.json` (15 output hashes), `encoder_audit.json`, `clarifications.json`,
`validation_freeze.json` (sha256 `cb15024506e3bd52…`, written before the test read),
`per_case_predictions.csv` (80 rows), `features/` (6 fresh caches), `checkpoints/` (4 fitted
checkpoints), `encoder/` (pinned snapshot + archived cards).

---

## 1. Provenance, selection, and input integrity

**1.1 Every analytic input is pinned and matched** (`audit.inputs`, `hash_ledger.json`): the three
Session-14 ResNet-50 feature caches, the four shipped checkpoints (`C0`, `C1`, `C3`, `oracle`), the
split manifest, the E3 protocol, and the Session-16 results (anchor source) — ten rows, every
recorded digest matched, all `match = true`.

**1.2 Eligibility audit preceded extraction** and is archived verbatim in `encoder_audit.json` and
`results.selection.candidates`. The frozen first-eligible selection rule chose candidate 1,
`redlessone/DermLIP_ViT-B-16` (Derm1M: 403,563 pairs; documented sources YouTube 45.6%, PubMed
19.4%, forums 15.1%, educational 9.8%, public datasets SCIN+MSKCC 17,137 (10.1%); Derm7pt appears
only as a related-work comparison and zero-shot evaluation target). Residual caveat recorded
verbatim: the ~79% web-sourced share cannot be positively excluded from holding Derm7pt-derived
figures; documentary consistency holds and is the protocol-intended reading. PanDerm recorded
`not_needed`, SkinMap `ineligible` (corpus includes Kawahara2018-7pt), ISIC ViT `not_reachable`.

**1.3 Revision pinning and encoder provenance.** Revision
`2509ca14a9971bdee4a1e35d8c107754fd158631` was pinned before any extraction; the Hub's current sha
reported for the repo equals it. Eight files were downloaded under the pinned revision (account
`aminul01-hg`, gate `auto` accepted): README.md, open_clip_config.json, merges.txt,
special_tokens_map.json, tokenizer.json, tokenizer_config.json, vocab.json, and
`open_clip_model.safetensors` (598,516,980 bytes, sha256 `727b22532b30…`). The model card and the
public Derm1M dataset card were archived under `encoder/`; load route
`open_clip.create_model_from_pretrained("local-dir:<pinned snapshot>")`. License discrepancy
recorded verbatim (YAML `cc-by-nc-4.0` vs card text CC BY-NC-ND 4.0).

**1.4 Clarifications E3-C1..E3-C6** were written to `clarifications.json`
(sha256 `4ca4f9d09c45ade0…`) **before any image was read**: shipped grid `[0.01, 0.1, 1.0, 10.0]`
tuned on validation only; C1 = raw 512-d `encode_image` output, no L2 renormalisation; residual
decision cell spelled out; harness/and futility definitions; all-seven bank secondary; C2 fresh
extraction with a ≤5e-7 equality check against the frozen caches.

**1.5 Fresh feature extraction.** All 534 manifest images were re-extracted on CPU:

| Split | n | C2 (ResNet-50) vs frozen cache, max abs diff | C1 (DermLIP) dim | C1 norm min/mean/max |
|---|---|---|---|---|
| train | 374 | **0.0** (bit-identical) | 512 | 9.357 / 10.067 / 10.906 |
| valid | 80 | **0.0** | 512 | 9.290 / 10.149 / 10.853 |
| test | 80 | **0.0** | 512 | 9.178 / 10.105 / 10.927 |

C1 embeddings are finite; extraction used the checkpoint's own preprocessing, batch 64,
`num_workers=2`, manifest order; no L2 renormalisation (E3-C2). C2 caches were written to the
session-17 namespace (`experiments/session17_e3/features/`) — the frozen `data/features` caches
were never touched.

## 2. Harness gate (validation only, before any C1 fit and before the freeze)

| Check | Result |
|---|---|
| C2 C3 refit arrays vs `C3.npz` | max abs diff **0.0** (bit-exact; coefs, intercepts, classes, label head) |
| C2 all-seven refit arrays vs `C1.npz` | max abs diff **0.0** |
| C2 projection vs frozen projection | max abs diff **0.0** |
| C2 validation concept probabilities vs shipped replay | max abs diff `2.93e-07` ≤ 5e-7 |
| C2 validation concept quality vs shipped | accuracy diff `0.0`; log-loss diff `5.34e-09` |
| C2 validation label probability vs shipped | max abs diff `1.15e-07` ≤ 5e-7 |

All six checks passed (`harness_gate.passed = true`): the fresh pipeline reproduces the shipped
procedure, so the harness is valid and the C1 comparison is attributable to the encoder.

## 3. Futility stop (validation only)

Mean per-concept accuracy over the C3 bank on validation: **C1 0.708333 vs C2 0.637500**, difference
**+0.070833 ≥ +0.02** → proceed (test split still unread). `futility.margin = 0.02`.

## 4. Validation freeze and the single test read

`validation_freeze.json` was written and hashed (`cb15024506e3bd52…`) after C1/C2 fitting and before
`y_test` was touched; it records `test_read = false`, the four fitted banks' validation-tuned
hyperparameters (`c1_c3`: concept C 0.01 / label C 1.0; `c2_c3`, `c1_all7`, `c2_all7`: concept C
0.01 / label C 0.1), and both validation quality tables. The ledger records
`test_read_count = 1` and `test_predictions_produced_after_freeze = true`. The test split is 80
cases / 23 positives, unchanged from Session 14/16.

## 5. Primary result — C3 concept accuracy, paired C1 vs C2 (n = 80)

| Quantity | Value |
|---|---|
| C1 (DermLIP) mean per-concept accuracy | **0.779167** (187/240) |
| C2 (fresh ResNet-50) mean per-concept accuracy | **0.675000** (162/240) |
| Observed difference (C1 − C2) | **+0.104167** |
| Bootstrap mean (B = 2000, seed 0, case-level) | +0.104240 |
| 95% percentile CI | **[+0.054167, +0.162500]** |
| Bootstrap p-value | 1e-12 |
| **Decision** | **`supported`** (CI low > 0 and point ≥ +0.05) |

Per-concept C3 test quality:

| Concept | C1 accuracy | C1 log-loss | C2 accuracy | C2 log-loss |
|---|---|---|---|---|
| pigment_network | 0.7500 | 0.7071 | 0.6250 | 1.1289 |
| dots_and_globules | 0.6875 | 0.7192 | 0.5500 | 1.1865 |
| blue_whitish_veil | 0.9000 | 0.2439 | 0.8500 | 0.3941 |

Paired per-case log-loss difference (C1 − C2, C3 bank): mean **−0.345104**, 95% CI
[−0.494819, −0.208542] (negative = C1 better).

## 6. Secondary (exploratory, labelled as such)

**All-seven concept accuracy** (paired): observed +0.062447, 95% CI [+0.026741, +0.098214],
p = 0.001. Paired log-loss difference: mean −0.244235, 95% CI [−0.337985, −0.154804].

**Label AUROC** (uncertainty: case-level bootstrap, B = 2000):

| Arm | AUROC |
|---|---|
| C0 replay (frozen C3 checkpoint) | 0.745233 |
| shipped C3 replay | 0.697178 |
| shipped C1 replay | 0.700229 |
| **C1 (DermLIP, fresh)** | **0.905416** |
| C2 (fresh ResNet-50, C3 bank) | 0.697178 |
| C1 − C2 paired | mean +0.208221, 95% CI [+0.086821, +0.347829], p = 1e-12 |

C2's shipless label head reproduces the shipped C3 arm exactly (arrays bit-identical), so its
test AUROC equals the shipped C3 replay to the last digit — an internal consistency confirmation.

**Oracle ceilings (shared annotation-based; independent of the encoder):** `oracle_C3_refit`
0.913806 (C = 1.0), `oracle_all7` refit/stored 0.941648 (C = 10.0). Paired contrasts:
oracle_C3_refit − C1 = +0.008590, 95% CI [−0.071653, +0.097664] (p = 0.879 — an equal-arm
directional positive point estimate sits inside the oracle's interval); oracle_C3_refit − C2 =
+0.216811, 95% CI [+0.092718, +0.344583] (p = 1e-12).

## 7. Interpretation (per protocol §7)

The outcome is **supported**: the representation limit identified in Session 16 is at least partly
a **pretraining-domain limit**. The frozen DermLIP encoder, plumbed through the unchanged
concept/label pipeline and tuned only on validation, raises C3 concept accuracy by +10.4 pp
(CI [+5.4, +16.3]) and the all-seven bank by +6.2 pp, and its label AUROC climbs from ~0.70
(ResNet-50 arms) to 0.905 against a shared oracle ceiling of 0.914. Under the predeclared
interpretation rules, the concept-CBM narrative should be re-scoped around representation choice;
the Session-16 bank findings (H3 unsupported) remain untouched.

**Limitations recorded in the artifact** (verbatim list exists in `results.limitations`): one
eligible candidate evaluated (no second encoder run, by design); n = 80 / 23 positives means
"inconclusive" would not have implied equivalence; the ~79% web-sourced share of Derm1M cannot be
positively excluded; C1 is frozen (a fine-tuned encoder is a different experiment); Derm7pt-only
evidence, no clinical or deployment claim.

## 8. Counterfactual bookkeeping — H1/H4/H6 (protocol §6)

Protocol §6: "the E3 outcome directly updates H1/H4/H6 in the project's verdict documents; no
earlier artifact is rewritten." The Session-16 hypothesis table lives in a frozen,
hash-referenced artifact (`reports/session16_concept_sufficiency_analysis.md` §5) and is not
rewritten; the update is recorded here, in the session-17 record, for the project's living
verdict documents to fold in. The statuses below are the session-17 reading; Session-16's own
table is untouched.

| Session-16 hypothesis | S16 status | E3 update (this run) |
|---|---|---|
| **H1** — the binding limit is image-to-concept representation | supported | **Remains supported; attributed in part to pretraining domain.** Same pipeline, bank, and tuning grid; the frozen DermLIP encoder lifts C3 concept accuracy by +10.4 pp [+5.4, +16.3] and label AUROC to 0.9054 vs 0.6972 (fresh ResNet-50 control). The image-to-concept limiter is not a property of the concept targets themselves; an external encoder moves it. |
| **H4** — 374 train images + annotation granularity bound the study | unresolved (requires an E3 run) | **Partially resolved.** With n and annotations unchanged, the external encoder lifted every endpoint — data scale + annotation granularity were not the sole binding constraint. The data-scale arm itself remains untested; under the supported branch of §7 the next lever is representation choice, not escalation to the S18 learning-curve design. |
| **H6** — the pipeline extracts most signal available from these features | partially_supported | **The "beyond these features" caveat now has evidence.** From DermLIP features the same pipeline extracts materially more (label AUROC 0.9054 vs 0.6972; C3 +10.4 pp), while the incremental value of predicted concepts over annotation-oracle concepts stays small on the AUROC analogue (oracle_C3_refit − C1 = +0.0086, 95% CI [−0.0717, +0.0977], p = 0.879; point ≤ the 0.01 convention, wide CI, exploratory). The pipeline is not the binding constraint: better features yield more signal and the pipeline absorbs most of it. |

Bank findings unchanged: H3 unsupported stands (E3 did not re-test bank composition); H2 and H5
are untouched by this experiment.

## 9. Anchors, deviations, and compliance

All five recorded anchors reproduced within 5e-7 (exactly, to the printed digit): C0 replay
0.745233, shipped C3 0.697178, shipped C1 0.700229, oracle_C3_refit 0.913806, oracle_all7_stored
0.941648. Recorded deviations: `ENV-OPENCLIP` (open_clip_torch 3.3.0 tree added; no existing pin
changed; carried into `environment.lock` with a dated correction note), `E3-EMBED` (raw embeddings,
E3-C2 wording), `E3-CLAR` (clarifications file). Protocol compliance block in the results JSON:
selection rule honoured, single test read, test read after freeze, futility evaluated before
freeze. The test-suite record is `reports/session17_e3_test_results.md`.

## 10. Artifacts and reproduction

```
.venv/bin/python scripts/session17_e3_execution.py
```

Outputs (all hashed in `experiments/session17_e3/hash_ledger.json`): `reports/session17_e3_results.json`,
`experiments/session17_e3/{hash_ledger.json, encoder_audit.json, clarifications.json,
validation_freeze.json, per_case_predictions.csv}`, six feature caches, four fitted checkpoints.
Nothing is overwritten on re-run (`_refuse_existing`); frozen inputs are digest-gated and a
mismatch aborts without writing. The pinned encoder snapshot (598 MB safetensors) lives under
`experiments/session17_e3/encoder/` and is not re-downloaded.
