"""
S&P 500 Active Management Analysis — source package.

See the README for a module overview and the paper in paper/ for full context.
"""

from . import (
    berk_green,
    bootstrap,
    cross_validation,
    data_loader,
    mixed_population,
    plotting,
    regression,
    rolling_window,
    stationary_bootstrap,
    vintage_robustness,
)

__all__ = [
    "berk_green",
    "bootstrap",
    "cross_validation",
    "data_loader",
    "mixed_population",
    "plotting",
    "regression",
    "rolling_window",
    "stationary_bootstrap",
    "vintage_robustness",
]
