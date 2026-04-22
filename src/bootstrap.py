"""
Analysis 2: Bootstrap simulation using real S&P 500 return sequences.

Instead of assuming normal returns, we block-bootstrap from the actual
1928-2024 record. This preserves fat tails, volatility clustering, and
regime effects that a Gaussian assumption would smooth away.

Reference: Section 4.2 of the paper.
"""
from __future__ import annotations

import numpy as np


def bootstrap_fund_performance(
    returns: np.ndarray,
    n_funds: int = 10_000,
    horizon: int = 10,
    gross_alpha: float = 0.01,
    alpha_vol: float = 0.05,
    fund_fee: float = 0.0075,
    index_fee: float = 0.0003,
    rng: np.random.Generator | None = None,
) -> float:
    """
    Simulate a population of fund managers and return the underperformance rate.

    For each simulated fund we:

    1. Draw a random starting index in the historical return series.
    2. Walk forward ``horizon`` years, wrapping at the end of the series
       (block bootstrap with wraparound).
    3. Add manager-specific alpha with per-year Gaussian noise (tracking error).
    4. Subtract fund and index fees to get net cumulative wealth for each.
    5. Count the fund as "underperforming" if its terminal wealth is below
       the index's.

    Parameters
    ----------
    returns : np.ndarray
        Annual market returns (decimal, e.g. 0.10 for +10%).
    n_funds : int
        Number of simulated funds.
    horizon : int
        Investment horizon in years.
    gross_alpha : float
        Expected annual excess return before fees (manager skill level).
    alpha_vol : float
        Annual tracking error on realized alpha.
    fund_fee : float
        Annual fund expense ratio (as a decimal).
    index_fee : float
        Annual index-fund expense ratio (as a decimal).
    rng : np.random.Generator, optional
        Random number generator. If None, uses a fresh default generator.

    Returns
    -------
    float
        Fraction of simulated funds that ended below the index (in [0, 1]).
    """
    if rng is None:
        rng = np.random.default_rng()

    n_years = len(returns)
    underperform = 0

    for _ in range(n_funds):
        start = rng.integers(0, n_years)
        cum_index = 1.0
        cum_fund = 1.0

        for t in range(horizon):
            idx = (start + t) % n_years
            market = returns[idx]
            alpha_realized = gross_alpha + rng.normal(0.0, alpha_vol)

            fund_gross = market + alpha_realized
            index_net = market - index_fee
            fund_net = fund_gross - fund_fee

            cum_index *= 1.0 + index_net
            cum_fund *= 1.0 + fund_net

        if cum_fund < cum_index:
            underperform += 1

    return underperform / n_funds


def sensitivity_grid(
    returns: np.ndarray,
    alphas: list[float],
    tracking_errors: list[float],
    horizon: int = 10,
    n_funds: int = 10_000,
    fund_fee: float = 0.0075,
    seed: int = 42,
) -> dict[tuple[float, float], float]:
    """
    Compute a 2D sensitivity grid over (gross_alpha, tracking_error).

    Each cell receives an independent RNG stream via ``SeedSequence.spawn``
    (NumPy >= 1.25), so cell estimates are statistically independent. This
    replaces the shared-RNG scheme used in earlier drafts, which induced
    cell-to-cell dependence that inflated the variance of inter-cell deltas.
    """
    seed_seq = np.random.SeedSequence(seed)
    n_cells = len(alphas) * len(tracking_errors)
    children = seed_seq.spawn(n_cells)
    grid: dict[tuple[float, float], float] = {}
    k = 0
    for sigma in tracking_errors:
        for a in alphas:
            grid[(a, sigma)] = bootstrap_fund_performance(
                returns,
                n_funds=n_funds,
                horizon=horizon,
                gross_alpha=a,
                alpha_vol=sigma,
                fund_fee=fund_fee,
                rng=np.random.default_rng(children[k]),
            )
            k += 1
    return grid


def fee_sensitivity(
    returns: np.ndarray,
    fees: list[float],
    gross_alpha: float = 0.01,
    horizon: int = 10,
    n_funds: int = 10_000,
    seed: int = 42,
) -> dict[float, float]:
    """Sensitivity over fund expense ratio at a fixed alpha."""
    rng = np.random.default_rng(seed)
    return {
        f: bootstrap_fund_performance(
            returns,
            n_funds=n_funds,
            horizon=horizon,
            gross_alpha=gross_alpha,
            fund_fee=f,
            rng=rng,
        )
        for f in fees
    }


def horizon_sweep(
    returns: np.ndarray,
    horizons: list[int],
    gross_alpha: float = 0.01,
    n_funds: int = 10_000,
    seed: int = 42,
) -> dict[int, float]:
    """Sweep the horizon parameter at a fixed skill level."""
    rng = np.random.default_rng(seed)
    return {
        h: bootstrap_fund_performance(
            returns,
            n_funds=n_funds,
            horizon=h,
            gross_alpha=gross_alpha,
            rng=rng,
        )
        for h in horizons
    }
