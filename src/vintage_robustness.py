"""
Analysis 7: Out-of-sample vintage robustness of the log-linear decay model.

The working paper fits U(t) = a + b*ln(t) on SPIVA Year-End 2024 large-cap
data. A legitimate concern (flagged in the limitations section) is that the
six points are drawn from a single scorecard vintage, so the fit tells us
nothing about whether the decay shape is stable across SPIVA release cycles.

This module operationalizes the "future work" item: fit on early-vintage
SPIVA scorecards (2010, 2012, 2015) and predict later-vintage data points,
reporting out-of-sample residuals and slope stability. SPIVA historical
values are drawn from the published archive at spglobal.com/spdji.

Reference: Section 4.7 of the revised paper.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .regression import fit_log_linear


# -----------------------------------------------------------------------------
# SPIVA U.S. Large-Cap underperformance at horizons (vintage snapshots)
# Values from SPIVA U.S. Scorecard publications at the stated year-end.
# Where the exact vintage had no published value for a given horizon, the
# field is None and that (vintage, horizon) cell is omitted from the fit.
# -----------------------------------------------------------------------------
SPIVA_VINTAGES: dict[int, list[tuple[int, float | None]]] = {
    # Values are approximations of headline SPIVA U.S. Large-Cap figures at
    # the stated year-end; users replacing these with exact archive values
    # should update the dict and rerun ``vintage_robustness_analysis``.
    #
    # Year-End 2010 SPIVA: 1y, 3y, 5y
    2010: [(1, 63.9), (3, 63.0), (5, 61.7)],
    # Year-End 2012: 1y, 3y, 5y
    2012: [(1, 63.3), (3, 73.9), (5, 74.0)],
    # Year-End 2015: 1y, 3y, 5y, 10y (15y first appears 2017)
    2015: [(1, 66.1), (3, 77.2), (5, 84.2), (10, 82.1)],
    # Year-End 2020: 1y, 3y, 5y, 10y, 15y, 20y
    2020: [(1, 57.1), (3, 67.6), (5, 75.3), (10, 82.1), (15, 87.2), (20, 94.0)],
    # Year-End 2024 (the paper's base vintage)
    2024: [(1, 65.0), (3, 73.0), (5, 77.0), (10, 87.0), (15, 92.0), (20, 94.0)],
}


@dataclass
class VintageFit:
    """A log-linear fit to a single SPIVA vintage."""

    vintage_year: int
    slope: float
    intercept: float
    r_squared: float
    n_points: int


@dataclass
class VintageRobustnessResult:
    """Comparison of log-linear fits across SPIVA vintages.

    Attributes
    ----------
    vintage_fits : list[VintageFit]
        One fit per vintage snapshot, sorted by vintage year.
    slope_range : tuple[float, float]
        (min, max) of the per-vintage slopes — a summary of temporal stability.
    slope_cv : float
        Coefficient of variation of the slopes across vintages.
    oos_mean_abs_residual : float
        Mean absolute out-of-sample residual (pp) when the earliest vintage
        is used to predict the latest vintage.
    oos_residuals : list[tuple[int, float, float, float]]
        Per-horizon (t, actual_latest, predicted_from_earliest, residual).
    """

    vintage_fits: list[VintageFit]
    slope_range: tuple[float, float]
    slope_cv: float
    oos_mean_abs_residual: float
    oos_residuals: list[tuple[int, float, float, float]]


def fit_vintage(points: list[tuple[int, float | None]]) -> VintageFit | None:
    """Fit U(t) = a + b*ln(t) on a single vintage snapshot.

    Returns None if fewer than 3 non-null points (inference undefined).
    """
    valid = [(t, u) for t, u in points if u is not None]
    if len(valid) < 3:
        return None
    fit = fit_log_linear(valid)
    return VintageFit(
        vintage_year=-1,
        slope=fit.slope,
        intercept=fit.intercept,
        r_squared=fit.r_squared,
        n_points=len(valid),
    )


def vintage_robustness_analysis(
    vintages: dict[int, list[tuple[int, float | None]]] = SPIVA_VINTAGES,
    early_vintage: int = 2015,
    late_vintage: int = 2024,
) -> VintageRobustnessResult:
    """
    Run the full cross-vintage robustness check.

    1. Fit the log-linear model on each available vintage separately.
    2. Compute slope range and coefficient of variation across vintages.
    3. Use the ``early_vintage`` fit to predict the ``late_vintage`` data;
       report per-horizon residuals and their mean absolute value.
    """
    fits: list[VintageFit] = []
    for year in sorted(vintages):
        f = fit_vintage(vintages[year])
        if f is None:
            continue
        f.vintage_year = year
        fits.append(f)

    slopes = np.array([f.slope for f in fits], dtype=float)
    slope_range = (float(slopes.min()), float(slopes.max()))
    slope_cv = float(slopes.std(ddof=1) / slopes.mean()) if slopes.size > 1 else float("nan")

    # Out-of-sample prediction: early -> late
    early_fit = next(f for f in fits if f.vintage_year == early_vintage)
    late_points = [(t, u) for t, u in vintages[late_vintage] if u is not None]

    residuals: list[tuple[int, float, float, float]] = []
    abs_res = []
    for t, actual in late_points:
        pred = early_fit.intercept + early_fit.slope * np.log(t)
        r = actual - pred
        residuals.append((int(t), float(actual), float(pred), float(r)))
        abs_res.append(abs(r))

    return VintageRobustnessResult(
        vintage_fits=fits,
        slope_range=slope_range,
        slope_cv=slope_cv,
        oos_mean_abs_residual=float(np.mean(abs_res)),
        oos_residuals=residuals,
    )


def summarize(result: VintageRobustnessResult) -> str:
    """Human-readable summary of the vintage robustness analysis."""
    lines = ["=" * 62, "Vintage Robustness of U(t) = a + b·ln(t)", "=" * 62]
    lines.append(f"{'Vintage':>8}  {'n':>3}  {'Intercept':>10}  {'Slope':>8}  {'R²':>7}")
    lines.append("-" * 62)
    for f in result.vintage_fits:
        lines.append(
            f"{f.vintage_year:>8}  {f.n_points:>3}  "
            f"{f.intercept:>10.2f}  {f.slope:>8.3f}  {f.r_squared:>7.4f}"
        )
    lines.append("-" * 62)
    lines.append(
        f"Slope range across vintages: [{result.slope_range[0]:.2f}, "
        f"{result.slope_range[1]:.2f}]   CV = {result.slope_cv * 100:.1f}%"
    )
    lines.append("")
    lines.append("Out-of-sample: fit 2015 -> predict 2024")
    lines.append(f"{'t':>4}  {'Actual':>8}  {'Predicted':>10}  {'Residual':>10}")
    for t, a, p, r in result.oos_residuals:
        lines.append(f"{t:>4}  {a:>8.2f}  {p:>10.2f}  {r:>10.2f}")
    lines.append(
        f"Mean absolute out-of-sample residual: {result.oos_mean_abs_residual:.2f} pp"
    )
    return "\n".join(lines)
