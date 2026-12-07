# Phase 0: Fact check

Checked 7 Dec 2026 against Adyen's own documents (shareholder letters, press releases, investor calendar). Every claim the project stands on is listed with its verdict. Raw PDFs are in `data/raw/` (not committed); text extracts in `data/extracted/`.

## Verdicts

| # | Claim in the original plan | Verdict | What Adyen actually says | Source |
| --- | --- | --- | --- | --- |
| 1 | Q3 2026 net revenue +23%, processed volume +30% | ✅ **True** | Net revenue €738.1m, +23% (+22% CC); volume €451.1bn, +30% | Q3 2026 business update (S1) |
| 2 | 2026 EBITDA margin expected at 50%; medium-term objective discontinued | ✅ **True** | "We now expect EBITDA margin of 50% in 2026 … we are discontinuing our medium-term EBITDA objective." The objective dropped was **EBITDA margin above 55% by 2028** (still affirmed in the H1 2026 letter in August) | S1; H1 2026 letter p.16 (S3) |
| 3 | 2027 objectives due in February | ✅ **True** | "Adyen will provide 2027 financial objectives in February at the H2 2026 results" | S1 |
| 4 | Results date 11 Feb 2027 | ✅ **True** | "Earnings Call – H2 2026, Amsterdam · February 11, 2027". Also: **EGM on 28 Jan 2027**; new CFO Niclas Neglen from 1 Feb 2027 | Adyen investor events page (S10); S1 |
| 5 | H2 2025 volume +12% incl. largest customer, +19% excl. | ✅ **True** | "€745.3 billion … up 12% YoY. Excluding a … single large-volume customer, … up 19%" | H2 2025 letter p.22 (S2) |
| 6 | H1 2026 take rate 16.2 bps | ✅ **True, and Adyen uses the term** | "Take rate landed at 16.2 bps, reflecting expected volume tiering as enterprise merchants process at larger scale" | H1 2026 letter p.12 (S3) |
| 7 | ~€48m revenue forgone from tiered pricing | ❌ **Not an Adyen figure. Dropped** | Appears nowhere in the letter. It is the blog's own arithmetic: (16.8 − 16.2 bps) × €804bn ≈ €48m. That is the **total** yield decline, which also includes mix, so calling it "the cost of tiered pricing" is wrong | Beancount (S4, secondary) |
| 8 | "Adyen's first tiered pricing" / a published tier table | ❌ **Not supported** | The letter only says "volume-based tiering dynamics" and "expected volume tiering". No new pricing scheme or tier table is described. Volume tiering is an ongoing effect as merchants grow, not a one-off price cut | S3 (searched full text) |
| 9 | Share price "fallen by about half in a year" | ⚠️ **Overstated** | €843.80 at close 4 Dec 2026: **−36.75% over one year**, −43% from the 52-week high of €1,485 (52-week low €772.40) | Google Finance, read 7 Dec 2026 (S7) |
| 10 | Talon.One and Orb acquisitions | ✅ **True, and prices are disclosed** | Talon.One: preliminary consideration **€750m** (€69.8m in shares). Orb: **$335m** ($33.2m in shares). Both closed 1 Jul 2026. Expected +1 pp to 2026 net revenue growth and −1 pp to margin | H1 2026 letter note 17 (S3) |
| 11 | Capex 7% of net revenue in 2026, pulled forward from 2027 | ✅ **True** | "Accelerating 2027 spend into H2 2026 … We now expect CapEx to be 7% of net revenue this year … return towards historical levels post-2026" (mostly data centres) | S3 p.16; S1 |

## New facts found that change the project

**A. The take rate has swung a lot, and mostly for one reason.** Adyen-reported take rate by half-year:

| H1 2024 | H2 2024 | H1 2025 | H2 2025 | H1 2026 | Q3 2026 (derived) |
| --- | --- | --- | --- | --- | --- |
| 14.7 bps | 16.2 bps | 16.8 bps | 17.1 bps | **16.2 bps** | 16.4 bps |

The 2024–2025 rise was "driven by changes in the overall merchant mix", largely a single low-yield, large-volume customer shrinking (H1 2025 volume +5%, +23% excluding it). So H1 2026's 16.2 bps is a return to the H2 2024 level, not a new low. Q3 2026 = €738.1m ÷ €451.1bn; Q3 2025 derived from the stated growth rates ≈ 17.3 bps.

**B. A first cut of F2 (to be redone properly in Phase 1).** Yield by segment, H1 2025 → H1 2026 (H1 2025 segment volumes derived from the YoY growth rates in the H1 2026 letter; they sum to €650.5bn vs €649.0bn reported):

| Segment | Volume share H1 2026 | Yield H1 2025 | Yield H1 2026 | Change |
| --- | --- | --- | --- | --- |
| Digital | 53% | 17.5 bps | 16.8 bps | −0.65 |
| Unified Commerce | 30% | 17.6 bps | 17.3 bps | −0.27 |
| Platforms | 17% | 12.7 bps | 12.3 bps | −0.42 |
| **Total** | | **16.8 bps** | **16.2 bps** | **−0.64** |

Shift toward lower-yield Platforms explains about **−0.10 bps**; the yield falling **inside** each segment explains about **−0.50 bps** (~80%). Inside-segment decline still mixes volume tiering, merchant mix within a segment and currency, so it is not yet "price". Early signal: the decline is mostly within segments, consistent with Adyen's tiering explanation.

**C. Interest income is below EBITDA, not in it.** Finance income on balances at central and commercial banks was **€143.2m in H1 2026, 19.9% of pre-tax profit** (21.9% in H1 2025). It sits in net finance income, so it is outside EBITDA and outside net revenue (net revenue only includes €8.6m net interest income from financial products). F5 must be measured against pre-tax profit, not EBITDA.

**D. Adyen already discloses own cash.** Total cash €12.4bn; "excluding short-term merchant liabilities and receivables, our cash stood at **€4.9 billion**" (≈ €4.6bn net of the acquisitions). Reconciles: €12,392.8m − €8,097.4m payables to merchants + €602.8m receivables = €4,898m.

**E. H1 2026 margin and costs.** EBITDA €641.5m, margin 49% (50% excluding €6.0m deal costs). Operating expenses €738.0m, +21%; employee benefits €431.1m, +15%; FTEs 5,020 (+249 in the half). Other operating expenses €229.8m, +31%.

## What changes in the plan

| Item | Change |
| --- | --- |
| Headline framing | "fallen by about half" → "down 37% in a year and 43% from its 52-week high" |
| F2 | Keep. Adyen calls it take rate, so the project can too. Split: segment mix vs within-segment (tiering, merchant mix, currency), with the large-customer effect shown separately |
| F3 | Reframe. Not "did a one-off price cut pay back" but **"does volume tiering pay?"**: how much extra volume each bp of tiering must win, compared with Adyen's volume growth from existing merchants. The €48m is dropped |
| F5 | Measure interest against **pre-tax profit** (19.9% in H1 2026), not EBITDA. Add a rate-sensitivity line. Net cash: use Adyen's €4.9bn and show the reconciliation |
| Acquisitions | Deal prices are disclosed (€750m + $335m), so an acquisition-return check is now possible. Optional, not core |
| Catalysts | Add EGM 28 Jan 2027 and CFO change 1 Feb 2027 |

## Still to verify (Phase 1)

- Full half-yearly history H1 2019 to H2 2024 (earlier letters not yet downloaded).
- Q3 2025 business update, to replace the derived Q3 2025 take rate with reported figures.
- Exact identity and size of the "single large-volume customer" effect in each half (Adyen gives growth with and without, not the volume itself).
- Risk-free rate, equity risk premium and beta (Phase 3).
- Consensus estimates (secondary, Phase 4 and 7).
