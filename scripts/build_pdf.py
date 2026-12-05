#!/usr/bin/env python
"""Render ``paper/manuscript.md`` to a print-ready HTML page and PDF.

Uses Python-Markdown for the body and headless Chromium for pagination, so the
deliverable is reproducible from the repository without LaTeX or a word processor.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import markdown

import argparse

ROOT = Path(__file__).resolve().parents[1]
#: Defaults keep the v1.0 defence manuscript reproducible byte-for-byte; ``--variant v2`` renders
#: revision 2.0 without touching the v1.0 outputs.
VARIANTS = {
    "v1": (ROOT / "paper" / "manuscript.md", ROOT / "paper" / "manuscript.html",
           ROOT / "paper" / "manuscript.pdf",
           "Guideline-Conditioned Concept Bottleneck Models — Final Defence Manuscript"),
    "v2": (ROOT / "paper" / "manuscript_v2.md", ROOT / "paper" / "manuscript_v2.html",
           ROOT / "paper" / "manuscript_v2.pdf",
           "What Does a Concept Bottleneck Cost? — Revision 2.1"),
}
MD, HTML, PDF, TITLE = VARIANTS["v1"]

CSS = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm; }
html { font-size: 10.2pt; }
body {
  font-family: "Source Serif Pro", "Georgia", "DejaVu Serif", serif;
  color: #1a202c; line-height: 1.48; max-width: 100%;
}
h1, h2, h3, h4 { font-family: "Helvetica Neue", "DejaVu Sans", sans-serif; color: #102a43; }
h1.title { font-size: 21pt; line-height: 1.2; margin: 0 0 6mm 0; }
h1 { font-size: 16pt; margin: 12mm 0 4mm 0; page-break-after: avoid; border-bottom: 1.5px solid #1f7a8c; padding-bottom: 2mm; }
h2 { font-size: 12.6pt; margin: 8mm 0 3mm 0; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 6mm 0 2mm 0; page-break-after: avoid; }
p { margin: 0 0 3.2mm 0; text-align: justify; hyphens: auto; }
ul, ol { margin: 0 0 3.5mm 0; padding-left: 6mm; }
li { margin-bottom: 1.4mm; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0 5mm 0; font-size: 8.6pt; page-break-inside: avoid; }
th { background: #102a43; color: #fff; text-align: left; padding: 2mm 2.2mm; font-family: "DejaVu Sans", sans-serif; font-size: 8.2pt; }
td { border-bottom: 0.6px solid #d9e2e8; padding: 1.8mm 2.2mm; vertical-align: top; }
tr:nth-child(even) td { background: #f5f8fa; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.6pt; background: #eef2f5; padding: 0.4mm 1mm; border-radius: 2px; }
pre { background: #f5f8fa; padding: 3mm; overflow-x: auto; font-size: 8.2pt; }
blockquote { border-left: 3px solid #c98a1b; margin: 3mm 0; padding: 1mm 0 1mm 5mm; color: #334e68; }
img { max-width: 100%; display: block; margin: 4mm auto 1.5mm auto; page-break-inside: avoid; }
em { color: #243b53; }
hr { border: none; border-top: 0.7px solid #bcccdc; margin: 8mm 0; }
a { color: #1f7a8c; text-decoration: none; }
.cover { page-break-after: always; padding-top: 22mm; }
.cover .kicker { font-family: "DejaVu Sans", sans-serif; font-size: 9pt; letter-spacing: 1.4px; text-transform: uppercase; color: #1f7a8c; }
.cover .meta { margin-top: 12mm; font-family: "DejaVu Sans", sans-serif; font-size: 9.4pt; color: #334e68; line-height: 1.8; }
.cover .notice { margin-top: 14mm; padding: 5mm; background: #f5f8fa; border-left: 3px solid #c98a1b; font-size: 8.8pt; }
.toc { page-break-after: always; }
.toc h2 { border-bottom: 1.5px solid #1f7a8c; }
.toc ol { list-style: none; padding-left: 0; font-size: 9.4pt; }
.toc li { margin: 1.3mm 0; }
.toc .lvl3 { padding-left: 7mm; font-size: 8.8pt; color: #486581; }
.figcap { font-size: 8.6pt; color: #486581; text-align: center; margin-top: -1mm; }
"""

COVER_V1 = """
<div class="cover">
  <div class="kicker">Final-Year Research Project · Defence Edition</div>
  <h1 class="title">Guideline-Conditioned, LLM-Agent-Edited Concept Bottleneck Models with Faithfulness Audits for Explainable Lesion Triage</h1>
  <div class="meta">
    <strong>Candidate:</strong> Aminul<br>
    <strong>Document:</strong> Final defence manuscript, version 1.0<br>
    <strong>Date:</strong> 5 December 2026<br>
    <strong>Evidence base:</strong> frozen artifacts under <code>reports/</code> and <code>experiments/</code>
  </div>
  <div class="notice">
    <strong>Examination status.</strong> Cleared for academic defence and viva. Not a clinical,
    deployment, or regulatory artifact. Journal submission additionally requires resolution or
    formal disclosure of the open items in §11 and the third-party licence question in §12.
  </div>
</div>
"""

COVER_V2 = """
<div class="cover">
  <div class="kicker">Research manuscript · Revision 2.2</div>
  <h1 class="title">What Does a Concept Bottleneck Cost? A powered decomposition on dermoscopic data, a corrected audit of CBM attributions, and a scoped negative result for guideline-conditioned LLM concept curation</h1>
  <div class="meta">
    <strong>Candidate:</strong> Aminul<br>
    <strong>Document:</strong> Research manuscript, revision 2.2 (supersedes v2.1 for claims; v1.0 and v2.1 are preserved)<br>
    <strong>Date:</strong> 5 December 2026<br>
    <strong>New evidence:</strong> <code>reports/session24_powered/</code>, <code>reports/session25_attribution/</code>, <code>reports/session26_metadata/</code>, <code>reports/session27_consistency_bound/</code>, <code>reports/session28_architectural_baselines/</code>, <code>reports/session29_external_replication/</code><br>
    <strong>Protocol:</strong> <code>research_audit/EXPERIMENTAL_IMPROVEMENT_PLAN.md</code> (frozen before execution)
  </div>
  <div class="notice">
    <strong>Status.</strong> Methodological manuscript on one public dataset. Not a clinical,
    deployment, or regulatory artifact. The DermLIP redistribution question (§12) must be resolved or
    formally disclosed before any public release, and the redundant encoder arm may be dropped if it
    is not.
  </div>
</div>
"""


def build_toc(html_body: str) -> str:
    items = []
    for level, title in re.findall(r"<h([23])>(.*?)</h\1>", html_body, flags=re.S):
        anchor = re.sub(r"<[^>]+>", "", title)
        slug = re.sub(r"[^a-z0-9]+", "-", anchor.lower()).strip("-")
        cls = "lvl3" if level == "3" else ""
        items.append(f'<li class="{cls}"><a href="#{slug}">{anchor}</a></li>')
    return '<div class="toc"><h2>Contents</h2><ol>' + "".join(items) + "</ol></div>"


def main() -> None:
    global MD, HTML, PDF, TITLE
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=sorted(VARIANTS), default="v1")
    args = parser.parse_args()
    MD, HTML, PDF, TITLE = VARIANTS[args.variant]
    text = MD.read_text(encoding="utf-8")
    # The title and status block: keep the first H1 as the document title, and treat the
    # cover separately.  Strip the duplicated H1 from the body.
    body_md = text.split("## Abstract", 1)[1]
    body_md = "## Abstract" + body_md

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
    body = md.convert(body_md)
    toc = build_toc(body)
    # Add heading ids for the TOC.
    def add_id(m: re.Match[str]) -> str:
        level, inner = m.group(1), m.group(2)
        plain = re.sub(r"<[^>]+>", "", inner)
        slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
        return f'<h{level} id="{slug}">{inner}</h{level}>'

    body = re.sub(r"<h([23])>(.*?)</h\1>", add_id, body, flags=re.S)
    body = body.replace("<em>Figure", '<em class="figcap">Figure')

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{TITLE}</title>
<style>{CSS}</style></head><body>
{COVER_V2 if args.variant == 'v2' else COVER_V1}
{toc}
{body}
</body></html>"""
    HTML.write_text(html, encoding="utf-8")
    print(f"wrote {HTML.relative_to(ROOT)}")

    chrome = "/usr/bin/chromium" if Path("/usr/bin/chromium").exists() else "google-chrome"
    cmd = [
        chrome, "--headless", "--disable-gpu", "--no-sandbox",
        "--allow-file-access-from-files", "--no-pdf-header-footer",
        "--virtual-time-budget=30000",
        f"--print-to-pdf={PDF}",
        HTML.as_uri(),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    print(f"wrote {PDF.relative_to(ROOT)} ({PDF.stat().st_size / 1024:.0f} KiB)")


if __name__ == "__main__":
    main()
