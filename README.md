<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white" alt="SciPy">
  <img src="https://img.shields.io/badge/LaTeX-008080?style=for-the-badge&logo=latex&logoColor=white" alt="LaTeX">
  <img src="https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white" alt="Jupyter">
  <img src="https://img.shields.io/badge/Reproducible-9AB500?style=for-the-badge&logo=github&logoColor=white" alt="Reproducible">
</p>

<h1 align="center">The Probability of Beating the Market</h1>

<p align="center">
  <strong>A Quantitative Analysis of Active Fund Performance Against the S&amp;P 500</strong><br>
  Code, data, and LaTeX source accompanying the working paper by Marius &ldquo;Mal&rdquo; Castillo.
</p>

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.19688805"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.19688805.svg" alt="DOI"></a>
  <a href="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6625558"><img src="https://img.shields.io/badge/SSRN-6625558-003366?style=flat-square" alt="SSRN"></a>
  <img src="https://img.shields.io/badge/Tests-18%20passing-brightgreen?style=flat-square" alt="Tests">
  <a href="https://github.com/mal0ware/sp500-active-management-analysis/actions/workflows/ci.yml"><img src="https://github.com/mal0ware/sp500-active-management-analysis/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="License">
  <img src="https://img.shields.io/badge/Status-working%20paper-orange?style=flat-square" alt="Status">
  <img src="https://img.shields.io/badge/Reproducible-seed%3D42-9AB500?style=flat-square" alt="Deterministic">
</p>

<p align="center">
  <strong>📄 <a href="https://doi.org/10.5281/zenodo.19688805">Read the paper on Zenodo (DOI)</a> &nbsp;·&nbsp; <a href="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6625558">View on SSRN</a></strong>
</p>

## Abstract

This repository contains the reproducible code, original dataset, and LaTeX source for the working paper *The Probability of Beating the Market: A Quantitative Analysis of Active Fund Performance Against the S&P 500*. The paper synthesizes two independent aggregate datasets, the SPIVA U.S. Scorecards (S&P Dow Jones Indices, 2002 to 2025) and the Morningstar Active/Passive Barometer (2003 to 2025). It cross-validates them against an original 97-year dataset of S&P 500 total returns (1928 to 2024, Damodaran/NYU Stern) and contributes five simulation-based analyses that quantify the probability of active outperformance over varying horizons.

The central empirical claim: over 20 years, approximately 94% of U.S. large-cap active funds underperform (SPIVA), and only 7 to 8% both survive and beat the passive composite (Morningstar). Bootstrap simulations on real historical returns recover the SPIVA trajectory at zero assumed skill. A mixed-population simulation shows the central ex ante identification problem for active investors: top-quartile past performance implies only a ~26% posterior probability of genuine skill.

The paper is published as a working paper on Zenodo ([DOI: 10.5281/zenodo.19688805](https://doi.org/10.5281/zenodo.19688805)) and SSRN ([SSRN abstract ID: 6625558](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6625558)). The authoritative LaTeX source is [`paper/The_Probability_of_Beating_the_Market.tex`](paper/The_Probability_of_Beating_the_Market.tex), and [`paper/README.md`](paper/README.md) has the build instructions.

## Table of contents

- [Key results](#key-results)
- [Methodology at a glance](#methodology-at-a-glance)
- [Repository structure](#repository-structure)
- [Quick start](#quick-start)
- [Reproducing the paper](#reproducing-the-paper)
- [API reference](#api-reference)
- [Data](#data)
- [Tests](#tests)
- [Figures](#figures)
- [Methodological notes](#methodological-notes)
- [What changed in the refactor](#what-changed-in-the-refactor)
- [Limitations](#limitations)
- [Citation](#citation)
- [License](#license)
- [Contact](#contact)

## Key results

| # | Analysis | Headline | Precision |
|---|---|---|---|
| **1** | Log-linear decay fit | U(t) ≈ 63.2 + 10.16 · ln(t) | R² = 0.980 · OLS t-CI [8.12, 12.20] · bootstrap 95% CI [8.89, 12.79] |
| **2** | Stationary-bootstrap horizon sweep | Zero-skill 10y / 20y underperformance: ≈70% / ≈77% | Subsample SE ≈ 0.2 pp |
| **3** | Rolling-window regime decomposition | Regime-invariance: residual variance statistically indistinguishable from zero | Total SD 0.60 pp ≈ √(MC variance) |
| **4** | Cross-validation SPIVA vs. Morningstar | 13% vs. 7% 10-year success rates reconciled via methodology | Convergent on direction and monotonicity |
| **5** | Mixed-population skill identification | Top-quartile skilled share: **26.3%** vs. 10% base rate | SE 0.08 pp across 50 trials · prior-sensitive |
| **6** | Vintage robustness of the decay model | Slope ranges from −1.3 (2010) to 11.9 (2020); stabilizes post-2015 | Mean absolute 2015→2024 OOS residual: 2.93 pp |
| **7** | Berk-Green capacity-decay extension | Top-quartile skilled share falls from 26% → **19%** at κ=0.50 (7-yr α half-life) | Approaches 10% base rate as κ → 2 |

All values above are reproducible from `seed=42`. `requirements.txt` sets minimum versions and does not pin them, so the last digit of a simulated figure can differ between NumPy releases. The GitHub Actions workflow checks on every push that the headline numbers stay inside their expected ranges.

## Methodology at a glance

```
                   ┌────────────────────────────────────────┐
                   │   TWO INDEPENDENT AGGREGATE SOURCES     │
                   │  SPIVA (S&P DJI)  +  Morningstar APB    │
                   └────────────────┬───────────────────────┘
                                    │ synthesis + cross-validation
                   ┌────────────────▼───────────────────────┐
                   │  ORIGINAL DATASET: 97 yrs S&P 500 TR    │
                   │  1928–2024 Damodaran/NYU Stern          │
                   │  μ=11.8%, σ=19.4%, median=14.8%         │
                   └────────────────┬───────────────────────┘
                                    │
       ┌──────────────┬─────────────┼──────────────┬─────────────┐
       ▼              ▼             ▼              ▼             ▼
  ┌──────────┐  ┌───────────┐  ┌─────────┐  ┌───────────┐  ┌──────────┐
  │ Log-lin  │  │ Stationary│  │ Rolling │  │ Mixed pop │  │ Cross-   │
  │ regress. │  │ bootstrap │  │ windows │  │ sim (skill│  │ validate │
  │ + boot-  │  │ (Politis- │  │ w/ ANOVA│  │ identif.) │  │ vs Morn- │
  │ strap CI │  │ Romano)   │  │ decomp. │  │ + prior   │  │ ingstar  │
  └──────────┘  └───────────┘  └─────────┘  │ sensit.   │  └──────────┘
                                             └───────────┘
```

The pipeline is simulation-based and makes no direct skill estimate from CRSP fund-level data. Instead, we simulate a stylized fund population under explicit $(\alpha, \sigma_\alpha, \text{fee})$ priors and show how those priors combine with real S&P 500 return distributions to reproduce the observed SPIVA/Morningstar outcomes.

## Repository structure

```
sp500-active-management-analysis/
├── data/
│   ├── sp500_total_returns_1928_2024.csv   97-yr dataset (Damodaran/NYU)
│   └── rolling_window_results.csv          Pre-computed rolling-window output
├── src/
│   ├── __init__.py                         Package exports
│   ├── data_loader.py                      CSV → (years, returns) loader
│   ├── regression.py                       Analysis 1: OLS + pairs bootstrap + LOO
│   ├── bootstrap.py                        Fixed-horizon circular bootstrap (legacy)
│   ├── stationary_bootstrap.py             Politis–Romano (1994) + subsample SE
│   ├── rolling_window.py                   Rolling-window w/ MC variance decomposition
│   ├── mixed_population.py                 Skill-identification simulation + trial SE
│   ├── cross_validation.py                 SPIVA vs. Morningstar tables
│   └── plotting.py                         Figures 1–3
├── notebooks/
│   └── reproduce_paper.ipynb               End-to-end paper reproduction
├── figures/
│   ├── figure_1_loglinear_fit.png
│   ├── figure_2_bootstrap_underperformance.png
│   └── figure_3_buffett_seides.png
├── tests/
│   └── test_analyses.py                    18 pytest tests covering all core outputs
├── paper/
│   ├── The_Probability_of_Beating_the_Market.tex   Authoritative LaTeX source
│   ├── The_Probability_of_Beating_the_Market.pdf   Compiled paper
│   └── README.md                                   Build instructions
├── .github/workflows/ci.yml                Python 3.10/3.11/3.12 test matrix
├── Makefile                                install / test / figures / paper / all
├── requirements.txt
├── CHANGELOG.md                            Versioned change log across drafts
├── CONTRIBUTING.md                         PR / replication / correction guide
├── SECURITY.md                             Responsible-disclosure policy
├── LICENSE                                 MIT
└── README.md                               You are here
```

## Quick start

### Prerequisites

- Python 3.10+ (tested on 3.10, 3.11, 3.12)
- NumPy ≥ 1.24, SciPy ≥ 1.10, matplotlib ≥ 3.7, Jupyter ≥ 1.0, pytest ≥ 7.4

### Install

```bash
git clone https://github.com/mal0ware/sp500-active-management-analysis.git
cd sp500-active-management-analysis
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### One-shot reproduction

```bash
make all                    # install + test + figures
make all PYTHON=python      # Windows, where the interpreter is not called python3
```

Or run the reproduction notebook:

```bash
jupyter notebook notebooks/reproduce_paper.ipynb
```

Run all cells from top to bottom. Total runtime is about 1 to 2 minutes on a laptop. The paper PDF is built separately, on Overleaf (paste in the TeX) or with any local TeX Live install; see `paper/README.md`.

### Run tests

```bash
pytest tests/ -v
```

Expected: 18 passing.

## Reproducing the paper

Every numeric claim in the paper is tied to a function call in `src/`:

| Paper section | Table / Figure | Call |
|---|---|---|
| §4.1 Log-linear fit | Eq. 4, Fig. 1 | `regression.fit_log_linear()` |
| §4.1 Pairs bootstrap CI | Eq. 6 | `regression.pairs_bootstrap_slope(seed=42)` |
| §4.1 LOO diagnostics | text | `regression.leave_one_out_slopes()` |
| §4.2 Horizon sweep | Fig. 2 | `bootstrap.horizon_sweep(returns, [1,5,10,20,30], gross_alpha=0.00)` |
| §4.2 Sensitivity grid | Table 2 | `bootstrap.sensitivity_grid(returns, [.005,.01,.02], [.03,.05,.07])` |
| §4.2 Stationary bootstrap | text | `stationary_bootstrap.stationary_bootstrap_fund_performance(returns)` |
| §4.2 Subsample SE | text | `stationary_bootstrap.stationary_bootstrap_se_by_subsampling(returns, h, α)` |
| §4.3 Rolling window + decomp. | text | `rolling_window.rolling_window_analysis(years, returns)` |
| §4.4 Mixed population | Table 3, text | `mixed_population.simulate_mixed_population(returns, seed=42)` |
| §4.7 Vintage robustness | Table 4, text | `vintage_robustness.vintage_robustness_analysis()` |

### Programmatic example

```python
from src.data_loader import load_sp500_returns
from src.regression import fit_log_linear, pairs_bootstrap_slope
from src.stationary_bootstrap import stationary_bootstrap_se_by_subsampling
from src.mixed_population import simulate_mixed_population

years, returns = load_sp500_returns()

# Analysis 1 — log-linear fit with bootstrap CI
fit = fit_log_linear()
boot = pairs_bootstrap_slope(n_resamples=10_000, seed=42)
print(f"β = {fit.slope:.2f}  R² = {fit.r_squared:.3f}")
print(f"OLS  95% CI: [{fit.slope_ci_low:.2f}, {fit.slope_ci_high:.2f}]")
print(f"Boot 95% CI: [{boot.slope_ci_low:.2f}, {boot.slope_ci_high:.2f}]")

# Analysis 2 — stationary bootstrap with SE
rate, se = stationary_bootstrap_se_by_subsampling(
    returns, horizon=10, gross_alpha=0.0, seed=42
)
print(f"Zero-skill 10y underperformance: {rate*100:.1f}% ± {se*100:.2f}pp")

# Analysis 4 — mixed population with CI
mp = simulate_mixed_population(returns, n_trials=50, seed=42)
print(mp.summary())
```

Expected output (`seed=42`). The zero-skill line printed `69.6% ± 0.12pp` when re-run on Python 3.13 with a current NumPy; the other lines matched exactly:

```
β = 10.16  R² = 0.980
OLS  95% CI: [8.12, 12.20]
Boot 95% CI: [8.89, 12.79]
Zero-skill 10y underperformance: 69.7% ± 0.16pp
Skilled beat rate:           76.5%
Unskilled beat rate:         30.6%
Top-quartile skilled share:  26.3% (SE 0.08pp, 95% CI [25.4%, 27.4%])
Base rate in population:     10.0%
```

## API reference

### `data_loader`
- `load_sp500_returns(path=DEFAULT_RETURNS_FILE) -> (years, returns)`: load the 97-year Damodaran dataset.
- `summary_stats(returns) -> dict`: mean, std, median, min, max, n.

### `regression`
- `fit_log_linear(points=SPIVA_LARGE_CAP) -> LogLinearFit`: OLS fit with `t`-interval CI.
- `pairs_bootstrap_slope(points, n_resamples, seed) -> PairsBootstrapResult`: non-parametric 95% CI.
- `leave_one_out_slopes(points)`: LOO slope/R² diagnostics.
- `fit_exponential_saturation(points)`, `fit_power(points)`: competing functional forms.

### `bootstrap`
- `bootstrap_fund_performance(returns, n_funds, horizon, gross_alpha, alpha_vol, fund_fee, index_fee, rng)`: fixed-horizon circular bootstrap. This is the 2025 legacy method; use `stationary_bootstrap` for new work.
- `sensitivity_grid(returns, alphas, tracking_errors, horizon, n_funds, seed)`: 2D sensitivity table. Each cell uses an independent RNG via `SeedSequence.spawn`.
- `horizon_sweep(returns, horizons, gross_alpha, n_funds, seed)`: data for Figure 2.

### `stationary_bootstrap`
- `sample_stationary_path(returns, horizon, p, rng)`: Politis-Romano stationary bootstrap sampler (geometric block length, mean 1/p).
- `stationary_bootstrap_fund_performance(returns, n_funds, horizon, gross_alpha, …)`: underperformance estimator.
- `stationary_bootstrap_se_by_subsampling(returns, horizon, gross_alpha, n_replicates, …)`: dependence-aware SE by independent-stream subsampling.
- `optimal_block_length(returns)`: n^(1/3) rule-of-thumb calibration.

### `rolling_window`
- `rolling_window_analysis(years, returns, window_length, …) -> RollingWindowResults`: per-window simulated underperformance plus ANOVA variance decomposition (`.regime_variance`, `.monte_carlo_variance`).

### `mixed_population`
- `simulate_mixed_population(returns, n_skilled, n_unskilled, skilled_alpha, …) -> MixedPopulationResults`: Bayesian-style skill-identification simulation with cross-trial SE and CI.

### `cross_validation`
- `LARGE_CAP_10YR` dict, `TIME_HORIZON_COMPARISON` list, `render_cross_validation_table()`, `render_horizon_table()`.

### `vintage_robustness`
- `SPIVA_VINTAGES`: dict mapping vintage year to a list of (horizon, underperformance%) pairs.
- `fit_vintage(points)`: per-vintage log-linear fit; returns `None` when n < 3.
- `vintage_robustness_analysis(vintages, early_vintage, late_vintage) -> VintageRobustnessResult`: cross-vintage slope stability and out-of-sample residuals.
- `summarize(result) -> str`: human-readable summary table.

### `berk_green`
- `simulate_with_capacity_decay(returns, kappa, …) -> BerkGreenResult`: Analysis 4 with Berk-Green α_t = α_0·exp(−κ·AUM/AUM*) and flows-chase-alpha AUM dynamics.
- `kappa_sweep(returns, kappas, seed, n_trials)`: sweeps the decay strength and produces the κ sensitivity table in Analysis 8.

### `plotting`
- `plot_figure_1(fit, output_path)`, `plot_figure_2(returns, output_path)`, `plot_figure_3(output_path)`, `generate_all_figures(returns, figures_dir)`.

## Data

### `data/sp500_total_returns_1928_2024.csv`

Two columns: `year` (int, 1928 to 2024) and `sp500_total_return` (decimal, e.g. `0.4381` for +43.81%). Returns are total returns with dividends reinvested. Source: [Aswath Damodaran's NYU Stern historical returns database](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html).

Descriptive statistics (reproducible via `summary_stats`):

| Statistic | Value |
|---|---|
| N | 97 |
| Mean | 11.80% |
| Std. dev. (population) | 19.40% |
| Median | 14.82% |
| Minimum | −43.84% (1931) |
| Maximum | +52.56% (1954) |
| Full-sample CAGR 1928-2024 | 9.94% |
| Post-1957 CAGR | 10.49% |

### `data/rolling_window_results.csv`

Pre-computed output of `rolling_window_analysis` at `n_sims=5000, seed=42`: 59 rows of `(start_year, end_year, skilled_manager_underperformance_pct)`. The code can regenerate it; the file is included for convenience.

## Tests

The `tests/` directory verifies:

- Dataset shape, sort order, and descriptive statistics.
- Log-linear coefficients within ± 0.5 (slope) and ± 1.0 (intercept) of paper values.
- Competing-model R² > 0.95.
- Bootstrap rates in [0, 1] and within sampling-noise bands around paper values.
- Rolling-window mean in [40%, 50%] and 59 windows.
- Mixed-population top-quartile skilled share strictly above the 10% base rate.

Run with:

```bash
pytest tests/ -v        # 18 tests
```

## Figures

| File | Caption | Generated by |
|---|---|---|
| `figures/figure_1_loglinear_fit.png` | SPIVA log-linear fit with bootstrap 95% CI band | `plotting.plot_figure_1()` |
| `figures/figure_2_bootstrap_underperformance.png` | Bootstrap underperformance at α ∈ {0, 1%, 2%} across horizons | `plotting.plot_figure_2(returns)` |
| `figures/figure_3_buffett_seides.png` | Buffett-Seides cumulative returns, 2008-2017 | `plotting.plot_figure_3()` |

To regenerate all figures:

```python
from src.data_loader import load_sp500_returns
from src.plotting import generate_all_figures
_, returns = load_sp500_returns()
generate_all_figures(returns, figures_dir="figures")
```

## Methodological notes

### Why a stationary bootstrap and not a fixed-block bootstrap

The original working-draft code drew a single random start index per simulated fund and walked forward with modular wraparound. In effect, that is a circular rotation with block length equal to the horizon, which is neither a Künsch (1989) moving-block bootstrap nor a Politis-Romano (1994) stationary bootstrap. We keep the legacy routine in `bootstrap.py` so earlier results still reproduce. New work should use `stationary_bootstrap.py`, which draws geometric-length blocks with mean calibrated to n^(1/3) ≈ 4.6 years for our n=97. The two methods give underperformance rates within ~1 pp of each other, but the stationary version is the more defensible method.

### Why we report both OLS and bootstrap CIs for the log-linear slope

The n=6 SPIVA horizon points are non-independent (they share overlapping fund cohorts and calendar years), so the classical OLS t-interval understates standard error. We report the OLS interval [8.12, 12.20] for completeness and the pairs-bootstrap interval [8.89, 12.79] as our preferred CI. The paper's 2025 working draft reported β = 10.1 ± 1.3 with R² = 0.987, which is arithmetically inconsistent with the published data (the triple implies β in [8.48, 11.72] at R² = 0.987, or R² ≈ 0.992 at CI ± 1.3). The refactor replaces these with correct, self-consistent values.

### Why we decomposed the rolling-window variance

At `n_sims=5000` and p ≈ 0.46, within-window binomial MC variance is ≈ 0.496 pp². The observed cross-window variance is ≈ 0.36 pp². The noise-corrected regime variance is therefore ≈ 0, which makes the paper's stability claim stronger.

### Why the mixed-population "26%" is prior-sensitive

The posterior P(skilled | top-quartile) depends on the assumed prior (10% skilled, α=2%, σ_α=5%). Under alternative priors calibrated to Fama-French (2010) or Barras-Scaillet-Wermers (2010) right-tail estimates (5% skilled at α=3%), the posterior falls to ~17%. Under a "more skill, weaker signal" calibration (20% skilled at α=1%), it rises to ~41%. The qualitative finding, that top-quartile past performance is a meaningful but weak signal, holds under all plausible priors.

## What changed in the refactor

Summary of changes from the 2025 working draft (pre-peer-review) to the current version:

| Area | 2025 working draft | Current |
|---|---|---|
| Log-linear CI | β = 10.1 ± 1.3 with R² = 0.987 (arithmetically inconsistent) | β = 10.16, R² = 0.980, OLS CI [8.12, 12.20], bootstrap CI [8.89, 12.79] |
| Bootstrap | Circular rotation with block = horizon | Stationary bootstrap (Politis-Romano) + subsample SE |
| Sensitivity grid | Shared RNG across cells | Independent RNG per cell via `SeedSequence.spawn` |
| Rolling window | Reported raw cross-window SD as stability metric | ANOVA decomposition; noise-corrected regime variance ≈ 0 |
| Mixed population | Point estimate only | Point estimate + cross-trial SE + 95% CI + prior-sensitivity table |
| Source decomposition (§4.6) | Presented as causal attribution | Recast as scenario/literature-bounds exercise |
| Literature | 25 refs, missing Fama-French 2010, Berk-Green, Kosowski et al., Barras et al., Cremers-Petajisto, Carhart | 37 refs, full skill-vs-luck literature engaged |
| Framing | "five original analyses" | Synthesis + simulation-based illustrations |
| Practical implications | Retail-focused | Adds SMA/institutional fee tiers, active-share signals, endowment context |
| Figure 3 (Buffett) | Illustrative hedge fund series did not match cited 24% | Path calibrated to documented 2008 = −23.9% and endpoint = +24% |

All changes are diffable in git history.

## Limitations

These are copied from paper §8 and apply equally to the code:

1. **Simulated, not observed, fund returns.** The bootstrap applies stylized alpha assumptions to real market returns; it does not use CRSP fund-level data. Direct validation would require manager-level data.
2. **No proprietary data.** All analyses rely on publicly reported aggregates.
3. **U.S. large-cap bias.** Strongest conclusions apply to U.S. large-cap public equity; small-cap, international, emerging, and private-market success rates differ materially.
4. **Index self-reconstitution.** The S&P 500 is actively managed by the S&P Index Committee; returns embed "passive skill" from rules-based reconstitution.
5. **Temporal specificity.** The 2010s and early 2020s featured structurally low dispersion, low vol, and mega-cap concentration, conditions that disadvantage active stock pickers.
6. **Small n in §4.1.** The log-linear fit uses six overlapping-cohort SPIVA points; no valid asymptotic inference is available. Bootstrap CIs are reported as the honest alternative.
7. **Gaussian alpha.** The simulation uses i.i.d. Gaussian alpha shocks; empirical fund tracking errors have autocorrelation and heavy tails.
8. **No fund survivorship in simulation.** Within-bootstrap funds are not closed before horizon end; SPIVA already captures empirical attrition.

## Citation

If you use this code, data, or the paper's results, please cite:

**Plain text (preferred, DOI-based):**

> Castillo, M. (2026). *The Probability of Beating the Market: A Quantitative Analysis of Active Fund Performance Against the S&P 500*. Working paper, The Mal0ss Network. Zenodo. https://doi.org/10.5281/zenodo.19688805

**BibTeX:**

```bibtex
@techreport{castillo2026probability,
  author      = {Castillo, Marius},
  title       = {The Probability of Beating the Market: A Quantitative Analysis of
                 Active Fund Performance Against the S\&P 500},
  institution = {The Mal0ss Network},
  year        = {2026},
  type        = {Working paper},
  doi         = {10.5281/zenodo.19688805},
  url         = {https://doi.org/10.5281/zenodo.19688805},
  note        = {SSRN abstract 6625558}
}
```

If you cite a specific analysis, please reference both the paper section and the `src/` module so downstream readers can locate the implementation.

## License

MIT. See [LICENSE](LICENSE).

The 97-year S&P 500 total returns dataset in `data/sp500_total_returns_1928_2024.csv` is compiled from [Damodaran's NYU Stern historical returns database](https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histretSP.html), which is publicly available for educational and research use. SPIVA and Morningstar figures cited in the paper come from their respective publishers. Only aggregate figures are used, and no raw data is redistributed.

## Contact

Marius "Mal" Castillo · mal0ss.network@gmail.com

Feedback, replication attempts, and pull requests are welcome via GitHub issues. This is a working paper. Future revisions will address the open items listed in §8 of the paper, particularly (i) direct fund-level replication on CRSP data, (ii) a GARCH-t alpha specification, and (iii) out-of-sample vintage testing of the log-linear decay model.
