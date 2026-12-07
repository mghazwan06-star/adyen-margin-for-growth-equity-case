"""Phase 2: build the 'Pricing break-even' tab (F3: does volume tiering pay?).

Reads the History and Yield bridge tabs written by phase1_history.py, so run that first.
Inputs written here (blue) are the few numbers Adyen gives in prose; everything else is a
live Excel formula. Re-run any time:

    python3 01-model/build/phase2_break_even.py

Units: volume in € bn, net revenue in € m, take rate and tier give-up in bps.
1 bp on € 1 bn of volume = € 0.1 m, hence the "/10" in the € formulas.
"""
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[2]
XLSX = ROOT / "01-model" / "adyen-model.xlsx"

NAVY = "1F2A44"
BLUE = Font(color="0000FF")
BOLD = Font(bold=True)
NOTE = Font(italic=True, color="808080")
TITLE = Font(bold=True, size=14, color=NAVY)
HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
SECTION = Font(bold=True, color=NAVY)
EST_FILL = PatternFill("solid", fgColor="FFF2CC")
KEY_FILL = PatternFill("solid", fgColor="E2EFDA")
PCT = "0.0%"
BPS = "0.00"
EUR = '#,##0.0;(#,##0.0);"–"'

# History column letters: H1 2025 = N, H1 2026 = P. Yield bridge: H1 2025 = D, H1 2026 = F.
H = "History!"
YB = "'Yield bridge'!"


def main():
    wb = openpyxl.load_workbook(XLSX)
    idx = wb.sheetnames.index("Pricing break-even")
    wb.remove(wb["Pricing break-even"])
    ws = wb.create_sheet("Pricing break-even", idx)
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 64
    for col in "BCDEFGHI":
        ws.column_dimensions[col].width = 15
    ws.column_dimensions["J"].width = 70

    R = {}
    row = [1]

    def put(r, c, v, fmt=None, font=None, fill=None):
        cell = ws.cell(row=r, column=c, value=v)
        if fmt:
            cell.number_format = fmt
        if font:
            cell.font = font
        if fill:
            cell.fill = fill
        return cell

    def head(labels, r=None):
        r = r or row[0]
        for j, lab in enumerate(labels):
            c = put(r, j + 1, lab, font=HEAD, fill=HEAD_FILL)
            c.alignment = Alignment(horizontal="left" if j == 0 else "center", wrap_text=True)
        row[0] = r + 1
        return r

    def section(text):
        row[0] += 1
        put(row[0], 1, text, font=SECTION)
        row[0] += 1

    def line(key, label, f=None, vals=None, fmt=PCT, note="", inp=False, est=False, bold=False, key_fill=False):
        """One row with Central / Low / High columns (B, C, D). f(col) -> formula; vals -> 3 inputs."""
        r = row[0]
        R[key] = r
        put(r, 1, label, font=BOLD if bold else None)
        for j, col in enumerate("BCD"):
            if vals is not None:
                v = vals[j]
            else:
                v = f(col)
            c = put(r, j + 2, v, fmt=fmt)
            if inp:
                c.font = BLUE
            if est:
                c.fill = EST_FILL
            if bold:
                c.font = BOLD
            if key_fill:
                c.fill = KEY_FILL
        put(r, 10, note, font=NOTE)
        row[0] += 1
        return r

    put(1, 1, "Tiered pricing break-even (F3): does volume tiering pay?", font=TITLE)
    put(2, 1, ("Question: for every 1 bp of take rate Adyen gives up to merchants as they scale, how much extra volume "
               "must they bring for net revenue to break even, and do existing merchants bring it? "
               "Blue = input (source in note); black = formula; yellow = my estimate (EST); green = headline result. "
               "Low / High columns change the estimate of existing-merchant growth; the Δ and take rate stay as measured in Phase 1."),
        font=NOTE).alignment = Alignment(wrap_text=True)
    ws.row_dimensions[2].height = 48
    ws.merge_cells("A2:J2")
    row[0] = 4

    # ------------------------------------------------------------------ 1. inputs
    head(["1. What Adyen discloses (inputs)", "Central", "Low growth", "High growth", "", "", "", "", "", "Source / reasoning"])
    line("sh_nr", "Share of H1 2026 net revenue growth from customers onboarded in 2024 and earlier",
         vals=[0.667, 0.60, 0.72], inp=True,
         note="S3 H1 2026 letter p.12: 'Roughly two thirds of our growth', net of volume tiering. 'Roughly' → ±6 pp range (EST). This is NET REVENUE growth, not volume growth.")
    line("sh_vol", "Share of volume growth from the same customers",
         f=lambda c: "=B{}".format(R["sh_nr"]) if c == "B" else None, fmt=PCT, est=True,
         note="EST. Central = revenue share: a floor, because tiered existing merchants earn less per € than new ones, so they are a bigger share of volume than of revenue. High 80%: H2 2023 letter (S6): 'over 80% of our growth from existing customers' (different definition).")
    ws.cell(row=R["sh_vol"], column=3, value=0.60).font = BLUE
    ws.cell(row=R["sh_vol"], column=4, value=0.80).font = BLUE
    for col in "CD":
        ws[f"{col}{R['sh_vol']}"].number_format = PCT
        ws[f"{col}{R['sh_vol']}"].fill = EST_FILL
    line("sh_base", "Share of H1 2025 volume and net revenue that came from those customers",
         vals=[0.95, 0.99, 0.90], inp=True, est=True,
         note="EST. Customers onboarded during 2025 were a small part of H1 2025 (share of wallet is under 20% in early years, S3). Range 90–99%.")

    # ------------------------------------------------------------------ 2. existing-merchant estimate
    section("2. Existing merchants (onboarded 2024 or earlier), H1 2025 → H1 2026")
    head(["", "Central", "Low growth", "High growth", "", "", "", "", "", "How it is worked out"])
    line("v25", "Total processed volume H1 2025 (€ bn)", f=lambda c: f"={H}N7", fmt=EUR, note="History")
    line("v26", "Total processed volume H1 2026 (€ bn)", f=lambda c: f"={H}P7", fmt=EUR, note="History")
    line("cv0", "Existing-merchant volume H1 2025 (€ bn)", f=lambda c: f"={c}{R['sh_base']}*{c}{R['v25']}", fmt=EUR,
         note="Base share × total")
    line("cdv", "Existing-merchant volume increase (€ bn)", f=lambda c: f"={c}{R['sh_vol']}*({c}{R['v26']}-{c}{R['v25']})",
         fmt=EUR, note="Share of volume growth × total increase")
    line("cv1", "Existing-merchant volume H1 2026 (€ bn)", f=lambda c: f"={c}{R['cv0']}+{c}{R['cdv']}", fmt=EUR)
    line("g", "Existing-merchant VOLUME growth (the benchmark for F3)", f=lambda c: f"={c}{R['cdv']}/{c}{R['cv0']}",
         bold=True, key_fill=True, note="Compared with the break-even below. Total volume growth was 23.9%.")
    line("n25", "Total net revenue H1 2025 (€ m)", f=lambda c: f"={H}N18", fmt=EUR)
    line("n26", "Total net revenue H1 2026 (€ m)", f=lambda c: f"={H}P18", fmt=EUR)
    line("cdn", "Existing-merchant net revenue increase (€ m)", f=lambda c: f"={c}{R['sh_nr']}*({c}{R['n26']}-{c}{R['n25']})",
         fmt=EUR, note="Adyen's 'two thirds' × total increase. Already net of tiering.")
    line("gr", "Existing-merchant NET REVENUE growth", f=lambda c: f"={c}{R['cdn']}/({c}{R['sh_base']}*{c}{R['n25']})",
         note="Lower than volume growth: the gap is the take-rate fall")
    line("t0", "Take rate H1 2025, all customers (bps)", f=lambda c: f"={YB}D17", fmt=BPS,
         note="Used as the existing merchants' starting rate (they were ≥90% of the base)")
    line("t1", "Implied existing-merchant take rate H1 2026 (bps)", f=lambda c: f"={c}{R['t0']}*(1+{c}{R['gr']})/(1+{c}{R['g']})",
         fmt=BPS, note="Start rate × (1 + revenue growth) ÷ (1 + volume growth)")
    line("d_imp", "Implied tier give-up on existing merchants, from Adyen's two-thirds (bps)",
         f=lambda c: f"={c}{R['t0']}-{c}{R['t1']}", fmt=BPS, note="Independent route to Δ")
    line("d_f2", "Tier give-up measured in Phase 1 (F2 residual: tiering + merchant mix inside segments) (bps)",
         f=lambda c: f"=-{YB}D30", fmt=BPS, bold=True, note="Yield bridge, main bridge H1 2025 → H1 2026. An upper bound for tiering alone (includes merchant mix).")

    # ------------------------------------------------------------------ 3. break-even
    section("3. Break-even (the F3 numbers)")
    head(["", "Central", "Low growth", "High growth", "", "", "", "", "", "How it is worked out"])
    line("d", "Δ used: tier give-up per year (bps)", f=lambda c: f"={c}{R['d_f2']}", fmt=BPS, note="Phase 1 measurement; the two-thirds route above is the cross-check (Checks tab)")
    line("v1", "BREAK-EVEN: extra volume needed per 1 bp given up", f=lambda c: f"=1/({c}{R['t0']}-1)", bold=True, key_fill=True,
         note="1 ÷ (take rate − 1). A merchant paying 16.85 bps must bring 6.3% more volume than it would have to stay revenue-neutral after a 1 bp cut.")
    line("vact", "Break-even extra volume for the actual Δ", f=lambda c: f"={c}{R['d']}/({c}{R['t0']}-{c}{R['d']})",
         note="Δ ÷ (take rate − Δ)")
    line("verdict", "F3 pre-set rule: existing-merchant growth vs break-even per 1 bp",
         f=lambda c: f'=IF({c}{R["g"]}>{c}{R["v1"]},"Paying: keep tiers","Not paying: tighten thresholds")', fmt=None, bold=True, key_fill=True,
         note="Rule set in PLAN.md before the data: growth above break-even → keep tiers; below → tighten")
    line("margin", "Growth ÷ break-even per 1 bp (x)", f=lambda c: f"={c}{R['g']}/{c}{R['v1']}", fmt='0.0"x"', note="Cushion before the rule flips")
    line("dmax", "Most Δ per year the growth could fund (bps), if the tiers caused ALL of it", f=lambda c: f"={c}{R['t0']}*{c}{R['g']}/(1+{c}{R['g']})",
         fmt=BPS, note="Δ where (take rate − Δ) × (1 + growth) = take rate")
    line("floor", "Take-rate floor: below this, 1 bp more needs more extra volume than existing merchants grow (bps)",
         f=lambda c: f"=1+1/{c}{R['g']}", fmt=BPS, bold=True,
         note="Solves 1 ÷ (t − 1) = growth. Tiering a merchant already below this rate cannot pay even if the tier caused all its growth.")
    line("astar", "STRICTER TEST: share of existing-merchant volume growth the tiers must have CAUSED for them to pay",
         f=lambda c: f"={c}{R['d']}*(1+{c}{R['g']})/({c}{R['t0']}*{c}{R['g']})", bold=True, key_fill=True,
         note="Growth that would have happened anyway (merchants' own growth) is not a return on the discount. Derived: net gain = V0 × (g·a·t − Δ·(1+g)); break-even a = Δ(1+g)/(t·g). Not in the pre-set rule; shown on top of it.")

    # ------------------------------------------------------------------ 4. euros
    section("4. € at stake, H1 2026 vs H1 2025 (existing merchants)")
    head(["", "Central", "Low growth", "High growth", "", "", "", "", "", "How it is worked out"])
    line("vol_eff", "Revenue from extra volume at the old take rate (€ m)", f=lambda c: f"=({c}{R['cv1']}-{c}{R['cv0']})*{c}{R['t0']}/10", fmt=EUR,
         note="Gross growth before tiering")
    line("tier_cost", "Revenue given up through tiering (€ m)", f=lambda c: f"={c}{R['d']}*{c}{R['cv1']}/10", fmt=EUR, bold=True, key_fill=True,
         note="Δ × H1 2026 volume. Upper bound: includes merchant mix inside segments.")
    line("model_g", "Modelled existing-merchant net revenue growth (€ m)", f=lambda c: f"={c}{R['vol_eff']}-{c}{R['tier_cost']}", fmt=EUR)
    line("impl_g", "Adyen-implied growth: 'two thirds' (€ m)", f=lambda c: f"={c}{R['cdn']}", fmt=EUR)
    line("gap", "Difference, % of Adyen-implied", f=lambda c: f"=({c}{R['model_g']}-{c}{R['impl_g']})/{c}{R['impl_g']}",
         note="Reconciliation: measured Δ explains Adyen's disclosed growth within a few %")
    line("share_back", "Tiering as % of gross existing-merchant growth", f=lambda c: f"={c}{R['tier_cost']}/{c}{R['vol_eff']}",
         bold=True, note="Tiers hand back roughly this fraction of every € of new volume revenue")
    line("tier_yr", "Revenue given up per year at this pace (€ m, = 2 × half)", f=lambda c: f"=2*{c}{R['tier_cost']}", fmt=EUR)
    line("tier_pct", "  as % of FY2026E net revenue", f=lambda c: f"={c}{R['tier_yr']}/Costs!B33", note="FY2026E net revenue from the Costs tab")
    line("per01", "Value of 0.1 bp less give-up (€ m a year)", f=lambda c: f"=2*0.1*{c}{R['cv1']}/10", fmt=EUR,
         note="If a tighter threshold cut the give-up by 0.1 bp and kept the volume")

    # ------------------------------------------------------------------ 5. net gain grid
    section("5. Net gain of tiering (€ m per half) by how much of the growth the tiers caused (central case)")
    r = head(["Share of existing-merchant growth caused by tiers ↓  /  Δ (bps) →", 0.25, 0.5, 0.75, 1.0, 1.5, "", "", "", "Net gain = V0 × (g·a·t − Δ·(1+g)) ÷ 10. Negative = tiers cost more than they bring."])
    for j in range(2, 7):
        ws.cell(row=r, column=j).number_format = BPS
    R["grid_head"] = r
    for a in (0.0, 0.1, 0.2, 0.3, 0.5, 1.0):
        rr = row[0]
        put(rr, 1, a, fmt="0%", font=BLUE)
        ws.cell(row=rr, column=1).alignment = Alignment(horizontal="left")
        for j in range(2, 7):
            col = "ABCDEF"[j - 1]
            put(rr, j, f"=$B${R['cv0']}*($B${R['g']}*$A{rr}*$B${R['t0']}-{col}${r}*(1+$B${R['g']}))/10", fmt=EUR)
        row[0] += 1

    # ------------------------------------------------------------------ 6. bands
    section("6. By band: the three segments (all customers in the segment, so a rougher test than the cohort)")
    head(["Band", "Take rate H1 25 (bps)", "Take rate H1 26 (bps)", "Δ (bps)", "Volume growth", "Net revenue growth",
          "Break-even per 1 bp", "Share of growth tiers must cause", "F3 rule", "Note"])
    ws.row_dimensions[row[0] - 1].height = 45
    bands = [("Digital", 5, 6, "Where the largest merchants sit; the segment with the most give-up"),
             ("Unified Commerce", 9, 10, ""),
             ("Platforms", 13, 14, "Lowest take rate: a given bp costs more volume")]
    R["bands"] = []
    for name, vr, nr, note in bands:
        rr = row[0]
        R["bands"].append(rr)
        put(rr, 1, name)
        put(rr, 2, f"={YB}D{vr+3}", BPS)
        put(rr, 3, f"={YB}F{vr+3}", BPS)
        put(rr, 4, f"=B{rr}-C{rr}", BPS)
        put(rr, 5, f"={YB}F{vr}/{YB}D{vr}-1", PCT)
        put(rr, 6, f"={YB}F{nr}/{YB}D{nr}-1", PCT)
        put(rr, 7, f"=1/(B{rr}-1)", PCT)
        put(rr, 8, f"=D{rr}*(1+E{rr})/(B{rr}*E{rr})", PCT)
        put(rr, 9, f'=IF(E{rr}>G{rr},"Paying","Not paying")')
        put(rr, 10, note, font=NOTE)
        row[0] += 1
    rr = row[0]
    R["band_total"] = rr
    put(rr, 1, "All customers", font=BOLD)
    put(rr, 2, f"={YB}D17", BPS)
    put(rr, 3, f"={YB}F17", BPS)
    put(rr, 4, f"=B{rr}-C{rr}", BPS)
    put(rr, 5, f"={H}P7/{H}N7-1", PCT)
    put(rr, 6, f"={H}P18/{H}N18-1", PCT)
    put(rr, 7, f"=1/(B{rr}-1)", PCT)
    put(rr, 8, f"=D{rr}*(1+E{rr})/(B{rr}*E{rr})", PCT)
    put(rr, 9, f'=IF(E{rr}>G{rr},"Paying","Not paying")')
    put(rr, 10, "Includes the effect of segment mix (−0.10 bps) and the large customer, so Δ here is the total change", font=NOTE)
    row[0] += 1
    put(row[0], 1, ("Merchant-size bands are not disclosed. Adyen gives one size fact: ~300 merchants are ~60% of growth, down from >70% "
                    "three years ago (S3). The single large customer that left earned almost nothing (take rate ~0 on ~€96bn in H1 2024, EST, Phase 1): "
                    "the extreme case of volume that does not pay."), font=NOTE).alignment = Alignment(wrap_text=True)
    ws.merge_cells(start_row=row[0], start_column=1, end_row=row[0], end_column=10)
    ws.row_dimensions[row[0]].height = 32
    row[0] += 1

    # ------------------------------------------------------------------ 7. plausibility
    section("7. Is it plausible that tiers cause that much? Share-of-wallet cross-check (EST)")
    head(["", "Central", "Slow", "Fast", "", "", "", "", "", "Source / reasoning"])
    line("yrs", "Years for share of wallet to double (from under 20% to over 40%)", vals=[7, 9, 5], fmt="0", inp=True, est=True,
         note="S3: share of wallet 'under 20% in years 3–7 to over 40% after year 12'. Doubling over ~5–9 years (EST).")
    line("sow", "Implied share-of-wallet growth per year (merchant volume growth from Adyen taking more of its wallet)",
         f=lambda c: f"=2^(1/{c}{R['yrs']})-1", note="The rest of existing-merchant growth is the merchants' own market growth")
    line("sow_sh", "Share-of-wallet as % of central existing-merchant volume growth", f=lambda c: f"={c}{R['sow']}/$B${R['g']}",
         note="Upper limit on what Adyen's pricing or product could be credited with")
    line("need", "Share of the share-of-wallet gains the tiers must explain to pay",
         f=lambda c: f"=$B${R['astar']}/{c}{R['sow_sh']}", bold=True, note="Stricter test ÷ share-of-wallet share. Below 100% = achievable, but not provable from public data.")

    R["end"] = row[0]
    update_links(wb, R)
    wb.save(XLSX)
    print({k: v for k, v in R.items() if k != "bands"})


def update_links(wb, R):
    f = wb["Findings & actions"]
    f["B7"] = ("Extra volume (%) per 1 bp of tiering for net revenue to break even (take rate 16.85 bps → 6.3%); "
               "benchmark: existing-merchant volume growth")
    f["C7"] = f"='Pricing break-even'!B{R['v1']}"
    f["C7"].number_format = "0.0%"
    f["D7"] = (f"=\"Existing-merchant volume growth \"&TEXT('Pricing break-even'!B{R['g']},\"0.0%\")"
               f"&\" (range \"&TEXT('Pricing break-even'!C{R['g']},\"0%\")&\"–\"&TEXT('Pricing break-even'!D{R['g']},\"0%\")&\")\"")
    f["E7"] = "Existing-merchant volume growth > break-even per 1 bp → paying, keep tiers; below → not paying, tighten thresholds"
    f["F7"] = (f"=IF('Pricing break-even'!B{R['g']}>C7,\"Paying: keep tiers\",\"Not paying: tighten thresholds\")")
    f["G7"] = "Keep tiers; do not tier merchants below the floor; tighten only if tiers explain less than the required share of growth"

    c = wb["Checks"]
    # move "Overall" down to make room for three new checks (rows 11-13)
    for col in ("A", "B"):
        c[f"{col}14"]._style = c[f"{col}11"]._style
        for r in (11, 12, 13):
            c[f"{col}{r}"]._style = c[f"{col}10"]._style
    pb = "'Pricing break-even'!"
    c["A11"] = "F3: two routes to the tier give-up agree (Adyen's 'two thirds' vs Phase 1 bridge), within 0.25 bps"
    c["B11"] = f'=IF(ABS({pb}B{R["d_imp"]}-{pb}B{R["d_f2"]})<0.25,"OK","FAIL")'
    c["A12"] = "F3: break-even identity holds, (take rate − Δ) × (1 + break-even volume) = take rate"
    c["B12"] = f'=IF(ABS(({pb}B{R["t0"]}-{pb}B{R["d"]})*(1+{pb}B{R["vact"]})-{pb}B{R["t0"]})<0.000001,"OK","FAIL")'
    c["A13"] = "F3: modelled existing-merchant revenue growth reconciles to Adyen's 'two thirds' within 5%"
    c["B13"] = f'=IF(ABS({pb}B{R["gap"]})<0.05,"OK","FAIL")'
    c["A14"] = "Overall"
    c["B14"] = '=IF(COUNTIF(B5:B13,"FAIL")>0,"FAIL",IF(COUNTIF(B5:B13,"PENDING")>0,"PENDING","OK"))'

    st = wb["Start here"]
    st["A3"] = ("Status: Phases 1–2 done (History, Yield bridge, Costs, Pricing break-even filled). "
                "Forecast and valuation tabs still empty.")
    st["A22"] = "  Pricing break-even – does volume tiering pay? (F3)"


if __name__ == "__main__":
    main()
