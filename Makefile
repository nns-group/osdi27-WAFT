LATEXMK ?= latexmk
MAIN := main.tex
SUPP := supplementary_material.tex
PAPER_PDF := WAFT_OSDI27_Paper.pdf
SUPP_PDF := WAFT_OSDI27_Supplementary_Material.pdf

.PHONY: all pdf submission clean distclean

all: submission

pdf:
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error $(MAIN)
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error $(SUPP)

submission: pdf
	cp main.pdf $(PAPER_PDF)
	cp supplementary_material.pdf $(SUPP_PDF)

clean:
	$(LATEXMK) -c $(MAIN) $(SUPP)

distclean:
	$(LATEXMK) -C $(MAIN) $(SUPP)
	rm -f $(PAPER_PDF) $(SUPP_PDF)
