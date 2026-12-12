# Equity research report

← [Back to the project](../README.md)

**[adyen-equity-research.pdf](adyen-equity-research.pdf)**: initiation of coverage, 7 December 2026. 18 pages.

| Pages | Section |
| --- | --- |
| 1 | Cover: title, rating, target, key findings |
| 2 | Summary: the case on one page, stock data, key figures |
| 3 | Contents, findings scorecard, terms |
| 4 | Investment summary (key debates) and company |
| 5–8 | Thesis 1: the price implies too little growth (F1). Thesis 2: the take rate is tiering that pays (F2, F3). Thesis 3: half the margin cut is recurring (F4) |
| 9 | Interest on merchants' money (F5) |
| 10–14 | Forecast, WACC, DCF, scenarios and target, comparables |
| 15–16 | Risks, catalysts and the February call (F6); recommendations |
| 17–18 | Appendix: income statement and cash; checks, sources and disclosures |

Every number is read from the recalculated workbook, and every chart is a native Excel chart from the workbook's Charts tab: [`charts/`](charts/) holds Excel's own output (vector SVG and 600 dpi PNG), exported by [`render_charts.py`](../01-model/build/render_charts.py). The PDF, the page previews in [`pages/`](pages/) and the exhibit images in [`exhibits/`](exhibits/) (used in the project README) are built by [`report.py`](../01-model/build/report.py).
