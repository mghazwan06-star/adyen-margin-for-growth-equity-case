"""Phase 1: build the History, Yield bridge and Costs tabs of adyen-model.xlsx.

Reads every hard-coded input from data/extracted/history-halves.csv (each row has a
source ID) and writes it into the workbook as blue inputs; everything else is a live
Excel formula. Re-run after changing the CSV:

    python3 01-model/build/phase1_history.py
"""
import csv
from collections import defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[2]
XLSX = ROOT / "01-model" / "adyen-model.xlsx"
CSV = ROOT / "data" / "extracted" / "history-halves.csv"

P = ["H1 2019", "H2 2019", "H1 2020", "H2 2020", "H1 2021", "H2 2021", "H1 2022", "H2 2022",
     "H1 2023", "H2 2023", "H1 2024", "H2 2024", "H1 2025", "H2 2025", "H1 2026"]
COL = {p: get_column_letter(i + 2) for i, p in enumerate(P)}  # B..P
SRC = {p: "S6" for p in P} | {"H1 2025": "S3b", "H2 2025": "S2", "H1 2026": "S3"}

NAVY = "1F2A44"
BLUE = Font(color="0000FF")
BLACK = Font(color="000000")
BOLD = Font(bold=True)
NOTE = Font(italic=True, color="808080")
TITLE = Font(bold=True, size=14, color=NAVY)
HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
SECTION = Font(bold=True, color=NAVY)
EST_FILL = PatternFill("solid", fgColor="FFF2CC")
FMT_M = '#,##0.0;(#,##0.0);"–"'
FMT_PCT = '0.0%;-0.0%;"–"'
FMT_BPS = '0.00'

data = defaultdict(dict)
src_of = defaultdict(dict)
for r in csv.DictReader(open(CSV)):
    data[r["metric"]][r["period"]] = float(r["value"])
    src_of[r["metric"]][r["period"]] = r["source"]


def fresh_sheet(wb, name):
    idx = wb.sheetnames.index(name)
    wb.remove(wb[name])
    ws = wb.create_sheet(name, idx)
    ws.sheet_view.showGridLines = False
    return ws


def header(ws, row, labels, first="€ m"):
    for j, lab in enumerate([first] + labels):
        c = ws.cell(row=row, column=j + 1, value=lab)
        c.font, c.fill = HEAD, HEAD_FILL
        c.alignment = Alignment(horizontal="left" if j == 0 else "center", wrap_text=True)


def section(ws, row, text):
    ws.cell(row=row, column=1, value=text).font = SECTION


# ----------------------------------------------------------------------------- History
def build_history(wb):
    ws = fresh_sheet(wb, "History")
    ws["A1"] = "Historical financials (half-yearly), H1 2019 to H1 2026"
    ws["A1"].font = TITLE
    ws["A2"] = ("Blue = input from Adyen's shareholder letters (source ID in row 5); black = formula; "
                "yellow = my estimate (EST). € m unless stated. H2 2019 and H1 2020 use the figures "
                "Adyen restated a year later; H1 2019 is as first reported (not restated by Adyen).")
    ws["A2"].font = NOTE
    header(ws, 4, P + ["Source / note"])
    ws.cell(row=5, column=1, value="Source ID (letter for the period)").font = NOTE
    for p in P:
        c = ws[f"{COL[p]}5"]
        c.value, c.font, c.alignment = SRC[p], NOTE, Alignment(horizontal="center")

    R = {}
    row = [6]

    def nxt():
        r = row[0]
        row[0] += 1
        return r

    def inp(key, label, metric, fmt=FMT_M, note="", est_periods=()):
        r = nxt()
        R[key] = r
        ws.cell(row=r, column=1, value=label)
        for p in P:
            if p in data.get(metric, {}):
                c = ws[f"{COL[p]}{r}"]
                c.value, c.font, c.number_format = data[metric][p], BLUE, fmt
        ws.cell(row=r, column=17, value=note).font = NOTE
        return r

    def frm(key, label, f, fmt=FMT_M, note="", periods=P, bold=False):
        r = nxt()
        R[key] = r
        ws.cell(row=r, column=1, value=label).font = BOLD if bold else BLACK
        for i, p in enumerate(P):
            if p not in periods:
                continue
            c = ws[f"{COL[p]}{r}"]
            c.value = f(p, i)
            c.number_format = fmt
            if bold:
                c.font = BOLD
        ws.cell(row=r, column=17, value=note).font = NOTE
        return r

    col = lambda p, k: f"{COL[p]}{R[k]}"
    prev = lambda i, k, lag: f"{get_column_letter(i + 2 - lag)}{R[k]}"

    section(ws, nxt(), "Volume")
    inp("vol", "Processed volume (€ bn)", "processed_volume")
    seg_est = ("H1 2025", "H2 2025")
    for key, lab, metric, g in [("vd", "  Digital (€ bn)", "volume_digital", "volume_growth_digital"),
                                ("vu", "  Unified Commerce (€ bn)", "volume_unified_commerce", "volume_growth_unified_commerce"),
                                ("vp", "  Platforms (€ bn)", "volume_platforms", "volume_growth_platforms")]:
        r = inp(key, lab, metric, note="Reported from H1 2023. H1/H2 2025 = EST: prior-year volume × Adyen's segment growth, scaled to total")
    # growth inputs for the EST, then fill EST formulas
    for key, lab, metric in [("gd", "  Digital volume growth y/y (Adyen)", "volume_growth_digital"),
                             ("gu", "  Unified Commerce volume growth y/y (Adyen)", "volume_growth_unified_commerce"),
                             ("gp", "  Platforms volume growth y/y (Adyen)", "volume_growth_platforms")]:
        inp(key, lab, metric, FMT_PCT, "Used only to estimate H1/H2 2025 segment volumes")
    for p in seg_est:
        i = P.index(p)
        denom = (f"({prev(i,'vd',2)}*(1+{col(p,'gd')})+{prev(i,'vu',2)}*(1+{col(p,'gu')})"
                 f"+{prev(i,'vp',2)}*(1+{col(p,'gp')}))")
        for v, g in [("vd", "gd"), ("vu", "gu"), ("vp", "gp")]:
            c = ws[col(p, v)]
            c.value = f"={prev(i,v,2)}*(1+{col(p,g)})*{col(p,'vol')}/{denom}"
            c.font, c.fill, c.number_format = BLACK, EST_FILL, FMT_M
    frm("vseg_chk", "  Segment volumes sum − total (€ bn)",
        lambda p, i: f"=IF({col(p,'vd')}=\"\",\"\",{col(p,'vd')}+{col(p,'vu')}+{col(p,'vp')}-{col(p,'vol')})",
        periods=P[8:], note="Should be ~0 (rounding)")
    inp("gx", "Volume growth y/y excl. single large-volume customer", "volume_growth_excl_large_customer", FMT_PCT,
        "Adyen-reported (the customer was first referenced in the Q3 2024 update)")
    r = nxt()
    R["cust"] = r
    ws.cell(row=r, column=1, value="Single large-volume customer volume (€ bn, EST)")
    ws.cell(row=r, column=17, value=(
        "EST. H1/H2 2025 and H1 2026: €5bn assumed (range 0–10; customer had largely left by H1 2025). "
        "H1/H2 2024 solved from growth with and without the customer: C(t-1) = [(1+g_excl)·V(t-1) − V(t) + C(t)] / (1+g_excl). "
        "Digital-pillar figures give the same answer (≈€96bn for H1 2024).")).font = NOTE
    for p in ("H1 2025", "H2 2025", "H1 2026"):
        c = ws[col(p, "cust")]
        c.value, c.font, c.fill, c.number_format = 5, BLUE, EST_FILL, FMT_M
    for p, nx in (("H1 2024", "H1 2025"), ("H2 2024", "H2 2025")):
        c = ws[col(p, "cust")]
        c.value = f"=((1+{col(nx,'gx')})*{col(p,'vol')}-{col(nx,'vol')}+{col(nx,'cust')})/(1+{col(nx,'gx')})"
        c.font, c.fill, c.number_format = BLACK, EST_FILL, FMT_M

    section(ws, nxt(), "Revenue")
    inp("nr", "Net revenue", "net_revenue", note="Adyen's top line (after scheme and interchange costs)")
    inp("nrd", "  Digital", "net_revenue_digital", note="Pillar split disclosed from H1 2024 (as comparatives)")
    inp("nru", "  Unified Commerce", "net_revenue_unified_commerce")
    inp("nrp", "  Platforms", "net_revenue_platforms")
    inp("nii", "  of which net interest income on financial products", "net_interest_income_in_net_revenue",
        note="Inside net revenue; separate from finance income on bank balances")
    inp("gcc", "Net revenue growth y/y, constant currency (Adyen)", "net_revenue_growth_cc", FMT_PCT)

    section(ws, nxt(), "Costs and profit")
    inp("wag", "Wages and salaries", "wages_and_salaries")
    inp("soc", "Social security and pension", "social_security_and_pension")
    frm("emp", "Employee benefits", lambda p, i: f"={col(p,'wag')}+{col(p,'soc')}")
    inp("oth", "Other operating expenses", "other_operating_expenses", note="IT, hosting, marketing, travel, professional fees etc.")
    inp("oi", "Other income / (expenses)", "other_income_expense", note="Reported line from 2023 (H2 2023: −€17.2m one-off)")
    frm("ebitda", "EBITDA", lambda p, i: f"={col(p,'nr')}-{col(p,'emp')}-{col(p,'oth')}+{col(p,'oi')}", bold=True,
        note="Adyen definition: EBIT + D&A")
    inp("da", "Amortisation and depreciation", "amortization_and_depreciation")
    frm("ebit", "EBIT", lambda p, i: f"={col(p,'ebitda')}-{col(p,'da')}")
    inp("fi", "Finance income (interest on cash at banks)", "finance_income", note="Below EBITDA; mostly interest on cash incl. merchant funds")
    inp("fe", "Finance expense", "finance_expense")
    inp("ofr", "Other financial results", "other_financial_results", note="FX and fair-value items")
    frm("pbt", "Pre-tax profit", lambda p, i: f"={col(p,'ebit')}+{col(p,'fi')}-{col(p,'fe')}+{col(p,'ofr')}", bold=True)
    inp("pbt_rep", "  Pre-tax profit as reported (check)", "pbt_reported")
    inp("tax", "Income taxes", "income_taxes")
    frm("ni", "Net income", lambda p, i: f"={col(p,'pbt')}-{col(p,'tax')}", bold=True)
    inp("capex", "Capex (cash: plant & equipment + intangibles)", "capex_cash",
        note="Includes POS rental terminals, so slightly above Adyen's own capex definition")
    inp("cfo", "Operating cash flow (reported)", "operating_cash_flow", note="Swings with merchant balances; not a profit measure")
    inp("fte", "FTE (period end)", "fte_period_end", '#,##0')

    section(ws, nxt(), "Cash: shown both ways")
    inp("cash", "Cash and cash equivalents (total, as reported)", "cash_total")
    inp("pay", "Payables to merchants and financial institutions", "payables_to_merchants_and_fis",
        note="Money Adyen holds for merchants and owes them")
    inp("rec", "Receivables from merchants and financial institutions", "receivables_from_merchants_and_fis")
    frm("nc_incl", "Net cash incl. merchant funds", lambda p, i: f"={col(p,'cash')}", bold=True,
        note="Adyen has no borrowings; lease liabilities to be added in Phase 3")
    frm("nc_excl", "Net cash excl. merchant funds (own cash)",
        lambda p, i: f"={col(p,'cash')}-{col(p,'pay')}+{col(p,'rec')}", bold=True,
        note="Adyen's own definition; H1 2026 = €4.9bn stated (S3)")
    frm("merch_share", "Merchant money as % of total cash", lambda p, i: f"=1-{col(p,'nc_excl')}/{col(p,'cash')}", FMT_PCT)

    section(ws, nxt(), "KPIs")
    frm("tr", "Take rate (bps) = net revenue ÷ volume", lambda p, i: f"={col(p,'nr')}/{col(p,'vol')}*10", FMT_BPS, bold=True)
    inp("tr_rep", "  Take rate as reported by Adyen (bps)", "take_rate_reported", FMT_BPS)
    frm("tr_x", "Take rate excl. single large customer (bps, EST)",
        lambda p, i: f"={col(p,'nr')}/({col(p,'vol')}-{col(p,'cust')})*10", FMT_BPS, periods=P[10:],
        note="Assumes the customer earned ~no net revenue (Adyen: 'limited impact on net revenue')")
    for k, lab, base in [("g_nr", "Net revenue growth y/y", "nr"), ("g_vol", "Volume growth y/y", "vol"),
                         ("g_emp", "Employee benefits growth y/y", "emp"), ("g_oth", "Other opex growth y/y", "oth"),
                         ("g_fte", "FTE growth y/y", "fte")]:
        frm(k, lab, lambda p, i, b=base: f"={col(p,b)}/{prev(i,b,2)}-1", FMT_PCT, periods=P[2:])
    frm("m", "EBITDA margin", lambda p, i: f"={col(p,'ebitda')}/{col(p,'nr')}", FMT_PCT, bold=True)
    frm("emp_pct", "Employee benefits % of net revenue", lambda p, i: f"={col(p,'emp')}/{col(p,'nr')}", FMT_PCT)
    frm("oth_pct", "Other opex % of net revenue", lambda p, i: f"={col(p,'oth')}/{col(p,'nr')}", FMT_PCT)
    frm("capex_pct", "Capex % of net revenue", lambda p, i: f"={col(p,'capex')}/{col(p,'nr')}", FMT_PCT)
    frm("nr_fte", "Net revenue per FTE (€ k, annualised, avg FTE)",
        lambda p, i: f"={col(p,'nr')}*2/AVERAGE({col(p,'fte')},{prev(i,'fte',1)})*1000", '#,##0', periods=P[1:])

    section(ws, nxt(), "Interest dependence (F5)")
    frm("fi_share", "Finance income as % of pre-tax profit", lambda p, i: f"={col(p,'fi')}/{col(p,'pbt')}", FMT_PCT, bold=True)
    frm("fi_yield", "Implied interest yield on avg total cash (annualised)",
        lambda p, i: f"={col(p,'fi')}*2/AVERAGE({col(p,'cash')},{prev(i,'cash',1)})", FMT_PCT, periods=P[1:])
    frm("rate1", "Pre-tax profit lost per 1 pp rate cut (€ m a year)",
        lambda p, i: f"=AVERAGE({col(p,'cash')},{prev(i,'cash',1)})*0.01", FMT_M, periods=P[1:],
        note="Avg total cash × 1%; assumes full pass-through, nothing passed to merchants")
    frm("rate1_pct", "  as % of last-12-month pre-tax profit",
        lambda p, i: f"={col(p,'rate1')}/({col(p,'pbt')}+{prev(i,'pbt',1)})", FMT_PCT, periods=P[1:])
    frm("fi_ltm_ni", "After-tax finance income as % of LTM net income",
        lambda p, i: (f"=(({col(p,'fi')}+{prev(i,'fi',1)})*(1-({col(p,'tax')}+{prev(i,'tax',1)})/({col(p,'pbt')}+{prev(i,'pbt',1)})))"
                      f"/({col(p,'ni')}+{prev(i,'ni',1)})"), FMT_PCT, periods=P[1:],
        note="Proxy for the share of equity value that rests on interest (finalised in Phase 3)")

    ws.column_dimensions["A"].width = 52
    for p in P:
        ws.column_dimensions[COL[p]].width = 10
    ws.column_dimensions["Q"].width = 70
    ws.freeze_panes = "B5"
    return R


# ----------------------------------------------------------------------------- Yield bridge
def build_bridge(wb, R):
    ws = fresh_sheet(wb, "Yield bridge")
    H = lambda p, k: f"History!{COL[p]}{R[k]}"
    ws["A1"] = "Take-rate bridge: why net revenue per € of volume fell"
    ws["A1"].font = TITLE
    ws["A2"] = ("Change in take rate (bps) split into (1) segment mix: volume shifting between Digital, Unified Commerce "
                "and Platforms, which earn different rates; (2) change within segments. The within part is then split into "
                "the single large customer (EST), currency (EST) and the rest: volume tiering and merchant mix inside a segment.")
    ws["A2"].font = NOTE
    ws["A2"].alignment = Alignment(wrap_text=True)
    ws.row_dimensions[2].height = 45

    per = ["H1 2024", "H2 2024", "H1 2025", "H2 2025", "H1 2026"]
    pc = {p: get_column_letter(i + 2) for i, p in enumerate(per)}
    header(ws, 4, per, "Segment inputs (from History)")
    rows = {}
    r = 5
    for seg, v, n in [("Digital", "vd", "nrd"), ("Unified Commerce", "vu", "nru"), ("Platforms", "vp", "nrp")]:
        rows[(seg, "vol")] = r
        ws.cell(row=r, column=1, value=f"{seg} volume (€ bn)")
        rows[(seg, "nr")] = r + 1
        ws.cell(row=r + 1, column=1, value=f"{seg} net revenue (€ m)")
        rows[(seg, "share")] = r + 2
        ws.cell(row=r + 2, column=1, value=f"{seg} share of volume")
        rows[(seg, "y")] = r + 3
        ws.cell(row=r + 3, column=1, value=f"{seg} take rate (bps)").font = BOLD
        for p in per:
            c = pc[p]
            ws[f"{c}{r}"] = f"={H(p, v)}"
            ws[f"{c}{r}"].number_format = FMT_M
            ws[f"{c}{r+1}"] = f"={H(p, n)}"
            ws[f"{c}{r+1}"].number_format = FMT_M
            ws[f"{c}{r+2}"] = f"={c}{r}/{H(p,'vol')}"
            ws[f"{c}{r+2}"].number_format = FMT_PCT
            ws[f"{c}{r+3}"] = f"={c}{r+1}/{c}{r}*10"
            ws[f"{c}{r+3}"].number_format = FMT_BPS
            ws[f"{c}{r+3}"].font = BOLD
            if p in ("H1 2025", "H2 2025"):
                for rr in (r, r + 2, r + 3):
                    ws[f"{c}{rr}"].fill = EST_FILL
        r += 4
    tot = r
    ws.cell(row=tot, column=1, value="Total take rate (bps)").font = BOLD
    ws.cell(row=tot + 1, column=1, value="Single large customer volume (€ bn, EST)")
    ws.cell(row=tot + 2, column=1, value="Take rate excl. large customer (bps, EST)")
    ws.cell(row=tot + 3, column=1, value="Net revenue growth: reported")
    ws.cell(row=tot + 4, column=1, value="Net revenue growth: constant currency (Adyen)")
    for p in per:
        c = pc[p]
        ws[f"{c}{tot}"] = f"={H(p,'tr')}"
        ws[f"{c}{tot+1}"] = f"={H(p,'cust')}"
        ws[f"{c}{tot+2}"] = f"={H(p,'tr_x')}"
        ws[f"{c}{tot+3}"] = f"={H(p,'g_nr')}"
        ws[f"{c}{tot+4}"] = f"={H(p,'gcc')}"
        for k, f in [(0, FMT_BPS), (1, FMT_M), (2, FMT_BPS), (3, FMT_PCT), (4, FMT_PCT)]:
            ws[f"{c}{tot+k}"].number_format = f
        ws[f"{c}{tot}"].font = BOLD

    # bridges
    b0 = tot + 7
    bridges = [("H1 2024", "H1 2025", "H1 2024 → H1 2025 (context: large customer leaves)"),
               ("H2 2024", "H2 2025", "H2 2024 → H2 2025 (context)"),
               ("H1 2025", "H1 2026", "H1 2025 → H1 2026 (MAIN: year on year)"),
               ("H2 2025", "H1 2026", "H2 2025 → H1 2026 (sequential: 17.1 → 16.2)")]
    header(ws, b0, [b[2] for b in bridges] + ["How it is worked out"], "Bridge (bps)")
    ws.row_dimensions[b0].height = 45
    lines = ["Starting take rate", "Segment mix", "Within segments", "  of which single large customer (EST)",
             "  of which currency (EST)", "  of which tiering and merchant mix inside segments (rest)",
             "Ending take rate (start + mix + within)", "Ending take rate (History)", "Total change",
             "Within segments, % of total change", "Tiering and merchant mix, % of total change",
             "Memo: currency, upper bound (if volume not affected by FX)"]
    how = ["History take rate",
           "Σ (volume share now − share before) × segment take rate before",
           "Σ volume share now × (segment take rate now − before)",
           "Change in (take rate − take rate excl. customer): the customer earned ~no revenue",
           "Central case 0: FX moves net revenue and volume (both in €) together, so the ratio barely moves",
           "Within segments − large customer − currency",
           "", "Check: must equal the line above", "",
           "F2 rule: ≥60% → tiering as merchants scale; ≤40% → structural (segment mix)", "",
           "Ending take rate × [(1 + reported growth) ÷ (1 + constant-currency growth) − 1]"]
    for k, lab in enumerate(lines):
        ws.cell(row=b0 + 1 + k, column=1, value=lab).font = BOLD if k in (0, 6, 9) else BLACK
        ws.cell(row=b0 + 1 + k, column=6, value=how[k]).font = NOTE
    segs = ["Digital", "Unified Commerce", "Platforms"]
    for j, (a, b, _) in enumerate(bridges):
        c = get_column_letter(j + 2)
        A, B = pc[a], pc[b]
        rr = lambda k: f"{c}{b0+1+k}"
        ws[rr(0)] = f"={A}{tot}"
        ws[rr(1)] = "=" + "+".join(f"({B}{rows[(s,'share')]}-{A}{rows[(s,'share')]})*{A}{rows[(s,'y')]}" for s in segs)
        ws[rr(2)] = "=" + "+".join(f"{B}{rows[(s,'share')]}*({B}{rows[(s,'y')]}-{A}{rows[(s,'y')]})" for s in segs)
        ws[rr(3)] = f"=({B}{tot}-{B}{tot+2})-({A}{tot}-{A}{tot+2})"
        ws[rr(4)] = 0
        ws[rr(4)].font, ws[rr(4)].fill = BLUE, EST_FILL
        ws[rr(5)] = f"={rr(2)}-{rr(3)}-{rr(4)}"
        ws[rr(6)] = f"={rr(0)}+{rr(1)}+{rr(2)}"
        ws[rr(7)] = f"={B}{tot}"
        ws[rr(8)] = f"={rr(7)}-{rr(0)}"
        ws[rr(9)] = f"={rr(2)}/{rr(8)}"
        ws[rr(10)] = f"={rr(5)}/{rr(8)}"
        ws[rr(11)] = f"={B}{tot}*((1+{B}{tot+3})/(1+{B}{tot+4})-1)"
        for k in range(12):
            ws[rr(k)].number_format = FMT_PCT if k in (9, 10) else '0.00;-0.00;"0.00"'
        for k in (0, 6, 9):
            ws[rr(k)].font = BOLD
    ws["A" + str(b0 + 14)] = ("Read: in the main bridge, the within-segment line is the answer to F2. The large-customer and "
                              "currency lines are estimates (yellow); change them on History and the bridge updates.")
    ws["A" + str(b0 + 14)].font = NOTE
    ws.column_dimensions["A"].width = 58
    for c in "BCDE":
        ws.column_dimensions[c].width = 20
    ws.column_dimensions["F"].width = 75
    return {"main_col": "D", "seq_col": "E", "b0": b0}


# ----------------------------------------------------------------------------- Costs
def build_costs(wb, R):
    ws = fresh_sheet(wb, "Costs")
    H = lambda p, k: f"History!{COL[p]}{R[k]}"
    ws["A1"] = "Costs: cost per € bn processed, which costs outgrew volume, and the 2025 → 2026 margin walk"
    ws["A1"].font = TITLE
    ws["A2"] = "€ m of cost per € bn of volume processed. Lower = more efficient. All formulas from History."
    ws["A2"].font = NOTE
    header(ws, 4, P, "€ m per € bn processed")
    lines = [("Employee benefits", "emp"), ("Other operating expenses", "oth"), ("Cash operating costs (EBITDA level)", None),
             ("Amortisation and depreciation", "da"), ("Net revenue per € bn (= take rate ÷ 10)", "nr"), ("EBITDA per € bn", "ebitda")]
    for k, (lab, key) in enumerate(lines):
        r = 5 + k
        ws.cell(row=r, column=1, value=lab).font = BOLD if key is None else BLACK
        for p in P:
            c = ws[f"{COL[p]}{r}"]
            if key is None:
                c.value = f"={COL[p]}5+{COL[p]}6"
                c.font = BOLD
            else:
                c.value = f"={H(p,key)}/{H(p,'vol')}"
            c.number_format = '0.000'
    header(ws, 12, P, "Growth y/y")
    glines = [("Volume", "g_vol"), ("Net revenue", "g_nr"), ("Employee benefits", "g_emp"),
              ("Other operating expenses", "g_oth"), ("FTE", "g_fte")]
    for k, (lab, key) in enumerate(glines):
        r = 13 + k
        ws.cell(row=r, column=1, value=lab)
        for p in P[2:]:
            ws[f"{COL[p]}{r}"] = f"={H(p,key)}"
            ws[f"{COL[p]}{r}"].number_format = FMT_PCT
    ws.cell(row=18, column=1, value="Cash operating costs growth y/y").font = BOLD
    ws.cell(row=19, column=1, value="  minus volume growth (pp)").font = BOLD
    ws.cell(row=20, column=1, value="  minus net revenue growth (pp)").font = BOLD
    for i, p in enumerate(P[2:], start=2):
        c, pc_ = COL[p], get_column_letter(i)
        ws[f"{c}18"] = f"=({H(p,'emp')}+{H(p,'oth')})/({H(P[i-2],'emp')}+{H(P[i-2],'oth')})-1"
        ws[f"{c}19"] = f"={c}18-{c}13"
        ws[f"{c}20"] = f"={c}18-{c}14"
        for r in (18, 19, 20):
            ws[f"{c}{r}"].number_format = FMT_PCT
            ws[f"{c}{r}"].font = BOLD
    ws["A21"] = "Positive = costs grew faster than volume (row 19) or than revenue (row 20)."
    ws["A21"].font = NOTE

    # margin walk
    ws["A23"] = "Margin walk FY2025 → FY2026E"
    ws["A23"].font = SECTION
    header(ws, 24, ["Value", "Source / how"], "Inputs")
    inputs = [
        ("FY2025 net revenue", f"={H('H1 2025','nr')}+{H('H2 2025','nr')}", "History", FMT_M),
        ("FY2025 EBITDA", f"={H('H1 2025','ebitda')}+{H('H2 2025','ebitda')}", "History", FMT_M),
        ("FY2025 employee benefits", f"={H('H1 2025','emp')}+{H('H2 2025','emp')}", "History", FMT_M),
        ("FY2025 other operating expenses", f"={H('H1 2025','oth')}+{H('H2 2025','oth')}", "History", FMT_M),
        ("FY2025 other income/(expenses)", f"={H('H1 2025','oi')}+{H('H2 2025','oi')}", "History", FMT_M),
        ("Q3 2025 net revenue", 598.4, "S12 (Q3 2025 business update)", FMT_M),
        ("Q3 2026 net revenue", 738.1, "S1 (Q3 2026 business update)", FMT_M),
        ("Q4 2026 growth y/y (EST)", 0.23, "EST: Q3 2026 reported growth carried forward; guidance 21–23% CC for FY", FMT_PCT),
        ("FY2026E net revenue", "=B30+B31+(H2_25-B30)*(1+B32)", "H1 2026 actual + Q3 2026 actual + Q4 2025 × (1 + growth)", FMT_M),
        ("FY2026E EBITDA margin (Adyen guidance)", 0.50, "S1: 'we now expect EBITDA margin of 50% in 2026'", FMT_PCT),
        ("Acquisitions (Talon.One, Orb) margin impact (pp)", -0.01, "S3: about −1 pp to 2026 margin", FMT_PCT),
        ("One-off deal costs (€ m)", 6.0, "S3: H1 2026, in other operating expenses", FMT_M),
        ("FY2026E other income/(expenses)", f"={H('H1 2026','oi')}", "H1 2026 actual; H2 assumed 0", FMT_M),
    ]
    for k, (lab, v, s, fmt) in enumerate(inputs):
        r = 25 + k
        ws.cell(row=r, column=1, value=lab)
        c = ws.cell(row=r, column=2, value=v)
        c.number_format = fmt
        c.font = BLUE if not (isinstance(v, str) and v.startswith("=")) else BLACK
        if "EST" in s:
            c.fill = EST_FILL
        ws.cell(row=r, column=3, value=s).font = NOTE
    # fix FY2026E NR formula: H1 2026 + Q3 2026 + Q4 2025 x (1+g); Q4 2025 = H2 2025 - Q3 2025
    ws["B33"] = f"={H('H1 2026','nr')}+B31+({H('H2 2025','nr')}-B30)*(1+B32)"
    # derived
    der = [
        ("FY2025 EBITDA margin", "=B26/B25", FMT_PCT),
        ("FY2026E EBITDA", "=B33*B34", FMT_M),
        ("FY2026E total cash operating costs", "=B33-B39+B37", FMT_M),
        ("  of which acquisitions (EST from Adyen's −1 pp)", "=-B35*B33", FMT_M),
        ("  of which one-off deal costs", "=B36", FMT_M),
        ("  organic recurring costs", "=B40-B41-B42", FMT_M),
        ("  organic employee benefits (EST: H2 split as H1 2026)",
         f"=B43*{H('H1 2026','emp')}/({H('H1 2026','emp')}+{H('H1 2026','oth')}-B36)", FMT_M),
        ("  organic other opex (EST)", "=B43-B44", FMT_M),
    ]
    for k, (lab, f, fmt) in enumerate(der):
        r = 38 + k
        ws.cell(row=r, column=1, value=lab)
        ws.cell(row=r, column=2, value=f).number_format = fmt
    header(ws, 47, ["pp of margin", "What it means"], "Walk (pp of net revenue)")
    walk = [
        ("FY2025 EBITDA margin", "=B38", "Start"),
        ("Employee benefits (organic)", "=-(B44/B33-B27/B25)", "Recurring: hiring ahead of revenue"),
        ("Other operating expenses (organic)", "=-(B45/B33-B28/B25)", "Recurring: tech, hosting, marketing, travel"),
        ("Acquisitions (Talon.One, Orb)", "=B35", "Acquired cost base, Adyen's estimate"),
        ("One-off deal costs", "=-B42/B33", "One-off"),
        ("Other income/(expenses)", "=B37/B33-B29/B25", "Small"),
        ("FY2026E EBITDA margin", "=SUM(B48:B53)", "End: must equal guidance (50%)"),
        ("Total change (pp)", "=B54-B48", ""),
        ("Recurring (organic) share of the fall", "=(B49+B50)/B55", "F4: >50% → recurring-led → margin risk"),
    ]
    for k, (lab, f, note) in enumerate(walk):
        r = 48 + k
        ws.cell(row=r, column=1, value=lab).font = BOLD if k in (0, 6, 8) else BLACK
        c = ws.cell(row=r, column=2, value=f)
        c.number_format = FMT_PCT if k < 8 else '0%'
        if k in (0, 6, 8):
            c.font = BOLD
        ws.cell(row=r, column=3, value=note).font = NOTE
    ws["A58"] = ("Adyen's stated reason for the cut (S1, Oct 2026): to 'accelerate investments in our team, platform, and "
                 "products'. That is a choice, so it is recurring until Adyen chooses otherwise.")
    ws["A58"].font = NOTE
    ws.column_dimensions["A"].width = 52
    for p in P:
        ws.column_dimensions[COL[p]].width = 10
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 14


# ----------------------------------------------------------------------------- links
def update_links(wb, R, br):
    f = wb["Findings & actions"]
    b0 = br["b0"]
    main = br["main_col"]
    f["C6"] = f"='Yield bridge'!{main}{b0+10}"
    f["C6"].number_format = '0%'
    f["D6"] = f"=\"Total change \"&TEXT('Yield bridge'!{main}{b0+9},\"0.00\")&\" bps (H1 25→H1 26)\""
    f["F6"] = '=IF(C6="","PENDING",IF(C6>=0.6,"Tiering-driven",IF(C6<=0.4,"Structural","Mixed")))'
    f["C8"] = "=Costs!B56"
    f["C8"].number_format = '0%'
    f["B8"] = "Share of the 2025→2026E margin fall from recurring (organic) cost growth"
    f["D8"] = "=\"Margin \"&TEXT(Costs!B48,\"0.0%\")&\" → \"&TEXT(Costs!B54,\"0.0%\")"
    f["E8"] = ">50% recurring → margin risk (lower terminal margin); else one-off/acquired → recoverable"
    f["F8"] = '=IF(C8="","PENDING",IF(C8>0.5,"Recurring-led: margin risk","One-off/acquired: recoverable"))'
    f["C9"] = f"=History!P{R['fi_ltm_ni']}"
    f["C9"].number_format = '0%'
    f["B9"] = ("Interest-dependent share of earnings (proxy for equity value until Phase 3): after-tax finance "
               "income ÷ LTM net income")
    f["D9"] = f"=\"Finance income = \"&TEXT(History!P{R['fi_share']},\"0.0%\")&\" of H1 26 pre-tax profit\""
    c = wb["Checks"]
    c["B6"] = (f"=IF(AND(ABS('Yield bridge'!D{b0+7}-'Yield bridge'!D{b0+8})<0.001,"
               f"ABS('Yield bridge'!E{b0+7}-'Yield bridge'!E{b0+8})<0.001),\"OK\",\"FAIL\")")
    c["A8"] = "History ties: pre-tax profit rebuilt = reported (all halves); own cash H1 26 = Adyen's €4.9bn (±€10m)"
    c["B8"] = (f"=IF(AND(SUMPRODUCT(ABS(History!B{R['pbt']}:P{R['pbt']}-History!B{R['pbt_rep']}:P{R['pbt_rep']}))<1,"
               f"ABS(History!P{R['nc_excl']}-4900)<10),\"OK\",\"FAIL\")")
    c["A10"] = "Take rate ties to Adyen-reported (H1 2024 → H1 2026, ±0.05 bps: Adyen rounds to 0.1)"
    c["B10"] = (f"=IF(SUMPRODUCT(--(ABS(History!L{R['tr']}:P{R['tr']}-History!L{R['tr_rep']}:P{R['tr_rep']})>0.051))=0,"
                f"\"OK\",\"FAIL\")")
    c["B5"] = '=IF(COUNT(Scenarios!B11:D11)=0,"PENDING",IF(ABS(Scenarios!E11-1)<0.0001,"OK","FAIL"))'
    c["B11"] = '=IF(COUNTIF(B5:B10,"FAIL")>0,"FAIL",IF(COUNTIF(B5:B10,"PENDING")>0,"PENDING","OK"))'

    s = wb["Sources"]
    hdr = [c.value for c in s[4]]
    existing = {s.cell(row=r, column=1).value: r for r in range(5, s.max_row + 1)}
    rows = {
        "S6": ["S6", "Shareholder letters H1 2019–H2 2024 (12), incl. interim financial statements", "Adyen",
               "https://investors.adyen.com/financials", "7 Dec 2026", "Primary", "Downloaded; text in data/extracted"],
        "S12": ["S12", "Q3 2025 business update: net revenue €598.4m, volume €346.9bn", "Adyen",
                "https://investors.adyen.com/financials/q3-2025", "7 Dec 2026", "Primary", "Downloaded"],
    }
    for k, vals in rows.items():
        r = existing.get(k) or s.max_row + 1
        for j, v in enumerate(vals[: len(hdr)]):
            s.cell(row=r, column=j + 1, value=v)

    st = wb["Start here"]
    st["A3"] = "Status: Phase 1 done (History, Yield bridge, Costs filled from Adyen's letters). Forecast and valuation tabs still empty."


def main():
    wb = openpyxl.load_workbook(XLSX)
    R = build_history(wb)
    br = build_bridge(wb, R)
    build_costs(wb, R)
    update_links(wb, R, br)
    wb.save(XLSX)
    print("rows:", R)
    print("bridge:", br)


if __name__ == "__main__":
    main()
