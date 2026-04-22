# `paper/` — The working paper

## Published / archived versions

- **DOI (canonical, citable):** [10.5281/zenodo.19688805](https://doi.org/10.5281/zenodo.19688805) — Zenodo
- **SSRN:** [abstract 6625558](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6625558)

Cite the DOI. The SSRN URL is the finance-community discovery venue.

## Authoritative source

`The_Probability_of_Beating_the_Market.tex` is the authoritative source for the paper.

### Building on Overleaf (recommended)

1. Upload `The_Probability_of_Beating_the_Market.tex` to a new Overleaf project (or copy-paste the content).
2. Overleaf will detect `\documentclass{elsarticle}` and pull the template from CTAN automatically.
3. Click **Recompile**. The PDF appears in the right pane.

### Building locally

```bash
cd paper
pdflatex -interaction=nonstopmode The_Probability_of_Beating_the_Market.tex
pdflatex -interaction=nonstopmode The_Probability_of_Beating_the_Market.tex
```

TeX Live 2022 or later. Required packages (all standard): `elsarticle`, `pgfplots`, `booktabs`, `amsmath`, `amssymb`, `hyperref`, `natbib`.

## `archive/`

`archive/The_Probability_of_Beating_the_Market_2025draft.pdf` is the pre-refactor 2025 working draft, preserved for reference because earlier citations point at it. The 2026 refactor (see `../CHANGELOG.md`) corrected the arithmetically inconsistent confidence interval in §4.1, upgraded the bootstrap to Politis–Romano stationary, added the vintage-robustness and Berk–Green analyses, and expanded the literature engagement. **Do not cite the archived draft for results that the current TeX supersedes** — use the current TeX for slope CIs, bootstrap methodology, rolling-window variance decomposition, and the mixed-population posterior.

## Why no current PDF is committed

Compiled artifacts are not version-controlled because the TeX build environment (TeX Live version, pdflatex settings) can produce byte-different PDFs from identical source. The TeX source is the canonical deliverable; users reproduce the PDF locally or via Overleaf.
