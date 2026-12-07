# Phase 3: The valuation engine

> **Updated in Phase 4 (7 Dec 2026):** the figures below are the Phase 3 first pass (€1,197 at price €843.80). After a consistency fix (take-rate decline 2.5% → 3.3% a year, as Phase 1 found) and a re-pull of price and Bund, the base case is **€1,178** at €848.00 (F5: 11.2% of equity value; FY2031E take rate 13.6 bps). See [phase-4-implied-growth.md](phase-4-implied-growth.md#what-changed-since-phase-3-and-why).

Built 7 Dec 2026. Model tabs: `Assumptions`, `Forecast`, `DCF`, `WACC` in [`01-model/adyen-model.xlsx`](../01-model/adyen-model.xlsx), rebuilt by [`01-model/build/phase3_valuation.py`](../01-model/build/phase3_valuation.py). Independent recalculation: [`01-model/check/dcf_check.py`](../01-model/check/dcf_check.py).

## Result

| # | Number | Value | What it means |
| --- | --- | --- | --- |
| **F5** | Share of equity value that depends on interest earned on merchants' money | **10.9%** (PV of float income €4.1bn of €37.9bn) | Above the pre-set 5%: **value separately**, flag rate-cut risk. A fall in the long-run deposit yield from 2.0% to 1.0% takes about 5% off the value per share |
| Engine | Value per share, first-pass base case | **€1,197** vs €843.80 (+42%); independent script gives €1,197.4521, the model €1,197.4521 | Placeholder base case: **not the verdict**. The verdict (F1) comes in Phase 4 after the base case is tuned and the price is reverse-solved |
| Engine | What the base case needs | Volume CAGR FY26–31 **18.7%**, take rate 16.3 → 14.2 bps, EBITDA margin 50% → 53%, WACC 9.4% | The implied-growth question (F1) is: how low can the volume path go before value falls to €844? |

Where the value sits: terminal value is **77% of enterprise value**, so the conclusions are mostly about what Adyen earns after 2031. Cash at 30 Jun 2026 adds €4.6bn (Adyen's own figure net of Talon.One and Orb), leases take off €0.4bn.

## What moves the value (one input at a time, first-pass base case)

| Input | Change | Value per share | vs base |
| --- | --- | --- | --- |
| Volume growth FY27 (fading 2 pp a year) | 22% → 15% | €948 | **−21%** |
| Equity risk premium | 4.2% → 5.0% | €1,035 | −14% |
| Beta | 1.45 → 1.67 (5y raw) | €1,063 | −11% |
| Beta | 1.45 → 1.29 (2y Blume) | €1,322 | +10% |
| EBITDA margin FY31 | 53% → 48% | €1,111 | −7% |
| Terminal growth | 3.0% → 2.5% | €1,135 | −5% |
| Take-rate decline | 2.5% → 4.0% a year | €1,135 | −5% |
| Deposit yield, long run | 2.0% → 1.0% | €1,140 | −5% |

Volume growth is the lever that matters most, which is why F1 is framed as "what growth does the price need". The discount rate comes second; the beta alone spans ±10%, so the note states the range rather than a point.

## How it was built

1. **Revenue.** FY2026E net revenue is anchored on Adyen's guidance (21.5% growth, lower half of 21–23% constant currency: H1 +21%, Q3 +22%). Volume is H1 actual + Q3 actual (€451.1bn) + Q4E (+28%). The implied Q4 net revenue growth is checked to be inside 15–30%. From FY2027E, three segments each grow volume at the total path plus a spread, and each segment's yield falls 2.5% a year (tiering).
2. **Costs.** EBITDA margin: 50% in 2026 (guided), held in 2027, then linear to 53% in 2031. 53%, not the withdrawn "above 55%", because F4 found recurring costs (53% of the margin fall) led it.
3. **Cash items.** Capex 7% of net revenue in 2026 (guided), then 5% (Adyen: back toward historical levels). D&A falls from 5.9% to 4.5% of net revenue. Working capital (excluding merchant money): 2% of each year's rise in net revenue (immaterial).
4. **Interest on merchants' money.** The float (payables less receivables, €7.5bn) is 0.47% of annualised volume and earns a yield that fades from 2.47% (H1 2026 implied) to 2.0%. It sits below EBITDA, so it is valued as a separate block (F5). Interest on Adyen's own cash is not forecast: own cash is added at face value.
5. **Discounting.** FCFF from 1 Jul 2026 (the H1 balance sheet already holds H1's cash), mid-period, from 30 Jun 2026, then the equity value is rolled forward 157 days to 4 Dec at the discount rate. WACC = cost of equity = 3.3% + 1.45 × 4.2% = **9.39%** (no financial debt; leases deducted as debt).
6. **Beta.** Regressed myself: Adyen vs Euro Stoxx 50, weekly returns, 5 years: raw 1.67 (standard error 0.18, R² 0.26), Blume-adjusted 1.45. 2 years: raw 1.44, adjusted 1.29. Third-party figures (1.29–2.11) bracket it.

## Checks

- Independent script (reads only the blue inputs and the reported history, rebuilds the whole forecast and DCF in plain Python) matches the DCF tab to four decimals. Checks tab: OK.
- New checks: WACC above terminal growth; FY2026E segment volumes sum to the total and implied Q4 growth is plausible; FY2026E margin equals guidance; pro forma own cash within €400m of Adyen's €4.9bn. All OK. The Checks tab's overall line still reads PENDING only because scenario probabilities are a Phase 4 item.

## Limits and what is estimated (yellow cells on Assumptions)

- **Risk-free rate and ERP are secondary and dated:** Bund ~3.3% from Trading Economics (12 Nov 2026), Damodaran's 4.20% implied ERP (1 Oct 2026). Re-pull on valuation day. Many practitioners use ~5% for the ERP; the Phase 4 grid will show it.
- **Volume path, yield decline, terminal margin and the exit multiple are my estimates.** The 14x exit multiple is a placeholder until the comps are in; the exit-multiple cross-check gives €1,359.
- **Pro forma cash of €4.6bn** is Adyen's figure and it reconciles: Talon.One (€750m) plus Orb ($335m, about €0.29bn) is about €1.04bn, of which €655m was already paid before 30 Jun ("prepaid acquisition consideration" in the H1 2026 balance sheet and cash flow). Only about €0.3bn was still to pay, so €4.9bn → €4.6bn.
- Lease additions after 2026 are not modelled (capex excludes right-of-use assets); small.
- Peer-beta cross-check is deferred to Phase 4 with the comps.

## Plain-terms guide

- **A DCF** values Adyen as the cash it will hand to its owners over time, shrunk back to today because a euro in 2031 is worth less than a euro now. The shrink rate (WACC, 9.4%) is the return investors demand for the risk.
- **FCFF** is the cash left after tax and after the spending that keeps the business running and growing.
- **Terminal value** is everything after 2031 rolled into one number. At 77% of value, small changes in how fast Adyen grows forever (3% vs 2.5%) matter, so the note shows a grid.
- **Beta** measures how violently Adyen's shares swing relative to the market. Higher beta, higher required return, lower value. Different data sources give 1.3 to 2.1, so honesty means giving a range.
- **Float income** is interest Adyen earns on merchants' money while it sits in transit. It is real profit but depends on interest rates, so it is valued as its own block (11% of equity value).
- **Why a first-pass value is not the answer:** €1,197 only says what *my current guesses* produce. The real question is what growth the price of €844 already assumes. That is the reverse DCF in Phase 4.
