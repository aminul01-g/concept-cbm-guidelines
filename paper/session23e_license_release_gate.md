# Session 23E — DermLIP License and Release Gate

Status: **UNRESOLVED (blocked, multiple open questions)**

Session: 23E (publication readiness gate) — 2026-10-19
Scope: read-only audit of the license terms governing DermLIP (`redlessone/DermLIP_ViT-B-16`) and of
what the repository actually contains and would redistribute. No legal conclusion is made or offered;
this document records evidence and blocks release decisions that the evidence cannot support.

## 1. The model card's three records (verbatim)

Observed from the live model card on 2026-10-19 (Session 23E independent re-fetch; content matches the
Session 23D live retrieval recorded in `reports/session23d_hash_ledger.json` external-evidence block, and
the frozen snapshot recorded at revision `2509ca14a9971bdee4a1e35d8c107754fd158631` on 2026-10-13):

| # | Record | Verbatim |
|---|--------|----------|
| 1 | Hugging Face YAML license tag | `license: cc-by-nc-4.0` |
| 2 | Model card body | `license: cc-by-nc-nd-4.0` |
| 3 | Access gate (gated repository; terms must be accepted to access files) | "DermLIP is released under CC BY-NC-ND 4.0 for non-commercial academic research. Please tell us briefly who you are and how you plan to use the model; this helps us track usage and report impact to our funders. Access is granted automatically." Gate checkbox: "I will use the model for non-commercial research only and will not redistribute the weights." |

Contact recorded on the card: Siyuan Yan (`siyuan.yan@monash.edu`).

Consequences accepted at download time (self-declared gate): non-commercial research use only; the
weights are not to be redistributed. The NoDerivatives wording in records 2 and 3 is stricter than the
YAML tag in record 1; the repository record previously captured only the tag-vs-body discrepancy.

## 2. What the study does with DermLIP

- The encoder is used **frozen** for feature extraction only; no training, fine-tuning, or weight
  modification (preregistration v2; Session 17 E3 evidence).
- Linearly probed concept heads are trained on frozen features; their parameters are derived from the
  encoder's outputs, not from its weights.
- No commercial or clinical deployment is proposed (C041; manuscript Section 12).

## 3. What the repository actually contains at HEAD (and on origin/main, `3eefeed`)

| Item | Status at HEAD | Redistributed? |
|------|----------------|----------------|
| DermLIP weights `open_clip_model.safetensors` (598,516,980 bytes) | **Not tracked** (ignored via `.gitignore:34` `*.safetensors`); blob `98e374d8…` exists in local-only history, reachable only from branch `backup/pre-weight-purge` (commit `18b6fc1`), which is **not on origin** | No — but local-only blob exists (F-23E-02) |
| DermLIP-derived frozen features `experiments/session17_e3/features/{train,valid,test}_*_dermlip_vitb16_lvl3_af9820c4.npz` (3 files; resnet50 counterparts are not DermLIP-derived) | **Tracked** and pushed to origin | **Yes** — contradicted by C033's clause (F-23E-01) |
| DermLIP model-repository content `experiments/session17_e3/encoder/snapshot/` (7 files: copy of the gated model card `README.md` whose YAML states `license: cc-by-nc-4.0`; `merges.txt`; `open_clip_config.json`; `special_tokens_map.json`; `tokenizer.json`; `tokenizer_config.json`; `vocab.json`) | **Tracked** and pushed to origin | **Yes** — model card + tokenizer/config files (F-23E-01) |
| `checkpoints/` | Does not exist | n/a |
| Derm7pt data | Not redistributed | No |

Contradicted statements (must be reconciled; action A02):

- C033 clause: "the study's use is non-commercial research on the frozen encoder, **redistributes
  neither weights nor derivatives**, and proposes no commercial or clinical deployment."
- Session 23C `license_audit.impact_on_study`: "**no artifact derived from the encoder weights is
  redistributed by the study**; the limitation must travel with any release that includes
  encoder-derived files."
- Manuscript Section 12 (lines 830–834) carries the same clause.

Both claims are false as statements about the repository at HEAD: three DermLIP-derived feature files
and seven DermLIP model-repository files are tracked and already pushed. Whether those files are
"derivatives" under CC BY-NC-ND 4.0 is precisely one of the open questions; the audit does not answer
it. What the audit establishes is that the manuscript's own wording cannot be reconciled with the
repository inventory without either (a) author clarification that derived embeddings/snapshot files may
be redistributed, or (b) removing those files from the distributed repository.

## 4. Permission questions to resolve (action A03)

Send to the DermLIP authors (contact: `siyuan.yan@monash.edu`), referencing the paper
(arXiv:2503.14911) and the access terms accepted:

1. Do the access terms permit redistribution of the **weights** to third parties in any form, or is
   redistribution prohibited in all cases?
2. Are **frozen feature embeddings** extracted from the encoder (numerical derivatives of its outputs)
   considered "derivatives" for the purposes of the CC BY-NC-ND 4.0 NoDerivatives term?
3. Does the NoDerivatives term restrict releasing **linearly probed heads trained on frozen features**
   (research artifacts) under a non-commercial academic license?
4. May a public research repository include **tokenizer/config files and a copy of the model card**
   from the gated model repository?
5. Which record governs — the YAML `cc-by-nc-4.0` tag, the card body `cc-by-nc-nd-4.0`, or the
   gate text (CC BY-NC-ND 4.0, non-commercial academic research)? Are there additional written terms
   beyond the auto-granted gate?
6. Is the study's use (frozen-encoder evaluation/benchmarking on Derm7pt, non-commercial research)
   within the intended uses, beyond the card's zero-shot/few-shot examples?

## 5. Release decision matrix (current state)

| Artifact | Decision | Condition to clear |
|----------|----------|--------------------|
| DermLIP weights | **Do not redistribute** (self-declared gate condition) | None — keep the blob local-only; never push `backup/pre-weight-purge` (A04) |
| Derived features / snapshot files | **Blocked** — currently tracked and pushed at HEAD | A03 written clarification; or removal from the distributed repository/artifact (A02) |
| Study code (train/eval, no weights inside) | **Blocked pending license decision** | A08: add LICENSE (or explicit "no license granted" notice) and a release-checklist license step |
| Manuscript text | Non-commercial research description only | A02: remove/qualify the "redistributes neither weights nor derivatives" sentence; keep status UNRESOLVED |
| Derm7pt data | Not redistributed | None |

## 6. Interim recommendation

1. Keep the repository non-public until A02 and A03 close (visibility itself is unconfirmed — F-23E-04;
   confirm and record it, action A04).
2. Do not push the `backup/pre-weight-purge` branch under any circumstance; decide history hygiene
   (purge the local blob or keep it local-only permanently) — A04.
3. Publish nothing that contains DermLIP-derived artifacts or model-repository files until A03
   answers; if no answer arrives, the fallback is removal of those files from the release artifact.
4. Do not represent the study or its release as license-cleared. Status stays **UNRESOLVED**.

## 7. Reopening conditions

This gate reopens — and only reopens — when one of the following is recorded:

- Written clarification from the DermLIP authors covering questions 1–6; or
- A decision to remove all DermLIP-derived and model-repository files from the distributed repository
  (keeping the repository private or publishing without them); or
- An explicit, recorded decision to keep the repository private permanently and cite only the
  manuscript's non-commercial research use.

Nothing in this document is legal advice; if the release decision has legal consequences, obtain
qualified counsel.
