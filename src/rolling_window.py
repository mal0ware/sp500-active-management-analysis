"""
Analysis 3: Rolling-window regime analysis (1957-2024).

For each possible 10-year historical window in the post-1957 era (when the
S&P 500 expanded to 500 components), simulate a population of skilled
managers and measure the underperformance rate. Reports the mean, std,
and range across all 59 windows.

Reference: Section 4.3 of the paper.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class RollingWindowResults:
    """Results of a rolling-window simulation with variance decomposition.

    ``underperformance_pcts`` holds the per-window point estimates (one per
    overlapping historical window). Because successive windows share up to
    nine of their ten underlying years, these values are strongly serially
    correlated; ``std`` is the cross-sectional dispersion and should not be
    interpreted as a standard error of the mean. Use ``regime_variance``
    for the noise-corrected estimate of across-regime dispersion.
    """

    windows: list[tuple[int, int]]
    underperformance_pcts: list[float]
    monte_carlo_variance: float = 0.0

    @property
    def mean(self) -> float:
        return float(np.mean(self.underperformance_pcts))

    @property
    def std(self) -> float:
        return float(np.std(self.underperformance_pcts, ddof=1))

    @property
    def regime_variance(self) -> float:
        """Cross-window variance with the within-window MC variance removed.

        Var_total = Var_regime + Var_MC  (ANOVA decomposition)
        returns max(0, Var_total - Var_MC) so negative residuals clip to zero.
        """
        total = self.std ** 2
        return float(max(0.0, total - self.monte_carlo_variance))

    @property
    def min(self) -> tuple[tuple[int, int], float]:
        idx = int(np.argmin(self.underperformance_pcts))
        return self.windows[idx], self.underperformance_pcts[idx]

    @property
    def max(self) -> tuple[tuple[int, int], float]:
        idx = int(np.argmax(self.underperformance_pcts))
        return self.windows[idx], self.underperformance_pcts[idx]


def rolling_window_analysis(
    years: list[int],
    returns: np.ndarray,
    window_length: int = 10,
    start_year_cutoff: int = 1957,
    n_sims: int = 5_000,
    gross_alpha: float = 0.01,
    alpha_vol: float = 0.05,
    fund_fee: float = 0.0075,
    index_fee: float = 0.0003,
    seed: int = 42,
) -> RollingWindowResults:
    """
    Compute the underperformance rate for each historical rolling window.

    Parameters
    ----------
    years, returns
        Aligned year list and return array from data_loader.
    window_length
        Window length in years (default 10).
    start_year_cutoff
        Minimum starting year. Post-1957 is standard (paper Section 4.3).
    n_sims
        Number of simulated managers per window.
    """
    rng = np.random.default_rng(seed)

    # Subset to post-cutoff data.
    post_years = [y for y in years if y >= start_year_cutoff]
    idx_lookup = {y: i for i, y in enumerate(years)}
    post_returns = np.array([returns[idx_lookup[y]] for y in post_years])

    windows: list[tuple[int, int]] = []
    pcts: list[float] = []

    for start_idx in range(len(post_returns) - window_length + 1):
        window = post_returns[start_idx : start_idx + window_length]
        start_year = post_years[start_idx]
        end_year = start_year + window_length - 1

        n_under = 0
        for _ in range(n_sims):
            cum_idx = 1.0
            cum_fund = 1.0
            for r in window:
                alpha_r = gross_alpha + rng.normal(0.0, alpha_vol)
                cum_idx *= 1.0 + r - index_fee
                cum_fund *= 1.0 + r + alpha_r - fund_fee
            if cum_fund < cum_idx:
                n_under += 1

        windows.append((start_year, end_year))
        pcts.append(n_under / n_sims * 100.0)

    # Within-window binomial MC variance, averaged across windows.
    # Var[p̂] = p(1-p)/n; convert to percentage-point units (×100^2).
    pct_arr = np.asarray(pcts) / 100.0
    mc_var_pct2 = float(np.mean(pct_arr * (1.0 - pct_arr)) / n_sims * 100.0 * 100.0)

    return RollingWindowResults(
        windows=windows,
        underperformance_pcts=pcts,
        monte_carlo_variance=mc_var_pct2,
    )
