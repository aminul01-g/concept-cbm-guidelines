# Session 23F — Draft Permission Request to the DermLIP Authors

Status: **DRAFT — NOT SENT**
Recipient: Siyuan Yan, `siyuan.yan@monash.edu` (contact recorded on the DermLIP model card)
Date prepared: 2026-10-19
Reference: DermLIP, arXiv:2503.14911, `redlessone/DermLIP_ViT-B-16`, revision `2509ca14a9971bdee4a1e35d8c107754fd158631`
Purpose: obtain written clarification before any public artifact release or repository visibility change. This is not a legal demand and does not assert permission.

## Draft message

Subject: Clarification request: redistribution terms for DermLIP-derived research artifacts

Dear Dr. Yan,

We are preparing a non-commercial research manuscript that evaluates frozen DermLIP features on the Derm7pt dataset. We accessed `redlessone/DermLIP_ViT-B-16` through the gated Hugging Face repository and accepted the stated terms. The model card contains three records that we do not want to interpret ourselves: the YAML tag says `cc-by-nc-4.0`, the card body says `cc-by-nc-nd-4.0`, and the access gate says the model is released under CC BY-NC-ND 4.0 for non-commercial academic research, with a condition that the weights will not be redistributed.

Our repository is currently private. It tracks three DermLIP-derived frozen-feature archives, two DermLIP-trained linear-probe checkpoints, a copy of the DermLIP model card in two places, the Derm1M dataset card, and six other DermLIP snapshot files (tokenizer/config files). The 598,516,980-byte DermLIP weight file is not tracked; we have kept it local-only and will not redistribute it. We have not made a public release.

We would be grateful for written clarification of the following six questions:

1. Do the access terms permit redistribution of the **weights** to third parties in any form, or is redistribution prohibited in all cases?

2. Are **frozen feature embeddings** extracted from the encoder (numerical derivatives of its outputs) considered “derivatives” for the purposes of the CC BY-NC-ND 4.0 NoDerivatives term?

3. Does the NoDerivatives term restrict releasing **linearly probed heads trained on frozen features** (research artifacts) under a non-commercial academic license?

4. May a public research repository include **tokenizer/config files and a copy of the model card** from the gated model repository?

5. Which record governs — the YAML `cc-by-nc-4.0` tag, the card body `cc-by-nc-nd-4.0`, or the gate text (CC BY-NC-ND 4.0, non-commercial academic research)? Are there additional written terms beyond the auto-granted gate?

6. Is our use — frozen-encoder evaluation and benchmarking on Derm7pt, non-commercial research — within the intended uses, beyond the card’s zero-shot/few-shot examples?

We are not asking for legal advice. We seek a factual clarification of your terms so that we can decide whether to remove the derived/snapshot files from any public release or to keep the repository private. We will record your answer verbatim and will not treat silence as permission.

Thank you for your time.

Sincerely,
[Author name and institutional contact to be inserted before sending]

## Internal handling record

- **Sent:** no.
- **Response received:** no.
- **Permission claimed:** no.
- **Fallback if no written answer:** remove DermLIP-derived features, linear-probe checkpoints, DermLIP model-card copies, and snapshot files from any public release; keep the repository private; retain the weights local-only.
- **Effect on 23F:** A03 remains `BLOCKED_PENDING_WRITTEN_RESPONSE`; public release remains `UNRESOLVED`.
- **Do not:** send automatically, represent the draft as an approval, or describe the study as license-cleared.

## Evidence to attach or cite

- `paper/session23f_license_discrepancy_register.md` — corrected 14-file inventory and three DermLIP records.
- `paper/session23e_license_release_gate.md` — original six-question gate and release decision matrix.
- `experiments/session17_e3/encoder/model_card_DermLIP_ViT-B-16.md` — frozen model-card snapshot (YAML tag, body, gate text).
- `experiments/session17_e3/encoder/derm1m_dataset_card.md` — separate Derm1M CC BY-NC 4.0 record.
- `reports/session23d_hash_ledger.json` — external-evidence block for the 2026-10-19 live retrieval.
