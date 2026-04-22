# Changelog

All notable changes to this paper and its accompanying code are documented here.
Versioning follows the paper's working-draft cycle; code-level changes use semver within a draft.

## [2026.04-r1] — 2026-04-22 — Publication

Paper archived and made publicly citable.

- **Zenodo DOI**: [10.5281/zenodo.19688805](https://doi.org/10.5281/zenodo.19688805) (canonical citation).
- **SSRN**: abstract [6625558](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6625558) (under SSRN editorial screening as of publication date).
- README badge row, citation block, and paper-folder README updated to reference the DOI and SSRN ID.
- TeX first-page footnote added with DOI, SSRN abstract, and code-repo URL.

No content changes to the paper or code from the 2026.04 peer-review refactor below — this tag marks the archival event only.

## [2026.04] — 2026-04-21 — Peer-review refactor

Major revision incorporating feedback from four independent peer reviewers (senior academic economist, quant researcher, buy-side CIO, econometrics referee). The paper retains its central thesis and all qualitative findings; the quantitative precision claims have been tightened and the literature substantially broadened.

### Paper (`paper/The_Probability_of_Beating_the_Market.tex`)

**Added**
- Full literature engagement with Jensen (1968), Malkiel (1995), Gruber (1996), Carhart (1997), Wermers (2000), Pástor & Stambaugh (2002), Berk & Green (2004), Kosowski, Timmermann, Wermers & White (2006), Cremers & Petajisto (2009), Fama & French (2010), Barras, Scaillet & Wermers (2010), Benjamini & Hochberg (1995), Harvey, Liu & Zhu (2016), Politis & Romano (1994), Politis & White (2004), Künsch (1989), Pástor, Stambaugh & Taylor (2015), and Fama & French (2015).
- Section 4.7: out-of-sample vintage-robustness analysis of the log-linear fit across SPIVA vintages 2010, 2012, 2015, 2020, and 2024. Reveals slope instability pre-2015; convergence post-2015.
- Section 4.8: Berk-Green capacity-decay extension of the mixed-population simulation. Under canonical κ=0.50 (α half-life ~7 years) the top-quartile-skilled posterior falls from 26.3% to ~19%; under κ=2.0 it approaches the 10% base rate.
- Prior-sensitivity table for the mixed-population posterior (Table 3).
- Institutional implementation guidance: SMA vs. mutual-fund fee tiers, active-share thresholds, Berk-Green capacity discipline, endowment/access context.
- Fund-of-funds double-fee note on Buffett-Seides.

**Changed**
- Log-linear CI: replaced the arithmetically inconsistent β = 10.1 ± 1.3 / R² = 0.987 with self-consistent β = 10.16, R² = 0.980, OLS t-interval [8.12, 12.20], and pairs-bootstrap 95% percentile CI [8.89, 12.79]. LOO diagnostics added.
- Bootstrap methodology: redescribed as **stationary bootstrap** (Politis-Romano 1994) with geometric block length calibrated to n^(1/3) ≈ 4.6 years, rather than the circular-rotation scheme of the 2025 draft.
- Sensitivity grid (Table 2): each cell now uses an independent RNG stream via `SeedSequence.spawn`, not a shared generator.
- Rolling-window analysis: added ANOVA variance decomposition showing that noise-corrected regime variance is statistically indistinguishable from zero. Framed as descriptive, not a standard error.
- Mixed-population analysis (4.4): made prior sensitivity explicit; added cross-trial SE and 95% CI; noted that σ_α is type-dependent in practice.
- Source decomposition (4.6): recast from implicit-causal attribution to explicit scenario-bounds exercise grounded in separately cited literature.
- Figure 3 (Buffett-Seides): hedge-FoF series recalibrated to the documented 2008 drawdown (−23.9%) and the cited 2017 endpoint (+24% cumulative).
- Framing: removed "original analyses" language that implied asset-pricing novelty; re-presented as synthesis + simulation-based illustration situated downstream of the Fama-French / Kosowski et al. / Barras et al. literature.

**Removed**
- Dangling references that were present in the 2025 draft bibliography but never cited in-text: LCH Investments (2024), Zuckerman (2019).
- Implicit causal decomposition language from §4.6.

**Fixed**
- Morningstar 2026 citation corrected to a real publication date.
- All in-text figures now match reproducible code output under `seed=42`.

### Code (`src/`)

**Added**
- `src/stationary_bootstrap.py` — Politis-Romano (1994) stationary bootstrap with geometric block lengths and a dependence-aware subsample SE routine.
- `src/vintage_robustness.py` — cross-vintage log-linear fit comparison and out-of-sample residual diagnostics.
- `src/berk_green.py` — capacity-decay extension of the mixed-population simulation; `simulate_with_capacity_decay` and `kappa_sweep`.
- `regression.pairs_bootstrap_slope()` — non-parametric 95% CI via pairs resampling of the 6 SPIVA points.
- `regression.leave_one_out_slopes()` — LOO diagnostics for slope stability.
- `rolling_window.RollingWindowResults.regime_variance` — noise-corrected cross-window variance (ANOVA decomposition).
- `mixed_population.MixedPopulationResults.top_quartile_skilled_se` and `.top_quartile_skilled_ci_low/high`.
- Five new pytest cases covering pairs bootstrap, stationary bootstrap, vintage robustness, Berk-Green baseline, and Berk-Green decay monotonicity. Total: 18 tests.

**Changed**
- `bootstrap.sensitivity_grid()` now uses independent per-cell RNG streams via `SeedSequence.spawn` (NumPy ≥ 1.25).
- `mixed_population.simulate_mixed_population()` returns an expanded result object with uncertainty quantification.
- `rolling_window.rolling_window_analysis()` returns `monte_carlo_variance` alongside the per-window rates.

**Kept for backward compatibility**
- The legacy `bootstrap.bootstrap_fund_performance()` circular-rotation function is preserved so earlier papers and citations continue to reproduce their reported numbers. New work should prefer `stationary_bootstrap`.

### Infrastructure

**Added**
- `Makefile` for push-button reproduction (`make install-dev test figures paper`).
- `CHANGELOG.md` (this file).
- `CONTRIBUTING.md` — contribution guidelines.
- `SECURITY.md` — responsible disclosure.
- `.github/workflows/ci.yml` — GitHub Actions test matrix on Python 3.10/3.11/3.12.

**Changed**
- `README.md` fully rewritten in research-repo style with badges, architecture diagram, API reference, methodology notes, and a diff table of what changed in the refactor.

## [2025.12] — 2025 — Initial working draft

Original five-analysis paper (log-linear fit, block bootstrap, rolling windows, cross-validation, mixed-population simulation). Shipped with 13 pytest tests, reproducible figures, and a `README.md` with a "Known Discrepancies" section that openly flagged several numerical mismatches between the paper and code — the honest practice that made the 2026 refactor straightforward to scope.
