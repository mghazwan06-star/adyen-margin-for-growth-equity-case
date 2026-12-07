# Adyen: has it traded margin for growth, and is that already in the price?

**An equity research and payments unit-economics case on Adyen** · Muhammad Ghazwan, BSc Economics and Business Economics (Finance), University of Amsterdam · Dec 2026 to Feb 2027 · *Independent student project, not affiliated with Adyen, not investment advice.*

> **Status: v1, in progress.** Results below are placeholders and will be filled from the model. No number here is a finding yet.
>
> **Phase 0 done (7 Dec 2026):** every fact the project stands on was checked against Adyen's own documents; two widely repeated claims were rejected. See the [fact check](appendix/phase-0-verification.md).

**The answer:** _Adyen's price assumes only X% volume growth a year to 2031, against Y% in my base case, so the shares are worth €Z (±W% vs today). A bps of the take-rate decline comes from volume tiering, which pays back at B% extra volume, so Adyen should [action]. I called FY2026 net revenue within C% of actual._ (filled only from the model)

## What I found, and what to do about it

| | Finding | Number | So what | Evidence |
| --- | --- | --- | --- | --- |
| **F1** | What today's price assumes | _X% volume CAGR to 2031 vs Y% base case_ | _Buy / Hold / Sell, target €Z_ | [Reverse DCF](01-model/) |
| **F2** | Why the take rate fell (17.1 → 16.2 bps) | _A bps within-segment tiering, B bps segment mix_ | _Tiering choice or structural: sets the take-rate path_ | [Yield bridge](01-model/) |
| **F3** | Does volume tiering pay? | _Breaks even at X% extra volume per bp; existing merchants at Y%_ | _Keep / tighten tier thresholds (€ m at stake)_ | [Pricing break-even](01-model/) |
| **F4** | Where the margin went | _X pp of the margin fall from [cost line]_ | _Recoverable or not: sets the terminal margin_ | [Costs](01-model/) |
| **F5** | Profit from rates, not payments | _X% of pre-tax profit is interest; €Y m lost per 1 pp rate cut_ | _Rate-cut risk; EV on €4.9bn own cash, not €12.4bn_ | [History](01-model/) |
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
| [`PROGRESS.md`](PROGRESS.md) | Phase-by-phase checklist, findings tracker and work log |

## Limits

- Public data only; no management access or merchant-level data.
- Merchant-size and some segment splits are my estimates and are marked.
- Study project, not investment advice.
