# Adyen: has it traded margin for growth, and is that already in the price?

**An equity research and payments unit-economics case on Adyen** · Muhammad Ghazwan, BSc Economics and Business Economics (Finance), University of Amsterdam · Dec 2026 to Feb 2027 · *Independent student project, not affiliated with Adyen, not investment advice.*

**The answer (7 Dec 2026):** At €848, Adyen's price assumes processed volume grows **9.4% a year to 2031**, against **18.0%** in our base case. On the rule set before the data, that makes it a **Buy**, with a **€1,084 target (+28%)**. 84% of the take-rate fall happened inside segments (volume tiering), and the tiers pay at **6.3%** extra volume per basis point given up, against **16.7%** existing-merchant growth. Half the 2026 margin cut is recurring. Our FY2026 forecasts go on the record before Adyen reports on 11 February 2027.

| Read | What it is |
| --- | --- |
| **[Equity research report (PDF, 20 pages)](02-note/adyen-equity-research.pdf)** | The showcase: rating, six findings, valuation, risks, recommendations |
| **[Excel model](01-model/adyen-model.xlsx)** | 15 tabs, live formulas, a Checks tab that must read OK |
| [Method](appendix/method.md) | How every number is built, step by step |
| [FY2026 preview](03-earnings-call/preview.md) · [reaction](03-earnings-call/reaction.md) | The call, locked before results and scored after |

## What I found, and what to do about it

Each finding is one number against a benchmark, with a decision rule written in [PLAN.md](PLAN.md) **before** the data came in.

| | Question | Number | Rule → result | Tab |
| --- | --- | --- | --- | --- |
| **F1** | What growth does the price imply? | **9.4%** volume CAGR FY2026–31 vs **18.0%** base (−8.6 pts) | ≥5 pts below base → **Buy** | Reverse DCF |
| **F2** | Why is the take rate falling? | **84%** of the 0.64 bp fall is inside segments; 16% is mix | ≥60% within → **tiering-driven** | Yield bridge |
| **F3** | Does volume tiering pay? | Break-even **6.3%** extra volume per bp vs **16.7%** existing-merchant growth (2.7x) | Growth above break-even → **keep the tiers** | Pricing break-even |
| **F4** | Where did the margin go? | **53%** of the 52.7% → 50.0% fall is recurring cost | >50% recurring → **margin risk** (borderline) | Costs |
| **F5** | How much profit is interest? | **19.9%** of H1 2026 pre-tax profit; €116m lost per 1 pt rate cut | Material → **own line, own cash only** | History, DCF |
| **F6** | Can we call FY2026? | Forecasts locked before 11 Feb 2027 | Beat consensus on ≥2 of 4 → edge shown | February call |

### Valuation at a glance

| | Value per share | vs €848 |
| --- | --- | --- |
| Bear: tiering race to the bottom (30%) | €799 | −6% |
| Base: growth with a pricing bill (50%) | €1,126 | +33% |
| Bull: platform compounding (20%) | €1,405 | +66% |
| **Target (probability-weighted)** | **€1,084** | **+28%** |
| Peer median EV/EBITDA (a no-growth floor) | €471 | −44% |

WACC 9.31% (CAPM, beta 1.45 regressed with `SLOPE` on five years of weekly returns). Our base case is worth the price only at an 11.8% WACC.

## Recommendations

1. **Investors: Buy, target €1,084.** The price needs half the growth Adyen is delivering, and even our bear case grows 12.7% a year. *Would change our mind:* 2027 objectives implying volume growth below 13% a year.
2. **Adyen, pricing: keep the volume tiers, with a floor.** They cost about €81m of net revenue a year (2.8% of FY2026E) and pay back 2.7 times over; do not tier below about 7 bps. *Would change our mind:* existing-merchant growth falling toward 6%.
3. **Adyen, cost: hold other operating expenses to net revenue growth.** They rose 31% in H1 2026 against revenue up 19%, and are the recurring core of the margin cut. *Would change our mind:* a 2027 margin objective back above 52%.

## How the model works

```
History (15 half-years) ──► Yield bridge (F2) · Costs (F4) · Pricing break-even (F3)
        │
        ▼
Assumptions ──► Forecast: volume × take rate → net revenue → EBITDA → FCFF + float interest
                    │
WACC (CAPM, SLOPE beta) ──► DCF ──► value per share ──► Scenarios ──► target
                    │
                    └──► Reverse DCF (Goal Seek) ──► F1 rating
```

| Tab | What it does |
| --- | --- |
| Cover | Rating, target, the six findings (live) and a clickable tab map |
| Assumptions | Every input with its source; a scenario switch (1 = bear, 2 = base, 3 = bull) |
| History · Yield bridge · Costs · Pricing break-even | The diagnosis: F2, F3, F4, F5 |
| Forecast · WACC · DCF | The valuation, one chain of plain formulas |
| Reverse DCF | F1: Goal Seek for the growth the price implies |
| Scenarios · Comps | Target price; peer cross-check |
| February call · Checks · Sources | F6 scorecard; 12 checks; every source |

Blue = input, black = formula, yellow = our estimate, green = key output. Three cells are solved rather than calculated (as with Goal Seek) and pasted; a check on the Checks tab proves each still holds.

## Read by role

| You are | Read | Time |
| --- | --- | --- |
| Equity research, banking, corporate finance | Report pages 1–3 → Thesis pages → model (Cover, Forecast, DCF, Reverse DCF) | 15 min |
| Fintech strategy | Report: Thesis 2/3 (take rate, tiering) and Recommendations → Yield bridge tab | 10 min |
| Want to check the numbers | [Method](appendix/method.md) → Checks tab → `01-model/check/dcf_check.py` | 10 min |

## Repository layout

| Folder | Contents |
| --- | --- |
| [`01-model/`](01-model/) | The Excel model, its builder ([`build/`](01-model/build/)) and independent checks ([`check/`](01-model/check/)) |
| [`02-note/`](02-note/) | The equity research report (PDF) |
| [`03-earnings-call/`](03-earnings-call/) | Preview locked before results; reaction after |
| [`data/extracted/`](data/extracted/) | Figures extracted from Adyen's letters, peer data, weekly prices |
| [`appendix/`](appendix/) | [Method](appendix/method.md) and the [Phase 0 fact check](appendix/phase-0-verification.md) |
| [`sources.md`](sources.md) · [`PLAN.md`](PLAN.md) | Every source with link and date read; the question, findings and rules |

## How this connects to my other projects

Three projects look at European payments from three sides: the **user** ([Revolut](https://github.com/mghazwan06-star/revolut-investing-strategy-case)), the **company** (this one) and the **market** (Wero, upcoming). User behaviour drives volume; volume times the take rate a company keeps drives value; the rules of the market decide both.

## Limits

- Public data only; no management access or merchant-level data.
- Estimates are marked in the model (yellow) and listed in the [method](appendix/method.md#limits).
- Study project, not investment advice.
