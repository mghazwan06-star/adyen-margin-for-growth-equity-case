# Phase 2: Does volume tiering pay?

Built 7 Dec 2026 from Adyen's H1 2026 letter and the Phase 1 history. Model tab: `Pricing break-even` in [`01-model/adyen-model.xlsx`](../01-model/adyen-model.xlsx), rebuilt by [`01-model/build/phase2_break_even.py`](../01-model/build/phase2_break_even.py). Estimates are marked EST (yellow cells). Draft chart: [`charts/f3-break-even-draft.png`](charts/f3-break-even-draft.png).

## Result

| # | Finding | Number | Pre-set rule | Verdict |
| --- | --- | --- | --- | --- |
| **F3** | Extra volume a merchant must bring per 1 bp of take rate given up, vs existing-merchant volume growth | **6.3% per bp** (at 16.85 bps) vs existing-merchant growth of **16.7%** (range 14–21%): 2.7x cushion | Growth above break-even → keep tiers | **Paying: keep tiers** |

**So what for Adyen (pricing):** keep volume tiers, but (1) do not tier any merchant whose take rate is already below about **7 bps**, because there 1 bp more needs more extra volume than existing merchants grow; (2) tighten first in **Digital**, where tiering bites hardest; (3) track one number, the **share of existing-merchant growth the tiers actually cause**, which must stay above about **23%** for tiers to pay and which public data cannot show.

**What it costs:** tiering hands back about **€41m of revenue per half-year (about €81m a year, 2.8% of FY2026E net revenue)**, which is **23% of the gross revenue** existing merchants' extra volume would otherwise bring. Each 0.1 bp less give-up is worth about €14m a year if the volume stays.

## How it works

If a merchant's take rate falls by Δ bps from t, revenue is unchanged only if its volume is higher by Δ ÷ (t − Δ). For a 1 bp cut at 16.85 bps that is 1 ÷ 15.85 = **6.3%**. The lower the take rate, the more each bp costs: at 12.7 bps (Platforms) 8.6%; at 7 bps 16.7%; at 5 bps 25%.

The benchmark is how fast existing merchants (those Adyen onboarded in 2024 or earlier) are growing. Adyen discloses only a share of **net revenue** growth, so volume growth is my estimate:

| | Central | Low | High |
| --- | --- | --- | --- |
| Share of H1 2026 net revenue growth from 2024-and-earlier customers (Adyen: "roughly two thirds") | 66.7% | 60% | 72% |
| Same customers' share of volume growth (EST) | 66.7% | 60% | 80% |
| Their share of the H1 2025 base (EST) | 95% | 99% | 90% |
| **Existing-merchant volume growth** | **16.7%** | 14.5% | 21.2% |
| Existing-merchant net revenue growth | 13.4% | 11.6% | 15.3% |

Total volume grew 23.9%; existing merchants account for two-thirds of that growth in the central case. The central volume share equals the revenue share on purpose: tiered existing merchants earn less per € than new ones, so their true volume share is at least their revenue share. The rule gives the same verdict in all three columns.

## Two independent routes to the give-up agree

| Route | Δ (bps a year) |
| --- | --- |
| Phase 1 bridge: tiering and merchant mix inside segments (F2) | **0.56** |
| From Adyen's "two thirds": existing-merchant revenue growth (13.4%) vs volume growth (16.7%) gives a take rate of 16.85 → 16.37 | 0.48 |

They differ by 0.09 bps (Checks tab: must be within 0.25). The € bridge also reconciles: modelled existing-merchant revenue growth €133m vs €140m implied by Adyen's two thirds (−4.5%, Checks: within 5%). The 0.56 is an upper bound for tiering alone, because it includes merchant mix inside segments.

## The test the pre-set rule does not make

The rule asks whether existing merchants grow faster than the break-even. They do, by a wide margin, but much of that growth would have happened without any discount: merchants' own businesses grow. A discount only earns its cost on the volume it **causes**. The break-even share is

> required share of growth caused by tiers = Δ × (1 + g) ÷ (t × g) = **23%** (19–27% across the cases)

I added this on top of the pre-set rule and did not use it to replace it. At the current 0.56 bps a year the tiers pay if they caused at least about a fifth of existing-merchant growth. The grid in the model shows how fast that moves:

| Tiering give-up per year | Share of growth tiers must cause |
| --- | --- |
| 0.25 bps | ~10% |
| 0.5 bps | ~20% |
| 1.0 bps | ~41% |
| 1.5 bps | ~62% |

Is 23% plausible? Adyen says a merchant's share of wallet doubles, from under 20% to over 40%, between years 3–7 and year 12. Doubling over 5–9 years is 8–15% a year, so share-of-wallet gains are roughly 48–89% of existing-merchant growth (central 62%), and the rest is the merchants' own market growth. The tiers would have to explain about **38% of the share-of-wallet gains** (26–49%). Achievable, not provable, and the largest uncertainty in F3.

## By band

Merchant-size bands are not disclosed, so the bands are Adyen's segments (all customers in each, a rougher test than the cohort):

| Segment | Take rate H1 25 → H1 26 (bps) | Volume growth | Net revenue growth | Break-even per 1 bp | Share of growth tiers must cause | Rule |
| --- | --- | --- | --- | --- | --- | --- |
| Digital | 17.54 → 16.82 | +17.5% | +12.7% | 6.0% | **28%** | Paying |
| Unified Commerce | 17.60 → 17.34 | +26.9% | +25.0% | 6.0% | 7% | Paying |
| Platforms | 12.69 → 12.26 | +42.1% | +37.3% | 8.6% | 11% | Paying |
| All customers | 16.85 → 16.21 | +23.9% | +19.2% | 6.3% | 20% | Paying |

**Digital is the weak spot**: the biggest give-up (0.72 bps), the slowest volume growth, and the highest share of growth the tiers must have caused. It is also where Adyen's largest content and subscription merchants sit.

Adyen's one size fact: about 300 merchants account for about 60% of growth, down from over 70% three years ago. The single large customer that left in 2024–25 (about €96bn of H1 2024 volume at roughly zero take rate, EST from Phase 1) is the extreme case of volume that does not pay.

## What would change my mind

- Evidence that merchants who reach a lower tier grow no faster than those who do not (tiers cause less than ~23% of growth) → tighten thresholds.
- The give-up accelerating past about 1.5 bps a year without faster growth (needs over 60% of growth caused by tiers) → tighten.
- Existing-merchant volume growth falling towards 6% → the pre-set rule itself flips.
- Adyen disclosing its tier schedule: the all-units assumption below can then be replaced.

## Limits

- **Tier schedules are not public.** I model the discount as applying to a merchant's whole volume (the harshest case). If tiers apply only to volume above a threshold, the cost is lower and the verdict is only stronger.
- **Volume growth for existing merchants is an estimate** from a revenue disclosure ("roughly two thirds"), shown as a range with every assumption listed (the decision-gate requirement).
- **The give-up includes merchant mix** inside segments, so it overstates tiering alone.
- **The pre-set rule is lenient**: it only fails if existing merchants' growth drops below 6.3%. That is a weakness of the rule, not of the data; it is why the stricter test is shown beside it. Thresholds are not changed after seeing the data.
- Plan correction: PLAN.md called Adyen's two-thirds figure volume growth; the H1 2026 letter says it is net revenue growth, now stated as such.
- Tiering effects on H2 and on Q3 2026 are not separately measured (Q3 2026 gives segment net revenue but no segment volume).
