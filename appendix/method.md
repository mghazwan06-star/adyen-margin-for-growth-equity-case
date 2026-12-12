# Method: how each number is built

Every step below is a standard analyst tool you can rebuild in a blank Excel file. Tab names refer to [`01-model/adyen-model.xlsx`](../01-model/adyen-model.xlsx). Figures are as at 7 December 2026.

## The question and the rules

**Has Adyen traded margin for growth, and does a share price down 37% in a year already price that in?** The project works out what today's price assumes, checks whether that is too cautious or too generous, and puts its own FY2026 forecasts on the record before Adyen reports on 11 February 2027.

Each finding is a number compared with a benchmark, and the rule that turns it into a verdict was written on 7 December 2026, **before** the data was collected. The thresholds are judgement; if one proves badly chosen, the report says so rather than moving it.

| # | Finding | Rule (set before the data) | Tab |
| --- | --- | --- | --- |
| **F1** | Volume growth a year to FY2031 that today's price implies, against our base case | Implied ≥5 points below base → **Buy**; within ±5 → **Hold**; ≥5 above → **Sell** | Reverse DCF |
| **F2** | Share of the take-rate fall from changes inside segments, against segment mix | Inside segments ≥60% → **tiering-driven**: model a take rate that keeps falling | Yield bridge |
| **F3** | Extra volume needed to repay 1 bp of price, against existing-merchant growth | Growth above the hurdle → tiers **pay**, keep them; below → tighten | Pricing break-even |
| **F4** | Share of the 2025 → 2026 margin fall that is recurring | Recurring >50% → **margin risk**: no return to 55%+ in the base case | Costs |
| **F5** | Interest on merchants' money as a share of pre-tax profit | Material → value it as its own line; own cash (not total cash) in the bridge | History, Forecast, DCF |
| **F6** | Our FY2026 forecasts against actuals, and against consensus | Beat consensus on ≥2 of 4 metrics → edge shown; otherwise say where the model was wrong | February call |

**Working rules:** every number is sourced in [sources.md](../sources.md) or labelled as our estimate; the share price is pulled on the day; net cash excludes merchant funds; "take rate" is net revenue ÷ processed volume, Adyen's own definition; consensus and peer data are labelled secondary; the verdict and target are written last, from the model.

## 1. History (tab: History)

Fifteen half-years of Adyen's reported figures, H1 2019 to H1 2026, typed from the shareholder letters with a source ID in row 5. Volume, net revenue, costs, cash and headcount are inputs (blue). Everything else is a formula, including EBITDA, take rate, growth and cost per € bn.

- **Take rate** = net revenue ÷ processed volume × 10 (€ m ÷ € bn gives € m per € bn; × 10 gives basis points). This is Adyen's own definition.
- **Own cash** = cash − payables to merchants + receivables from merchants. At June 2026 it is €4.9bn, the figure Adyen states. Total cash is €12.4bn, but €7.5bn of that is merchants' money.
- **Checks:** pre-tax profit rebuilt from its parts ties to the reported figure in every half.

## 2. Why the take rate fell (F2, tab: Yield bridge)

A **mix / rate decomposition**. The average take rate is each segment's rate weighted by its share of volume, so a change in the average splits into two parts:

- **Mix** = Σ (change in a segment's volume share × its old take rate): volume moving to cheaper Platforms.
- **Within** = Σ (new volume share × change in the segment's take rate): each segment's own price falling.

H1 2025 → H1 2026: −0.64 bps in total, of which −0.10 is mix and −0.54 is within segments (**84%**). A very large, near-zero-fee customer left the mix in 2024–25. Its volume is estimated from Adyen's growth with and without it (EST), and it explains almost none of the latest year.

## 3. Does tiering pay? (F3, tab: Pricing break-even)

If the take rate falls by Δ from t, revenue is unchanged only if volume rises by Δ ÷ (t − Δ). For Δ = 1 bp at t = 16.85 bps, that is **6.3%** extra volume per basis point.

The benchmark is how fast existing merchants grow. Adyen says about two thirds of H1 2026 growth came from customers onboarded in 2024 or earlier. We assume they were 95% of the H1 2025 base (EST). That gives **16.7%** growth, 2.7 times the hurdle, so the tiers pay. Below about 7 bps, one more basis point needs more volume than merchants add: that is the floor. The tiers cost about **€81m** of net revenue a year (0.56 bps from the F2 bridge × volume).

## 4. Where the margin went (F4, tab: Costs)

A margin walk from FY2025 (52.7%) to Adyen's guided FY2026 (50.0%). Each cost line's change is measured as a share of net revenue. Organic staff and other costs make up the **recurring** part (53% of the fall). Acquisitions (about 1 point, Adyen's estimate) and one-off deal costs are the rest. The total is fixed by guidance; only the split uses estimates (Q4 revenue, H2 cost split).

## 5. Forecast (tab: Forecast)

One company-level chain, FY2025A to FY2031E:

1. **Volume**: FY2026 = H1 actual + Q3 actual + Q4 2025 × 1.28. After that, each year = last year × (1 + growth). Growth starts at 22% in FY2027 and falls 2 points a year.
2. **Take rate**: FY2026 = net revenue ÷ volume. After that it falls 3.3% a year (the F2 evidence).
3. **Net revenue** = volume × take rate ÷ 10. FY2026 is FY2025 × 1.215 (the lower half of guidance).
4. **EBITDA** = net revenue × margin. The margin is 50% in 2026–27, then moves in a straight line to 53% in 2031 (F4: no return to 55%+).
5. **FCFF** = EBIT × (1 − tax) + D&A − capex − increase in working capital.
6. **Interest on merchants' money (F5)**: float = volume × 0.466% (payables less receivables ÷ annual volume). Interest = float × yield, with the yield fading from 2.47% to 2.0%, after tax. It is added to FCFF as its own line.

## 6. Discount rate (tab: WACC)

**CAPM**: cost of equity = risk-free rate + beta × equity risk premium = 3.22% + 1.45 × 4.20% = **9.31%**. Adyen has no financial debt, so WACC = cost of equity. Leases are deducted in the bridge instead.

- **Beta** is regressed in the sheet. Weekly log returns are `=LN(price ÷ last week's price)`, and the raw beta is `=SLOPE(Adyen returns, Euro Stoxx 50 returns)` = 1.67 (R² 0.26). The Blume adjustment, 0.67 × raw + 0.33, gives 1.45.

## 7. DCF (tab: DCF)

- The cash flows are H2 2026 (FY2026 less the H1 actual) and FY2027 to FY2031. Each is discounted from 30 June 2026 at mid-year: t = 0.25, 1, 2, 3, 4, 5.
- **Terminal value** = FY2031 cash flow × (1 + 3%) ÷ (WACC − 3%), discounted 5.5 years. It is 76% of enterprise value, at 12.6x FY2031 EBITDA.
- **Bridge**: enterprise value + own cash, pro forma (€4.6bn after the acquisitions) − leases (€0.4bn). That gives equity at 30 June, rolled forward to 7 December at the WACC, ÷ 31.7m diluted shares = **€1,126**.
- **WACC × terminal growth grid**: each cell is one formula that re-discounts the same cash flows.

## 8. What the price implies (F1, tab: Reverse DCF)

The same chain with one blue input: FY2027 volume growth, still fading 2 points a year. **Goal Seek** sets value − price to zero by changing it, which gives 13.4%. That path compounds at **9.4% a year** for FY2026–31, against 18.0% in the base case. The gap is −8.6 points, beyond the −5 point line, so the rating is **Buy**.

A second Goal Seek finds the WACC at which the base case is worth the price: **11.8%**, 2.5 points above ours.

## 9. Scenarios and target (tab: Scenarios)

Three stories move four drivers together: FY2027 growth, take-rate decline, FY2031 margin and capex. The selected case flows through the model via `CHOOSE` on the Assumptions tab.

| | Bear | Base | Bull |
| --- | --- | --- | --- |
| Value per share | €799 | €1,126 | €1,405 |
| Probability | 30% | 50% | 20% |

Target = SUMPRODUCT(values, probabilities) = **€1,084** (+28%).

The values are pasted (each case run once). A check confirms the stored value of the selected case equals the live DCF.

## 10. Comparables (tab: Comps)

Five listed payment peers (secondary data, 7 Dec 2026). The peer median EV / LTM EBITDA is 8.0x. Applied to Adyen, it gives **€471**: roughly what Adyen is worth if it stopped growing, so it is a floor, not a value. On own cash, Adyen trades at 16.9x.

## How the model is checked

- **Checks tab**: 13 checks, and the overall line must read OK. One of them is the Chart data tab's own checks, so a chart that no longer reconciles to the model fails the workbook.
- **`01-model/check/dcf_check.py`** rebuilds the forecast, beta, WACC and DCF in plain Python from hard-coded inputs only. It also solves the three pasted values (implied growth, break-even WACC, scenario values). The value per share matches the workbook to the cent.
- **`01-model/check/recalc_values.py`** recalculates every formula with an open-source engine; the report reads its output.
- **`01-model/check/excel_vs_python.py`** compares that engine with Microsoft Excel's own recalculation on every formula cell; they agree on all 2,014.
- **Charts** in the report are the workbook's own Excel charts (Charts tab), exported by `01-model/build/render_charts.py`. Nothing in the report is drawn outside Excel.

## Limits

- Public data only. There is no merchant-level data, and tier schedules are not disclosed.
- Estimates are yellow in the model: the large customer's volume, existing merchants' share of the base, Q4 2026, the H2 cost split, the forecast drivers and the scenario probabilities.
- The market explains only a quarter of Adyen's weekly moves, so the beta is noisy. The grid shows what a point either way does.
- Peer, consensus and market data are secondary and labelled.

## What changed on 8 Dec 2026

The first version used a segment-level forecast, a separately valued float, a Python solve engine with ten solve blocks, peer-beta relevering, a tornado chart and three sensitivity grids. It was cut to the tools above so that every number can be rebuilt by hand and defended. The answer barely moved: Buy in both versions. The base case went from €1,178 to €1,126 and the target from €1,133 to €1,084.
