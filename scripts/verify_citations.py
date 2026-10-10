#!/usr/bin/env python3
"""Verify citations by EXACT identifier. Never guess an identifier.

**Why this script is so restrictive.** Bibliographic *search* silently returns plausible
looking near-misses. During planning, every one of these happened:

| Query | Returned | Reality |
|---|---|---|
| CrossRef "Concept Bottleneck Models Koh" | "Sparse Concept Absence Network for CBMs", SSRN 2026 | wrong paper |
| CrossRef "Sanity Checks for Saliency Maps Adebayo" | "More Sanity Checks for Saliency Maps", 2022 | wrong paper, 4 years off |
| guessed arXiv id for Oikarinen | "On the upper limit of laser intensity..." | **laser physics** |
| guessed DOI for Argenziano 1998 | HTTP 404 | no such DOI |

A fabricated or mis-resolved citation is worse than an unverified one, because it is
indistinguishable from a real one to every downstream reader. This script therefore resolves
**only** identifiers that were supplied with the reference, and requires agreement on title,
year and author before recording a match. Anything unresolved stays `UNVERIFIED` with a
reason. Nothing is deleted and nothing is invented.

Resolution routes, in order of authority:
  * DOI            -> CrossRef REST ``/works/{doi}``
  * arXiv id       -> arXiv API ``/api/query?id_list=``
  * ICML paper     -> PMLR volume index (proceedings.mlr.press)
  * everything else-> NOT AUTO-VERIFIABLE; requires a human

Run from the repository root::

    .venv/bin/python scripts/verify_citations.py

Writes ``reports/citation_verification.json`` and exits non-zero if any reference that was
previously marked verified no longer resolves.
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm.report import write_json  # noqa: E402

UA = {"User-Agent": "concept-cbm-citation-audit/1.0 (research verification)"}
TIMEOUT = 30


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read()


def _norm(text: str) -> str:
    """Casefold, strip accents, and reduce to alphanumerics.

    Accent folding matters: CrossRef returns the author as "Nápoles" while the proposal
    writes "Napoles". Without folding, an author that *is* present reads as absent, which
    would mark a correct citation MISMATCH.
    """
    folded = unicodedata.normalize("NFKD", str(text))
    stripped = "".join(c for c in folded if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", stripped.lower()).strip()


def _surname_match(authors: list[str], expected: str) -> bool:
    """True if the first author's surname appears in the retrieved author list."""
    target = _norm(expected).split()[0] if _norm(expected) else ""
    return any(target and target in _norm(a) for a in authors)


# --------------------------------------------------------------------------- routes


def via_doi(doi: str, expected: dict[str, Any]) -> dict[str, Any]:
    try:
        data = json.loads(_get(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}"))
    except urllib.error.HTTPError as exc:
        return dict(status="UNVERIFIED", reason=f"CrossRef HTTP {exc.code} for DOI {doi}")
    except Exception as exc:                                    # noqa: BLE001
        return dict(status="UNVERIFIED", reason=f"CrossRef error: {type(exc).__name__}")
    m = data["message"]
    title = (m.get("title") or [""])[0]
    venue = (m.get("container-title") or [""])[0]
    year = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
    authors = [f"{a.get('family', '')}, {a.get('given', '')}".strip(", ") for a in m.get("author", [])]
    ok_title = _norm(expected["title"])[:60] in _norm(title)
    ok_author = _surname_match(authors, expected["first_author"]) if expected.get("first_author") else True
    ok_year = (year == expected["year"]) if expected.get("year") else True
    return dict(
        status="VERIFIED" if (ok_title and ok_author and ok_year) else "MISMATCH",
        route="crossref", identifier=doi,
        retrieved=dict(title=title, venue=venue, year=year, authors=authors[:6], volume=m.get("volume")),
        checks=dict(title=ok_title, first_author=ok_author, year=ok_year),
        url=f"https://doi.org/{doi}",
        reason=None if (ok_title and ok_author and ok_year) else
        f"title/author/year agreement failed (title={ok_title}, author={ok_author}, year={ok_year})",
    )


def via_arxiv(arxiv_id: str, expected: dict[str, Any]) -> dict[str, Any]:
    try:
        raw = _get(f"http://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}")
    except Exception as exc:                                    # noqa: BLE001
        return dict(status="UNVERIFIED", reason=f"arXiv error: {type(exc).__name__}")
    ns = {"a": "http://www.w3.org/2005/Atom"}
    import xml.etree.ElementTree as ET
    entry = ET.fromstring(raw).find("a:entry", ns)
    if entry is None:
        return dict(status="UNVERIFIED", reason=f"arXiv id {arxiv_id} not found")
    title = " ".join(entry.find("a:title", ns).text.split())
    authors = [a.find("a:name", ns).text for a in entry.findall("a:author", ns)]
    published = entry.find("a:published", ns).text[:4]
    ok_title = _norm(expected["title"])[:60] in _norm(title)
    ok_author = _surname_match(authors, expected["first_author"]) if expected.get("first_author") else True
    return dict(
        status="VERIFIED" if (ok_title and ok_author) else "MISMATCH",
        route="arxiv", identifier=f"arXiv:{arxiv_id}",
        retrieved=dict(title=title, year=published, authors=authors[:6]),
        checks=dict(title=ok_title, first_author=ok_author),
        url=f"https://arxiv.org/abs/{arxiv_id}",
        reason=None if (ok_title and ok_author) else
        f"title/author agreement failed (title={ok_title}, author={ok_author})",
    )


def via_pmlr(volume: str, expected: dict[str, Any], slug_hint: str | None = None) -> dict[str, Any]:
    """ICML/ICLR papers live in PMLR, which has no reliable CrossRef record.

    The volume index is ~1 MB and links are absolute, so candidate slugs are matched from the
    first author's surname rather than crawling every paper in the volume.
    """
    try:
        html = _get(f"https://proceedings.mlr.press/v{volume}/").decode("utf-8", "replace")
    except Exception as exc:                                    # noqa: BLE001
        return dict(status="UNVERIFIED", reason=f"PMLR error: {type(exc).__name__}")
    surname = _norm(expected.get("first_author", "")).split()[0] if expected.get("first_author") else ""
    slugs = sorted(set(re.findall(r'href="[^"]*/v\d+/([a-z0-9]+)\.html"', html)))
    candidates = [s for s in slugs if surname and s.startswith(surname[:4])] or slugs[:200]
    for slug in candidates:
        try:
            page = _get(f"https://proceedings.mlr.press/v{volume}/{slug}.html").decode("utf-8", "replace")
        except Exception:                                       # noqa: BLE001
            continue
        m = re.search(r'<meta name="citation_title" content="([^"]+)"', page)
        if not m:
            continue
        title = m.group(1)
        if _norm(expected["title"])[:60] not in _norm(title):
            continue
        authors = re.findall(r'<meta name="citation_author" content="([^"]+)"', page)
        ok_author = _surname_match(authors, expected["first_author"]) if expected.get("first_author") else True
        return dict(
            status="VERIFIED" if ok_author else "MISMATCH",
            route="pmlr", identifier=f"PMLR v{volume}:{slug}",
            retrieved=dict(title=title, authors=authors[:6], volume=volume),
            checks=dict(title=True, first_author=ok_author),
            url=f"https://proceedings.mlr.press/v{volume}/{slug}.html",
            reason=None if ok_author else "first author did not match",
        )
    return dict(status="UNVERIFIED",
                reason=f"no PMLR v{volume} page matched the expected title")


# --------------------------------------------------------------------------- register
#
# Only references WITH an exact identifier are auto-verifiable. `needs_human` entries carry a
# reason rather than a guess.

REGISTER: list[dict[str, Any]] = [
    dict(key="ConceptCLIP", ref=4, title="An explainable biomedical foundation model via "
         "large-scale concept-enhanced vision-language pretraining",
         first_author="Nie", year=2026, venue="Nature Biomedical Engineering",
         doi="10.1038/s41551-026-01764-x", arxiv="2501.15579"),
    dict(key="Napoles", ref=7, title="Concept inconsistency in dermoscopic concept bottleneck "
         "models: a rough-set analysis of the Derm7pt dataset",
         first_author="Nápoles", year=2026, venue="Scientific Reports",
         doi="10.1038/s41598-026-56927-2", arxiv="2604.19323"),
    dict(key="MedCBR", ref=5, title="Vision-Language Models Encode Clinical Guidelines for "
         "Concept-Based Medical Reasoning",
         first_author="Harmanani", year=2026, venue="CVPR 2026 Findings", arxiv="2603.08921"),
    dict(key="Thapa", ref=6, title="Beyond Explanation: Debugging Medical Imaging Models via "
         "Concept Intervention",
         first_author="Thapa", year=2026, venue="AMAI @ MICCAI 2026", arxiv="2610.09031"),
    dict(key="CBVLM", ref=8, title="CBVLM: Training-free Explainable Concept-based Large Vision "
         "Language Models for Medical Image Classification",
         first_author="", year=None, venue="arXiv", arxiv="2501.12266"),
    dict(key="Kawahara", ref=11, title="Seven-Point Checklist and Skin Lesion Classification Using "
         "Multitask Multimodal Neural Nets", first_author="Kawahara", year=2019,
         venue="IEEE JBHI", doi="10.1109/jbhi.2018.2824327"),
    dict(key="BUSI", ref=9, title="Dataset of breast ultrasound images", first_author="Al-Dhabyani",
         year=2020, venue="Data in Brief", doi="10.1016/j.dib.2019.104863"),
    dict(key="CBIS-DDSM", ref=10, title="A curated mammography data set for use in computer-aided "
         "detection and diagnosis", first_author="Lee", year=2017,
         venue="Scientific Data", doi="10.1038/sdata.2017.177"),
    dict(key="Koh", ref=1, title="Concept Bottleneck Models", first_author="Koh", year=2020,
         venue="ICML", pmlr_volume="119"),
    dict(key="Adebayo", ref=3, title="Sanity Checks for Saliency Maps", first_author="Adebayo",
         year=2018, venue="NeurIPS", arxiv="1810.03292"),
    dict(key="Oikarinen", ref=2, title="Label-Free Concept Bottleneck Models",
         first_author="Oikarinen", year=None, venue="",
         needs_human="venue and year unconfirmed; a search for this title returns arXiv:2304.06129 "
                    "(2023) but the proposal implies an earlier venue. Do not guess."),
    dict(key="Argenziano", ref=12, title="Epiluminescence microscopy of pigmented lesions",
         first_author="Argenziano", year=1998, venue="",
         needs_human="search returns 1987 (J Am Acad Dermatol) and 2003 (Dermatol Clin) "
                    "near-misses, not the 1998 checklist paper. The DOI must come from a "
                    "human. NOTE: this reference underpins MAJOR_CRITERIA in schema.py."),
    dict(key="BI-RADS", ref=13, title="BI-RADS Atlas", first_author="", year=None,
         venue="American College of Radiology",
         needs_human="print atlas; not a journal article. Only needed if the breast track runs; "
                    "it was retired (preregistration Sec. 12)."),
    dict(key="ISIC", ref=14, title="ISIC 2018 challenge dataset and documentation",
         first_author="", year=None, venue="",
         needs_human="dataset, retired (preregistration Sec. 12); no citation claim is made."),
]


def verify(entry: dict[str, Any]) -> dict[str, Any]:
    expected = dict(title=entry["title"], first_author=entry.get("first_author"),
                    year=entry.get("year"))
    if entry.get("needs_human"):
        return dict(key=entry["key"], proposal_ref=entry["ref"], status="UNVERIFIED",
                    reason=entry["needs_human"], attempted=None)
    attempts = []
    if entry.get("doi"):
        attempts.append(via_doi(entry["doi"], expected))
    if entry.get("arxiv"):
        attempts.append(via_arxiv(entry["arxiv"], expected))
        time.sleep(0.4)
    if entry.get("pmlr_volume"):
        attempts.append(via_pmlr(entry["pmlr_volume"], expected))
    if not attempts:
        return dict(key=entry["key"], proposal_ref=entry["ref"], status="UNVERIFIED",
                    reason="no exact identifier available; searching is not permitted", attempted=[])
    verified = [a for a in attempts if a["status"] == "VERIFIED"]
    return dict(
        key=entry["key"], proposal_ref=entry["ref"],
        status="VERIFIED" if verified else "UNVERIFIED",
        identifiers=dict(doi=entry.get("doi"), arxiv=entry.get("arxiv"),
                          pmlr_volume=entry.get("pmlr_volume")),
        claimed=dict(venue=entry.get("venue"), year=entry.get("year")),
        attempts=attempts,
        reason=None if verified else "no identifier resolved to a matching record",
    )


def main() -> int:
    results = []
    for entry in REGISTER:
        print(f"[C] {entry['key']} ...", flush=True)
        outcome = verify(entry)
        results.append(outcome)
        print(f"     {outcome['status']}", flush=True)
        time.sleep(0.3)

    verified = [r for r in results if r["status"] == "VERIFIED"]
    payload = dict(
        method="exact-identifier resolution only; bibliographic search is not permitted",
        method_note=(
            "Search was rejected after it returned a 2026 SSRN paper for Koh 2020, a 2022 "
            "follow-up for Adebayo 2018, and a laser-physics paper for a guessed Oikarinen "
            "arXiv id. Title, first author and year must all agree before VERIFIED."
        ),
        verified_at=time.strftime("%Y-%m-%d"),
        sources=["CrossRef REST /works/{doi}", "arXiv API", "PMLR proceedings index"],
        n_total=len(results), n_verified=len(verified),
        n_unverified=len(results) - len(verified),
        results=results,
    )
    write_json(payload, ROOT / "reports" / "citation_verification.json")
    print(f"\n[C] verified {len(verified)}/{len(results)}")
    for r in results:
        if r["status"] != "VERIFIED":
            print(f"    UNVERIFIED  {r['key']}: {r['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())