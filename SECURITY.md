# Security Policy

This is an academic research repository shipping Python code and a LaTeX paper. There is no server, database, API endpoint, or third-party data access. The only security-relevant surface area is:

1. **Code that could be used to compute malformed or misleading quantitative claims.** If you find a bug whose output could reasonably be cited in investment decision-making (e.g., an off-by-one that inflates the top-quartile skilled share from 26% to 50%), please treat it as a security-class issue and disclose as described below.

2. **Supply-chain integrity of pinned dependencies.** `requirements.txt` pins major versions only (e.g., `numpy>=1.24`). If a dependency ships a breaking change that silently alters numerical output under `seed=42`, please report it so we can pin more tightly.

3. **Data provenance.** The `data/sp500_total_returns_1928_2024.csv` file is compiled from Damodaran's NYU Stern public dataset. Any discovered transcription errors affect every downstream number; please report immediately.

## Reporting a vulnerability

Open a GitHub issue prefixed with `[SECURITY]`, or — for issues where public disclosure could cause citation-driven harm before a fix ships — email the author directly at `mal0ss.network@gmail.com` with subject `[SECURITY] sp500-active-management-analysis`.

Include:

- Affected file and line.
- The incorrect output and the expected output.
- A minimal reproduction (Python snippet + `seed=42`).
- Your assessment of who/what is affected (the paper? A downstream citation? A reader's investment decision?).

## Response

I will acknowledge receipt within 7 days, investigate within 30 days, and ship a fix with a CHANGELOG entry crediting the reporter (unless you prefer anonymity).

## What is not a security issue

- Requests for new features (file a regular issue).
- Disagreement about the paper's conclusions (file a regular issue, or publish a response).
- Performance or UX concerns.
