# Makefile for sp500-active-management-analysis
#
# Code-side push-button reproduction. The paper itself is built via Overleaf
# or any local TeX Live distribution; see paper/README.md.

PYTHON ?= python3
PIP    ?= $(PYTHON) -m pip
PYTEST ?= $(PYTHON) -m pytest
VENV   ?= .venv

.PHONY: help install install-dev test lint figures reproduce all clean distclean

help:
	@echo "Targets:"
	@echo "  install       Install runtime dependencies into the active environment"
	@echo "  install-dev   Install runtime + test dependencies"
	@echo "  test          Run the full pytest suite"
	@echo "  figures       Regenerate all paper figures into figures/"
	@echo "  reproduce     Execute the end-to-end notebook reproduction"
	@echo "  all           install-dev + test + figures"
	@echo "  clean         Remove __pycache__ and build artifacts"
	@echo "  distclean     clean + remove the virtualenv"

install:
	$(PIP) install -r requirements.txt

install-dev: install
	$(PIP) install pytest

test:
	$(PYTEST) tests/ -v

lint:
	$(PYTHON) -m py_compile src/*.py tests/*.py

figures:
	$(PYTHON) -c "from src.data_loader import load_sp500_returns; from src.plotting import generate_all_figures; _, r = load_sp500_returns(); generate_all_figures(r, figures_dir='figures')"

reproduce:
	jupyter nbconvert --to notebook --execute notebooks/reproduce_paper.ipynb \
	  --output reproduce_paper.executed.ipynb

all: install-dev test figures

clean:
	rm -rf src/__pycache__ tests/__pycache__ .pytest_cache
	rm -f notebooks/reproduce_paper.executed.ipynb

distclean: clean
	rm -rf $(VENV)
