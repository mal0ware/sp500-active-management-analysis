"""
Analysis 1: Log-linear regression of underperformance vs. horizon.

Fits U(t) = a + b * ln(t) to the SPIVA large-cap underperformance data and
reports OLS point estimates, standard errors, 95% confidence intervals, and
R^2. Also provides comparison against exponential-saturation and power fits
as the paper describes.

Reference: Section 4.1 of the paper.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats
from scipy.optimize import curve_fit


# SPIVA U.S. large-cap data points used in the paper (year, underperformance %)
SPIVA_LARGE_CAP = [
    (1, 65.0),
    (3, 73.0),
    (5, 77.0),
    (10, 87.0),
    (15, 92.0),
    (20, 94.0),
]


@dataclass
class LogLinearFit:
    """Results from a log-linear OLS fit with uncertainty."""

    intercept: float
    slope: float
    slope_se: float
    slope_ci_low: float
    slope_ci_high: float
    r_squared: float
    residual_std: float
    n_obs: int
    dof: int

    def predict(self, t: float | np.ndarray) -> float | np.ndarray:
        return self.intercept + self.slope * np.log(t)

    def predict_with_ci(
        self, t: np.ndarray, alpha: float = 0.05
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Return predictions and a 95% confidence band for the fit.
        The band widens away from the mean of ln(t).
        """
        t = np.asarray(t, dtype=float)
        x = np.log(t)
        y_hat = self.intercept + self.slope * x

        # Recreate the training x-values from the dataclass isn't enough — we need
        # mean(x_train) and Sxx. Recompute from SPIVA_LARGE_CAP for consistency.
        x_train = np.log(np.array([pt[0] for pt in SPIVA_LARGE_CAP]))
        x_mean = x_train.mean()
        sxx = np.sum((x_train - x_mean) ** 2)
        t_crit = stats.t.ppf(1.0 - alpha / 2.0, df=self.dof)

        se_mean = self.residual_std * np.sqrt(
            1.0 / self.n_obs + (x - x_mean) ** 2 / sxx
        )
        lower = y_hat - t_crit * se_mean
        upper = y_hat + t_crit * se_mean
        return y_hat, lower, upper


def fit_log_linear(
    points: list[tuple[float, float]] = SPIVA_LARGE_CAP,
) -> LogLinearFit:
    """
    Fit U(t) = a + b * ln(t) by OLS and return a LogLinearFit with CI info.
    """
    t_arr = np.array([p[0] for p in points], dtype=float)
    y_arr = np.array([p[1] for p in points], dtype=float)
    x_arr = np.log(t_arr)

    n = t_arr.size
    x_mean = x_arr.mean()
    y_mean = y_arr.mean()
    sxx = np.sum((x_arr - x_mean) ** 2)
    sxy = np.sum((x_arr - x_mean) * (y_arr - y_mean))

    slope = sxy / sxx
    intercept = y_mean - slope * x_mean

    y_hat = intercept + slope * x_arr
    residuals = y_arr - y_hat
    ss_res = np.sum(residuals ** 2)
    ss_tot = np.sum((y_arr - y_mean) ** 2)
    r_squared = 1.0 - ss_res / ss_tot

    dof = n - 2
    residual_std = np.sqrt(ss_res / dof)
    slope_se = residual_std / np.sqrt(sxx)
    t_crit = stats.t.ppf(0.975, df=dof)
    ci_half = t_crit * slope_se

    return LogLinearFit(
        intercept=float(intercept),
        slope=float(slope),
        slope_se=float(slope_se),
        slope_ci_low=float(slope - ci_half),
        slope_ci_high=float(slope + ci_half),
        r_squared=float(r_squared),
        residual_std=float(residual_std),
        n_obs=int(n),
        dof=int(dof),
    )


def fit_exponential_saturation(
    points: list[tuple[float, float]] = SPIVA_LARGE_CAP,
) -> tuple[tuple[float, float, float], float]:
    """
    Fit U(t) = A * (1 - exp(-k t)) + c by non-linear least squares.
    Returns ((A, k, c), R^2).
    """
    t_arr = np.array([p[0] for p in points], dtype=float)
    y_arr = np.array([p[1] for p in points], dtype=float)

    def model(t, A, k, c):
        return A * (1.0 - np.exp(-k * t)) + c

    popt, _ = curve_fit(model, t_arr, y_arr, p0=(30.0, 0.2, 65.0), maxfev=10_000)
    y_hat = model(t_arr, *popt)
    ss_res = np.sum((y_arr - y_hat) ** 2)
    ss_tot = np.sum((y_arr - y_arr.mean()) ** 2)
    r2 = 1.0 - ss_res / ss_tot
    return tuple(float(v) for v in popt), float(r2)


def fit_power(
    points: list[tuple[float, float]] = SPIVA_LARGE_CAP,
) -> tuple[tuple[float, float], float]:
    """
    Fit U(t) = a * t^b by non-linear least squares.
    Returns ((a, b), R^2).
    """
    t_arr = np.array([p[0] for p in points], dtype=float)
    y_arr = np.array([p[1] for p in points], dtype=float)

    def model(t, a, b):
        return a * np.power(t, b)

    popt, _ = curve_fit(model, t_arr, y_arr, p0=(65.0, 0.1), maxfev=10_000)
    y_hat = model(t_arr, *popt)
    ss_res = np.sum((y_arr - y_hat) ** 2)
    ss_tot = np.sum((y_arr - y_arr.mean()) ** 2)
    r2 = 1.0 - ss_res / ss_tot
    return tuple(float(v) for v in popt), float(r2)


# ---------------------------------------------------------------------------
# Pairs bootstrap CI for the log-linear slope
# ---------------------------------------------------------------------------
@dataclass
class PairsBootstrapResult:
    """Pairs-resampling bootstrap CI for a regression slope."""

    slope_estimate: float
    slope_bootstrap_median: float
    slope_bootstrap_se: float
    slope_ci_low: float
    slope_ci_high: float
    n_resamples: int
    n_points: int


def pairs_bootstrap_slope(
    points: list[tuple[float, float]] = SPIVA_LARGE_CAP,
    n_resamples: int = 10_000,
    seed: int = 42,
) -> PairsBootstrapResult:
    """
    Non-parametric 95% CI on the log-linear slope via pairs resampling.

    Each bootstrap replicate draws ``n`` (x, y) pairs with replacement from
    the original n=6 SPIVA points (Efron, 1979). We report the percentile
    interval; for n=6 this is preferable to BCa, whose acceleration is
    numerically unstable at such small sample size.
    """
    fit = fit_log_linear(points)
    rng = np.random.default_rng(seed)
    t_arr = np.array([p[0] for p in points], dtype=float)
    y_arr = np.array([p[1] for p in points], dtype=float)
    x_arr = np.log(t_arr)
    n = len(points)

    slopes: list[float] = []
    for _ in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        if np.unique(idx).size < 2:
            continue
        xi, yi = x_arr[idx], y_arr[idx]
        sxx = np.sum((xi - xi.mean()) ** 2)
        if sxx == 0.0:
            continue
        sxy = np.sum((xi - xi.mean()) * (yi - yi.mean()))
        slopes.append(sxy / sxx)

    slopes_arr = np.asarray(slopes, dtype=float)
    return PairsBootstrapResult(
        slope_estimate=fit.slope,
        slope_bootstrap_median=float(np.median(slopes_arr)),
        slope_bootstrap_se=float(slopes_arr.std(ddof=1)),
        slope_ci_low=float(np.percentile(slopes_arr, 2.5)),
        slope_ci_high=float(np.percentile(slopes_arr, 97.5)),
        n_resamples=int(slopes_arr.size),
        n_points=n,
    )


def leave_one_out_slopes(
    points: list[tuple[float, float]] = SPIVA_LARGE_CAP,
) -> list[tuple[tuple[float, float], float, float]]:
    """
    Leave-one-out diagnostics for the log-linear slope.
    Returns a list of ((t_dropped, y_dropped), slope_loo, r2_loo).
    """
    t_arr = np.array([p[0] for p in points], dtype=float)
    y_arr = np.array([p[1] for p in points], dtype=float)
    x_arr = np.log(t_arr)
    out = []
    for i in range(len(points)):
        mask = np.arange(len(points)) != i
        xi, yi = x_arr[mask], y_arr[mask]
        sxx = np.sum((xi - xi.mean()) ** 2)
        sxy = np.sum((xi - xi.mean()) * (yi - yi.mean()))
        b = sxy / sxx
        a = yi.mean() - b * xi.mean()
        ss_res = np.sum((yi - (a + b * xi)) ** 2)
        ss_tot = np.sum((yi - yi.mean()) ** 2)
        r2 = 1.0 - ss_res / ss_tot
        out.append(((float(t_arr[i]), float(y_arr[i])), float(b), float(r2)))
    return out
