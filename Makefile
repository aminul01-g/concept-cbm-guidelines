# Convenience targets for the final defence edition.
# The authoritative instructions are in docs/DEMONSTRATION_GUIDE.md.

PY := .venv/bin/python

.PHONY: help verify figures manuscript pdf deck all

help:
	@echo "make verify      # run the full 790-test evidence suite"
	@echo "make figures     # render paper/figures/fig01..fig10 from frozen artifacts"
	@echo "make manuscript  # rebuild paper/manuscript.md from the audited candidate"
	@echo "make pdf         # rebuild paper/manuscript.pdf"
	@echo "make deck        # rebuild the defence PPTX"
	@echo "make all         # figures + manuscript + pdf + deck"

verify:
	$(PY) -m pytest tests/ -q

figures:
	$(PY) scripts/render_final_figures.py

manuscript:
	$(PY) scripts/build_manuscript.py

pdf: manuscript
	$(PY) scripts/build_pdf.py

deck:
	$(PY) scripts/build_defence_deck.py

all: figures manuscript pdf deck
	@echo "Final outputs: paper/manuscript.pdf, docs/defence/Concept_CBM_Defence_Presentation.pptx"
