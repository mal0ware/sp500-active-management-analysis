"""
Analysis 8: Berk-Green alpha-decay extension.

In the Berk-Green (2004) equilibrium, rational investors direct flows toward
funds with positive net alpha, and those flows grow fund AUM until decreasing
returns to scale drive marginal net alpha to zero. Empirically, Pastor-
Stambaugh-Taylor (2015) document significant decreasing returns to scale
at both fund and industry level.

The mixed-population simulation in ``mixed_population.py`` assumes constant
gross alpha over the investment horizon. This module implements a simple
capacity-decay extension:

    alpha_t = alpha_0 * exp( -kappa * AUM_t / AUM_star )

where AUM grows in proportion to past realized net excess return:

    AUM_t = AUM_{t-1} * (1 + max(0, net_excess_{t-1}))

The conservative calibration of kappa pins the alpha half-life near the
2-3 year Berk-Green benchmark. We then recompute the top-quartile-skilled
posterior from Analysis 4 under this decay and report the delta.

References:
    Berk, J.B. and Green, R.C. (2004). Mutual Fund Flows and Performance
    in Rational Markets. JPE 112(6), 1269-1295.

    Pastor, L., Stambaugh, R.F., and Taylor, L.A. (2015). Scale and Skill
    in Active Management. JFE 116(1), 23-45.

Reference: Section 4.8 of the revised paper.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class BerkGreenResult:
    """Posterior of skill under capacity-decay alpha.

    Attributes
    ----------
    skilled_beat_rate : float
        Fraction of skilled managers beating the index by horizon end.
    unskilled_beat_rate : float
        Fraction of unskilled managers beating the index by horizon end.
    top_quartile_skilled_pct : float
        Posterior P(skilled | top-quartile) under alpha decay.
    top_quartile_skilled_se : float
        Cross-trial standard error of the posterior.
    base_rate : float
        Prior P(skilled) in the simulated population.
    kappa : float
        Decay strength: alpha multiplied by exp(-kappa * AUM/AUM*).
    half_life_years : float
        Median years to first alpha halving, computed from the simulated paths.
    n_trials : int
    """

    skilled_beat_rate: float
    unskilled_beat_rate: float
    top_quartile_skilled_pct: float
    top_quartile_skilled_se: float
    base_rate: float
    kappa: float
    half_life_years: float
    n_trials: int

    def summary(self) -> str:
        return (
            f"Berk-Green capacity decay (kappa={self.kappa:.2f}):\n"
            f"  Skilled beat rate:          {self.skilled_beat_rate * 100:.1f}%\n"
            f"  Unskilled beat rate:        {self.unskilled_beat_rate * 100:.1f}%\n"
            f"  Top-quartile skilled share: "
            f"{self.top_quartile_skilled_pct * 100:.1f}% "
            f"(SE {self.top_quartile_skilled_se * 100:.2f}pp)\n"
            f"  Base rate:                  {self.base_rate * 100:.1f}%\n"
            f"  Median alpha half-life:     {self.half_life_years:.1f} years"
        )


def simulate_with_capacity_decay(
    returns: np.ndarray,
    n_skilled: int = 1_000,
    n_unskilled: int = 9_000,
    skilled_alpha_0: float = 0.02,
    unskilled_alpha_0: float = 0.00,
    alpha_vol: float = 0.05,
    kappa: float = 0.50,
    horizon: int = 10,
    fund_fee: float = 0.0075,
    index_fee: float = 0.0003,
    n_trials: int = 50,
    seed: int = 42,
) -> BerkGreenResult:
    """
    Run the mixed-population simulation with Berk-Green capacity decay.

    The mechanism: each skilled manager starts with gross alpha
    ``skilled_alpha_0``, begins at AUM = 1 (normalized to the fund's launch
    AUM ``AUM_star``), and grows AUM proportional to realized positive net
    excess return. Realized gross alpha in year ``t`` scales by
    ``exp(-kappa * AUM_t)``. Unskilled managers have no initial alpha so
    the decay is irrelevant for them; they retain alpha=0.

    With ``kappa=0.50``, a manager that roughly doubles AUM sees their
    realized alpha fall by ~40%, producing an empirical half-life around
    2-3 years for successful managers, consistent with Berk-Green.
    """
    rng = np.random.default_rng(seed)
    n_years = len(returns)
    n_total = n_skilled + n_unskilled

    skilled_beat_rates: list[float] = []
    unskilled_beat_rates: list[float] = []
    top_quartile_skilled: list[float] = []
    half_lives: list[float] = []

    for _ in range(n_trials):
        start = int(rng.integers(0, n_years))
        excess_skilled = np.empty(n_skilled)
        excess_unskilled = np.empty(n_unskilled)

        for i in range(n_skilled):
            cum_idx = 1.0
            cum_fund = 1.0
            aum = 1.0  # normalized to AUM_star at t=0
            alpha_path = []
            for t in range(horizon):
                r = returns[(start + t) % n_years]
                decayed_alpha = skilled_alpha_0 * np.exp(-kappa * aum)
                alpha_path.append(decayed_alpha)
                alpha_r = decayed_alpha + rng.normal(0.0, alpha_vol)
                cum_idx *= 1.0 + r - index_fee
                cum_fund *= 1.0 + r + alpha_r - fund_fee
                # AUM grows with past net excess (Berk-Green: flows chase alpha)
                net_excess = (cum_fund / cum_idx) - 1.0
                if net_excess > 0:
                    aum *= 1.0 + min(net_excess, 0.5)
            excess_skilled[i] = cum_fund - cum_idx
            # Alpha half-life: first t where alpha_t < alpha_0 / 2
            ap = np.asarray(alpha_path)
            halved = np.where(ap < skilled_alpha_0 / 2.0)[0]
            if halved.size > 0:
                half_lives.append(float(halved[0] + 1))

        for i in range(n_unskilled):
            cum_idx = 1.0
            cum_fund = 1.0
            for t in range(horizon):
                r = returns[(start + t) % n_years]
                alpha_r = unskilled_alpha_0 + rng.normal(0.0, alpha_vol)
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
    tq_se = (
        float(tq.std(ddof=1) / np.sqrt(tq.size)) if tq.size > 1 else float("nan")
    )
    median_hl = float(np.median(half_lives)) if half_lives else float("nan")

    return BerkGreenResult(
        skilled_beat_rate=float(np.mean(skilled_beat_rates)),
        unskilled_beat_rate=float(np.mean(unskilled_beat_rates)),
        top_quartile_skilled_pct=tq_mean,
        top_quartile_skilled_se=tq_se,
        base_rate=n_skilled / n_total,
        kappa=kappa,
        half_life_years=median_hl,
        n_trials=n_trials,
    )


def kappa_sweep(
    returns: np.ndarray,
    kappas: list[float] | None = None,
    seed: int = 42,
    n_trials: int = 20,
) -> dict[float, BerkGreenResult]:
    """
    Sweep over capacity-decay strengths. kappa=0 reproduces the no-decay
    baseline of Analysis 4; kappa>0 moves the posterior toward the base rate.
    """
    if kappas is None:
        kappas = [0.0, 0.25, 0.50, 1.00, 2.00]
    return {
        k: simulate_with_capacity_decay(
            returns, kappa=k, seed=seed, n_trials=n_trials
        )
        for k in kappas
    }
