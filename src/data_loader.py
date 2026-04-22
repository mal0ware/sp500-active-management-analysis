"""
Data loading utilities for the S&P 500 active management analysis.

Loads the Damodaran/NYU Stern historical returns dataset (1928-2024) that
is the empirical backbone of all simulations in this repository.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np


# Locate the repo root regardless of where the code is called from.
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DEFAULT_RETURNS_FILE = DATA_DIR / "sp500_total_returns_1928_2024.csv"


def load_sp500_returns(path: str | Path = DEFAULT_RETURNS_FILE) -> tuple[list[int], np.ndarray]:
    """
    Load the S&P 500 annual total returns dataset.

    Parameters
    ----------
    path : str or Path
        Path to the CSV file. Defaults to the packaged dataset.

    Returns
    -------
    years : list[int]
        Sorted list of years in the dataset.
    returns : np.ndarray
        Array of annual total returns (dividends reinvested), aligned with ``years``.
    """
    path = Path(path)
    years: list[int] = []
    returns: list[float] = []

    with path.open("r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            years.append(int(row["year"]))
            returns.append(float(row["sp500_total_return"]))

    # Sort by year to guarantee ordering.
    paired = sorted(zip(years, returns))
    years = [y for y, _ in paired]
    returns_arr = np.array([r for _, r in paired], dtype=float)
    return years, returns_arr


def summary_stats(returns: np.ndarray) -> dict[str, float]:
    """Return key descriptive statistics of the returns series."""
    return {
        "n": int(returns.size),
        "mean": float(returns.mean()),
        "std": float(returns.std()),
        "median": float(np.median(returns)),
        "min": float(returns.min()),
        "max": float(returns.max()),
    }
