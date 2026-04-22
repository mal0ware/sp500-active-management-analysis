"""
Sanity tests for the core analyses.

These tests verify that:
- The dataset loads with the expected shape and statistics.
- The log-linear regression produces sensible coefficients.
- The bootstrap simulation returns valid probabilities in [0, 1].
- The rolling-window and mixed-population simulations run without error
  and produce results within reasonable bounds.

Run with:  pytest tests/
"""
from __future__ import annotations

import numpy as np
import pytest

from src.bootstrap import bootstrap_fund_performance, horizon_sweep
from src.data_loader import load_sp500_returns, summary_stats
from src.mixed_population import simulate_mixed_population
from src.regression import (
    SPIVA_LARGE_CAP,
    fit_exponential_saturation,
    fit_log_linear,
    fit_power,
)
from src.rolling_window import rolling_window_analysis


# ---------------------------------------------------------------------------
# Data loader
# ---------------------------------------------------------------------------
def test_dataset_shape():
    years, returns = load_sp500_returns()
    assert len(years) == 97
    assert len(returns) == 97
    assert years[0] == 1928
    assert years[-1] == 2024


def test_dataset_statistics():
    """Paper reports: mean 11.8%, std 19.4%, median 14.8%."""
    _, returns = load_sp500_returns()
    stats = summary_stats(returns)
    assert stats["mean"] == pytest.approx(0.118, abs=0.001)
    assert stats["std"] == pytest.approx(0.194, abs=0.001)
    assert stats["median"] == pytest.approx(0.148, abs=0.001)


def test_dataset_is_sorted():
    years, _ = load_sp500_returns()
    assert years == sorted(years)


# ---------------------------------------------------------------------------
# Regression (Analysis 1)
# ---------------------------------------------------------------------------
def test_log_linear_fit_basic():
    fit = fit_log_linear()
    # Paper reports slope 10.1 ± 1.3, intercept near 63.9.
    assert fit.slope == pytest.approx(10.1, abs=0.5)
    assert fit.intercept == pytest.approx(63.5, abs=1.0)
    assert fit.r_squared > 0.97
    assert fit.slope_ci_low < fit.slope < fit.slope_ci_high
    assert fit.n_obs == 6
    assert fit.dof == 4


def test_log_linear_predictions_monotonic():
    fit = fit_log_linear()
    preds = [fit.predict(t) for t in [1, 3, 5, 10, 15, 20]]
    assert preds == sorted(preds), "Predictions must increase with horizon"


def test_competing_models_fit_well():
    _, exp_r2 = fit_exponential_saturation()
    _, power_r2 = fit_power()
    assert exp_r2 > 0.95
    assert power_r2 > 0.95


# ---------------------------------------------------------------------------
# Bootstrap (Analysis 2)
# ---------------------------------------------------------------------------
def test_bootstrap_returns_valid_probability():
    _, returns = load_sp500_returns()
    rate = bootstrap_fund_performance(returns, n_funds=500, horizon=10, gross_alpha=0.01)
    assert 0.0 <= rate <= 1.0


def test_bootstrap_zero_skill_has_high_underperformance():
    """Zero-skill managers with positive fees should mostly underperform."""
    _, returns = load_sp500_returns()
    rng = np.random.default_rng(123)
    rate = bootstrap_fund_performance(
        returns, n_funds=2_000, horizon=20, gross_alpha=0.0, rng=rng
    )
    # Paper reports ~77% at 20y; allow room for sampling noise.
    assert 0.65 <= rate <= 0.85


def test_bootstrap_high_skill_outperforms():
    """α=3% managers should mostly beat the index."""
    _, returns = load_sp500_returns()
    rng = np.random.default_rng(123)
    rate = bootstrap_fund_performance(
        returns, n_funds=2_000, horizon=10, gross_alpha=0.03, rng=rng
    )
    assert rate < 0.2


def test_horizon_sweep_returns_dict():
    _, returns = load_sp500_returns()
    results = horizon_sweep(returns, horizons=[1, 5, 10], n_funds=500)
    assert set(results.keys()) == {1, 5, 10}
    assert all(0.0 <= v <= 1.0 for v in results.values())


# ---------------------------------------------------------------------------
# Rolling window (Analysis 3)
# ---------------------------------------------------------------------------
def test_rolling_window_basic():
    years, returns = load_sp500_returns()
    # Use a small n_sims for speed in CI. With fewer sims, Monte Carlo noise
    # inflates the cross-window std above the paper's 0.8% (which used 5,000
    # sims per window); 3% is a safe upper bound at 500 sims.
    result = rolling_window_analysis(
        years, returns, window_length=10, n_sims=500, seed=42
    )
    assert len(result.windows) == 59  # 1957-2024 with 10-year windows
    assert 40.0 < result.mean < 50.0  # Paper reports 45.6%
    assert result.std < 3.0  # Paper reports 0.8% at n_sims=5000


def test_rolling_window_all_percentages_valid():
    years, returns = load_sp500_returns()
    result = rolling_window_analysis(years, returns, n_sims=200, seed=42)
    assert all(0.0 <= p <= 100.0 for p in result.underperformance_pcts)


# ---------------------------------------------------------------------------
# Mixed population (Analysis 4)
# ---------------------------------------------------------------------------
def test_mixed_population_basic():
    _, returns = load_sp500_returns()
    # Small counts for fast test
    result = simulate_mixed_population(
        returns, n_skilled=100, n_unskilled=900, n_trials=5, seed=42
    )
    assert 0.0 <= result.skilled_beat_rate <= 1.0
    assert 0.0 <= result.unskilled_beat_rate <= 1.0
    assert 0.0 <= result.top_quartile_skilled_pct <= 1.0
    # Skilled should beat more often than unskilled
    assert result.skilled_beat_rate > result.unskilled_beat_rate
    # Top quartile should be enriched for skilled vs base rate
    assert result.top_quartile_skilled_pct > result.base_rate


# ---------------------------------------------------------------------------
# Pairs bootstrap (Analysis 1 extension)
# ---------------------------------------------------------------------------
def test_pairs_bootstrap_slope_converges_near_ols():
    from src.regression import fit_log_linear, pairs_bootstrap_slope

    ols = fit_log_linear()
    boot = pairs_bootstrap_slope(n_resamples=3_000, seed=42)
    # Median should be close to OLS slope; CI should contain OLS estimate
    assert abs(boot.slope_bootstrap_median - ols.slope) < 1.0
    assert boot.slope_ci_low < ols.slope < boot.slope_ci_high
    assert boot.n_resamples > 2_500  # degenerate resamples excluded


# ---------------------------------------------------------------------------
# Stationary bootstrap (Analysis 2 alternative)
# ---------------------------------------------------------------------------
def test_stationary_bootstrap_matches_legacy_qualitatively():
    from src.stationary_bootstrap import stationary_bootstrap_fund_performance

    _, returns = load_sp500_returns()
    rng = np.random.default_rng(42)
    result = stationary_bootstrap_fund_performance(
        returns, n_funds=2_000, horizon=10, gross_alpha=0.0, rng=rng
    )
    # Zero-skill 10y should land in the 60-80% range; paper reports ~69%
    assert 0.60 <= result.underperformance_rate <= 0.80
    assert result.mean_block_length > 1.0
    assert result.se > 0.0


# ---------------------------------------------------------------------------
# Vintage robustness (Analysis 7)
# ---------------------------------------------------------------------------
def test_vintage_robustness_runs():
    from src.vintage_robustness import vintage_robustness_analysis

    result = vintage_robustness_analysis()
    # At least three vintages have >= 3 points and thus produce fits
    assert len(result.vintage_fits) >= 3
    # Coefficient of variation is reported
    assert not np.isnan(result.slope_cv)
    # OOS residuals computed for every horizon in the 2024 vintage
    assert len(result.oos_residuals) == 6
    # Mean absolute residual is a finite non-negative number
    assert result.oos_mean_abs_residual >= 0.0
    assert result.oos_mean_abs_residual < 20.0  # sanity bound


# ---------------------------------------------------------------------------
# Berk-Green capacity decay (Analysis 8)
# ---------------------------------------------------------------------------
def test_berk_green_baseline_matches_no_decay():
    """kappa=0 should reproduce Analysis 4 within Monte Carlo noise."""
    from src.berk_green import simulate_with_capacity_decay

    _, returns = load_sp500_returns()
    result = simulate_with_capacity_decay(
        returns,
        n_skilled=200,
        n_unskilled=1800,
        kappa=0.0,
        n_trials=5,
        seed=42,
    )
    # With kappa=0 the decay is inactive, so we should be near the 26% baseline
    assert 0.18 < result.top_quartile_skilled_pct < 0.35
    assert result.base_rate == pytest.approx(0.10)


def test_berk_green_decay_reduces_skill_posterior():
    """Stronger decay should push the posterior toward the base rate."""
    from src.berk_green import kappa_sweep

    _, returns = load_sp500_returns()
    results = kappa_sweep(returns, kappas=[0.0, 2.0], n_trials=5, seed=42)
    # Zero-decay posterior should exceed strong-decay posterior
    assert (
        results[0.0].top_quartile_skilled_pct
        > results[2.0].top_quartile_skilled_pct
    )
    # Strong decay should approach the 10% base rate
    assert results[2.0].top_quartile_skilled_pct < 0.20
