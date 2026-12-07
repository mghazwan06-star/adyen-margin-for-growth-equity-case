# Adyen: Margin for Growth — Project Plan

Revised 7 Dec 2026 · Muhammad Ghazwan · Independent student project, not investment advice.


## The question

**Has Adyen traded margin for growth, and does a share price down 37% in a year already price that in?**

The project solves for what today's price assumes, tests whether those assumptions are too cautious or too generous, and then puts its own forecasts on the record before Adyen reports on 11 February 2027.

### Why it matters now (all verified against Adyen's own documents on 7 Dec 2026)

Full fact check, including two claims that were rejected: [appendix/phase-0-verification.md](appendix/phase-0-verification.md).

| Fact | Source |
| --- | --- |
| Growth sped up: Q3 2026 net revenue €738.1m, +23%; processed volume €451.1bn, +30% | Adyen Q3 2026 business update (S1) |
| Margin given up: 2026 EBITDA margin now expected at 50% (53% in 2025); the "above 55% by 2028" objective, reaffirmed in August, was discontinued in October | S1; H1 2026 letter (S3) |
| Take rate fell: 16.2 bps in H1 2026 from 17.1 bps in H2 2025 and 16.8 bps in H1 2025; Adyen attributes it to "expected volume tiering" | S3 |
| €1bn+ spent on acquisitions: Talon.One (€750m) and Orb ($335m), closed 1 Jul 2026 | S3 |
| Capex pulled forward: 7% of net revenue in 2026 vs 5% before | S1, S3 |
| The market reacted: share price €843.80 (close 4 Dec 2026), −37% over one year, −43% from the 52-week high of €1,485 | Google Finance, 7 Dec 2026 (S7) |
| 2027 objectives come with H2 2026 results on 11 Feb 2027 | Adyen investor calendar (S10) |

**Rejected in Phase 0:** the "~€48m revenue forgone from tiered pricing" (a blogger's own calculation of the total yield decline, not an Adyen figure) and "Adyen's first tiered pricing" (Adyen describes ongoing volume tiering, not a new pricing scheme).

## Results first: what the project must find out

The project is judged by its findings, not its method. Each finding below is a **number**, compared against a **benchmark**, that leads to an **action** someone can take. The decision rule for each is written now, before the data is in, so the result can't be bent to fit a view (the same discipline as the Revolut decision rule).

| # | Finding to quantify | Benchmark it's compared to | Decision rule (set before the data) | Action it drives | Who acts |
| --- | --- | --- | --- | --- | --- |
| **F1** | **The market's implied growth:** the volume CAGR FY26–31 that today's price needs, at my base-case yield and margin | Adyen's own growth (Q3 2026: +30% volume) and my base case | Implied CAGR ≥ 5 pp **below** my base → undervalued, **Buy**. Within ±5 pp → **Hold**. ≥ 5 pp **above** → **Sell** | Rating and target price | Investor |
| **F2** | **Why the take rate is falling:** bps of the 0.6 bps decline (H1 2025 → H1 2026) from segment mix (shift to lower-yield Platforms) vs decline *within* segments (volume tiering, merchant mix, currency), with the large-customer effect shown separately | Total take-rate change, Adyen-reported | Within-segment ≥ 60% → driven by **tiering as merchants scale**: a pricing choice that keeps falling as they grow. Segment mix ≥ 60% → **structural**, model a permanently lower blended rate | Which take-rate path goes in the base case; what management is told about pricing | Investor, management |
| **F3** | **Does volume tiering pay?** For every 1 bp of take rate given up on existing merchants, the extra volume (%) they must bring for net revenue to break even | Volume growth of existing merchants, estimated from Adyen's statement that about two-thirds of H1 2026 **net revenue** growth came from customers onboarded in 2024 or earlier (the letter says net revenue, not volume; the volume split is my estimate, shown as a range) | Existing-merchant volume growth above break-even → **tiering is paying**, keep it. Below → **not paying**, tighten tier thresholds | A pricing recommendation for management, with the € m at stake | Management |
| **F4** | **Where the margin went:** pp of the 2025 → 2026 EBITDA margin fall by cause (headcount, tech, acquisitions, one-offs) | Cost per € bn processed, 2019–H1 2026 | Recurring costs growing faster than volume → **margin risk**, lower terminal margin. One-off/acquired-led → **recoverable**, keep terminal margin | Terminal-margin assumption; cost recommendation to management | Investor, management |
| **F5** | **Profit from interest rates, not payments:** finance income on bank balances as a share of pre-tax profit (it sits below EBITDA), the € m of pre-tax profit lost per 1 pp cut in rates, and the share of equity value that depends on it; net cash excluding merchant balances | Pre-tax profit (H1 2026: €143.2m finance income = 19.9% of €720.0m); Adyen's stated €4.9bn own cash | Interest-dependent value > 5% of equity value → **value it separately** and flag rate-cut risk. Own cash used in the EV bridge, never total cash (€12.4bn) | EV bridge; a rate-sensitivity line in the note | Investor |
| **F6** | **The February call:** my FY2026 net revenue, volume, yield and margin vs actuals, and my 2027 objectives call | Consensus (secondary) error on the same metrics | Beat consensus on ≥ 2 of 4 metrics → edge shown. Otherwise → report where the model was wrong and fix it | Model update and a public scorecard | Me, investor |

**Headline the project is built to produce (template, filled only from the model):**
> "Adyen's price assumes only **X%** volume growth a year to 2031, against **Y%** in my base case, so the shares are worth **€Z** (**±W%** vs today). **A** bps of the take-rate decline comes from volume tiering, which pays back at **B%** extra volume, so Adyen should **[action]**. I called FY2026 net revenue within **C%** of actual."

If a finding comes out as "no gap", that is still a result: the note says so, with the number and what was checked.

### Three actions the note must end with

1. **For investors:** a rating, target price and the one number that would flip it (from F1 and the tornado).
2. **For Adyen management, on pricing:** keep or tighten volume-tier thresholds, with the € m at stake (F2, F3).
3. **For Adyen management, on cost:** which cost line to hold back and the margin it gives back by 2028 (F4).

Each action states what would change my mind.

## How the findings are built (method, kept behind the results)

| Part | Answers | What gets built |
| --- | --- | --- |
| **A. Unit economics** | F2, F4, F5 | Half-yearly history 2019–H1 2026; take-rate bridge (segment mix vs within-segment: tiering, merchant mix, currency); cost per € bn processed by cost line; growth with and without the largest customer; finance income vs pre-tax profit and rate sensitivity; own cash (€4.9bn) reconciled to total cash (€12.4bn) |
| **B. What the price implies** | F1 | Five-year segment driver forecast; FCFF bridge; WACC (regressed beta, peer-beta cross-check); terminal value by growth and exit multiple; reverse DCF (fix two drivers, solve the third); bull/base/bear as named, consistent stories; tornado; WACC × g and yield × volume grids; comps (Nexi, Worldline, PayPal, Global Payments, Fiserv) |
| **C. Did the trade-off pay?** | F3 | Break-even model: revenue forgone per bp cut vs extra volume needed, by merchant size band (bands labelled as estimates) |
| **The call** | F6 | **Preview note** locked and committed ~6 Feb; **reaction note** within 48h of 11 Feb results |

The decision-rule thresholds (±5 pp, 60%, 10%) are my judgement, set before the data. If one turns out to be badly chosen, the note says so rather than quietly moving it.

Out of scope (deliberately): Power BI dashboard, Talon.One/Orb acquisition returns (deal prices are now disclosed: €750m + $335m; optional add-on if time allows), full Wero analysis (one paragraph linking to the Wero project).

## Deliverables

| Deliverable | Folder | What it is |
| --- | --- | --- |
| Excel model | `01-model/` | Start here, Assumptions, History, Yield bridge, Costs, Forecast, DCF, WACC, Reverse DCF, Comps, Scenarios, Sensitivities, Pricing break-even, Checks, Sources. Inputs in one place, live formulas, Checks tab must read OK |
| Independent DCF check | `01-model/check/` | A short script that recalculates the DCF from the Assumptions tab and compares |
| Initiation note | `02-note/` | 8–10 page 16:9 PDF, answer first. Verdict and target written last, from the model |
| Earnings call | `03-earnings-call/` | `preview.md` (locked before results, never edited after) and `reaction.md` |
| README | root | Answer first, results table, read-by-role, like the Revolut repo |

### Initiation note layout (8–10 pages)

1. Cover: verdict strip (rating, target, price on the day) and the headline sentence
2. Findings and actions: F1–F6 as one number each, then the three actions. A reader who stops here has the whole result
3. Volume: growth with and without the largest customer, segment mix
4. Take rate: bridge waterfall + volume-tiering break-even curve
5. Margin: cost per € bn processed, margin walk 2025→2026, capex
6. Reverse DCF: what the price requires vs my base case
7. Value: football field, tornado, weights table
8. Comparables: peer table + multiple vs growth scatter
9. Risks and catalysts: likelihood × impact grid, the February call box
10. Appendix: statements (balance sheet excl. merchant funds), FCFF bridge, sources and limits

## Timeline

| When | Output |
| --- | --- |
| 7 Dec | **Phase 0 done:** facts verified against Adyen's documents ([verification](appendix/phase-0-verification.md)) |
| 8–21 Dec | Download H1 2019–H2 2024 letters; History tab; cash reconciliation; yield bridge; cost per € bn (Part A) |
| 22 Dec–12 Jan | Forecast, DCF, WACC, reverse DCF, comps, scenarios, pricing break-even (Parts B, C); independent DCF check |
| 13 Jan–5 Feb | Initiation note; README results table |
| **~6 Feb** | **Preview note locked and committed. Not edited afterwards.** |
| 11 Feb | Adyen H2 2026 results and 2027 objectives (confirm date on Adyen's financial calendar) |
| By 13 Feb | Reaction note, model update, CV line finalised |

If exams squeeze the schedule, the note moves. The preview date does not.

## Rules

1. Every number is sourced in `sources.md` (link + date read) or labelled as my estimate.
2. Share price pulled live on the day, with the date next to it. Never from memory.
3. Net cash excludes merchant funds; shown both ways.
4. "Take rate" = net revenue ÷ processed volume, the term and definition Adyen itself uses (H1 2026 letter).
5. Consensus and target prices labelled secondary.
6. If the data shows no gap, the note says so and shows what was checked.
7. Verdict and target written last, from the model. If the model does not support a clear call, the cover says so.

## Limits (stated in the note)

- Public data only; no management access or merchant-level data.
- Merchant-size and some segment splits are my estimates and are marked.
- Study project, not investment advice.

## Target CV line (results first, filled from the model)

"Found Adyen's share price implies only X% annual volume growth vs Y% in my base case (Z% upside); showed its volume tiering pays back at B% extra volume and recommended [action]; forecast FY2026 net revenue within C% of actual, ahead of consensus."
