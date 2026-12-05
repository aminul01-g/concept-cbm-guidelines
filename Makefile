# Convenience targets for the final defence edition.
# The authoritative instructions are in docs/DEMONSTRATION_GUIDE.md.

PY := .venv/bin/python

.PHONY: help verify figures figures-v2 manuscript pdf deck all session24 session25 session26 session27 session28 session29 pdf-v2

help:
	@echo "make verify      # run the full 790-test evidence suite"
	@echo "make figures     # render paper/figures/fig01..fig10 from frozen artifacts"
	@echo "make manuscript  # rebuild paper/manuscript.md from the audited candidate"
	@echo "make pdf         # rebuild paper/manuscript.pdf"
	@echo "make deck        # rebuild the defence PPTX"
	@echo "make all         # figures + manuscript + pdf + deck"
	@echo "make session24   # powered re-evaluation (both encoders) + analysis + controls"
	@echo "make session25   # attribution-convention analysis on the frozen C3 checkpoint"
	@echo "make session26   # metadata audit of the Derm7pt directory prefix"
	@echo "make session27   # rough-set encoding ceiling"
	@echo "make session28   # architectural baselines (CEM, nonlinear, distilled, hybrid) + analysis"
	@echo "make session29   # PH2 external consistency check"
	@echo "make pdf-v2      # rebuild paper/manuscript_v2.pdf from paper/manuscript_v2.md"

verify:
	$(PY) -m pytest tests/ -q

figures:
	$(PY) scripts/render_final_figures.py

figures-v2:
	$(PY) scripts/build_v2_figures.py

manuscript:
	$(PY) scripts/build_manuscript.py

pdf: manuscript
	$(PY) scripts/build_pdf.py

deck:
	$(PY) scripts/build_defence_deck.py

session24:
	OMP_NUM_THREADS=4 $(PY) scripts/session24_powered_eval.py --encoder r50
	OMP_NUM_THREADS=4 $(PY) scripts/session24_powered_eval.py --encoder dermlip
	$(PY) scripts/session24_analysis.py
	$(PY) scripts/session24_cross_encoder.py
	$(PY) scripts/session24_margin_justification.py

session24-controls:
	OMP_NUM_THREADS=4 $(PY) scripts/session24_powered_eval.py --encoder r50 --permutation-control
	OMP_NUM_THREADS=4 $(PY) scripts/session24_powered_eval.py --encoder dermlip --permutation-control

session25:
	$(PY) scripts/session25_attribution.py

session26:
	$(PY) scripts/session26_metadata_audit.py

pdf-v2:
	$(PY) scripts/build_pdf.py --variant v2

session27:
	$(PY) scripts/session27_consistency_bound.py

session28:
	$(PY) scripts/session28_architectural_baselines.py --encoder r50 --encoder dermlip
	$(PY) scripts/session28_architectural_analysis.py

session29:
	$(PY) scripts/session29_external_replication.py

all: figures manuscript pdf deck
	@echo "Final outputs: paper/manuscript.pdf, docs/defence/Concept_CBM_Defence_Presentation.pptx"
