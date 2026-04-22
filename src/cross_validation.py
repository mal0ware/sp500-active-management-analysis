"""
Analysis 5: Cross-validation against Morningstar Active/Passive Barometer.

This module codifies the comparison tables from Section 3.3 and Section 4.5
of the paper. SPIVA and Morningstar are independent datasets using different
methodologies; agreement on the direction and magnitude of active
underperformance provides convergent validity.

Values sourced from:
- SPIVA U.S. Year-End 2024 and Mid-Year 2025
- Morningstar U.S. Active/Passive Barometer Year-End 2024 and 2025
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BenchmarkComparison:
    """Side-by-side SPIVA vs. Morningstar comparison for a given horizon."""

    horizon_years: int
    spiva_success_pct: float | None
    morningstar_success_pct: float | None
    note: str = ""


# Large-cap 10-year comparison from Table 1 of the paper.
LARGE_CAP_10YR = {
    "spiva_underperformance_pct": 87.0,
    "spiva_implied_success_pct": 13.0,
    "morningstar_survive_and_beat_pct": 7.0,
    "morningstar_cheapest_quintile_pct": 27.0,
    "morningstar_most_expensive_quintile_pct": 15.0,
}


# Time-horizon pattern from Table 3 of the paper.
TIME_HORIZON_COMPARISON: list[BenchmarkComparison] = [
    BenchmarkComparison(1, 35.0, 38.0),
    BenchmarkComparison(5, 23.0, 24.0, "Morningstar ~24%, approximate"),
    BenchmarkComparison(
        10,
        13.0,
        21.0,
        "Morningstar higher due to all-category coverage (includes fixed income)",
    ),
]


def render_cross_validation_table() -> str:
    """Return the Table 1 cross-validation as a plain-text ASCII table."""
    rows = [
        ("Metric", "SPIVA", "Morningstar"),
        ("Active underperformance", "87%", "—"),
        ("Active survival + beat", "—", "7%"),
        ("Implied active success", "13%", "7%"),
        ("Cheapest quintile success", "—", "27%"),
        ("Most expensive quintile", "—", "15%"),
    ]
    widths = [max(len(r[c]) for r in rows) for c in range(3)]
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    out_lines = [sep]
    for i, row in enumerate(rows):
        cells = " | ".join(f"{cell:<{widths[c]}}" for c, cell in enumerate(row))
        out_lines.append(f"| {cells} |")
        if i == 0:
            out_lines.append(sep)
    out_lines.append(sep)
    return "\n".join(out_lines)


def render_horizon_table() -> str:
    """Return the Table 3 time-horizon comparison as a plain-text table."""
    header = ("Horizon", "SPIVA Success", "Morningstar Success")
    rows: list[tuple[str, str, str]] = [header]
    for r in TIME_HORIZON_COMPARISON:
        rows.append(
            (
                f"{r.horizon_years}yr",
                f"{r.spiva_success_pct}%" if r.spiva_success_pct is not None else "—",
                f"{r.morningstar_success_pct}%"
                if r.morningstar_success_pct is not None
                else "—",
            )
        )
    widths = [max(len(r[c]) for r in rows) for c in range(3)]
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    out_lines = [sep]
    for i, row in enumerate(rows):
        cells = " | ".join(f"{cell:<{widths[c]}}" for c, cell in enumerate(row))
        out_lines.append(f"| {cells} |")
        if i == 0:
            out_lines.append(sep)
    out_lines.append(sep)
    return "\n".join(out_lines)
