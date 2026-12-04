# NOTICE — third-party components and responsible use

This repository is a **non-commercial academic research artifact**. It is not a medical device
and must not be used for clinical diagnosis, triage, or patient management.

## Derm7pt

The study uses the public, de-identified Derm7pt dermoscopic dataset
(Kawahara et al., *IEEE J Biomed Health Inform* 2019). Raw images and the extracted release are
**not tracked** in this repository; they are re-obtained from the dataset's distribution under
its own terms. Derived manifests (`data/manifests/`) and aggregate statistics are tracked.

## DermLIP / Derm1M

The E3 encoder follow-up uses the gated `redlessone/DermLIP_ViT-B-16` model
(revision `2509ca14a9971bdee4a1e35d8c107754fd158631`). Its record is internally inconsistent:

| Record | Text |
|---|---|
| Hugging Face YAML tag | `cc-by-nc-4.0` |
| Model-card body | `cc-by-nc-nd-4.0` |
| Access gate | "released under CC BY-NC-ND 4.0 for non-commercial academic research"; no redistribution of weights |

The **598,516,980-byte weight blob is not tracked** in this repository. The repository does track
three DermLIP-derived feature archives, two DermLIP-trained linear-probe checkpoints, two copies
of the model card, the Derm1M dataset card, and six other snapshot files. Whether those tracked
files are "derivatives" under CC BY-NC-ND 4.0 is **unresolved**; the authors have not been
contacted for written clarification, and no legal interpretation is offered. Users must not
redistribute them commercially and should treat them as subject to the DermLIP terms.

## Qwen2.5

The concept-bank agent used a local `qwen2.5:3b` model through Ollama. Model weights are not
tracked. The recorded prompts, responses, hashes, and edit decisions are research provenance and
contain no personal data.

## Licences

Original code and documentation: CC BY-NC 4.0 (see `LICENSE`). Third-party components are
excluded from that licence and retain their own terms.

## No clinical claim

Every "triage" reference names the research question. The study reports no clinical validation,
no deployment, no patient-level analysis, and no regulatory clearance.
