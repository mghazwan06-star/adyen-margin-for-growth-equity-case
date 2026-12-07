# Progress tracker

The working checklist for the project. Update it at the end of every work session: tick what's done, note what's blocked, add a line to the log. The plan ([PLAN.md](PLAN.md)) says *what* and *why*; this file says *where we are*.

**Last updated:** 7 Dec 2026 · **Current phase:** 1 (History and diagnosis) · **Next hard deadline:** forecast lock ~6 Feb 2027 · **Results:** 11 Feb 2027

## Status at a glance

| Phase | Dates | Status | Findings | Done when |
| --- | --- | --- | --- | --- |
| 0. Verify | 7–10 Dec | ✅ Done (7 Dec) | none | Every founding fact checked against Adyen |
| 1. History and diagnosis | 8–21 Dec | 🟡 Next | F2, F4, F5 | Three findings with a number and a verdict |
| 2. Tiering payback | 22–28 Dec | ⬜ Not started | F3 | Break-even vs existing-merchant growth |
| 3. Forecast and valuation | 29 Dec–7 Jan | ⬜ Not started | feeds F1 | Value per share moves sensibly; independent check matches |
| 4. What the price implies | 8–15 Jan | ⬜ Not started | F1 | Implied growth vs base case, with verdict |
| 5. Conclusions | 16–20 Jan | ⬜ Not started | all | Rating, target, three recommendations written |
| 6. Report | 21 Jan–3 Feb | ⬜ Not started | all | Note PDF, charts, README filled |
| 7. Lock | by 6 Feb | ⬜ Not started | F6 | Preview committed and pushed, never edited after |
| 8. Score | 11–13 Feb | ⬜ Not started | F6 | Scorecard and reaction note published |
| 9. Package | 14–20 Feb | ⬜ Not started | all | CV line, portfolio card, one-pager |

Legend: ✅ done · 🟡 in progress / next · ⬜ not started · 🔴 blocked

## Findings tracker

The project is judged on these six numbers. Fill the **Result** column only from the model.

| # | Finding | Decision rule (pre-set) | Early signal | Result | Verdict | Phase |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | Volume CAGR FY26–31 implied by today's price vs my base case | ≥5 pp below base → Buy; ±5 pp → Hold; ≥5 pp above → Sell | none yet | | | 4 |
| F2 | Share of take-rate decline (17.1 → 16.2 bps) from within-segment change vs segment mix | ≥60% within-segment → tiering-driven; ≥60% mix → structural | ~80% within-segment (rough, H1 25 → H1 26, derived volumes) | | | 1 |
| F3 | Extra volume per 1 bp of tiering needed to break even vs existing-merchant growth | Growth above break-even → keep tiers; below → tighten thresholds | none yet | | | 2 |
| F4 | pp of 2025 → 2026 margin fall (53% → 50%) by cause | Recurring costs outgrowing volume → margin risk; one-off/acquired → recoverable | H1 26 opex +21% vs net revenue +19%; other opex +31% | | | 1 |
| F5 | Interest-dependent value as % of equity value | >5% → value separately, flag rate risk | Finance income = 19.9% of H1 26 pre-tax profit | | | 1, 3 |
| F6 | FY2026 forecast error vs actual, against consensus | Beat consensus on ≥2 of 4 metrics → edge shown | n/a | | | 7, 8 |

---

## Phase 0: Verify ✅

**Goal:** make sure the facts the project stands on are real.

- [x] Q3 2026 update: net revenue €738.1m (+23%), volume €451.1bn (+30%), 50% margin, objective dropped
- [x] H2 2025 results: volume +12% / +19% excl. large customer
- [x] H1 2026 letter: take rate 16.2 bps (Adyen's own term)
- [x] €48m "forgone revenue" → **rejected** (blogger's arithmetic)
- [x] "First tiered pricing" → **rejected** (not in Adyen's documents)
- [x] Share price: €843.80 (4 Dec close), −36.75% 1Y → plan corrected from "about half"
- [x] Results date 11 Feb 2027; EGM 28 Jan 2027; CFO change 1 Feb 2027
- [x] Talon.One €750m, Orb $335m (disclosed)
- [x] H1 2025, H2 2025, H1 2026 letters downloaded and extracted
- [x] Verified metrics CSV; sources.md; plan, README and model corrected

**Output:** [appendix/phase-0-verification.md](appendix/phase-0-verification.md), [data/extracted/verified-metrics.csv](data/extracted/verified-metrics.csv)

---

## Phase 1: History and diagnosis 🟡

**Goal:** understand what actually happened to Adyen's economics. **Answers F2, F4, F5.**

### 1a. Data collection
- [ ] Download shareholder letters H1 2019 → H2 2024 (12 PDFs) into `data/raw/`
- [ ] Download Q3 2025 business update (to replace the derived Q3 2025 take rate)
- [ ] Download FY2025 annual report (audited figures, notes on finance income and cash)
- [ ] Extract text into `data/extracted/` and add each to sources.md (S6)

### 1b. History tab (H1 2019 → H1 2026, 15 halves)
- [ ] Volume: total and by segment (Digital, Unified Commerce, Platforms), where disclosed
- [ ] Volume growth with and without the single large customer, where disclosed
- [ ] Net revenue: total and by segment and region
- [ ] Take rate: Adyen-reported, cross-checked against net revenue ÷ volume
- [ ] Costs: employee benefits, other opex, D&A; FTEs
- [ ] EBITDA, EBIT, finance income, pre-tax profit, net income
- [ ] Capex, operating cash flow, free cash flow
- [ ] Balance sheet: total cash, payables to merchants, receivables from merchants, own cash
- [ ] Every input row has a source ID; Checks tab balance-sheet line reads OK

### 1c. F2: Take-rate bridge
- [ ] Redo the H1 2025 → H1 2026 split with reported segment volumes (not derived)
- [ ] Add H2 2024 → H2 2025 and H1 2024 → H1 2025 bridges for context
- [ ] Separate the large-customer effect where Adyen gives growth with and without it
- [ ] Estimate currency effect from reported vs constant-currency growth
- [ ] Apply the decision rule → verdict in Findings tab
- [ ] Draft chart: take-rate waterfall

### 1d. F4: Cost and margin
- [ ] Cost per € bn processed by cost line, 2019 → H1 2026
- [ ] Margin walk FY2025 (53%) → FY2026E (50%): headcount, other opex, acquisitions (~1 pp per Adyen), one-offs (€6.0m)
- [ ] Which cost lines grew faster than volume, and since when
- [ ] Apply the decision rule → verdict
- [ ] Draft chart: margin walk

### 1e. F5: Interest and cash
- [ ] Finance income as % of pre-tax profit, every half since 2019
- [ ] Implied yield on average cash balance (finance income ÷ average total cash)
- [ ] € m pre-tax profit lost per 1 pp rate cut
- [ ] Own-cash reconciliation for each half (total cash − merchant payables + merchant receivables)
- [ ] Draft chart: finance income share of pre-tax profit over time

### 1f. Close Phase 1
- [ ] Update Findings tracker above (F2, F4, F5 results and verdicts)
- [ ] Update README "What I found" rows F2, F4, F5 with real numbers
- [ ] Commit and push as "v1"

**Decision gate:** if Adyen doesn't disclose segment volumes before 2024, the F2 bridge covers only the halves where it does, and the note says so.

---

## Phase 2: Tiering payback ⬜

**Goal:** test whether volume tiering pays for itself. **Answers F3.**

- [ ] Define the mechanism: revenue given up per 1 bp on existing-merchant volume
- [ ] Estimate existing-merchant volume (Adyen: ~two-thirds of H1 2026 growth from customers onboarded ≤2024)
- [ ] Break-even extra volume per bp, by merchant size band (bands = EST, labelled)
- [ ] Compare with existing-merchant volume growth
- [ ] Sensitivity: break-even across a range of tiering assumptions
- [ ] Apply decision rule → verdict; € m at stake
- [ ] Draft chart: break-even curve vs actual growth

**Decision gate:** if existing-merchant volume can't be estimated credibly, F3 is shown as a range with each assumption listed.

---

## Phase 3: Forecast and valuation ⬜

**Goal:** build the engine that produces a value per share. **Feeds F1 and F5.**

- [ ] Five-year segment forecast: volume × take rate → net revenue
- [ ] Cost forecast → EBITDA, D&A, EBIT
- [ ] Capex path: 7% in 2026, back toward ~5% after (Adyen guidance)
- [ ] Working capital excluding merchant balances; method written out
- [ ] Finance income forecast with a rate path (stated source)
- [ ] FCFF bridge
- [ ] WACC: risk-free rate (source, date), ERP (source), regressed beta (index, window), peer-beta cross-check
- [ ] Terminal value: Gordon growth and exit multiple; TV % of EV
- [ ] EV → equity bridge using €4.9bn own cash (updated to latest)
- [ ] Write `01-model/check/` script; independent DCF value matches the model
- [ ] Checks tab all OK

---

## Phase 4: What the price implies ⬜

**Goal:** answer the headline question. **Answers F1.**

- [ ] Re-pull share price on the valuation day; record date and source
- [ ] Reverse DCF: fix take rate and margin, solve volume CAGR; repeat for each driver
- [ ] Comps: Nexi, Worldline, PayPal, Global Payments, Fiserv (EV/EBITDA, EV/revenue, P/E, growth-adjusted, data date)
- [ ] One-line business-model note per peer
- [ ] Bull, base, bear as named stories with consistent drivers
- [ ] Probabilities with written reasoning; sum to 100%
- [ ] Tornado chart; WACC × g grid; take rate × volume grid
- [ ] Apply F1 decision rule → verdict

---

## Phase 5: Conclusions ⬜

**Goal:** turn numbers into decisions before any design work.

- [ ] All six rows of the Findings tracker filled (F6 pending until February)
- [ ] Rating, target price, the one number that would flip it
- [ ] Recommendation 1 (investors), 2 (pricing), 3 (cost), each with "what would change my mind"
- [ ] Contradiction check across findings and assumptions
- [ ] Headline sentence filled from the model
- [ ] 60-second verbal explanation practised

---

## Phase 6: Report ⬜

**Goal:** present the answer well.

- [ ] Note page 1: cover, verdict strip, headline
- [ ] Page 2: six findings and three actions
- [ ] Pages 3–9: volume, take rate, margin, reverse DCF, value, comps, risks
- [ ] Page 10: appendix (statements, FCFF bridge, sources, limits)
- [ ] Charts: football field, take-rate waterfall, margin walk, tornado, risk grid, tiering break-even
- [ ] Source line and one-line takeaway under every chart
- [ ] README fully filled, "v1" banner removed
- [ ] Limits and "not investment advice" stated

**If time is short:** shorten the note first; never drop sources or limits.

---

## Phase 7: Lock (by ~6 Feb) ⬜

**This date does not move.**

- [ ] FY2026 forecasts: net revenue, volume, take rate, EBITDA margin (H2 2026 and FY)
- [ ] Call on 2027 objectives: growth, margin, capex
- [ ] Consensus recorded (secondary, labelled, dated)
- [ ] "What would make me wrong" (three items)
- [ ] Share price on lock date
- [ ] Commit, push, record commit hash in `preview.md`

---

## Phase 8: Score (11–13 Feb) ⬜

- [ ] Download H2 2026 letter; add to sources
- [ ] Fill scorecard: my error vs consensus error
- [ ] Write what was right, wrong and why
- [ ] Update model with actuals; re-run valuation
- [ ] Update F6 in Findings tracker and README

---

## Phase 9: Package (14–20 Feb) ⬜

- [ ] Final CV line with real numbers
- [ ] Portfolio card, result in the first line
- [ ] One-page summary PDF
- [ ] Pin repo on GitHub profile

---

## Open questions and blockers

| # | Question | Blocks | Status |
| --- | --- | --- | --- |
| Q1 | Does Adyen disclose segment volumes before 2024? | F2 history depth | Open |
| Q2 | Exact volume of the "single large-volume customer" per half (only growth rates given)? | Clean F2 split | Open |
| Q3 | Are the F1–F5 thresholds (5 pp, 60%, 5%) the right ones? Change before data, not after | All verdicts | Open: your call |
| Q4 | Exam dates and weekly hours | Phase 3 and 6 timing | Open: your call |

## Decisions log

| Date | Decision | Why |
| --- | --- | --- |
| 7 Dec | Project built around six findings with pre-set decision rules | Results and actions, not method |
| 7 Dec | Earnings-call forecast is the main feature; lock ~6 Feb | Proof of judgement; date can't move |
| 7 Dec | Dropped Power BI; Wero reduced to one paragraph | Low signal for the time; Wero has its own project |
| 7 Dec | Rejected the €48m and "first tiered pricing" claims | Not in Adyen's documents |
| 7 Dec | F3 reframed to "does volume tiering pay?" | Adyen describes ongoing tiering, not a one-off cut |
| 7 Dec | F5 measured against pre-tax profit, not EBITDA | Finance income sits below EBITDA |
| 7 Dec | Use "take rate" | Adyen uses the term and defines it as net revenue ÷ volume |

## Session log

| Date | What got done | Next step |
| --- | --- | --- |
| 7 Dec | Plan, repo and model skeleton set up; repo public on GitHub; Phase 0 verification complete | Phase 1a: download H1 2019–H2 2024 letters |
