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

## Compiled PDF

The compiled PDF of record, `The_Probability_of_Beating_the_Market.pdf`, is committed alongside the source so the cited artifact is available directly from the repository. The LaTeX source remains authoritative; rebuild as described above to regenerate the PDF. See `../CHANGELOG.md` for the revision history across drafts.
