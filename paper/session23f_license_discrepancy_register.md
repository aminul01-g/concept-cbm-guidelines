# Session 23F — DermLIP License Discrepancy Register

Session: 23F (P0 remediation sidecars) — 2026-10-19
Status: **PARTIAL_BLOCKED_LICENSE** — inventory and patch proposals are ready; the release status remains **UNRESOLVED**.
Scope: repository inventory, the three DermLIP license records, the Derm1M dataset-card record, the contradicted wording, and exact patch proposals. No legal conclusion is made or offered. No predecessor artifact is edited.

## 1. Executive finding

The Session 23E license gate undercounted the repository and stated that `checkpoints/` does not exist. It counted 3 DermLIP-derived feature files and 7 snapshot files (10 total). At HEAD `3eefeed` and on `origin/main`, the repository tracks **14** DermLIP/Derm1M-related files:

- 3 DermLIP-derived feature archives;
- 2 DermLIP-trained linear-probe checkpoints;
- 9 model-card/snapshot files (2 copies of the DermLIP model card, 1 Derm1M dataset card, and 6 other DermLIP snapshot files).

The 598,516,980-byte DermLIP weight blob is **not tracked**; it is present in the ignored working tree and in local-only history. The study therefore does **not** redistribute the weights, but it does redistribute tracked DermLIP-derived features, linear-probe checkpoints, and card/snapshot files. Whether those tracked files are “derivatives” under CC BY-NC-ND 4.0 is unresolved. Release remains blocked pending written author clarification (A03).

## 2. The three DermLIP records and the Derm1M record

| Record | Verbatim evidence | Status |
|---|---|---|
| Hugging Face YAML license tag | `license: cc-by-nc-4.0` | Recorded |
| DermLIP model-card body | `license: cc-by-nc-nd-4.0` | Recorded |
| Access gate (gated repository) | “DermLIP is released under CC BY-NC-ND 4.0 for non-commercial academic research.” Gate checkbox: “I will use the model for non-commercial research only and will not redistribute the weights.” | Recorded |
| Derm1M dataset card | `license: cc-by-nc-4.0`; “Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)” | Separate dataset license; no NoDerivatives term recorded |

Live HF API retrieval on 2026-10-19 returned: `id=redlessone/DermLIP_ViT-B-16`, `private=false` (Hugging Face model repository metadata, not GitHub visibility), `gated=auto`, `sha=2509ca14a9971bdee4a1e35d8c107754fd158631`, `lastModified=2026-09-21T01:04:40.000Z`, tags including `arxiv:2503.14911` and `license:cc-by-nc-4.0`; `cardData.license=cc-by-nc-4.0`; `extra_gated_prompt` contains the CC BY-NC-ND 4.0 non-commercial academic research statement and the no-redistribution checkbox. Contact on the card: Siyuan Yan, `siyuan.yan@monash.edu`.

The model card’s YAML tag and body disagree. The gate text and body indicate NoDerivatives terms; the YAML tag does not. The gate terms are stricter than the tag. No legal interpretation is offered.

## 3. Authoritative repository inventory

All 14 files below are tracked at HEAD `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` and at `origin/main` (`3eefeed`). Hashes and sizes are from this session’s read-only inventory.

### 3.1 DermLIP-derived feature archives (3)

| Bytes | SHA-256 | Path |
|---:|---|---|
| 169,684 | `11e26249a3f1ad337ba9938dc89053aa7ca634d90b588ae5c18892dcad2ccc8b` | `experiments/session17_e3/features/test_c864f17f6f8d_dermlip_vitb16_lvl3_af9820c4.npz` |
| 790,612 | `65f431797b405bdcc988f2036273146dd369d2bb4bc21f635be44b10b9017afb` | `experiments/session17_e3/features/train_b26986b30912_dermlip_vitb16_lvl3_af9820c4.npz` |
| 169,684 | `d03fa8feda003798298f2ce34232f403f25a8c549b92056abfb1472ba082001d` | `experiments/session17_e3/features/valid_c3e788dd308c_dermlip_vitb16_lvl3_af9820c4.npz` |

### 3.2 DermLIP-trained linear-probe checkpoints (2)

| Bytes | SHA-256 | Path | Contents |
|---:|---|---|---|
| 23,980 | `449da94c71cc10f5adfe04ca275ec1b582e9b40d6d9847e692eaa52fc940bfb4` | `experiments/session17_e3/checkpoints/dermlip_all7.npz` | `concept_0..6_{coef,intercept,classes}.npy`, `label_{coef,intercept}.npy` |
| 10,292 | `2306d3bff83b1fe1dc50c7ca58184e79b1cc7e274730b42e6a95cc817d827c63` | `experiments/session17_e3/checkpoints/dermlip_c3.npz` | `concept_0..2_{coef,intercept,classes}.npy`, `label_{coef,intercept}.npy` |

These are linear heads trained on frozen DermLIP features. Their parameters are derived from the encoder’s outputs, not from its weights. They are nevertheless tracked, pushed, and part of the repository’s redistribution surface. They are directly relevant to A03 question 3.

### 3.3 Model-card and snapshot files (9)

| Bytes | SHA-256 | Path | Category |
|---:|---|---|---|
| 4,468 | `ca7a243307b460c33a37ccf70f2f2bc67e53bf9196f91b15e2f0446d68efa447` | `experiments/session17_e3/encoder/model_card_DermLIP_ViT-B-16.md` | DermLIP model card |
| 5,444 | `cc564b07f3e3bb2a43588ec347259c687b04c02710e1ff9dee932a9aa9afee5d` | `experiments/session17_e3/encoder/derm1m_dataset_card.md` | Derm1M dataset card; CC BY-NC 4.0 |
| 4,468 | `ca7a243307b460c33a37ccf70f2f2bc67e53bf9196f91b15e2f0446d68efa447` | `experiments/session17_e3/encoder/snapshot/README.md` | Byte-identical copy of the DermLIP model card |
| 524,619 | `9fd691f7c8039210e0fced15865466c65820d09b63988b0174bfe25de299051a` | `experiments/session17_e3/encoder/snapshot/merges.txt` | Snapshot |
| 532 | `274003b2ce3821652bddd63ad34b01a33f7a249172e2981aa25da4819a005ca5` | `experiments/session17_e3/encoder/snapshot/open_clip_config.json` | Snapshot |
| 588 | `2cdb3b8331a60c92fc1e55a13e9fd61fd2293c5a51275fdcccd62b780052530e` | `experiments/session17_e3/encoder/snapshot/special_tokens_map.json` | Snapshot |
| 3,642,035 | `43d4281659ce30b6aca2c7485944b3d73925bb7f87c7234daf3b6b094a6d618c` | `experiments/session17_e3/encoder/snapshot/tokenizer.json` | Snapshot |
| 736 | `39bae5313c2da6467866dee758e754d69f0e302a875027b142531cb9c51c7c28` | `experiments/session17_e3/encoder/snapshot/tokenizer_config.json` | Snapshot |
| 862,328 | `5047b556ce86ccaf6aa22b3ffccfc52d391ea4accdab9c2f2407da5b742d4363` | `experiments/session17_e3/encoder/snapshot/vocab.json` | Snapshot |

The two DermLIP model-card copies are byte-identical (`ca7a2433…`). The Derm1M dataset card is a different source and license track; it must not be used to interpret DermLIP’s NoDerivatives terms.

### 3.4 Adjacent tracked files not counted in the 14

These are tracked but not DermLIP-derived in the sense at issue: `experiments/session17_e3/checkpoints/resnet50_all7.npz`, `experiments/session17_e3/checkpoints/resnet50_c3.npz`, and `experiments/session17_e3/encoder_audit.json`. They are listed here so a future inventory does not confuse the count again.

### 3.5 Local-only weight blob

| Item | Evidence |
|---|---|
| Working-tree path | `experiments/session17_e3/encoder/snapshot/open_clip_model.safetensors` |
| Working-tree presence | Present, 598,516,980 bytes, ignored by `.gitignore:34`; untracked |
| Size | 598,516,980 bytes |
| Blob | `98e374d8fa39b40d0c6477f29f304584695fb747` |
| Tracked at HEAD? | No. `*.safetensors` is ignored by `.gitignore:34`. |
| On origin? | No. `git ls-remote origin` exposes only `HEAD` and `refs/heads/main` at `3eefeed`. |
| Reachable from | Local branch `backup/pre-weight-purge` at `18b6fc1`; local reflog entries on 2026-10-18. |
| Action | Retain local-only; never push the branch. See `paper/session23f_artifact_quarantine_plan.md`. |

## 4. Correction of the Session 23E inventory

The following Session 23E statements are factually wrong and must not be carried forward:

| Session 23E statement | Correction |
|---|---|
| `checkpoints/` — “Does not exist” (`paper/session23e_license_release_gate.md:43`) | False. Two DermLIP linear-probe checkpoints are tracked and pushed: `dermlip_all7.npz` and `dermlip_c3.npz`. |
| F-23E-01 describes “three DermLIP-derived feature files and seven DermLIP model-repository files” (10 total) | Incomplete. Add the two DermLIP checkpoints and the two root cards (one DermLIP model card, one Derm1M dataset card); total 14. |
| “No checkpoints directory exists in the repository” (`paper/session23e_claim_audit.json`, F-23E-01 detail) | False for the DermLIP and resnet50 checkpoints; `experiments/session17_e3/checkpoints/` is tracked. |
| “The study’s own artifacts do not redistribute the weights, so nothing in the current package is blocked by this” (`paper/session23c_publication_blockers.md:21`) | The weights are not redistributed, but tracked DermLIP-derived features, checkpoints, and card/snapshot files are already pushed; release is blocked pending A03. |

New finding: **F-23F-01 — incomplete license inventory and false checkpoint absence.** The 23E gate’s 10-file count understates the redistribution surface and misstates the checkpoint directory; the corrected count is 14 DermLIP/Derm1M-related files.

## 5. Contradicted wording and exact patch proposals

No predecessor file is edited in Session 23F. The following are exact patch proposals for a future authorized edit.

### 5.1 Manuscript Section 12 (lines 830–834)

Current:

> **The artifact's release/redistribution status is
> UNRESOLVED** pending author/legal clarification; this study's use is non-commercial research on
> the frozen encoder, it redistributes neither weights nor derivatives, and no clinical or
> commercial deployment is proposed.

Proposed:

> **The artifact's release/redistribution status is
> UNRESOLVED** pending written clarification from the DermLIP authors. The repository tracks three
> DermLIP-derived feature archives, two DermLIP-trained linear-probe checkpoints, two copies of the
> DermLIP model card, the Derm1M dataset card, and six other DermLIP snapshot files; it does not
> track the 598,516,980-byte DermLIP weight blob, which is retained local-only. Whether these tracked
> files are “derivatives” under CC BY-NC-ND 4.0 is unresolved. The study's use is non-commercial
> research on the frozen encoder; no clinical or commercial deployment is proposed.

### 5.2 C033 clause (`paper/session23d_claim_evidence_matrix.json`)

Current clause:

> The artifact's release/redistribution status is UNRESOLVED pending clarification; the study's use is non-commercial research on the frozen encoder, redistributes neither weights nor derivatives, and proposes no commercial or clinical deployment.

Proposed clause:

> The artifact's release/redistribution status is UNRESOLVED pending written author clarification. The repository tracks three DermLIP-derived feature archives, two DermLIP-trained linear-probe checkpoints, two copies of the DermLIP model card, the Derm1M dataset card, and six other DermLIP snapshot files; the 598,516,980-byte DermLIP weight blob is not tracked and is retained local-only. Whether the tracked files are “derivatives” under CC BY-NC-ND 4.0 is unresolved. The study's use is non-commercial research on the frozen encoder and proposes no commercial or clinical deployment.

Recommended C033 statistics additions: `weights_tracked: false`, `weights_local_blob_bytes: 598516980`, `tracked_dermlip_derived_features: 3`, `tracked_dermlip_checkpoints: 2`, `tracked_card_snapshot_files: 9`, `release_status: unresolved`.

### 5.3 Session 23C `license_audit.impact_on_study`

Current:

> no artifact derived from the encoder weights is redistributed by the study; the limitation must travel with any release that includes encoder-derived files

Proposed:

> the study does not redistribute the 598,516,980-byte encoder weights; it does redistribute three DermLIP-derived feature archives, two linear-probe checkpoints, two copies of the DermLIP model card, the Derm1M dataset card, and six other snapshot files. Whether those files are “derivatives” under CC BY-NC-ND 4.0 is unresolved. The limitation must travel with any release that includes encoder-derived files.

Do not edit the frozen 23C file; record this as a superseding correction in the 23F package.

### 5.4 Session 23C independent audit F-23C-04 (line 84)

Current:

> no artifact derived from the encoder weights is redistributed by this study — the restriction must simply travel with any release that includes encoder-derived files

Proposed superseding note:

> the study does not redistribute the encoder weights, but it does redistribute tracked DermLIP-derived features, linear-probe checkpoints, and card/snapshot files. Whether they are “derivatives” is unresolved; release remains blocked pending written clarification.

### 5.5 Session 23C publication blockers B1 (line 21)

Current:

> The study's own artifacts do not redistribute the weights, so nothing in the current package is blocked by this — the *release decision* is.

Proposed:

> The study does not redistribute the weights, but tracked DermLIP-derived features, linear-probe checkpoints, and card/snapshot files are already pushed. The release decision is blocked pending written author clarification or removal of those files from the distributed artifact.

### 5.6 Release checklist row

Current:

> | No credentials, restricted data, or model weights | **PASS** |

Proposed:

> | No credentials, restricted data, or model weights | **FAIL / UNRESOLVED** — tracked DermLIP-derived features, linear-probe checkpoints, and card/snapshot files; weight blob local-only |

## 6. Release decision

| Artifact | Current decision | Condition to clear |
|---|---|---|
| DermLIP weights | Do not redistribute | Keep the blob local-only; never push `backup/pre-weight-purge` |
| Tracked DermLIP-derived features | Blocked | A03 written clarification or removal from the distributed artifact |
| Tracked DermLIP linear-probe checkpoints | Blocked | A03 written clarification (question 3) or removal |
| DermLIP model-card copies and snapshot files | Blocked | A03 written clarification (question 4) or removal |
| Derm1M dataset card | Separate CC BY-NC 4.0 track | Keep its attribution/license notice with the file |
| Study code | Blocked pending A08 | Add a root license or explicit no-license notice |
| Manuscript text | Patch-ready | Apply Section 12/C033/23C wording patches; keep status UNRESOLVED |

**Release status: UNRESOLVED. Public artifact release is not cleared.** No legal advice is offered; obtain qualified counsel if the release decision has legal consequences.

## 7. Acceptance criteria for A02

A02 can close only when the manuscript, C033, and release checklist wording match the corrected inventory and state release status `UNRESOLVED`. In 23F the inventory and patches are prepared; the frozen files are not edited. Status remains **PARTIAL_BLOCKED_LICENSE**.
