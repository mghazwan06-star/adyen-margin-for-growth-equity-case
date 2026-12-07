# Phase 1: Where the margin and the take rate went

Built 7 Dec 2026 from Adyen's 15 half-year shareholder letters (H1 2019 to H1 2026) plus the Q3 2025 and Q3 2026 updates. Every input is in [`data/extracted/history-halves.csv`](../data/extracted/history-halves.csv) with its source ID; the model tabs are `History`, `Yield bridge` and `Costs` in [`01-model/adyen-model.xlsx`](../01-model/adyen-model.xlsx), rebuilt by [`01-model/build/phase1_history.py`](../01-model/build/phase1_history.py). My estimates are marked EST (yellow cells in the model).

## Results

| # | Finding | Number | Pre-set rule | Verdict |
| --- | --- | --- | --- | --- |
| **F2** | Share of the H1 2025 → H1 2026 take-rate fall (16.85 → 16.21 bps, −0.64) that happened *inside* segments | **84%** (−0.54 bps); segment mix 16% (−0.10 bps) | ≥60% within-segment → tiering-driven | **Tiering-driven** |
| **F4** | Share of the FY2025 → FY2026E margin fall (52.7% → 50.0%, −2.7 pp) from recurring cost growth | **53%** (−1.4 pp); acquisitions −1.0 pp, deal costs −0.2 pp | >50% recurring → margin risk | **Recurring-led: margin risk** (borderline, see below) |
| **F5** | After-tax interest income as a share of last-12-month net income (proxy for value until Phase 3) | **18%**; finance income = 19.9% of H1 2026 pre-tax profit; **€116m** pre-tax lost per 1 pp rate cut (8% of LTM pre-tax profit) | >5% → value separately | **Value separately** |

## F2: the take rate falls about 0.5–0.7 bps a year, and the 2024–25 "rise" hid it

| bps | H1 2024 | H2 2024 | H1 2025 | H2 2025 | H1 2026 |
| --- | --- | --- | --- | --- | --- |
| Take rate, reported | 14.74 | 16.25 | 16.85 | 17.05 | **16.21** |
| Take rate excl. the single large customer (EST) | 17.44 | 17.40 | 16.98 | 17.16 | **16.31** |
| Digital | 14.51 | 16.93 | 17.54 | 18.34 | 16.82 |
| Unified Commerce | 18.20 | 17.24 | 17.60 | 17.09 | 17.34 |
| Platforms | 9.81 | 11.13 | 12.69 | 12.65 | 12.26 |

**Main bridge, H1 2025 → H1 2026 (−0.64 bps):**

| Effect | bps | Share |
| --- | --- | --- |
| Segment mix (more volume in lower-rate Platforms) | −0.10 | 16% |
| Within segments | −0.54 | 84% |
| · of which the single large customer (EST) | +0.03 | ~0 |
| · of which currency (EST, central case) | 0.00 | 0 (upper bound −0.25) |
| · of which volume tiering and merchant mix inside segments | −0.56 | 88% |

- **The rise from 14.7 to 17.1 bps in 2024–25 was one customer leaving, not pricing power.** A single large-volume customer that earned almost nothing was about €96bn of H1 2024 volume (solved from Adyen's growth with and without it; the Digital pillar figures give the same answer). Strip it out and the take rate went 17.44 → 16.98 → 16.31 bps: a steady fall of 3–4% a year (−0.46 then −0.67 bps).
- **Digital fell most** (17.54 → 16.82 bps), the segment where Adyen's largest enterprise merchants sit: consistent with Adyen's own explanation, "expected volume tiering as enterprise merchants process at larger scale".
- **Currency is not the explanation.** Adyen reports constant-currency growth for revenue but not for volume. Both are translated into euros, so FX mostly cancels in the ratio. Even if it didn't cancel at all, currency would explain at most −0.25 bps, and the within-segment share stays 84%.
- **Q3 2026 confirms it:** 16.36 bps vs 17.25 bps in Q3 2025 (€738.1m ÷ €451.1bn vs €598.4m ÷ €346.9bn; S1, S12).

So what: model the base-case take rate falling about 0.5 bps a year, not recovering to 17 bps. Phase 2 tests whether the extra volume tiering wins is worth it.

## F4: costs are not outgrowing volume; they are outgrowing revenue

| H1 2026 vs H1 2025 | Growth |
| --- | --- |
| Processed volume | +24% |
| Cash operating costs (employees + other opex) | +20% |
| Net revenue | +19% |
| Employee benefits | +15% (FTE +10%) |
| Other operating expenses | **+31%** |

- **Cost per € bn processed is still falling** (€0.85m → €0.82m in H1). Adyen is not getting less efficient at processing payments.
- **The squeeze is the take rate.** Each € bn earns less (€1.69m → €1.62m of net revenue), so costs that grow more slowly than volume can still grow faster than revenue.
- **Other operating expenses are the line to watch**: +31% in H1 2026, 17.6% of net revenue against 16.0% a year earlier. Employee costs grew slower than revenue.

**Margin walk FY2025 → FY2026E:**

| | pp |
| --- | --- |
| FY2025 EBITDA margin | 52.7% |
| Employee benefits (organic) | −0.1 |
| Other operating expenses (organic) | −1.3 |
| Acquisitions (Talon.One, Orb), Adyen's estimate | −1.0 |
| One-off deal costs (€6.0m) | −0.2 |
| Other income | −0.1 |
| FY2026E EBITDA margin (Adyen guidance) | 50.0% |

Recurring share 53%, just over the 50% line. **The verdict flips to "recoverable" if the acquisitions cost more than about 1.1 pp** instead of Adyen's "about 1 pp". Adyen's stated reason for the cut ("accelerate investments in our team, platform, and products") is a choice, which supports treating it as recurring until Adyen says otherwise. So what: keep the terminal margin below the old >55% objective in the base case; the February 2027 objectives are the test.

Method: FY2026E net revenue = H1 2026 actual + Q3 2026 actual + Q4 2025 × 1.23 (EST) = €2,868m; EBITDA = 50% guidance. The H2 split between employee and other costs follows H1 2026 (EST). Because the end margin is fixed by guidance, the total fall (−2.7 pp) does not depend on these estimates; only the split does.

## F5: interest is a fifth of profit, and it sits below EBITDA

| | H1 2023 | H1 2024 | H1 2025 | H2 2025 | H1 2026 |
| --- | --- | --- | --- | --- | --- |
| Finance income (€ m) | 93.4 | 176.8 | 138.7 | 128.9 | 143.2 |
| % of pre-tax profit | 25% | **33%** | 22% | 17% | 19.9% |
| Implied yield on avg total cash | 2.9% | 4.1% | 2.5% | 2.2% | 2.5% |
| Total cash (€ m) | 6,412 | 8,735 | 12,521 | 10,797 | 12,393 |
| Own cash, excl. merchant funds (€ m) | 2,347 | 3,260 | 4,403 | 4,987 | **4,898** |

- **Net cash both ways:** €12.4bn total, but €7.5bn of that is merchants' money (payables €8.1bn less receivables €0.6bn). Adyen's own cash is **€4.9bn**, matching the figure Adyen states. Only the €4.9bn belongs to shareholders in the valuation.
- **But the interest is earned on all of it.** Finance income comes from the full €12.4bn, merchant float included, so a 1 pp rate cut costs about €116m of pre-tax profit a year (8% of the last 12 months).
- **Interest was near zero until H2 2022** and peaked at a third of pre-tax profit in H1 2024. Part of the profit growth since 2022 is rates, not payments.

So what: value the interest stream separately in Phase 3 at a rate path, not inside the payments multiple.

## Data notes and limits

- **Restatement:** Adyen corrected an error in H2 2020 that changed H2 2019 and H1 2020 (H2 2019 net revenue €275.6m → €296.6m). The model uses restated figures. H1 2019 is as first reported; Adyen did not restate it in the letters (the restated FY2019 net income implies H1 2019 was understated by about €13m).
- **Segment volumes** are reported from H1 2023; H1 and H2 2025 are estimated from Adyen's segment growth rates (they sum to the reported total within €0.2bn).
- **Single large customer:** volumes are estimates (€96bn H1 2024, €44bn H2 2024, ~€5bn since). Adyen never discloses the volume itself.
- **Capex** here is cash capex including POS rental terminals, slightly above Adyen's own definition.
- **Not yet done:** charts (take-rate waterfall, margin walk, interest share) are drafted in Phase 6; lease liabilities enter the EV bridge in Phase 3.
