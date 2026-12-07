# Adyen: has it traded margin for growth, and is that already in the price?

**An equity research and payments unit-economics case on Adyen** · Muhammad Ghazwan, BSc Economics and Business Economics (Finance), University of Amsterdam · Dec 2026 to Feb 2027 · *Independent student project, not affiliated with Adyen, not investment advice.*

> **Status: v1, in progress.** F1 to F5 are filled from the model (Phases 1–4); only F6 (the February call) is still a placeholder.
>
> **Phase 0 done (7 Dec 2026):** every fact the project stands on was checked against Adyen's own documents; two widely repeated claims were rejected. See the [fact check](appendix/phase-0-verification.md).
>
> **Phase 1 done (7 Dec 2026):** 15 half-years of Adyen's financials (H1 2019 to H1 2026) entered and reconciled; take-rate bridge, cost per € bn and margin walk built. See the [diagnosis](appendix/phase-1-diagnosis.md).
>
> **Phase 2 done (7 Dec 2026):** break-even test of volume tiering built and checked two ways. See the [tiering note](appendix/phase-2-tiering.md).
>
> **Phase 3 done (7 Dec 2026):** forecast, DCF and WACC built; an independent script reproduces the value per share. See the [valuation note](appendix/phase-3-valuation.md).
>
> **Phase 4 done (7 Dec 2026):** reverse DCF, scenarios, sensitivities and comparables built; the price is solved for the growth it assumes. See the [implied-growth note](appendix/phase-4-implied-growth.md).

**The answer:** _Adyen's price assumes only X% volume growth a year to 2031, against Y% in my base case, so the shares are worth €Z (±W% vs today). A bps of the take-rate decline comes from volume tiering, which pays back at B% extra volume, so Adyen should [action]. I called FY2026 net revenue within C% of actual._ (filled only from the model)

## What I found, and what to do about it

| | Finding | Number | So what | Evidence |
| --- | --- | --- | --- | --- |
| **F1** | What today's price assumes | **8.8% volume CAGR to 2031** (≈5% net revenue growth) vs **18.7%** in my base case: **9.9 pp** of cushion. The price sits on my bear case (€833); base €1,178, probability-weighted €1,133 | **Buy** by the pre-set rule (≥5 pp). Holds in 4 of 5 discount-rate cases; flips to Hold only at a WACC of **10.7%** (beta ~1.78) vs 9.3% used. Rating and target finalised in Phase 5 | [Implied-growth note](appendix/phase-4-implied-growth.md) · Reverse DCF tab |
| **F2** | Why the take rate fell (16.8 → 16.2 bps, H1 25 → H1 26) | **84% (−0.54 bps) within segments**, 16% (−0.10 bps) segment mix. Excluding one large customer, the take rate has fallen 3–4% a year since 2024 | **Tiering-driven:** model ~0.5 bps a year of decline, no recovery to 17 bps | [Diagnosis](appendix/phase-1-diagnosis.md#f2-the-take-rate-falls-about-0507-bps-a-year-and-the-202425-rise-hid-it) · Yield bridge tab |
| **F3** | Does volume tiering pay? | **6.3% extra volume per bp** needed to break even vs **16.7%** existing-merchant growth (range 14–21%). Tiers give back **€41m a half-year (~€81m a year, 23% of gross growth)**; they must cause **≥23%** of that growth to pay | **Keep tiers**; no tiering below ~7 bps take rate; tighten first in Digital (needs 28%) | [Tiering note](appendix/phase-2-tiering.md) · Pricing break-even tab |
| **F4** | Where the margin went (52.7% → 50.0%) | **1.4 of 2.7 pp (53%) recurring**, mostly other opex (+31% in H1 26); acquisitions 1.0 pp, deal costs 0.2 pp. Cost per € bn still falls; revenue per € bn falls faster | **Recurring-led: margin risk** (borderline: flips if acquisitions cost >1.1 pp) | [Diagnosis](appendix/phase-1-diagnosis.md#f4-costs-are-not-outgrowing-volume-they-are-outgrowing-revenue) · Costs tab |
| **F5** | Profit from rates, not payments | **19.9% of H1 26 pre-tax profit is interest** (peak 33% in H1 24); **€116m** pre-tax lost per 1 pp rate cut; 18% of LTM net income; **11.2% of equity value** in the DCF | **Value separately**; EV on €4.9bn own cash, not €12.4bn (€7.5bn is merchants' money) | [Diagnosis](appendix/phase-1-diagnosis.md#f5-interest-is-a-fifth-of-profit-and-it-sits-below-ebitda) · History tab |
| **F6** | The February call | _Net revenue within X% of actual vs consensus Y%_ | _Public scorecard; model fixed where wrong_ | [Preview](03-earnings-call/preview.md) · [Reaction](03-earnings-call/reaction.md) |

Each finding has a decision rule written **before** the data came in: see [PLAN.md](PLAN.md#results-first-what-the-project-must-find-out).

## Recommendations

1. **Investors:** _rating, target, and the one number that would flip it._
2. **Adyen, pricing:** _keep or tighten volume-tier thresholds, with the € m at stake._
3. **Adyen, cost:** _the cost line to hold back and the margin it returns by 2028._

Each states what would change my mind.

## How this connects to my other projects

Three projects look at European payments from three sides: the **user** ([Revolut](https://github.com/mghazwan06-star/revolut-investing-strategy-case)), the **company** (this one) and the **market** (Wero, upcoming). User behaviour drives volume; volume times the yield a company keeps drives value; the rules of the market decide both.

## Read by role

| You are | Read | Time |
| --- | --- | --- |
| Equity research, banking, corporate finance | Note → model (Start here tab) → preview and reaction | 15 min |
| Fintech strategy | Yield bridge → pricing break-even → note | 10 min |

## Repository layout

| Folder | Contents |
| --- | --- |
| [`01-model/`](01-model/) | Excel model (single source of truth) and an independent DCF check |
| [`02-note/`](02-note/) | Initiation note (PDF) |
| [`03-earnings-call/`](03-earnings-call/) | Preview locked before results, reaction after |
| [`data/`](data/) | Extracted figures from filings (raw PDFs listed in sources, not committed) |
| [`appendix/`](appendix/) | Method notes and limits |
| [`sources.md`](sources.md) | Every source, with link and date read |
| [`PLAN.md`](PLAN.md) | Project plan |

## Limits

- Public data only; no management access or merchant-level data.
- Merchant-size and some segment splits are my estimates and are marked.
- Study project, not investment advice.
