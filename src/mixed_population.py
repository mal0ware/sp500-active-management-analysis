"""
Analysis 4: Mixed-population simulation — skill existence vs. identification.

Simulates a population in which 10% of managers have genuine skill (alpha=2%)
and 90% have none (alpha=0%). Measures both how often each group beats the
index, and what fraction of top-quartile performers are actually skilled.

This is the paper's key conceptual contribution: even when skill is real and
detectable on average, ex ante identification is unreliable.

Reference: Section 4.4 of the paper.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MixedPopulationResults:
    """Averaged results across simulation trials with cross-trial SE.

    ``top_quartile_skilled_pct`` is the mean posterior P(skilled | top quartile)
    averaged across ``n_trials`` Monte Carlo draws. ``top_quartile_skilled_se``
    is the standard error of that mean across trials. Because every trial
    shares the same 97-year historical return panel, this SE quantifies
    Monte Carlo uncertainty only — it does not quantify uncertainty about
    the underlying data-generating process.
    """

    skilled_beat_rate: float
    unskilled_beat_rate: float
    top_quartile_skilled_pct: float
    top_quartile_skilled_se: float
    top_quartile_skilled_ci_low: float
    top_quartile_skilled_ci_high: float
    base_rate: float
    n_trials: int

    def summary(self) -> str:
        return (
            f"Skilled beat rate:           {self.skilled_beat_rate * 100:.1f}%\n"
            f"Unskilled beat rate:         {self.unskilled_beat_rate * 100:.1f}%\n"
            f"Top-quartile skilled share:  {self.top_quartile_skilled_pct * 100:.1f}% "
            f"(SE {self.top_quartile_skilled_se * 100:.2f}pp, "
            f"95% CI [{self.top_quartile_skilled_ci_low * 100:.1f}%, "
            f"{self.top_quartile_skilled_ci_high * 100:.1f}%])\n"
            f"Base rate in population:     {self.base_rate * 100:.1f}%"
        )


def simulate_mixed_population(
    returns: np.ndarray,
    n_skilled: int = 1_000,
    n_unskilled: int = 9_000,
    skilled_alpha: float = 0.02,
    unskilled_alpha: float = 0.00,
    alpha_vol: float = 0.05,
    horizon: int = 10,
    fund_fee: float = 0.0075,
    index_fee: float = 0.0003,
    n_trials: int = 50,
    seed: int = 42,
) -> MixedPopulationResults:
    """
    Run the mixed-population simulation across multiple trials.

    For each trial:
    1. Pick a random starting year in the historical record.
    2. Simulate all skilled and unskilled managers over `horizon` years.
    3. Compute beat rates and the skilled share of the top quartile.
    Average the results across trials.
    """
    rng = np.random.default_rng(seed)
    n_years = len(returns)
    n_total = n_skilled + n_unskilled

    skilled_beat_rates: list[float] = []
    unskilled_beat_rates: list[float] = []
    top_quartile_skilled: list[float] = []

    for _ in range(n_trials):
        start = int(rng.integers(0, n_years))
        excess_skilled = np.empty(n_skilled)
        excess_unskilled = np.empty(n_unskilled)

        for i in range(n_skilled):
            cum_idx = 1.0
            cum_fund = 1.0
            for t in range(horizon):
                r = returns[(start + t) % n_years]
                alpha_r = skilled_alpha + rng.normal(0.0, alpha_vol)
                cum_idx *= 1.0 + r - index_fee
                cum_fund *= 1.0 + r + alpha_r - fund_fee
            excess_skilled[i] = cum_fund - cum_idx

        for i in range(n_unskilled):
            cum_idx = 1.0
            cum_fund = 1.0
            for t in range(horizon):
                r = returns[(start + t) % n_years]
                alpha_r = unskilled_alpha + rng.normal(0.0, alpha_vol)
                cum_idx *= 1.0 + r - index_fee
                cum_fund *= 1.0 + r + alpha_r - fund_fee
            excess_unskilled[i] = cum_fund - cum_idx

        skilled_beat_rates.append(float(np.mean(excess_skilled > 0)))
        unskilled_beat_rates.append(float(np.mean(excess_unskilled > 0)))

        all_excess = np.concatenate([excess_skilled, excess_unskilled])
        all_labels = np.concatenate(
            [np.ones(n_skilled, dtype=int), np.zeros(n_unskilled, dtype=int)]
        )
        threshold = np.percentile(all_excess, 75)
        in_top = all_excess >= threshold
        if in_top.any():
            top_quartile_skilled.append(
                float(all_labels[in_top].sum() / in_top.sum())
            )

    tq = np.asarray(top_quartile_skilled, dtype=float)
    tq_mean = float(tq.mean()) if tq.size else float("nan")
    tq_se = float(tq.std(ddof=1) / np.sqrt(tq.size)) if tq.size > 1 else float("nan")
    ci_low = float(np.percentile(tq, 2.5)) if tq.size >= 20 else tq_mean - 1.96 * tq_se
    ci_high = float(np.percentile(tq, 97.5)) if tq.size >= 20 else tq_mean + 1.96 * tq_se

    return MixedPopulationResults(
        skilled_beat_rate=float(np.mean(skilled_beat_rates)),
        unskilled_beat_rate=float(np.mean(unskilled_beat_rates)),
        top_quartile_skilled_pct=tq_mean,
        top_quartile_skilled_se=tq_se,
        top_quartile_skilled_ci_low=ci_low,
        top_quartile_skilled_ci_high=ci_high,
        base_rate=n_skilled / n_total,
        n_trials=n_trials,
    )
