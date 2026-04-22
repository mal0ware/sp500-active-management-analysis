"""
Stationary bootstrap (Politis and Romano, 1994) for S&P 500 return paths.

Replaces the fixed-block circular-rotation scheme in ``bootstrap.py`` with a
proper stationary bootstrap: block lengths are drawn i.i.d. from a geometric
distribution with mean 1/p, blocks are concatenated with wraparound, and the
resulting resample is strictly stationary for any p in (0, 1].

References:
    Politis, D.N. and Romano, J.P. (1994). The Stationary Bootstrap.
    Journal of the American Statistical Association, 89(428), 1303-1313.

    Politis, D.N. and White, H. (2004). Automatic block-length selection for
    the dependent bootstrap. Econometric Reviews, 23(1), 53-70.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def sample_stationary_path(
    returns: np.ndarray,
    horizon: int,
    p: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """
    Draw a single horizon-length return path via stationary bootstrap.

    Blocks have geometric length L ~ Geom(p) (mean 1/p) and random starts;
    blocks are concatenated with wraparound until ``horizon`` values are filled.
    """
    n = len(returns)
    out = np.empty(horizon, dtype=float)
    t = 0
    while t < horizon:
        block_len = int(rng.geometric(p))
        start = int(rng.integers(0, n))
        for k in range(block_len):
            if t >= horizon:
                break
            out[t] = returns[(start + k) % n]
            t += 1
    return out


def optimal_block_length(returns: np.ndarray) -> float:
    """
    Rule-of-thumb block mean for the stationary bootstrap on an annual series.

    For short annual records (n ~ 100), an analytic Politis-White calibration
    is unstable; we use the conservative default E[L] = n^(1/3) which gives
    a block mean of ~4.6 years on n=97 — consistent with empirical calibration
    of U.S. equity return autocorrelation at annual frequency.
    """
    return float(len(returns) ** (1.0 / 3.0))


@dataclass
class StationaryBootstrapResult:
    """Aggregated output of a bootstrap fund simulation."""

    underperformance_rate: float
    se: float
    n_funds: int
    horizon: int
    mean_block_length: float


def stationary_bootstrap_fund_performance(
    returns: np.ndarray,
    n_funds: int = 10_000,
    horizon: int = 10,
    gross_alpha: float = 0.01,
    alpha_vol: float = 0.05,
    fund_fee: float = 0.0075,
    index_fee: float = 0.0003,
    mean_block_length: float | None = None,
    rng: np.random.Generator | None = None,
) -> StationaryBootstrapResult:
    """
    Simulate a fund population with stationary-bootstrapped market paths.

    Returns the underperformance rate and an approximate binomial standard
    error. For a more defensible SE that accounts for market-path dependence,
    call ``stationary_bootstrap_se_by_subsampling`` below.
    """
    if rng is None:
        rng = np.random.default_rng()
    if mean_block_length is None:
        mean_block_length = optimal_block_length(returns)
    p = 1.0 / mean_block_length

    under = 0
    for _ in range(n_funds):
        path = sample_stationary_path(returns, horizon, p, rng)
        cum_i, cum_f = 1.0, 1.0
        for m in path:
            alpha_r = gross_alpha + rng.normal(0.0, alpha_vol)
            cum_i *= 1.0 + m - index_fee
            cum_f *= 1.0 + m + alpha_r - fund_fee
        if cum_f < cum_i:
            under += 1

    rate = under / n_funds
    se = float(np.sqrt(rate * (1.0 - rate) / n_funds))
    return StationaryBootstrapResult(
        underperformance_rate=float(rate),
        se=se,
        n_funds=n_funds,
        horizon=horizon,
        mean_block_length=float(mean_block_length),
    )


def stationary_bootstrap_se_by_subsampling(
    returns: np.ndarray,
    horizon: int,
    gross_alpha: float,
    n_funds_per_replicate: int = 2_000,
    n_replicates: int = 50,
    alpha_vol: float = 0.05,
    fund_fee: float = 0.0075,
    index_fee: float = 0.0003,
    mean_block_length: float | None = None,
    seed: int = 42,
) -> tuple[float, float]:
    """
    Estimate underperformance rate with a dependence-aware standard error
    using independent RNG streams per replicate (SeedSequence spawning).
    Returns (mean_rate, se_across_replicates).
    """
    if mean_block_length is None:
        mean_block_length = optimal_block_length(returns)
    ss = np.random.SeedSequence(seed)
    children = ss.spawn(n_replicates)
    rates = np.empty(n_replicates)
    for i, child in enumerate(children):
        rng = np.random.default_rng(child)
        res = stationary_bootstrap_fund_performance(
            returns,
            n_funds=n_funds_per_replicate,
            horizon=horizon,
            gross_alpha=gross_alpha,
            alpha_vol=alpha_vol,
            fund_fee=fund_fee,
            index_fee=index_fee,
            mean_block_length=mean_block_length,
            rng=rng,
        )
        rates[i] = res.underperformance_rate
    return float(rates.mean()), float(rates.std(ddof=1) / np.sqrt(n_replicates))
