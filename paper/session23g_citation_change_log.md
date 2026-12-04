# Session 23G — Candidate Citation Change Log

**Status:** candidate-applied in `paper/session23g_candidate_manuscript.md`; review only, not a
submission or release approval.

- Entry HEAD: `3eefeed248b700f39ae9f3cbaa99cf3ad9bddf78` (branch `main`)
- Source manuscript: `paper/session23d_manuscript_corrected.md`, sha256
  `256370377c44377298527af0af317b9ff6291f3eee981a3ad09ba1924c3838ec`
- Candidate manuscript: `paper/session23g_candidate_manuscript.md`
- Patch source: `paper/session23f_citation_remediation.json` (sha256
  `2138ad5ca78f154681f1ab65c5066b564d253be14dae4197bdaea4626929ee36`)

## 1. Verified reference 12

Reference 12 is **Oikarinen, T., Das, S., Nguyen, L. M., and Weng, T.-W. “Label-Free Concept
Bottleneck Models.” ICLR 2023. arXiv:2304.06129.** The arXiv record is v2, updated 2023-06-05,
with comment “Published at ICLR 2023”; DOI `10.48550/arXiv.2304.06129`. The earlier
“explainable AI for medical imaging” characterization was unsupported by the verified record and
was removed, not re-cited.

No new external verification was performed in Session 23G. The Session 23F evidence is adopted as
recorded; full-text characterization remains out of scope.

## 2. Nine in-text markers

The nine citation-needed markers in the source manuscript (23D line anchors) were each replaced
exactly once. The candidate manuscript contains **0** such markers.

| 23D line | Kind | Candidate treatment |
|---:|---|---|
| 9 | Header/status | Replaced the “unverified citations” clause with exact-identifier verification or explicit retirement; non-submission-ready reasons retained. |
| 205 | Reference characterization | Replaced the medical-imaging claim with the verified label-free CBM characterization and identifier. |
| 232 | Scope marker | Replaced with an explicit statement that systematic novelty review was not performed and is future work (A12). |
| 857 | Draft-status paragraph | Removed the citation clause; deferred corrections, two suite failures, and unexecuted analyses remain. |
| 895 | Reference 12 entry | Replaced with the full verified ICLR 2023 citation. |
| 897 | Reference 13 entry | Marked BI-RADS as a retired source; no claim depends on it. |
| 899 | Reference 14 entry | Marked ISIC 2018 as a retired source; no claim depends on it. |
| 906 | Citation-status paragraph | Records that Session 23F verified reference 12, superseding the earlier non-adoption note. |
| 967 | Historical correction row | Retained F-23C-10 but marked it superseded by Session 23F verification. |

## 3. Stale citation counts

The source carried five additional count statements beyond the nine markers. All were patched to
the same disposition:

| 23D location | Before | Candidate |
|---|---|---|
| Manuscript line 217 | 11 verified / 3 unverified | 12 verified / 2 retired / 0 unverified |
| Manuscript line 901 | 11 verified / 3 unverified | 12 verified / 2 retired / 0 unverified |
| Matrix C034 | `n_verified` 11; `n_unverified` 3 | `n_verified` 12; `n_unverified` 0; `n_retired` 2 |
| Matrix U008 | Unresolved because three references were unverified | Still unresolved, now only because full-text verification was never performed |
| Figure/table plan T15 | 11 verified / 3 unverified | 12 verified / 2 retired / 0 unverified |

BI-RADS (reference 13) and ISIC 2018 (reference 14) are retired. BUSI (10) and CBIS-DDSM (11)
remain verified but their dataset arms are retired; they are cited only for completeness of the
scan. The final disposition is therefore **14 total = 12 verified + 2 retired + 0 unverified**.

## 4. Current-status pointers

Three current-status pointers were moved from the 23D matrix to the candidate matrix:

- Contributions paragraph (23D line 103): now points to
  `paper/session23g_candidate_claim_matrix.json`.
- §12 fabricated-evidence paragraph (23D line 836): now points to the candidate matrix.
- Appendix A.4 (23D line 952): now points to the candidate matrix.

The historical provenance statements at 23D lines 26–30, 913–914, and 949–954 remain historical
and were not rewritten. The A.4 table retains the 23D correction rows and adds one 23G row.

## 5. Validation

- Marker count in candidate manuscript: **0**.
- Stale strings “11 of 14 verified”, “3 marked unverified”, and “3 unverified” are absent from the
  candidate manuscript’s citation-status text.
- All replacements were asserted to occur exactly once in the source before writing.
- No reference was added, removed, or promoted beyond the verified/retired disposition above.
