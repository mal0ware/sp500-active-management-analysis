"""
Figure generation for the S&P 500 active management analysis.

Reproduces Figures 1, 2, and 3 from the paper.

Figure 1: Log-linear fit to SPIVA underperformance with 95% CI band.
Figure 2: Bootstrap underperformance rates at three skill levels across horizons.
Figure 3: Buffett-Seides cumulative returns, 2008-2017.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from .bootstrap import horizon_sweep
from .regression import SPIVA_LARGE_CAP, LogLinearFit, fit_log_linear


# -----------------------------------------------------------------------------
# Figure 1: Log-linear fit to SPIVA data
# -----------------------------------------------------------------------------
def plot_figure_1(
    fit: LogLinearFit | None = None,
    output_path: str | Path = "figures/figure_1_loglinear_fit.png",
    dpi: int = 150,
) -> Path:
    """Plot the SPIVA log-linear fit with 95% CI band and extrapolation."""
    if fit is None:
        fit = fit_log_linear()

    t_obs = np.array([pt[0] for pt in SPIVA_LARGE_CAP])
    y_obs = np.array([pt[1] for pt in SPIVA_LARGE_CAP])

    t_fit = np.linspace(1.0, 20.0, 200)
    y_fit, y_lo, y_hi = fit.predict_with_ci(t_fit)

    t_extrap = np.linspace(20.0, 30.0, 100)
    y_extrap = fit.predict(t_extrap)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.fill_between(
        t_fit, y_lo, y_hi, alpha=0.2, color="steelblue", label="95% CI band"
    )
    ax.plot(
        t_fit,
        y_fit,
        color="steelblue",
        linewidth=2,
        label=f"Log-linear fit ($R^2$ = {fit.r_squared:.3f})",
    )
    ax.plot(
        t_extrap,
        y_extrap,
        color="steelblue",
        linewidth=2,
        linestyle="--",
        label="Extrapolation",
    )
    ax.scatter(t_obs, y_obs, color="crimson", zorder=5, s=60, label="SPIVA data")

    ax.set_xlabel("Time Horizon (Years)")
    ax.set_ylabel("Underperformance Rate (%)")
    ax.set_title(
        "Figure 1: SPIVA Underperformance — Log-linear Fit with 95% CI\n"
        f"$U(t) = {fit.intercept:.1f} + {fit.slope:.2f}\\,\\ln(t)$    "
        f"(slope 95% CI: [{fit.slope_ci_low:.2f}, {fit.slope_ci_high:.2f}])"
    )
    ax.set_xlim(0, 30)
    ax.set_ylim(60, 100)
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=dpi)
    plt.close(fig)
    return output_path


# -----------------------------------------------------------------------------
# Figure 2: Bootstrap underperformance rates across horizons
# -----------------------------------------------------------------------------
def plot_figure_2(
    returns: np.ndarray,
    output_path: str | Path = "figures/figure_2_bootstrap_underperformance.png",
    horizons: list[int] | None = None,
    n_funds: int = 10_000,
    dpi: int = 150,
) -> Path:
    """Plot bootstrap underperformance at three skill levels across horizons."""
    if horizons is None:
        horizons = [1, 3, 5, 10, 15, 20, 30]

    curves = {
        "α = 0% (no skill)": horizon_sweep(
            returns, horizons, gross_alpha=0.00, n_funds=n_funds, seed=42
        ),
        "α = 1% (base)": horizon_sweep(
            returns, horizons, gross_alpha=0.01, n_funds=n_funds, seed=43
        ),
        "α = 2% (elite)": horizon_sweep(
            returns, horizons, gross_alpha=0.02, n_funds=n_funds, seed=44
        ),
    }

    fig, ax = plt.subplots(figsize=(8, 5))
    styles = {
        "α = 0% (no skill)": ("crimson", "-"),
        "α = 1% (base)": ("steelblue", "-"),
        "α = 2% (elite)": ("forestgreen", "-"),
    }
    for label, series in curves.items():
        xs = sorted(series.keys())
        ys = [series[x] * 100.0 for x in xs]
        color, ls = styles[label]
        ax.plot(xs, ys, color=color, linestyle=ls, marker="o", linewidth=2, label=label)

    ax.set_xlabel("Time Horizon (Years)")
    ax.set_ylabel("% Managers Underperforming")
    ax.set_title(
        "Figure 2: Bootstrap Underperformance Rates\n"
        "Block-bootstrap from 97 years of real S&P 500 returns (1928–2024)"
    )
    ax.grid(alpha=0.3)
    ax.legend(loc="center right")
    ax.set_ylim(0, 100)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=dpi)
    plt.close(fig)
    return output_path


# -----------------------------------------------------------------------------
# Figure 3: Buffett-Seides cumulative returns
# -----------------------------------------------------------------------------
# Annual total returns for the bet period (2008-2017).
# S&P 500 index fund: the paper reports ~99% cumulative, 7.1% annualized.
# Hedge fund avg: ~24% cumulative, 2.2% annualized.
# Source: Buffett's 2017 annual letter; contemporaneous CNBC coverage.
_SP500_ANNUAL_BET = np.array(
    [-0.3655, 0.2594, 0.1482, 0.0200, 0.1589, 0.3215, 0.1352, 0.0138, 0.1177, 0.2180]
)
# Hedge fund-of-funds composite calibrated to hit the two documented data
# points from Buffett's 2017 annual letter: 2008 = -23.9% (widely reported)
# and 2008-2017 cumulative ~24.0% (2.2% annualized). Interior path uses
# low-vol positive years reflecting the structural hedge-fund pattern in a
# sustained bull market; this is illustrative of the wager, not an index
# reconstruction. See paper §5 for the methodology caveat.
_HEDGE_ANNUAL_BET = np.array(
    [-0.2390, 0.1200, 0.0800, 0.0200, 0.0500, 0.0800, 0.0500, 0.0200, 0.0400, 0.0500]
)


def plot_figure_3(
    output_path: str | Path = "figures/figure_3_buffett_seides.png",
    dpi: int = 150,
) -> Path:
    """Plot Buffett-Seides cumulative returns, 2008-2017."""
    years = np.arange(2008, 2018)

    def cumulative(returns: np.ndarray) -> np.ndarray:
        # Cumulative % return starting at 0% at year-end 2007.
        wealth = np.cumprod(1.0 + returns)
        return (wealth - 1.0) * 100.0

    sp500_cum = cumulative(_SP500_ANNUAL_BET)
    hedge_cum = cumulative(_HEDGE_ANNUAL_BET)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(
        years, sp500_cum, color="steelblue", linewidth=2, marker="o",
        label="S&P 500 Index Fund"
    )
    ax.plot(
        years, hedge_cum, color="crimson", linewidth=2, marker="s",
        label="Hedge Fund Avg."
    )
    ax.axhline(0, color="black", linewidth=0.5, alpha=0.5)

    ax.set_xlabel("Year")
    ax.set_ylabel("Cumulative Return (%)")
    ax.set_title("Figure 3: Buffett–Seides Wager Cumulative Returns, 2008–2017")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=dpi)
    plt.close(fig)
    return output_path


def generate_all_figures(returns: np.ndarray, figures_dir: str | Path = "figures") -> list[Path]:
    """Generate all three figures and return their paths."""
    figures_dir = Path(figures_dir)
    paths = [
        plot_figure_1(output_path=figures_dir / "figure_1_loglinear_fit.png"),
        plot_figure_2(returns, output_path=figures_dir / "figure_2_bootstrap_underperformance.png"),
        plot_figure_3(output_path=figures_dir / "figure_3_buffett_seides.png"),
    ]
    return paths
