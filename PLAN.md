# Adyen: Margin for Growth — Project Plan

Revised 8 Dec 2026 (scope cut) · Muhammad Ghazwan · Independent student project, not investment advice.

## The question

**Has Adyen traded margin for growth, and does a share price down 37% in a year already price that in?**

The project works out what today's price assumes, checks whether that is too cautious or too generous, and puts its own FY2026 forecasts on the record before Adyen reports on 11 February 2027.

### Why it matters now (checked against Adyen's own documents, 7 Dec 2026)

| Fact | Source |
| --- | --- |
| Growth sped up: Q3 2026 net revenue €738.1m, +23%; processed volume €451.1bn, +30% | Adyen Q3 2026 business update (S1) |
| Margin given up: 2026 EBITDA margin now expected at 50% (53% in 2025); the "above 55% by 2028" objective was discontinued in October | S1; H1 2026 letter (S3) |
| Take rate fell: 16.2 bps in H1 2026 from 16.8 bps in H1 2025; Adyen attributes it to "expected volume tiering" | S3 |
| Over €1bn spent on acquisitions: Talon.One (€750m) and Orb ($335m), closed 1 Jul 2026 | S3 |
| The market reacted: €848 on 7 Dec 2026, down 37% over one year | Google Finance (S7) |
| 2027 objectives come with H2 2026 results on 11 Feb 2027 | Adyen investor calendar (S10) |

Full fact check, including two claims that were rejected: [appendix/phase-0-verification.md](appendix/phase-0-verification.md).

## Scope, revised 8 December 2026

The first version grew past what one person can rebuild by hand and defend line by line: a 36-page report with about 100 exhibits, a segment-level forecast, a Python solve engine with ten solve blocks, a separately valued float, peer-beta relevering and several sensitivity grids. This version keeps the same question, the same six findings and the same quality bar, and cuts the machinery by roughly a third.

**The test for every piece that stays:** could I rebuild it in a blank Excel file, and explain every number in an interview?

| Kept | Simplified | Dropped |
| --- | --- | --- |
| History of 15 half-years, take-rate bridge, margin walk | Forecast at company level, not by segment | Segment-level forecast |
| One FCFF DCF with CAPM WACC | Beta regressed in the sheet with `SLOPE`, not a script | Peer beta unlevering and relevering |
| One reverse DCF, solved with Goal Seek | One solve (growth) plus one break-even WACC, instead of ten solve blocks | Tornado chart, take-rate × volume grid, exit-multiple cross-check |
| Bear, base, bull scenarios and a probability-weighted target | Scenario switch on the Assumptions tab (`CHOOSE`) | Separate DCF for the interest on merchants' money (now one line in the main DCF) |
| Comparables as a cross-check | Break-even test for tiering on the central case | Break-even by merchant size band |
| The February call | Report of 20 pages and 57 exhibits (from 36 and 101) | Sensitivity tab, "Findings & actions" tab (now on the Cover) |

## Results first: the six findings

Each finding is a **number** compared against a **benchmark**, with a decision rule written before the data came in.

| # | Finding | Benchmark | Rule (set before the data) | Where in the model |
| --- | --- | --- | --- | --- |
| **F1** | Volume growth a year to FY2031 that today's price implies | Our base-case growth | Implied ≥ 5 points **below** base → **Buy**; within ±5 → **Hold**; ≥ 5 above → **Sell** | Reverse DCF |
| **F2** | Share of the take-rate fall from changes *inside* segments vs segment mix | Total change H1 2025 → H1 2026 | Inside segments ≥ 60% → **tiering-driven**: model a take rate that keeps falling | Yield bridge |
| **F3** | Extra volume needed to repay 1 bp of price | How fast existing merchants grow | Growth above the hurdle → tiers **pay**, keep them; below → tighten | Pricing break-even |
| **F4** | Share of the 2025 → 2026 margin fall that is recurring | Total fall | Recurring > 50% → **margin risk**: no return to 55%+ in the base case | Costs |
| **F5** | Interest on merchants' money as a share of pre-tax profit | Pre-tax profit | Material → value it as its own line, use own cash (not total cash) in the bridge | History, Forecast, DCF |
| **F6** | Our FY2026 forecasts vs actuals | Consensus error | Beat consensus on ≥ 2 of 4 → edge shown; otherwise say where the model was wrong | February call |

The thresholds (±5 points, 60%, 50%) are judgement, set before the data. If one proves badly chosen, the report says so rather than moving it.

## Deliverables

| Deliverable | Folder | What it is |
| --- | --- | --- |
| Excel model | `01-model/` | 15 tabs: Cover, Assumptions, History, Yield bridge, Costs, Pricing break-even, Forecast, WACC, DCF, Reverse DCF, Scenarios, Comps, February call, Checks, Sources. Live formulas; three solved values pasted with a check each; Checks tab must read OK |
| Independent check | `01-model/check/` | `dcf_check.py` rebuilds the forecast and DCF in plain Python and solves the three pasted values |
| Equity research report | `report/` | 20 pages, answer first; every number from the model |
| Earnings call | `03-earnings-call/` | `preview.md` locked before results (never edited after) and `reaction.md` |
| README and method | root, `appendix/` | Results table, read-by-role, tab map; one method note |

### Report layout (about 20 pages)

1. Cover: rating, target, price, the headline and the key numbers
2. Summary: one page with the six findings, the valuation and the three actions
3. Thesis 1/3, the price implies too little growth (F1): reverse DCF and growth history
4. Thesis 2/3, the take rate is a pricing choice (F2, F3): bridge and break-even
5. Thesis 3/3, the margin reset is mostly recurring (F4): margin walk and cost per € bn
6. Company and history (two pages): volume, segments, take rate, margins, cash and interest (F5)
7. Forecast (one page) and valuation (DCF, WACC, grid; two pages)
8. Scenarios and target (one page), comparables (one page)
9. Risks and catalysts; the February call (F6)
10. Appendix: income statement, cash and balance-sheet items, sources, limits, disclosures

## Timeline

| When | Output |
| --- | --- |
| 7 Dec | Facts verified; Phases 1–4 built (first version) |
| 8 Dec | Scope cut (15-tab model); report and GitHub redesigned; report on GitHub Pages |
| 9–14 Dec | Loose ends: social preview, pinned repo |
| Dec–Jan | Learn the model well enough to defend every number; rebuild WACC, DCF and reverse DCF by hand |
| 26 Jan–5 Feb | Workbook checked in Excel; consensus recorded; preview drafted |
| **~6 Feb** | **Preview locked and committed. Not edited afterwards.** |
| 11 Feb | Adyen H2 2026 results and 2027 objectives |
| By 13 Feb | Reaction note, model and report updated |
| 14–20 Feb | CV line, portfolio card, one-page summary |

## Rules

1. Every number is sourced in `sources.md` (link and date read) or labelled as our estimate.
2. Share price pulled on the day, with the date beside it.
3. Net cash excludes merchant funds.
4. "Take rate" = net revenue ÷ processed volume, Adyen's own definition.
5. Consensus and peer data labelled secondary.
6. Verdict and target written last, from the model.

## Limits

- Public data only; no management access or merchant-level data.
- Some splits are estimates and are marked (EST).
- Study project, not investment advice.
