# Phase 4: What today's price already assumes

Built 7 Dec 2026. Model tabs: `Reverse DCF`, `Scenarios`, `Sensitivities`, `Comps` and the calculation tab `Engine` in [`01-model/adyen-model.xlsx`](../01-model/adyen-model.xlsx), rebuilt by [`01-model/build/phase4_implied.py`](../01-model/build/phase4_implied.py). Independent recalculation: [`01-model/check/dcf_check.py --phase4`](../01-model/check/dcf_check.py). Draft charts: [tornado](charts/f1-tornado-draft.png), [reverse DCF](charts/f1-reverse-dcf-draft.png), [scenarios](charts/f1-scenarios-draft.png).

## Result

| # | Number | Value | Pre-set rule | Verdict |
| --- | --- | --- | --- | --- |
| **F1** | Volume CAGR FY2026–31 that the price of €848.00 needs, at my base-case take rate and margin | **8.8%** a year (≈5.0% net revenue growth), against **18.7%** in my base case: **9.9 pp** of cushion | Implied ≥5 pp below base → Buy | **Buy** |
| Robustness | Same solve under harsher discount rates | Buy in 4 of 5 cases (gaps −12.5, −9.9, −6.5, −5.7 pp); **Hold** only when beta 1.67 and ERP 5.0% are combined (gap −2.1 pp) | | Holds unless the discount rate is pushed to the top of the range |
| **The one number that flips it** | WACC at which the verdict becomes Hold | **10.7%** (model 9.3%), equal to a beta of about **1.78** at the model's 4.2% ERP | | Needs 1.4 pp more discount rate than I use |
| Value | Base case, probability-weighted | **€1,178** base (+39%); **€1,133** probability-weighted (+34%) | | Placeholder for Phase 5's target price |

**In one sentence:** the price assumes Adyen's volume growth halves almost at once (from +24–30% now to about 12.6% next year, then fading to about 5% by 2031), which leaves net revenue growing 5% a year, the pace of a mature payments company. Adyen is growing net revenue 21–23% this year.

## What the price implies (reverse DCF)

Each solve changes only the named driver until the model's value per share equals the price.

| Driver solved | Held fixed | Price implies | My base case |
| --- | --- | --- | --- |
| **Volume CAGR FY26–31** (F1) | Take rate −3.3% a year; margin 50% → 53% | **8.8%** (FY27 growth 12.1% fading 2 pp a year) | 18.7% (FY27 22%) |
| Take rate FY2031E | Base volume path; margin 53% | **8.1 bps**, a fall of 12.8% a year, close to the ~7 bps floor from F3 | 13.6 bps (−3.3% a year) |
| EBITDA margin FY2031E | Base volume path; base take rate | **33%** | 53% (FY2025: 52.7%; FY2026 guide 50%) |

So the price is consistent with any one of: growth far below today's, a take rate that collapses to the pricing floor, or a margin that falls by about a third. Each is a much harsher outcome than anything in Adyen's reported history.

**Does the answer depend on the path's shape?** Barely. A flat path implies 9.1% a year, my 2 pp fade 8.8%, a 4 pp fade 8.6%.

**Does it depend on the discount rate?** Yes, and this is the main risk to the call:

| Case | WACC | Value (base drivers) | Volume CAGR the price implies | Gap to base | F1 |
| --- | --- | --- | --- | --- | --- |
| Low beta (2y Blume 1.29) | 8.6% | €1,300 | 6.2% | −12.5 pp | Buy |
| **Model (beta 1.45, ERP 4.2%)** | **9.3%** | **€1,178** | **8.8%** | **−9.9 pp** | **Buy** |
| High beta (5y raw 1.67) | 10.2% | €1,045 | 12.2% | −6.5 pp | Buy |
| ERP 5.0% (practitioner norm) | 10.5% | €1,017 | 13.0% | −5.7 pp | Buy |
| High beta and ERP 5.0% | 11.6% | €904 | 16.7% | −2.1 pp | **Hold** |

## Three named stories (Scenarios tab)

| | Bear: tiering race to the bottom | Base: growth with a pricing bill | Bull: platform compounding |
| --- | --- | --- | --- |
| Volume CAGR FY26–31 | 13.4% | 18.7% | 21.7% |
| Take rate FY2031E | 12.4 bps | 13.6 bps | 14.9 bps |
| EBITDA margin FY2031E | 48% | 53% | 57% |
| Value per share | **€833** (−2%) | **€1,178** (+39%) | **€1,472** (+74%) |
| Probability (my judgement) | 30% | 50% | 20% |

**The price sits almost exactly on the bear case** (4% of the way from bear to base). Weighted value €1,133. The reasoning for each probability is written on the tab; the bear gets more weight than the bull because the margin objective was withdrawn and F2/F4 point that way. If the bear were 50% likely (base:bull ratio unchanged) the weighted value would still be €1,047, +23% above the price.

## What moves the value (Sensitivities tab, one input at a time)

| Input | Low → high | Value per share | Swing |
| --- | --- | --- | --- |
| FY27 volume growth | 17% → 27% | €998 → €1,389 | €392 |
| Equity risk premium | 5.0% ← 3.5% | €1,017 ← €1,377 | €360 |
| Beta | 1.67 ← 1.29 | €1,045 ← €1,302 | €256 |
| FY31 EBITDA margin | 48% → 58% | €1,094 → €1,262 | €168 |
| Volume growth fade | 3 ← 1 pp a year | €1,105 ← €1,255 | €150 |
| Take-rate decline | 5.0% ← 1.5% a year | €1,109 ← €1,256 | €147 |
| Terminal growth | 2.5% → 3.5% | €1,116 → €1,251 | €135 |
| Long-run deposit yield (F5) | 1% → 3% | €1,119 → €1,237 | €118 |
| Capex | 7% ← 4% | €1,128 ← €1,203 | €75 |
| Working capital | 5% ← 0% | €1,170 ← €1,183 | €13 |

Volume and the discount rate dominate. **Every one-at-a-time case stays above the price** (lowest: €998). In the WACC × terminal-growth grid none of the 25 cells falls below €848 (lowest €916, at WACC 10.3% and g 1.5%); in the take-rate × volume grid one does (€826: take rate falling 6% a year with FY27 volume growth of only 14%).

## Comparables (Comps tab): context, not valuation

| | EV / LTM EBITDA | Forward P/E | Consensus revenue growth |
| --- | --- | --- | --- |
| PayPal | 8.0x | 9.9x | 4.2% |
| Fiserv | 7.7x | 7.2x | −0.5% |
| Global Payments | 8.7x | 6.1x | (acquisition-inflated) |
| Nexi | 7.5x | 6.6x | (disposal-distorted) |
| Worldline | 9.3x | 2.8x | −2.0% |
| **Adyen, own-cash basis** | **16.9x** | 20.5x (aggregator) | 21.0% |

- Peers trade at **7.5–9.3x** EBITDA and are low-growth and mostly levered. At the peer median Adyen would be worth **€471**, 44% below the price: the market pays about twice the mature-peer multiple for Adyen's growth. This does not contradict F1; it shows how much of the price is already a growth premium, and that a no-growth Adyen would be worth a lot less than €848.
- My Gordon terminal value is equivalent to **11.1x FY2031E EBITDA**, almost 6 turns below Adyen's own multiple today (16.9x) and 3 above the peers (8.0x). The 14x exit-multiple placeholder gives €1,324; it stays a cross-check.
- **Why own cash matters:** an aggregator's EV counts total cash (€12bn incl. merchants' money), giving 11.4x. Using Adyen's own €4.6bn pro forma gives 16.9x.
- Peer-derived beta (unlevered, median) is **0.53**, a cost of equity of 5.5%. Mature levered peers have far lower equity risk than Adyen's own return history, so this is a floor, not a candidate; the tested range stays 1.29–1.67.

## What changed since Phase 3 (and why)

| Change | Effect | Reason |
| --- | --- | --- |
| Take-rate decline 2.5% → **3.3%** a year | about −3% on value | **Consistency fix.** Phase 1 concluded "about 0.5 bps a year" (3–4% a year ex-large customer: 2.6% then 3.9%); Phase 3 had used 2.5%, which was kinder than my own finding. Corrected in the conservative direction |
| Price €843.80 → **€848.00**, valuation date 4 → 7 Dec | price +0.5% | Re-pulled on the day (Google Finance and stockanalysis.com agree) |
| Risk-free 3.3% → **3.22%** | about +1% | Bund 3.215% on 7 Dec (Trading Economics) |
| Value per share €1,197 → **€1,178** | −1.6% net | The three items above |

Nothing else in the base case was changed. In particular **the volume path was not touched after I saw the first-pass +42%**: any tweak after that point could be motivated, so the base case is frozen and the doubts are carried by the bear case and the discount-rate table instead. Decision rules and thresholds are unchanged (still Q3 open).

## Self-audit

What I checked, and what it found:

1. **Two independent calculations agree.** The workbook was recalculated by an open-source formula engine ([`recalc_values.py`](../01-model/check/recalc_values.py)) and compared with the plain-Python script on **90 numbers**: base value, all three reverse solves, the five discount cases, fade cases, flip point, three scenarios, 20 tornado runs, and both 5×5 grids. Maximum difference under 1e-5 euros or percentage points. Checks tab: **all OK**.
2. **Solver integrity.** Each of the 10 price-solving blocks lands within €0.01 of the price and ends strictly inside its starting bracket (not on a bracket edge); the flip-point solves converge.
3. **Found and fixed:** (a) the take-rate decline inconsistency above; (b) the Sources tab had accumulated duplicate rows from re-running Phase 3 (the script is now idempotent); (c) `PLAN.md` quoted a 10% threshold for F5 where the pre-set rule is 5% (text corrected; the rule never changed); (d) Phase 3 text and F5 (now 11.2% of equity value, was 10.9%) carried pre-refresh numbers, updated.
4. **Structural conservatism I did not fix, and its direction.** The explicit forecast stops in 2031 while net revenue is still growing about 11%, then drops straight to 3% growth. A fade period would add value, so it would lower the growth the price implies: it makes F1's Buy *safer*, not weaker.
5. **Sensitivities were fixed before results.** Ranges and their reasons are written next to each input; the scenario inputs came from earlier findings (bear volume = F3's existing-merchant growth, 16.7%; yield decline from F2).

## Limits

- **The discount rate is the weak point.** ERP is Damodaran's 1 October figure (the December one could not be retrieved); beta is my own regression with a 1.29–1.67 range. The Buy turns to Hold only at the extreme corner, but a reader who prefers beta 1.7 and ERP 5% gets Hold.
- **Comps are secondary data, LTM not NTM**, from an aggregator, not reconciled to filings; Nexi's and Worldline's EBITDA do not match the aggregator's own ratios exactly and their growth forecasts are distorted by disposals. Used for context only.
- **My base case is judgement.** The volume path (18.7%) is below consensus revenue growth (21% a year) but is still my number; F1 compares the price with it, so a lower base would shrink the cushion (a base CAGR of 13.7% would be the Hold boundary).
- **Probabilities are judgement,** with the reasoning written beside them.
- The workbook stores formulas, not results, so Excel (or the recalculation script) computes the numbers on opening.

## Plain-terms guide

- **Reverse DCF.** A normal valuation asks "given my forecast, what is the share worth?". This one asks "given the price, what forecast is the market assuming?" It is like seeing a house's asking price and working out what rent it must earn. Here the €848 price only needs Adyen to grow about 9% a year in volume, while it is growing 24–30% now.
- **Why net revenue is the sharper way to say it.** Volume 8.8% minus a 3.3% yearly fall in the take rate leaves net revenue growing about 5% a year. That is how a mature company grows, not Adyen.
- **The cushion (9.9 pp)** is how much slower growth could be, in my base case, before the price would be fair. The rule asks for 5 pp, so this passes.
- **Why the discount rate can flip it.** A higher required return shrinks all future cash, so the price then needs more growth to be fair. At a 10.7% rate the cushion shrinks to exactly 5 pp.
- **Bear, base, bull** are three consistent stories, not three random numbers: faster growth goes with higher margin and a slower fall in the take rate, and the reverse. The price sits on the bear, so the market is paying for the bad story and getting the others free, if the probabilities are right.
- **Why peers don't settle it.** The peers grow about 0–4% and carry debt; Adyen has no debt and grows five times faster. They show what a no-growth Adyen would be worth (about €471), not what it should trade at.
