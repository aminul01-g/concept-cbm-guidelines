# Session 23F — Artifact Quarantine and Repository Visibility Plan

Session: 23F (P0 remediation sidecars) — 2026-10-19
Status: **COMPLETE_RECORDED** for the 23F scope: visibility and local-only retention are recorded, and the purge decision is deferred to a separately authorized action.
Scope: repository hygiene for the DermLIP weight blob, the tracked DermLIP-derived files, remote state, and GitHub visibility. No artifact is deleted, moved, committed, or pushed in this session. No visibility change is made.

## 1. Visibility record

- Owner confirmation received in Session 23F planning (2026-10-19): the GitHub repository `https://github.com/aminul01-g/concept-cbm-guidelines` is **private**.
- Independent verification was not possible in this environment: `gh` is not available, and anonymous GitHub API/web/raw probes returned 404 while authenticated `git ls-remote` resolved.
- The owner confirmation is recorded as the authoritative visibility record for Session 23F, with the caveat that it is not an independent probe.
- Standing rule: keep the repository non-public until A02, A03, and A08 close. No visibility change is authorized in 23F.

## 2. Remote and local reference state

| Item | Observed state |
|---|---|
| `git ls-remote origin` | Only `HEAD` and `refs/heads/main` at `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` |
| `main` tracking | `origin/main` at `3eefeed` |
| `backup/pre-weight-purge` | Local only, at `18b6fc1`; **not** on origin |
| `master` | Local only, at `1b260fd`; 63 files; no DermLIP, safetensors, or zip content found |
| Tags | `session8-prospective-v2` (`393f2f8`), `sessions-0-7-frozen` (`647beee`) |
| Working tree at entry | HEAD `3eefeed`; no tracked modifications; 18 untracked Session 23C/D/E files; Session 23F adds eight more |
| Local restricted data | `Derm7pt.zip`, 159,112,080 bytes, ignored by `.gitignore:20:/Derm7pt.zip`, not tracked |

## 3. Local-only weight blob

| Item | Evidence |
|---|---|
| Blob | `98e374d8fa39b40d0c6477f29f304584695fb747` |
| Working-tree presence | Present at `experiments/session17_e3/encoder/snapshot/open_clip_model.safetensors`, 598,516,980 bytes, ignored and untracked |
| Size | 598,516,980 bytes |
| Tracked at HEAD? | No; `*.safetensors` is ignored by `.gitignore:34` |
| On origin? | No; `git ls-remote` exposes no such object path and only `main` at `3eefeed` |
| Reachable from | Local branch `backup/pre-weight-purge` at `18b6fc1`, created 2026-10-18 14:01:30 +0600; the commit is also in `main`’s reflog at 2026-10-18 13:45:18 +0600 |
| `git fsck --no-reflogs --unreachable` | Does not list the blob because it is reachable from the local `backup/pre-weight-purge` branch |
| Risk | The blob is not in any pushed ref, but it is present in the local object database and could be pushed accidentally if the branch or a containing commit were pushed |

## 4. Tracked DermLIP/Derm1M-related files (14)

The corrected inventory is in `paper/session23f_license_discrepancy_register.md` §3. Summary:

| Category | Count | State |
|---|---:|---|
| DermLIP-derived feature archives | 3 | Tracked at HEAD and origin/main; pushed |
| DermLIP-trained linear-probe checkpoints | 2 | Tracked at HEAD and origin/main; pushed |
| DermLIP model-card copies | 2 | Tracked at HEAD and origin/main; pushed; byte-identical (`ca7a2433…`) |
| Derm1M dataset card | 1 | Tracked at HEAD and origin/main; pushed; separate CC BY-NC 4.0 track |
| DermLIP snapshot files (excluding the README copy) | 6 | Tracked at HEAD and origin/main; pushed |
| **Total** | **14** | |

Adjacent tracked files not counted in the 14: `experiments/session17_e3/checkpoints/resnet50_all7.npz`, `experiments/session17_e3/checkpoints/resnet50_c3.npz`, and `experiments/session17_e3/encoder_audit.json`. The resnet50 checkpoints are baseline (non-DermLIP) heads; `encoder_audit.json` is metadata.

## 5. Purge-or-retain decision

**Decision for Session 23F: retain local-only. Do not purge. Do not push.**

Rationale:

1. The original session constraints prohibit deleting, moving, or rewriting restricted artifacts without separate authorization.
2. The weight blob is not on origin, so no public redistribution has occurred through the pushed refs.
3. A tip deletion would not remove the blob or the tracked derived files from history; a real purge would require deleting the local backup branch, expiring reflogs, and garbage-collecting objects, which is a destructive history operation requiring explicit authorization.
4. Public release is separately blocked by A03 and A08; the safe interim state is a private repository with the blob local-only.

Future options, each requiring separate explicit authorization:

| Option | Effect | Requirement |
|---|---|---|
| Keep private permanently | No public exposure of DermLIP-derived files | Owner decision; no history change |
| Clean export | Publish a new repository/archive without weights or DermLIP-derived/snapshot files | A03 outcome and owner decision |
| Written permission | Include permitted files in the public artifact | Written DermLIP author clarification |
| History rewrite | Remove the blob from local history | Separate destructive-operation authorization; `backup/pre-weight-purge` must not be pushed |

## 6. What would change the posture

- A written answer to A03 that permits redistribution of the specific tracked categories; or
- An authorized decision to remove the DermLIP-derived and snapshot files from the distributed artifact; or
- An explicit decision to keep the repository private permanently and cite only the manuscript’s non-commercial research use.

Until one of these is recorded, the repository stays private and the release remains `UNRESOLVED`.

## 7. Non-actions in Session 23F

- 0 artifacts deleted or moved.
- 0 commits, pushes, resets, rebases, stashes, cleans, or history rewrites.
- 0 visibility changes.
- 0 weight files redistributed.
- 0 legal conclusions.
