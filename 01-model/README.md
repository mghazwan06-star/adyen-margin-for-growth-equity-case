# Model guide

**[adyen-model.xlsx](adyen-model.xlsx)**: 17 tabs, one chain of plain formulas from Adyen's reported history to a target price. Every number in the [report](../report/adyen-equity-research.pdf) is read from this workbook, and every chart in it is a native Excel chart on the Charts tab.

← [Back to the project](../README.md) · [Method](../appendix/method.md) · [Checks](check/README.md)

## How to read it

| Colour | Means |
| --- | --- |
| Blue text | Input: typed from a source (ID in the source column) |
| Black text | Formula |
| Green text | Link to another tab (Chart data) |
| Yellow fill | Our estimate (EST), listed in the [limits](../appendix/method.md#limits) |
| Green fill | Key output |

Three values are **solved** rather than calculated, as you would with Goal Seek: the growth the price implies, the break-even WACC and the three scenario values. Each is pasted in, and a line on the Checks tab proves it still holds.

## The tabs, in the order the model flows

| Tab | What it does | Finding | Method |
| --- | --- | --- | --- |
| Cover | Rating, target, the six findings (live), clickable tab map | all | |
| Assumptions | Every input with its source; scenario switch (1 bear, 2 base, 3 bull) | | |
| History | 15 half-years, H1 2019 to H1 2026: volume, revenue, costs, cash, take rate | F5 | [§1](../appendix/method.md#1-history-tab-history) |
| Yield bridge | Take-rate change split into segment mix and within-segment price | F2 | [§2](../appendix/method.md#2-why-the-take-rate-fell-f2-tab-yield-bridge) |
| Costs | Cost per € bn processed; margin walk FY2025 → FY2026E | F4 | [§4](../appendix/method.md#4-where-the-margin-went-f4-tab-costs) |
| Pricing break-even | Extra volume needed to repay 1 bp, against existing-merchant growth | F3 | [§3](../appendix/method.md#3-does-tiering-pay-f3-tab-pricing-break-even) |
| Forecast | Volume × take rate → net revenue → EBITDA → FCFF, plus float interest | F5 | [§5](../appendix/method.md#5-forecast-tab-forecast) |
| WACC | CAPM; beta from `SLOPE` on 5 years of weekly log returns, Blume-adjusted | | [§6](../appendix/method.md#6-discount-rate-tab-wacc) |
| DCF | Mid-year discounting, Gordon terminal value, equity bridge, WACC × growth grid | | [§7](../appendix/method.md#7-dcf-tab-dcf) |
| Reverse DCF | Goal Seek for the FY2027 growth that makes value = price | F1 | [§8](../appendix/method.md#8-what-the-price-implies-f1-tab-reverse-dcf) |
| Scenarios | Bear, base, bull; probability-weighted target | | [§9](../appendix/method.md#9-scenarios-and-target-tab-scenarios) |
| Comps | Five payment peers, EV/EBITDA, the no-growth floor | | [§10](../appendix/method.md#10-comparables-tab-comps) |
| Charts | The report's 11 charts (E1–E11) as native Excel charts, one per printed page | all | [Charts](#charts) |
| Chart data | One linked block per chart; waterfall and football-field helper columns; 8 chart checks | all | [Charts](#charts) |
| February call | FY2026 forecasts to score against actuals and consensus | F6 | |
| Checks | 13 checks; the overall line must read OK | | [Checks](../appendix/method.md#how-the-model-is-checked) |
| Sources | Mirror of [sources.md](../sources.md) | | |

## Key outputs (7 Dec 2026)

| | Value | Tab |
| --- | --- | --- |
| WACC | 9.31% (beta 1.45) | WACC |
| Base-case value per share | €1,126 | DCF |
| Price-implied volume growth, FY2026–31 | 9.4% a year (FY2027 13.4%) | Reverse DCF |
| Break-even WACC | 11.8% | Reverse DCF |
| Target price | €1,084 (bear €799 / base €1,126 / bull €1,405) | Scenarios |

## Rebuild it

The workbook is written by [`build/build_model.py`](build/build_model.py) from the CSVs in [`data/extracted/`](../data/extracted/). How to rebuild and check it: [check/README.md](check/README.md).

## Charts

The report's charts are Excel charts, not pictures drawn elsewhere. Each one on the **Charts** tab plots a block on **Chart data**, and every figure in that block is a green link to the model (for example `=History!N7+History!O7`). Change an input on Assumptions and the charts move with the model.

| Chart | What it shows | Built from | Construction |
| --- | --- | --- | --- |
| E1 | Processed volume, FY2019–FY2025 | History | Column |
| E2 | Net revenue and EBITDA margin, FY2025A–FY2031E | Forecast | Column plus line on a second axis |
| E3 | Base-case volume against the path the price implies | Forecast, Reverse DCF | Line |
| E4 | Take rate since 2019, reported and without the large customer | History, Yield bridge | Line |
| E5 | Take-rate bridge, H1 2025 → H1 2026 | Yield bridge | Waterfall |
| E6 | Break-even curve, existing-merchant growth and the floor | Pricing break-even | Scatter |
| E7 | EBITDA margin walk, FY2025 → FY2026E | Costs | Waterfall |
| E8 | Finance income as % of pre-tax profit | History | Column |
| E9 | From cash flows to equity value | DCF | Waterfall |
| E10 | Football field: DCF grid, scenarios, peers, target, price | DCF, Scenarios, Comps | Floating bar |
| E11 | EV / EBITDA, peers against Adyen | Comps | Column |

**Waterfalls** are stacked columns on an invisible base. Four helper columns do the work: Base `=MIN(running total before, after)`, Total for the start and end bars, Up `=MAX(step, 0)` and Down `=MAX(−step, 0)`. **The football field** is a stacked bar whose first series (the low) has no fill, so only the low-to-high range shows. Both are standard constructions you can rebuild by hand in a blank sheet.

The Chart data tab checks itself: each waterfall must land on its end bar, every football-field bar must equal its high, and the DCF range must contain the base-case value. The overall result feeds the Checks tab.

`build/render_charts.py` has Excel open the workbook, recalculate it and print the Charts tab to PDF; each chart is cropped out as a vector SVG (used by the report) and a 600 dpi PNG, in [`report/charts/`](../report/charts/).
