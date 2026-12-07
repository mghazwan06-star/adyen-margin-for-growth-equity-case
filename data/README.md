# Data

Everything the model reads, as plain files. Adyen's own figures are primary; peer and market data are secondary and dated. Each source ID (S1, S3, ...) is listed with its link in [sources.md](../sources.md).

← [Back to the project](../README.md)

| File | What it holds | Source |
| --- | --- | --- |
| [extracted/history-halves.csv](extracted/history-halves.csv) | 15 half-years of reported figures, one row per metric and half, with source ID and note | Adyen shareholder letters (S2, S3, S6) |
| [extracted/verified-metrics.csv](extracted/verified-metrics.csv) | The founding facts checked in the [Phase 0 fact check](../appendix/phase-0-verification.md) | Adyen (S1–S3, S12) |
| [extracted/comps-2026-12-07.csv](extracted/comps-2026-12-07.csv) | Five payment peers: market cap, EV, LTM revenue and EBITDA, forward P/E, growth | stockanalysis.com, 7 Dec 2026 (S8) |
| [extracted/beta-prices-weekly.csv](extracted/beta-prices-weekly.csv) | Weekly closes of Adyen and the Euro Stoxx 50, Dec 2021 to Nov 2026, for the beta | Yahoo Finance (S9b) |
| [extracted/*-letter.txt](extracted/) | Text of each shareholder letter, H1 2019 to H1 2026, for search and checking | Adyen (S6) |

The original PDFs are not stored here (`raw/` is kept empty); the links are in [sources.md](../sources.md).
