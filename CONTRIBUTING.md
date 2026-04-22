# Contributing

This repository accompanies an academic working paper. Contributions are welcome in three forms.

## 1. Replication reports

If you reproduce the paper's headline results on a different platform, numpy version, or hardware, please open an issue titled `Replication: <platform/version>` containing:

- Output of `python -m pip freeze | grep -E "numpy|scipy|matplotlib"`.
- Output of `pytest tests/ -v`.
- Output of the example script in the README's "Programmatic example" section.
- Any deviations from the expected values (values are deterministic under `seed=42`).

Reports that confirm bit-identical reproduction are as valuable as reports that surface discrepancies.

## 2. Methodological extensions

Genuine extensions (not reformatting) are welcome. Examples of wanted contributions:

- **CRSP fund-level replication** of the mixed-population posterior against real fund returns rather than simulated priors.
- **GARCH-t alpha specification** replacing the i.i.d. Gaussian manager shocks.
- **Berk-Green capacity decay** modeled explicitly (α_t decaying as AUM grows).
- **FDR-based skill estimation** (Barras-Scaillet-Wermers 2010) on updated SPIVA institutional data.
- **Additional vintage archives** for `src/vintage_robustness.py` — if you have verified SPIVA numbers from pre-2010 or intermediate years, please open a PR that extends `SPIVA_VINTAGES` with citations.
- **International / small-cap / emerging-market** analogues of the paper's simulations.

Each extension should ship with:
- A new module in `src/`.
- At least one test in `tests/`.
- A short section addition in the `paper/*.tex` source (or a separate supplementary document) explaining the contribution.
- A CHANGELOG entry.

## 3. Corrections

If you find an arithmetic error, a data error, a methodological flaw, or a citation mistake, please open an issue with `Correction:` prefix and include the file/line reference and the corrected value. The repository has a history of honest public disclosure of numerical mismatches (see the 2025 working draft's "Known Discrepancies" README section); that practice continues.

## Code style

- Python 3.10+ with `from __future__ import annotations`.
- Type hints on every public function signature.
- Docstrings on every module and every public function.
- No external dependencies beyond `numpy`, `scipy`, `matplotlib`, `jupyter`, `pytest`.
- Deterministic behavior under `seed=42` is a hard requirement — any non-determinism is a bug.

## Commit messages

One-line imperative subject, optional body. Reference paper sections or GitHub issue numbers in the body. Example:

```
Add Fama-French 2015 five-factor citation to §2.2

Closes #17. Also fixes the Harvey-Liu-Zhu 2016 page range.
```

## Testing

Every PR must keep `pytest tests/` at green with no warnings, across Python 3.10, 3.11, and 3.12. The GitHub Actions workflow enforces this.

## License

By contributing you agree that your contribution will be released under the same MIT license as the repository.
