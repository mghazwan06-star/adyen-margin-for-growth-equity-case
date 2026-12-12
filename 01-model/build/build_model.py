"""Build 01-model/adyen-model.xlsx from scratch.

    python3 01-model/build/build_model.py

One script, one workbook. Hard-coded numbers come from data/extracted/ (Adyen's letters, peer data, weekly
prices) and from the input list below; everything else is a plain Excel formula you can click into.

Three cells are solved rather than calculated, the way an analyst would with Goal Seek: the price-implied
volume growth and the break-even discount rate (Reverse DCF tab), and the stored value of each scenario
(Scenarios tab). They are solved by 01-model/check/dcf_check.py, an independent rebuild of the model in
plain Python, and pasted in as values. The Checks tab proves each one still holds.

Colours: blue = input, black = formula, yellow fill = our estimate (EST), green fill = key output.
"""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
XLSX = ROOT / "01-model" / "adyen-model.xlsx"
CELLS = HERE / "cells.json"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "01-model" / "check"))
import phase1_history as P1  # noqa: E402  (History, Yield bridge, Costs tabs: unchanged)
import build_charts  # noqa: E402  (Charts and Chart data tabs)

NAVY, GOLD, BLUE_T, TEAL, GREY, RED, GREEN = "1F2A44", "C9A227", "2F5597", "2E75B6", "8A8F99", "C00000", "2E7D32"
F_HEAD = PatternFill("solid", fgColor=NAVY)
F_SEC = PatternFill("solid", fgColor="E8ECF3")
F_EST = PatternFill("solid", fgColor="FFF2CC")
F_OUT = PatternFill("solid", fgColor="E2EFDA")
THIN = Side(style="thin", color="BFC5D2")
PCT, PCT2, M1, M0, X1 = "0.0%", "0.00%", '#,##0.0;(#,##0.0);"–"', '#,##0;(#,##0);"–"', '0.0"x"'
EUR0, EUR2, BPS = '"€"#,##0', '"€"#,##0.00', "0.00"

TABS = [  # name, tab colour, group, what it does
    ("Cover", NAVY, "Overview", "Rating, target, the six findings and this map"),
    ("Assumptions", GOLD, "Inputs", "Every forecast and valuation input in one place, with its source; the scenario switch"),
    ("History", BLUE_T, "Diagnosis", "Fifteen half-years of Adyen's reported figures and KPIs, H1 2019 to H1 2026"),
    ("Yield bridge", BLUE_T, "Diagnosis", "F2: why the take rate fell (segment mix vs inside segments)"),
    ("Costs", BLUE_T, "Diagnosis", "F4: cost per € bn processed and the FY2025 → FY2026E margin walk"),
    ("Pricing break-even", BLUE_T, "Diagnosis", "F3: the extra volume each basis point of price must bring"),
    ("Forecast", TEAL, "Valuation", "Volume × take rate → net revenue → EBITDA → free cash flow, FY2026E–FY2031E"),
    ("WACC", TEAL, "Valuation", "CAPM with Adyen's own beta, regressed in the sheet with SLOPE"),
    ("DCF", TEAL, "Valuation", "Discounted cash flow, terminal value, equity bridge, WACC × growth grid"),
    ("Reverse DCF", TEAL, "Valuation", "F1: the growth today's price implies, and the rating rule"),
    ("Scenarios", TEAL, "Valuation", "Bear, base and bull; probabilities; the target price"),
    ("Comps", TEAL, "Valuation", "Five listed payment peers; what their multiple implies for Adyen"),
    ("Charts", NAVY, "Exhibits", "Every chart in the report, as a native Excel chart; one per printed page"),
    ("Chart data", NAVY, "Exhibits", "The linked data block behind each chart, with its own checks"),
    ("February call", RED, "Results", "F6: FY2026 forecasts locked before 11 Feb 2027, scored after"),
    ("Checks", GREEN, "Control", "Integrity checks; all must read OK"),
    ("Sources", GREY, "Control", "Every source: document, link, date read, primary or secondary"),
]
C = {}  # name -> "Sheet!$B$5"; written to cells.json for the report


def name(key, sheet, ref):
    C[key] = f"{sheet}!{ref}"


def q(sheet):
    return f"'{sheet}'" if " " in sheet else sheet


def ref(key):
    sh, cell = C[key].split("!")
    col, row = re.match(r"([A-Z]+)(\d+)", cell).groups()
    return f"{q(sh)}!${col}${row}"


def put(ws, cell, value, fmt=None, bold=False, color=None, fill=None, italic=False, size=10, wrap=False, align=None):
    c = ws[cell]
    c.value = value
    is_formula = isinstance(value, str) and value.startswith("=")
    is_num = isinstance(value, (int, float, datetime)) and not isinstance(value, bool)
    col = color or ("0000FF" if is_num else "000000")
    c.font = Font(name="Arial", size=size, bold=bold, italic=italic, color=col)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if wrap or align:
        c.alignment = Alignment(wrap_text=wrap, horizontal=align, vertical="top" if wrap else None)
    return c


def title(ws, text, sub):
    put(ws, "A1", text, bold=True, size=16, color=NAVY)
    ws.row_dimensions[1].height = 24
    put(ws, "A2", sub, italic=True, size=9, color="565C69")


def header(ws, row, labels, col0=1):
    for j, lab in enumerate(labels):
        c = ws.cell(row, col0 + j, lab)
        c.font = Font(name="Arial", size=9, bold=True, color="FFFFFF")
        c.fill = F_HEAD
        c.alignment = Alignment(horizontal="left" if j == 0 else "center", wrap_text=True, vertical="center")


def section(ws, row, text, width=8):
    for j in range(1, width + 1):
        ws.cell(row, j).fill = F_SEC
    put(ws, f"A{row}", text, bold=True, color=NAVY)


def note(ws, cell, text):
    put(ws, cell, text, italic=True, size=9, color="565C69")


def widths(ws, spec):
    for col, w in spec.items():
        ws.column_dimensions[col].width = w


# ============================================================================================ Assumptions

# key, label, value, format, unit, source, note, estimate?
INPUTS = [
    ("sec", "Market data and balance sheet"),
    ("val_date", "Valuation date", datetime(2026, 12, 7), "d mmm yyyy", "", "S7", "Close of 7 Dec 2026", False),
    ("price", "Share price", 848.0, EUR2, "€", "S7", "Close 7 Dec 2026 (Google Finance)", False),
    ("shares", "Diluted shares", 31.686419, "0.000", "m", "S3", "31,566,677 outstanding at 30 Jun 2026 + 119,742 dilutive plan shares", False),
    ("bs_date", "Balance sheet date", datetime(2026, 6, 30), "d mmm yyyy", "", "S3", "Cash flows from 1 Jul 2026 are valued; cash is as at this date", False),
    ("own_cash", "Own cash, pro forma for acquisitions", 4600, M0, "€ m", "S3",
     "Adyen: €4.9bn excluding merchant funds, about €4.6bn after paying for Talon.One and Orb", False),
    ("leases", "Lease liabilities (treated as debt)", 409.363, M1, "€ m", "S3", "Current 71.1 + non-current 338.3 at 30 Jun 2026", False),
    ("sec", "Discount rate"),
    ("rf", "Risk-free rate", 0.0322, PCT2, "", "S9", "10-year German Bund, 7 Dec 2026", False),
    ("erp", "Equity risk premium", 0.042, PCT2, "", "S9", "Damodaran implied premium, 1 Oct 2026", False),
    ("tax", "Tax rate", 0.245, PCT, "", "S3", "H1 2026 effective rate 24.4% (statutory 25.8%, innovation box)", False),
    ("tg", "Terminal growth", 0.03, PCT, "", "EST", "About euro-area nominal GDP growth; below the risk-free rate", True),
    ("sec", "FY2026E (mostly reported or guided)"),
    ("q3_26", "Q3 2026 processed volume", 451.1, M1, "€ bn", "S1", "Q3 2026 business update", False),
    ("q3_25", "Q3 2025 processed volume", 346.9, M1, "€ bn", "S12", "Q3 2025 business update; Q4 2025 = H2 2025 − Q3 2025", False),
    ("q4_g", "Q4 2026 volume growth y/y", 0.28, PCT, "", "EST", "Between H1 (+24%) and Q3 (+30%)", True),
    ("nr_g26", "FY2026E net revenue growth", 0.215, PCT, "", "S1", "Guidance 21–23% at constant currency; lower half", False),
    ("m26", "EBITDA margin FY2026E", 0.50, PCT, "", "S1", "Adyen guidance, Q3 2026 update", False),
    ("capex26", "Capex % net revenue FY2026E", 0.07, PCT, "", "S1", "Adyen guidance", False),
    ("da26", "D&A % net revenue FY2026E", 0.059, PCT, "", "S3", "H1 2026 actual", False),
    ("sec", "Forecast drivers, FY2027E–FY2031E (the four scenario drivers come from the Scenarios tab)"),
    ("scen", "Scenario selected (1 = bear, 2 = base, 3 = bull)", 2, "0", "", "", "Change to 1 or 3 to run the bear or bull case through the whole model", False),
    ("g27", "Volume growth FY2027E", "=CHOOSE({scen},Scenarios!B6,Scenarios!C6,Scenarios!D6)", PCT, "", "EST", "From the Scenarios tab", True),
    ("fade", "Volume growth fade per year", 0.02, PCT, "", "EST", "Growth falls by this many points a year after FY2027E", True),
    ("dec", "Take-rate decline per year", "=CHOOSE({scen},Scenarios!B7,Scenarios!C7,Scenarios!D7)", PCT, "", "EST",
     "Base 3.3%: the take rate excluding the large customer fell 2.6% then 3.9% a year (F2)", True),
    ("m27", "EBITDA margin FY2027E", 0.50, PCT, "", "EST", "Held at the 2026 level until the 2027 objectives", True),
    ("m31", "EBITDA margin FY2031E", "=CHOOSE({scen},Scenarios!B8,Scenarios!C8,Scenarios!D8)", PCT, "", "EST",
     "Base 53% = FY2025 level (F4); straight line from FY2027E", True),
    ("capex_ss", "Capex % net revenue, FY2027E onward", "=CHOOSE({scen},Scenarios!B9,Scenarios!C9,Scenarios!D9)", PCT, "", "EST",
     "Base 5%: Adyen says capex returns to historical levels", True),
    ("da31", "D&A % net revenue FY2031E", 0.045, PCT, "", "EST", "Straight line from FY2026E; below capex in a growing business", True),
    ("nwc", "Working capital, % of the rise in net revenue", 0.02, PCT, "", "EST", "Merchant balances excluded; immaterial", True),
    ("sec", "Interest on merchants' money (F5)"),
    ("float_pct", "Merchant float, % of annual volume", "=(History!P45-History!P46)/(History!P7*2*1000)", PCT2, "", "S3",
     "Payables less receivables at 30 Jun 2026 ÷ annualised H1 volume", False),
    ("dy0", "Yield on cash, FY2026E", "=History!P66", PCT2, "", "S3", "H1 2026 finance income ÷ average cash, annualised", False),
    ("dyT", "Yield on cash, FY2031E", 0.02, PCT2, "", "EST", "Straight line from the H1 2026 level", True),
]


def build_assumptions(wb):
    ws = wb["Assumptions"]
    title(ws, "Assumptions", "Every hard-coded forecast and valuation input. Blue = input; black = link; yellow = our "
                             "estimate (EST). Change a blue cell and the whole model updates.")
    header(ws, 4, ["Input", "Value", "Unit", "Source", "Why this value"])
    r = 5
    for it in INPUTS:
        if it[0] == "sec":
            section(ws, r, it[1], 5)
            r += 1
            continue
        key, lab, val, fmt, unit, src, why, est = it
        name(key, "Assumptions", f"B{r}")
        put(ws, f"A{r}", lab)
        c = put(ws, f"B{r}", val, fmt=fmt, fill=F_EST if est else None)
        if isinstance(val, str):
            c.font = Font(name="Arial", size=10, color="000000")
        put(ws, f"C{r}", unit, size=9)
        put(ws, f"D{r}", src, size=9)
        note(ws, f"E{r}", why)
        r += 1
    sc = C["scen"].split("!")[1]  # e.g. B26: the scenario switch
    for row in ws.iter_rows(min_row=5, max_row=r, min_col=2, max_col=2):
        for c in row:
            if isinstance(c.value, str):
                c.value = c.value.replace("{scen}", sc)
    ws[sc].fill = F_OUT
    ws[sc].font = Font(name="Arial", size=11, bold=True, color="0000FF")
    widths(ws, {"A": 44, "B": 14, "C": 7, "D": 8, "E": 90})


# ============================================================================================ Pricing break-even (F3)

def build_breakeven(wb):
    ws = wb["Pricing break-even"]
    title(ws, "Does volume tiering pay? (F3)", "If the take rate falls by Δ from t, revenue is unchanged only if volume "
                                                "rises by Δ ÷ (t − Δ). Compare that hurdle with how fast existing merchants grow.")
    header(ws, 4, ["", "Value", "How it is calculated"])
    rows = [
        ("sec", "1. How fast do existing merchants grow?"),
        ("be_share", "Share of H1 2026 growth from customers onboarded in 2024 or earlier", 0.667, PCT, "Adyen: 'roughly two thirds' (S3)", False),
        ("be_base", "Their share of H1 2025 volume", 0.95, PCT, "EST: long-standing merchants are almost all of the base", True),
        ("be_v25", "Processed volume H1 2025 (€ bn)", "=History!N7", M1, "History tab", False),
        ("be_v26", "Processed volume H1 2026 (€ bn)", "=History!P7", M1, "History tab", False),
        ("be_ev0", "Existing merchants' volume H1 2025 (€ bn)", "={be_base}*{be_v25}", M1, "share × volume", False),
        ("be_dv", "Their extra volume (€ bn)", "={be_share}*({be_v26}-{be_v25})", M1, "two thirds of the increase", False),
        ("be_g", "Existing-merchant volume growth", "={be_dv}/{be_ev0}", PCT, "the benchmark for F3", False),
        ("sec", "2. The hurdle"),
        ("be_t", "Take rate H1 2025 (bps)", "=History!N51", BPS, "History tab", False),
        ("be_1bp", "Extra volume needed to repay 1 bp of price", "=1/({be_t}-1)", PCT, "Δ ÷ (t − Δ) with Δ = 1 bp", False),
        ("be_x", "Growth ÷ hurdle (x)", "={be_g}/{be_1bp}", X1, "above 1 = the tiers pay", False),
        ("be_rule", "F3 verdict (rule set before the data)", '=IF({be_g}>{be_1bp},"Paying: keep the tiers","Not paying: tighten")', None, "growth above hurdle → keep", False),
        ("be_floor", "Take-rate floor (bps)", "=1+1/{be_g}", "0.0", "below this, 1 bp more needs more volume than merchants add", False),
        ("sec", "3. What the tiers cost"),
        ("be_give", "Take-rate give-up inside segments, H1 2025 → H1 2026 (bps)", "=-'Yield bridge'!D30", BPS, "F2 bridge", False),
        ("be_cost", "Revenue given up per year (€ m)", "={be_give}*({be_ev0}+{be_dv})*0.1*2", M1, "bps × € bn × 0.1 = € m, for a half; × 2", False),
        ("be_pct", "  as % of FY2026E net revenue", "={be_cost}/Forecast!C9", PCT, "", False),
        ("be_01", "Value of 0.1 bp less give-up (€ m a year)", "={be_cost}/{be_give}*0.1", M1, "", False),
    ]
    _rows(ws, "Pricing break-even", rows, 5)
    widths(ws, {"A": 62, "B": 14, "C": 60})


def _rows(ws, sheet, rows, r):
    for it in rows:
        if it[0] == "sec":
            section(ws, r, it[1], 3)
            r += 1
            continue
        key, lab, val, fmt, why, est = it
        name(key, sheet, f"B{r}")
        put(ws, f"A{r}", lab)
        if isinstance(val, str):
            val = re.sub(r"\{(\w+)\}", lambda m: C[m.group(1)].split("!")[1] if C[m.group(1)].startswith(sheet + "!")
                         else ref(m.group(1)), val)
        c = put(ws, f"B{r}", val, fmt=fmt, fill=F_EST if est else None)
        if key in ("be_g", "be_rule", "be_x"):
            c.fill, c.font = F_OUT, Font(name="Arial", size=10, bold=True)
        note(ws, f"C{r}", why)
        r += 1
    return r


# ============================================================================================ Forecast

YRS = ["FY2025A", "FY2026E", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"]
FC = "BCDEFGH"


def build_forecast(wb):
    ws = wb["Forecast"]
    title(ws, "Forecast", "Processed volume × take rate = net revenue; × margin = EBITDA; then tax, reinvestment and "
                          "free cash flow. FY2025A is reported; each later year is a formula of the year before.")
    header(ws, 4, ["€ m unless stated"] + YRS + ["How"])
    A = ref
    L = {}

    def line(r, key, label, cells, fmt, how="", bold=False, out=False):
        L[key] = r
        name("fc_" + key, "Forecast", f"C{r}")
        put(ws, f"A{r}", label, bold=bold)
        for col, f in zip(FC, cells):
            if f is None:
                continue
            c = put(ws, f"{col}{r}", f, fmt=fmt, bold=bold, fill=F_OUT if out else None)
            if isinstance(f, str):
                c.font = Font(name="Arial", size=10, bold=bold, color="000000")
        note(ws, f"I{r}", how)

    def prev(col):
        return FC[FC.index(col) - 1]

    line(5, "vol", "Processed volume (€ bn)",
         ["=History!N7+History!O7", f"=History!P7+{A('q3_26')}+(History!O7-{A('q3_25')})*(1+{A('q4_g')})"] +
         [f"={prev(c)}5*(1+{c}6)" for c in FC[2:]], M1, "FY26: H1 actual + Q3 actual + Q4 2025 × (1 + Q4 growth)", bold=True)
    line(6, "vg", "  growth", ["=B5/(History!L7+History!M7)-1", "=C5/B5-1", f"={A('g27')}"] +
         [f"={prev(c)}6-{A('fade')}" for c in FC[3:]], PCT, "FY27 scenario driver, then minus the fade each year")
    line(7, "tr", "Take rate (bps)", ["=B9/B5*10", "=C9/C5*10"] + [f"={prev(c)}7*(1-{A('dec')})" for c in FC[2:]], BPS,
         "Net revenue ÷ volume; falls by the decline each year")
    line(8, "trc", "  change", [None] + [f"={c}7/{prev(c)}7-1" for c in FC[1:]], PCT)
    line(9, "nr", "Net revenue", ["=History!N18+History!O18", f"=B9*(1+{A('nr_g26')})"] +
         [f"={c}5*{c}7/10" for c in FC[2:]], M0, "Volume (€ bn) × take rate (bps) ÷ 10 = € m", bold=True)
    line(10, "nrg", "  growth", ["=B9/(History!L18+History!M18)-1"] + [f"={c}9/{prev(c)}9-1" for c in FC[1:]], PCT)
    line(11, "m", "EBITDA margin", ["=B12/B9", f"={A('m26')}", f"={A('m27')}"] +
         [f"={prev(c)}11+({A('m31')}-$D$11)/4" for c in FC[3:]], PCT, "Guided 50% in FY26; straight line from FY27 to FY31")
    line(12, "ebitda", "EBITDA", ["=History!N30+History!O30"] + [f"={c}9*{c}11" for c in FC[1:]], M0, bold=True)
    line(13, "dap", "D&A % net revenue", ["=B14/B9", f"={A('da26')}"] + [f"={prev(c)}13+({A('da31')}-$C$13)/5" for c in FC[2:]], PCT)
    line(14, "da", "Depreciation and amortisation", ["=History!N31+History!O31"] + [f"={c}9*{c}13" for c in FC[1:]], M0)
    line(15, "ebit", "EBIT", [f"={c}12-{c}14" for c in FC], M0, bold=True)
    line(16, "tx", "Tax on EBIT", [None] + [f"={c}15*{A('tax')}" for c in FC[1:]], M0, "EBIT × tax rate")
    line(17, "nopat", "NOPAT (operating profit after tax)", [None] + [f"={c}15-{c}16" for c in FC[1:]], M0, bold=True)
    line(18, "cxp", "Capex % net revenue", ["=B19/B9", f"={A('capex26')}"] + [f"={A('capex_ss')}" for _ in FC[2:]], PCT)
    line(19, "capex", "Capex", ["=History!N40+History!O40"] + [f"={c}9*{c}18" for c in FC[1:]], M0)
    line(20, "dnwc", "Increase in working capital", [None] + [f"={A('nwc')}*({c}9-{prev(c)}9)" for c in FC[1:]], M0,
         "% of the rise in net revenue")
    line(21, "fcff", "Free cash flow to the firm (FCFF)", [None] + [f"={c}17+{c}14-{c}19-{c}20" for c in FC[1:]], M0,
         "NOPAT + D&A − capex − working capital", bold=True, out=True)
    section(ws, 23, "Interest on merchants' money (F5): earned on the float, so it grows with volume", 9)
    line(24, "flt", "Merchant float (€ bn)", [None] + [f"={c}5*{A('float_pct')}" for c in FC[1:]], M1, "Volume × float %")
    line(25, "dy", "Yield on the float", [None, f"={A('dy0')}"] + [f"={prev(c)}25+({A('dyT')}-$C$25)/5" for c in FC[2:]], PCT2)
    line(26, "fi", "Interest on the float, pre-tax", [None] + [f"={c}24*1000*{c}25" for c in FC[1:]], M0, "€ bn × 1,000 × yield")
    line(27, "fia", "Interest on the float, after tax", [None] + [f"={c}26*(1-{A('tax')})" for c in FC[1:]], M0, bold=True)
    line(28, "cf", "Cash flow valued (FCFF + float interest)", [None] + [f"={c}21+{c}27" for c in FC[1:]], M0,
         "What the DCF discounts", bold=True, out=True)
    widths(ws, {"A": 40, **{c: 11 for c in FC}, "I": 52})
    ws.freeze_panes = "B5"
    return L


# ============================================================================================ WACC

def build_wacc(wb):
    ws = wb["WACC"]
    title(ws, "Discount rate (WACC)", "Adyen has no financial debt, so the WACC is the cost of equity: risk-free rate + "
                                      "beta × equity risk premium. Beta is regressed here, on five years of weekly returns.")
    header(ws, 4, ["Component", "Value", "How"])
    rows = list(csv.DictReader(open(ROOT / "data" / "extracted" / "beta-prices-weekly.csv")))
    n = len(rows)
    first, last = 7, 6 + n
    items = [
        ("w_rf", "Risk-free rate", f"={ref('rf')}", PCT2, "Assumptions"),
        ("w_erp", "Equity risk premium", f"={ref('erp')}", PCT2, "Assumptions"),
        ("w_raw", "Beta, raw (5 years, weekly)", f"=SLOPE(H{first + 1}:H{last},I{first + 1}:I{last})", "0.00",
         "SLOPE of Adyen's weekly returns on the Euro Stoxx 50's, columns H and I"),
        ("w_r2", "  R² of the regression", f"=RSQ(H{first + 1}:H{last},I{first + 1}:I{last})", "0.00", "share of Adyen's moves the market explains"),
        ("w_beta", "Beta used (Blume-adjusted)", "=0.67*{w_raw}+0.33", "0.00", "pulls a raw beta one third of the way to 1"),
        ("w_ke", "Cost of equity", "={w_rf}+{w_beta}*{w_erp}", PCT2, "CAPM"),
        ("w_we", "Weight of equity", 1.0, PCT, "no financial debt; leases are deducted in the equity bridge"),
        ("w_wacc", "WACC", "={w_ke}*{w_we}", PCT2, "used in the DCF"),
        ("w_spread", "WACC − terminal growth", f"={{w_wacc}}-{ref('tg')}", PCT2, "must be positive"),
    ]
    r = 5
    for key, lab, f, fmt, how in items:
        name(key, "WACC", f"B{r}")
        if isinstance(f, str):
            f = re.sub(r"\{(\w+)\}", lambda m: C[m.group(1)].split("!")[1], f)
        c = put(ws, f"A{r}", lab)
        c = put(ws, f"B{r}", f, fmt=fmt, bold=key in ("w_wacc", "w_beta"), fill=F_OUT if key == "w_wacc" else None)
        if isinstance(f, str):
            c.font = Font(name="Arial", size=10, bold=key in ("w_wacc", "w_beta"), color="000000")
        note(ws, f"C{r}", how)
        r += 1
    note(ws, f"A{r + 1}", "Source: weekly closes from Yahoo Finance (S9b, secondary). Returns are log returns: LN(this week ÷ last week).")
    header(ws, first - 1, ["Week", "Adyen (€)", "Euro Stoxx 50", "Adyen return", "Stoxx return"], col0=5)
    for i, row_ in enumerate(rows):
        rr = first + i
        put(ws, f"E{rr}", row_["week"], size=9, color="000000")
        put(ws, f"F{rr}", float(row_["adyen"]), fmt="#,##0.0", size=9)
        put(ws, f"G{rr}", float(row_["stoxx50"]), fmt="#,##0.0", size=9)
        if i:
            put(ws, f"H{rr}", f"=LN(F{rr}/F{rr - 1})", fmt=PCT, size=9)
            put(ws, f"I{rr}", f"=LN(G{rr}/G{rr - 1})", fmt=PCT, size=9)
    widths(ws, {"A": 32, "B": 11, "C": 58, "D": 3, "E": 11, "F": 10, "G": 12, "H": 12, "I": 12})


# ============================================================================================ DCF

DC = "CDEFGH"  # H2 2026E, FY2027E..FY2031E


def build_dcf(wb):
    ws = wb["DCF"]
    title(ws, "Discounted cash flow", "Cash flows from 1 July 2026 discounted at the WACC to 30 June 2026 (mid-year), plus a "
                                      "terminal value; then own cash, leases and a roll-forward to the valuation date.")
    header(ws, 4, ["€ m", "", "H2 2026E", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"])
    W = ref("w_wacc")

    lines = [
        (5, "EBITDA", lambda c: f"=Forecast!C12-History!P30" if c == "C" else f"=Forecast!{c}12", "H2 2026 = FY2026E − H1 2026 actual"),
        (6, "− Depreciation and amortisation", lambda c: f"=Forecast!C14-History!P31" if c == "C" else f"=Forecast!{c}14", ""),
        (7, "EBIT", lambda c: f"={c}5-{c}6", ""),
        (8, "− Tax on EBIT", lambda c: f"={c}7*{ref('tax')}", ""),
        (9, "NOPAT", lambda c: f"={c}7-{c}8", ""),
        (10, "+ Depreciation and amortisation", lambda c: f"={c}6", ""),
        (11, "− Capex", lambda c: f"=Forecast!C19-History!P40" if c == "C" else f"=Forecast!{c}19", ""),
        (12, "− Increase in working capital", lambda c: "=Forecast!C20*0.5" if c == "C" else f"=Forecast!{c}20", "H2 = half the year"),
        (13, "Free cash flow to the firm", lambda c: f"={c}9+{c}10-{c}11-{c}12", ""),
        (14, "+ Interest on the float, after tax", lambda c: "=Forecast!C27*0.5" if c == "C" else f"=Forecast!{c}27", "F5"),
        (15, "Cash flow valued", lambda c: f"={c}13+{c}14", ""),
        (16, "Years from 30 Jun 2026 (mid-year)", lambda c: {"C": 0.25, "D": 1, "E": 2, "F": 3, "G": 4, "H": 5}[c], "middle of each period"),
        (17, "Discount factor", lambda c: f"=1/(1+{W})^{c}16", "1 ÷ (1 + WACC)^years"),
        (18, "Present value", lambda c: f"={c}15*{c}17", ""),
    ]
    for r, lab, f, how in lines:
        bold = r in (7, 9, 13, 15, 18)
        put(ws, f"A{r}", lab, bold=bold)
        for c in DC:
            v = f(c)
            cell = put(ws, f"{c}{r}", v, fmt="0.00" if r == 16 else ("0.000" if r == 17 else M0), bold=bold)
            if isinstance(v, str):
                cell.font = Font(name="Arial", size=10, bold=bold, color="000000")
        note(ws, f"I{r}", how)
    name("dcf_cf", "DCF", "C15")
    section(ws, 20, "From cash flows to value per share", 9)
    days = f"({ref('val_date')}-{ref('bs_date')})"
    items = [
        ("d_pv", "Present value of cash flows, H2 2026–FY2031", "=SUM(C18:H18)", M0),
        ("d_tv", "Terminal value at end FY2031", f"=H15*(1+{ref('tg')})/({W}-{ref('tg')})", M0),
        ("d_tvdf", "Discount factor for the terminal value (5.5 years)", f"=1/(1+{W})^5.5", "0.000"),
        ("d_pvtv", "Present value of the terminal value", "={d_tv}*{d_tvdf}", M0),
        ("d_ev", "Enterprise value at 30 Jun 2026", "={d_pv}+{d_pvtv}", M0),
        ("d_tvpct", "  terminal value, % of enterprise value", "={d_pvtv}/{d_ev}", PCT),
        ("d_tvx", "  terminal value ÷ FY2031E EBITDA (x)", "={d_tv}/H5", X1),
        ("d_float", "  interest on the float, % of present value", "=SUMPRODUCT(C14:H14,C17:H17)/{d_pv}", PCT),
        ("d_cash", "+ Own cash, pro forma", f"={ref('own_cash')}", M0),
        ("d_lease", "− Lease liabilities", f"={ref('leases')}", M0),
        ("d_eq0", "Equity value at 30 Jun 2026", "={d_ev}+{d_cash}-{d_lease}", M0),
        ("d_roll", "Roll forward to the valuation date (× (1 + WACC)^(days ÷ 365))", f"=(1+{W})^({days}/365)", "0.0000"),
        ("d_eq", "Equity value at the valuation date", "={d_eq0}*{d_roll}", M0),
        ("d_sh", "÷ Diluted shares (m)", f"={ref('shares')}", "0.00"),
        ("vps", "Value per share", "={d_eq}/{d_sh}", EUR0),
        ("d_px", "Share price", f"={ref('price')}", EUR2),
        ("d_up", "Upside", "={vps}/{d_px}-1", "+0.0%;-0.0%"),
    ]
    r = 21
    for key, lab, f, fmt in items:
        name(key, "DCF", f"B{r}")
        f = re.sub(r"\{(\w+)\}", lambda m: C[m.group(1)].split("!")[1], f)
        put(ws, f"A{r}", lab, bold=key in ("d_ev", "d_eq0", "vps"))
        put(ws, f"B{r}", f, fmt=fmt, bold=key in ("d_ev", "d_eq0", "vps"), fill=F_OUT if key == "vps" else None,
            color="000000")
        r += 1
    # WACC x terminal growth grid: every cell is the whole valuation above, re-run in one formula
    g0 = r + 2
    section(ws, g0, "Value per share (€): WACC (down) × terminal growth (across). Each cell re-discounts the same cash flows.", 9)
    put(ws, f"A{g0 + 1}", "WACC ↓  ·  terminal growth →", italic=True, size=9, color="565C69")
    gs = [-0.01, -0.005, 0, 0.005, 0.01]
    for j, dg in enumerate(gs):
        col = get_column_letter(3 + j)
        put(ws, f"{col}{g0 + 1}", f"={ref('tg')}+({dg})", fmt=PCT, bold=True, color="000000")
    for i, dw in enumerate(gs):
        rr = g0 + 2 + i
        put(ws, f"B{rr}", f"={W}+({dw})", fmt=PCT2, bold=True, color="000000")
        for j in range(5):
            col = get_column_letter(3 + j)
            w, g = f"$B{rr}", f"{col}${g0 + 1}"
            f = (f"=(SUMPRODUCT($C$15:$H$15,1/(1+{w})^$C$16:$H$16)+$H$15*(1+{g})/({w}-{g})/(1+{w})^5.5"
                 f"+{ref('own_cash')}-{ref('leases')})*(1+{w})^({days}/365)/{ref('shares')}")
            put(ws, f"{col}{rr}", f, fmt=EUR0, color="000000", fill=F_OUT if (i == 2 and j == 2) else None)
    name("grid", "DCF", f"C{g0 + 2}")
    note(ws, f"A{g0 + 8}", "The centre cell equals the value per share above. Cash flows do not depend on the WACC or "
                           "terminal growth, so the grid is exact without re-running the forecast.")
    widths(ws, {"A": 50, "B": 12, **{c: 11 for c in DC}, "I": 34})


# ============================================================================================ Reverse DCF (F1)

def build_reverse(wb):
    ws = wb["Reverse DCF"]
    title(ws, "Reverse DCF: what growth does today's price imply? (F1)",
          "The same DCF run backwards. Everything is held at the base case except FY2027E volume growth (the fade stays "
          "at 2 points a year). Goal Seek finds the growth at which value per share equals the share price.")
    put(ws, "A4", "Price-implied volume growth FY2027E")
    name("rv_g", "Reverse DCF", "B4")
    put(ws, "B4", 0.12, fmt=PCT2, fill=F_EST)
    note(ws, "C4", "Solved: Data → What-If Analysis → Goal Seek: set B26 to 0 by changing B4 (pasted value)")
    header(ws, 6, ["€ m", "", "FY2026E", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"])
    cols = "CDEFGH"

    def pv(c):
        return "CDEFGH"[cols.index(c) - 1]

    A = ref
    L = [
        (7, "Volume growth", lambda c: "=Forecast!C6" if c == "C" else ("=$B$4" if c == "D" else f"={pv(c)}7-{A('fade')}"), PCT),
        (8, "Processed volume (€ bn)", lambda c: "=Forecast!C5" if c == "C" else f"={pv(c)}8*(1+{c}7)", M1),
        (9, "Take rate (bps), as base case", lambda c: f"=Forecast!{c}7", BPS),
        (10, "Net revenue", lambda c: "=Forecast!C9" if c == "C" else f"={c}8*{c}9/10", M0),
        (11, "EBITDA (base-case margin)", lambda c: f"={c}10*Forecast!{c}11", M0),
        (12, "D&A (base-case % of net revenue)", lambda c: f"={c}10*Forecast!{c}13", M0),
        (13, "Tax on EBIT", lambda c: f"=({c}11-{c}12)*{A('tax')}", M0),
        (14, "Capex (base-case % of net revenue)", lambda c: f"={c}10*Forecast!{c}18", M0),
        (15, "Increase in working capital", lambda c: "" if c == "C" else f"={A('nwc')}*({c}10-{pv(c)}10)", M0),
        (16, "Interest on the float, after tax", lambda c: f"={c}8*{A('float_pct')}*1000*Forecast!{c}25*(1-{A('tax')})", M0),
        (17, "Cash flow valued", lambda c: "=DCF!C15" if c == "C" else f"={c}11-{c}13-{c}14-{c}15+{c}16", M0),
        (18, "Present value (DCF discount factors)", lambda c: f"={c}17*DCF!{c}17", M0),
    ]
    for r, lab, f, fmt in L:
        put(ws, f"A{r}", lab, bold=r in (8, 17))
        for c in cols:
            v = f(c)
            if v == "":
                continue
            put(ws, f"{c}{r}", v, fmt=fmt, color="000000", bold=r in (8, 17))
    note(ws, "I17", "FY2026E column = the H2 2026 cash flow on the DCF tab (FY2026 is not affected)")
    W = ref("w_wacc")
    days = f"({ref('val_date')}-{ref('bs_date')})"
    items = [
        ("rv_pv", "Present value of cash flows", "=SUM(C18:H18)", M0),
        ("rv_tv", "Present value of the terminal value", f"=H17*(1+{ref('tg')})/({W}-{ref('tg')})/(1+{W})^5.5", M0),
        ("rv_vps", "Value per share at the implied growth",
         f"=({{rv_pv}}+{{rv_tv}}+{ref('own_cash')}-{ref('leases')})*(1+{W})^({days}/365)/{ref('shares')}", EUR2),
        ("rv_px", "Share price", f"={ref('price')}", EUR2),
        ("rv_diff", "Difference (Goal Seek sets this to 0)", "={rv_vps}-{rv_px}", EUR2),
        ("sec", "The F1 result"),
        ("rv_cagr", "Volume CAGR FY2026–31 the price implies", "=(H8/C8)^(1/5)-1", PCT),
        ("rv_base", "Volume CAGR FY2026–31, our base case", "=(Forecast!H5/Forecast!C5)^(1/5)-1", PCT),
        ("rv_gap", "Gap (implied − base)", "={rv_cagr}-{rv_base}", "+0.0%;-0.0%"),
        ("rv_nr", "Net revenue CAGR FY2026–31 the price implies", "=(H10/C10)^(1/5)-1", PCT),
        ("rating", "F1 rating (rule set before the data)", '=IF({rv_gap}<=-0.05,"Buy",IF({rv_gap}>=0.05,"Sell","Hold"))', None),
        ("rv_hold", "Hold boundary: implied CAGR within 5 points of", "={rv_base}-0.05", PCT),
        ("sec", "How much discount rate would the base case bear?"),
        ("rv_w", "WACC at which our base case is worth the share price", 0.1, PCT2),
        ("rv_wv", "Base-case value per share at that WACC",
         f"=(SUMPRODUCT(DCF!$C$15:$H$15,1/(1+{{rv_w}})^DCF!$C$16:$H$16)+DCF!$H$15*(1+{ref('tg')})/({{rv_w}}-{ref('tg')})"
         f"/(1+{{rv_w}})^5.5+{ref('own_cash')}-{ref('leases')})*(1+{{rv_w}})^({days}/365)/{ref('shares')}", EUR2),
        ("rv_wd", "Difference (Goal Seek sets this to 0)", "={rv_wv}-{rv_px}", EUR2),
        ("rv_head", "Headroom over our WACC", f"={{rv_w}}-{W}", "+0.0%;-0.0%"),
    ]
    r = 21
    for it in items:
        if it[0] == "sec":
            r += 1
            section(ws, r, it[1], 8)
            r += 1
            continue
        key, lab, f, fmt = it
        name(key, "Reverse DCF", f"B{r}")
        if isinstance(f, str):
            f = re.sub(r"\{(\w+)\}", lambda m: C[m.group(1)].split("!")[1], f)
        put(ws, f"A{r}", lab, bold=key in ("rv_cagr", "rating", "rv_w"))
        c = put(ws, f"B{r}", f, fmt=fmt, bold=key in ("rv_cagr", "rating", "rv_w"),
                fill=F_EST if key == "rv_w" else (F_OUT if key in ("rv_cagr", "rating") else None))
        if isinstance(f, str):
            c.font = Font(name="Arial", size=10, bold=key in ("rv_cagr", "rating"), color="000000")
        r += 1
    note(ws, f"C{C['rv_w'].split('B')[1]}",
         f"Solved: Goal Seek on B{C['rv_wd'].split('!B')[1]} by changing this cell (pasted value)")
    note(ws, f"C{C['rv_diff'].split('!B')[1]}", "Checks tab: must be within €0.01")
    note(ws, f"C{C['rating'].split('!B')[1]}", "≥5 points below base → Buy; within ±5 → Hold; ≥5 above → Sell")
    # fix the Goal Seek instruction now that row numbers are known
    ws["C4"].value = (f"Solved: Data → What-If Analysis → Goal Seek: set B{C['rv_diff'].split('!B')[1]} to 0 by changing B4 "
                      "(pasted value)")
    widths(ws, {"A": 46, "B": 13, **{c: 11 for c in cols}, "I": 30})


# ============================================================================================ Scenarios

SCEN = [  # driver, bear, base, bull, format
    ("Volume growth FY2027E", 0.167, 0.22, 0.25, PCT),
    ("Take-rate decline per year", 0.05, 0.033, 0.015, PCT),
    ("EBITDA margin FY2031E", 0.48, 0.53, 0.57, PCT),
    ("Capex % net revenue, FY2027E onward", 0.07, 0.05, 0.05, PCT),
]
STORY = [
    ("Bear: tiering race to the bottom", "Growth only from existing merchants (F3: 16.7%); the take rate falls faster; "
     "recurring costs keep pace with revenue (F4), so the margin drifts to 48%; capex stays at the 2026 level."),
    ("Base: growth with a pricing bill", "Growth fades from today's pace; the take rate keeps falling at the observed 3.3% "
     "a year (F2); the margin recovers only to FY2025's 53%."),
    ("Bull: platform compounding", "Q3's acceleration holds; tiering slows as Talon.One and Orb lift pricing; operating "
     "leverage restores the withdrawn 'above 55%' objective."),
]


def build_scenarios(wb):
    ws = wb["Scenarios"]
    title(ws, "Scenarios and the target price", "Three stories move the four drivers together. Switch the scenario cell on "
                                                "Assumptions to run each one through the whole model.")
    header(ws, 5, ["Driver", "Bear", "Base", "Bull", "Why"])
    for i, (lab, b, m, u, fmt) in enumerate(SCEN):
        r = 6 + i
        put(ws, f"A{r}", lab)
        for col, v in zip("BCD", (b, m, u)):
            put(ws, f"{col}{r}", v, fmt=fmt, fill=F_EST)
    note(ws, "E6", "Q3 2026 +30%, H1 +24%; bear = existing-merchant growth only (F3)")
    note(ws, "E7", "Observed 2.6% and 3.9% a year excluding the large customer (F2)")
    note(ws, "E8", "53% = FY2025; 48% = costs keep outgrowing revenue (F4); 57% ≈ old objective")
    note(ws, "E9", "7% = the 2026 level persists")
    put(ws, "A10", "Volume CAGR FY2026–31")
    for col in "BCD":
        g = f"{col}6"
        fd = ref("fade")
        put(ws, f"{col}10", f"=((1+{g})*(1+{g}-{fd})*(1+{g}-2*{fd})*(1+{g}-3*{fd})*(1+{g}-4*{fd}))^(1/5)-1", fmt=PCT, color="000000")
        put(ws, f"{col}11", f"=Forecast!$C$7*(1-{col}7)^5", fmt="0.0", color="000000")
    put(ws, "A11", "Take rate FY2031E (bps)")
    section(ws, 13, "Value and the target", 5)
    put(ws, "A14", "Value per share (€)")
    put(ws, "A15", "Probability (our judgement)")
    put(ws, "A16", "Contribution (€)")
    name("sc_vals", "Scenarios", "B14")
    for col, pr in zip("BCD", (0.3, 0.5, 0.2)):
        put(ws, f"{col}14", 1000.0, fmt=EUR0, fill=F_EST, bold=True)
        put(ws, f"{col}15", pr, fmt="0%", fill=F_EST)
        put(ws, f"{col}16", f"={col}14*{col}15", fmt=EUR0, color="000000")
    note(ws, "E14", "Pasted values: each scenario run through the DCF with the switch on Assumptions (Checks tab confirms)")
    note(ws, "E15", "Bear above bull: the take-rate (F2) and margin (F4) evidence leans down")
    items = [("target", "Target price (probability-weighted)", "=SUM(B16:D16)", EUR0),
             ("sc_up", "Upside to the share price", f"={{target}}/{ref('price')}-1", "+0.0%;-0.0%"),
             ("sc_psum", "Probabilities sum to", "=SUM(B15:D15)", "0%"),
             ("sc_live", "Live value of the selected scenario (DCF tab)", f"={ref('vps')}", EUR2),
             ("sc_store", "Stored value of the selected scenario", f"=INDEX(B14:D14,{ref('scen')})", EUR2),
             ("sc_be", "Bear probability at which the weighted value equals the price",
              f"=((5*C14+2*D14)/7-{ref('price')})/((5*C14+2*D14)/7-B14)", "0%")]
    r = 18
    for key, lab, f, fmt in items:
        name(key, "Scenarios", f"B{r}")
        f = re.sub(r"\{(\w+)\}", lambda m: C[m.group(1)].split("!")[1], f)
        put(ws, f"A{r}", lab, bold=key == "target")
        put(ws, f"B{r}", f, fmt=fmt, bold=key == "target", fill=F_OUT if key == "target" else None, color="000000")
        r += 1
    note(ws, f"C{C['sc_be'].split('!B')[1]}", "base and bull keep their 5 : 2 ratio")
    section(ws, r + 1, "The three stories", 5)
    for i, (h, t) in enumerate(STORY):
        put(ws, f"A{r + 2 + i}", h, bold=True)
        put(ws, f"B{r + 2 + i}", t, wrap=True, size=9, color="000000")
        ws.merge_cells(f"B{r + 2 + i}:E{r + 2 + i}")
        ws.row_dimensions[r + 2 + i].height = 30
    widths(ws, {"A": 46, "B": 12, "C": 12, "D": 12, "E": 70})


# ============================================================================================ Comps

def build_comps(wb):
    ws = wb["Comps"]
    title(ws, "Comparable companies", "Listed payment peers on last-twelve-month figures (secondary data). A cross-check, "
                                      "not the valuation: none has Adyen's growth or net cash.")
    header(ws, 4, ["Company", "Ticker", "Ccy", "Market cap (bn)", "EV (bn)", "LTM revenue (bn)", "LTM EBITDA (bn)",
                   "EV / revenue", "EV / EBITDA", "Forward P/E", "Revenue growth (cons.)", "Why only a partial match"])
    rows_ = list(csv.DictReader(open(ROOT / "data" / "extracted" / "comps-2026-12-07.csv")))
    peers = [x for x in rows_ if x["ticker"] != "ADYEN"]          # the five peers; Adyen is never in its own median
    agg = next(x for x in rows_ if x["ticker"] == "ADYEN")          # the aggregator's view of Adyen, shown as a memo
    r = 5
    for pr in peers:
        put(ws, f"A{r}", pr["company"])
        put(ws, f"B{r}", pr["ticker"], size=9)
        put(ws, f"C{r}", pr["currency"], size=9)
        for col, k in zip("DEFG", ("market_cap_bn", "ev_reported_bn", "ltm_revenue_bn", "ltm_ebitda_bn")):
            put(ws, f"{col}{r}", float(pr[k]), fmt="#,##0.0" if k != "ltm_ebitda_bn" else "#,##0.00")
        put(ws, f"H{r}", f"=E{r}/F{r}", fmt=X1, color="000000")
        put(ws, f"I{r}", f"=E{r}/G{r}", fmt=X1, color="000000")
        put(ws, f"J{r}", float(pr["forward_pe"]), fmt=X1)
        put(ws, f"K{r}", float(pr["revenue_growth_3y_consensus"]), fmt="+0.0%;-0.0%")
        note(ws, f"L{r}", pr["comparability_note"])
        r += 1
    last = r - 1
    put(ws, f"A{r}", "Peer median", bold=True)
    for col in "HIJK":
        put(ws, f"{col}{r}", f"=MEDIAN({col}5:{col}{last})", fmt=X1 if col != "K" else "+0.0%;-0.0%", bold=True, color="000000")
    name("cp_med", "Comps", f"I{r}")
    r += 1
    put(ws, f"A{r}", "Adyen (own-cash EV)", bold=True)
    put(ws, f"B{r}", "ADYEN", size=9)
    put(ws, f"C{r}", "EUR", size=9)
    put(ws, f"D{r}", f"={ref('price')}*{ref('shares')}/1000", fmt="#,##0.0", color="000000")
    put(ws, f"E{r}", f"=D{r}-{ref('own_cash')}/1000+{ref('leases')}/1000", fmt="#,##0.0", color="000000")
    put(ws, f"F{r}", "=(History!O18+History!P18)/1000", fmt="#,##0.0", color="000000")
    put(ws, f"G{r}", "=(History!O30+History!P30)/1000", fmt="#,##0.00", color="000000")
    put(ws, f"H{r}", f"=E{r}/F{r}", fmt=X1, color="000000")
    put(ws, f"I{r}", f"=E{r}/G{r}", fmt=X1, color="000000", bold=True)
    put(ws, f"K{r}", 0.21, fmt="+0.0%;-0.0%")
    note(ws, f"L{r}", "Consensus revenue growth 21% (S11, secondary). EV counts only Adyen's own cash")
    for c_ in "ABCDEFGHIJK":
        ws[f"{c_}{r}"].fill = F_OUT
    name("cp_ady", "Comps", f"I{r}")
    name("cp_mcap", "Comps", f"D{r}")
    name("cp_ev", "Comps", f"E{r}")
    name("cp_ltm", "Comps", f"G{r}")
    r += 1
    put(ws, f"A{r}", "Memo: Adyen, aggregator EV", italic=True)
    put(ws, f"E{r}", float(agg["ev_reported_bn"]), fmt="#,##0.0")
    put(ws, f"G{r}", float(agg["ltm_ebitda_bn"]), fmt="#,##0.00")
    put(ws, f"I{r}", f"=E{r}/G{r}", fmt=X1, color="000000")
    note(ws, f"L{r}", "The aggregator nets all €12.4bn of cash, including merchants' money, so its EV is about €8bn too low")
    name("cp_agg", "Comps", f"I{r}")
    r += 2
    section(ws, r, "What the peer multiple implies for Adyen", 12)
    r += 1
    rows = [("cp_val", "Value per share at the peer median EV / EBITDA",
             f"=({{cp_med}}*{{cp_ltm}}*1000+{ref('own_cash')}-{ref('leases')})/{ref('shares')}", EUR0),
            ("cp_vs", "  vs the share price", f"={{cp_val}}/{ref('price')}-1", "+0%;-0%")]
    for key, lab, f, fmt in rows:
        name(key, "Comps", f"B{r}")
        f = re.sub(r"\{(\w+)\}", lambda m: C[m.group(1)].split("!")[1], f)
        put(ws, f"A{r}", lab)
        put(ws, f"B{r}", f, fmt=fmt, color="000000", bold=key == "cp_val")
        r += 1
    note(ws, f"A{r}", "A floor, not a value: the peers grow 0–4% a year, so this is roughly what Adyen is worth if it stopped "
                      "growing. Source: stockanalysis.com (S&P Global data), 7 Dec 2026 (S8, secondary).")
    widths(ws, {"A": 26, "B": 9, "C": 6, **{c: 11 for c in "DEFGHIJK"}, "L": 70})


# ============================================================================================ February call, Checks, Sources, Cover

def build_feb(wb):
    ws = wb["February call"]
    title(ws, "The February call (F6)", "Our FY2026 forecasts, locked in 03-earnings-call/preview.md before Adyen reports "
                                        "on 11 February 2027, and scored afterwards against the actuals and consensus.")
    header(ws, 4, ["FY2026", "Our forecast", "Consensus (secondary)", "Actual (11 Feb)", "Our error", "Consensus error"])
    rows = [("Processed volume (€ bn)", "=Forecast!C5", M1), ("Net revenue (€ m)", "=Forecast!C9", M0),
            ("Take rate (bps)", "=Forecast!C7", BPS), ("EBITDA margin", "=Forecast!C11", PCT)]
    for i, (lab, f, fmt) in enumerate(rows):
        r = 5 + i
        put(ws, f"A{r}", lab)
        put(ws, f"B{r}", f, fmt=fmt, color="000000", bold=True)
        put(ws, f"E{r}", f'=IF(D{r}="","",B{r}/D{r}-1)', fmt="+0.0%;-0.0%", color="000000")
        put(ws, f"F{r}", f'=IF(OR(C{r}="",D{r}=""),"",C{r}/D{r}-1)', fmt="+0.0%;-0.0%", color="000000")
    name("feb", "February call", "B5")
    note(ws, "A10", "Rule (set before the data): beat consensus on at least two of the four → edge shown; otherwise say "
                    "where the model was wrong and fix it. Consensus is filled on the lock date.")
    widths(ws, {"A": 26, "B": 14, "C": 20, "D": 16, "E": 12, "F": 16})


def build_checks(wb, checks):
    ws = wb["Checks"]
    title(ws, "Checks", "Every check must read OK. The overall line is linked from the Cover.")
    header(ws, 4, ["Check", "Result", "Detail"])
    r = 5
    for lab, f, det in checks:
        put(ws, f"A{r}", lab, wrap=True)
        put(ws, f"B{r}", f, color="000000", bold=True)
        note(ws, f"C{r}", det)
        r += 1
    put(ws, f"A{r + 1}", "Overall", bold=True)
    put(ws, f"B{r + 1}", f'=IF(COUNTIF(B5:B{r - 1},"OK")={r - 5},"OK","CHECK")', bold=True, color="000000", fill=F_OUT)
    name("chk", "Checks", f"B{r + 1}")
    widths(ws, {"A": 70, "B": 10, "C": 60})


def build_sources(wb):
    ws = wb["Sources"]
    title(ws, "Sources", "Mirrored from sources.md. Primary = Adyen's own documents; secondary = aggregators.")
    header(ws, 4, ["ID", "What it supports", "Publisher", "Link", "Date read", "Type", "Status"])
    r = 5
    for ln in open(ROOT / "sources.md", encoding="utf-8"):
        if ln.startswith("| S"):
            pt = [re.sub(r"\*\*", "", x.strip()) for x in ln.strip().strip("|").split("|")]
            for j, v in enumerate(pt[:7]):
                put(ws, f"{get_column_letter(j + 1)}{r}", v, size=9, wrap=j in (1, 6), color="000000")
            r += 1
    widths(ws, {"A": 6, "B": 70, "C": 22, "D": 40, "E": 11, "F": 12, "G": 40})


def build_cover(wb):
    ws = wb["Cover"]
    put(ws, "A1", "Adyen N.V. (Euronext: ADYEN): valuation model", bold=True, size=16, color=NAVY)
    put(ws, "A2", "Has Adyen traded margin for growth, and is that already in the price? Every number below is a live link.",
        italic=True, size=9, color="565C69")
    heads = [("Rating", ref("rating"), "@"), ("Target price", ref("target"), EUR0), ("Share price", ref("price"), EUR2),
             ("Upside", ref("sc_up"), "+0.0%;-0.0%"), ("Base-case DCF", ref("vps"), EUR0), ("Checks", ref("chk"), "@")]
    for j, (h, f, fmt) in enumerate(heads):
        col = "ACDEFG"[j]  # B holds the note on how the target is set
        put(ws, f"{col}4", h, bold=True, size=9, color="FFFFFF", fill=F_HEAD, align="center")
        put(ws, f"{col}5", "=" + f, fmt=fmt, bold=True, size=14, color=NAVY, fill=F_SEC, align="center")
    put(ws, "B4", "How the target is set", bold=True, size=9, color="FFFFFF", fill=F_HEAD)
    put(ws, "B5", "Bear / base / bull weighted 30 / 50 / 20% (Scenarios tab)", size=9, fill=F_SEC, wrap=True, color="000000")
    ws.row_dimensions[5].height = 30
    section(ws, 7, "The six findings (live)", 7)
    header(ws, 8, ["#", "Question", "Number", "Benchmark", "Result"])
    F = [
        ("F1", "What growth does the price imply?", "=" + ref("rv_cagr"), PCT, f'="vs "&TEXT({ref("rv_base")},"0.0%")&" base"', "=" + ref("rating")),
        ("F2", "Why is the take rate falling?", "='Yield bridge'!D34", "0%", '="within segments; rule ≥60%"', '=IF(\'Yield bridge\'!D34>=0.6,"Tiering","Mix")'),
        ("F3", "Does volume tiering pay?", "=" + ref("be_g"), PCT, f'="vs "&TEXT({ref("be_1bp")},"0.0%")&" per bp"', "=" + ref("be_rule")),
        ("F4", "Where did the margin go?", "=Costs!B56", "0%", '="of the fall recurring; rule >50%"', '=IF(Costs!B56>0.5,"Margin risk","Recoverable")'),
        ("F5", "How much profit is interest?", "=History!P65", PCT, '="of H1 2026 pre-tax profit"', '="Valued as its own line"'),
        ("F6", "Can we call FY2026?", "='February call'!B6", M0, '="FY2026E net revenue, € m"', '="Scored after 11 Feb 2027"'),
    ]
    for i, (k, qn, num, fmt, bench, res) in enumerate(F):
        r = 9 + i
        put(ws, f"A{r}", k, bold=True, color=NAVY)
        put(ws, f"B{r}", qn, color="000000")
        put(ws, f"C{r}", num, fmt=fmt, bold=True, color="000000")
        put(ws, f"D{r}", bench, size=9, color="000000")
        put(ws, f"E{r}", res, bold=True, color=NAVY)
    section(ws, 16, "Tab map: click a name to go there", 7)
    header(ws, 17, ["Tab", "Group", "What it does"])
    for i, (tab, colr, grp, what) in enumerate(TABS[1:]):
        r = 18 + i
        c = put(ws, f"A{r}", tab, color="0563C1")
        c.hyperlink = f"#{q(tab)}!A1"
        c.font = Font(name="Arial", size=10, color="0563C1", underline="single")
        put(ws, f"B{r}", grp, size=9, color="000000")
        put(ws, f"C{r}", what, size=9, color="000000")
        ws.merge_cells(f"C{r}:G{r}")
    r = 18 + len(TABS)
    section(ws, r, "Colour key", 7)
    put(ws, f"A{r + 1}", 123, color="0000FF")
    put(ws, f"B{r + 1}", "Blue = input (from Adyen's documents or a market source)", size=9, color="000000")
    put(ws, f"A{r + 2}", "=A{0}".format(r + 1), color="000000")
    put(ws, f"B{r + 2}", "Black = formula", size=9, color="000000")
    put(ws, f"A{r + 3}", 123, fill=F_EST)
    put(ws, f"B{r + 3}", "Yellow = our estimate (EST), with the reason beside it", size=9, color="000000")
    put(ws, f"A{r + 4}", 123, fill=F_OUT, color="000000")
    put(ws, f"B{r + 4}", "Green fill = key output", size=9, color="000000")
    put(ws, f"A{r + 5}", "=A{0}".format(r + 1), color="2E7D32")
    put(ws, f"B{r + 5}", "Green text = link to another tab (Chart data)", size=9, color="000000")
    note(ws, f"A{r + 7}", "Independent student project, not investment advice. Model, data and method: "
                          "github.com/mghazwan06-star/adyen-margin-for-growth-equity-case")
    widths(ws, {"A": 22, "B": 40, "C": 16, "D": 30, "E": 22, "F": 16, "G": 12})


def finish(wb):
    for tab, colr, grp, what in TABS:
        ws = wb[tab]
        ws.sheet_properties.tabColor = colr
        ws.sheet_view.showGridLines = False
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        for row in ws.iter_rows():
            for c in row:
                if c.value is None:
                    continue
                f = c.font
                c.font = Font(name="Arial", size=f.sz if f.sz and f.sz != 11 else 10, bold=f.b, italic=f.i,
                              color=f.color, underline=f.u)
        if tab != "Cover":
            a1 = ws["A1"]
            a1.font = Font(name="Arial", size=16, bold=True, color=NAVY)
            link = ws.cell(1, 6 if tab not in ("Assumptions",) else 5)
            if link.value is None:
                link.value = "← Cover"
                link.hyperlink = "#Cover!A1"
                link.font = Font(name="Arial", size=9, color="0563C1", underline="single")


# ============================================================================================ main

def build():
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for tab, *_ in TABS:
        wb.create_sheet(tab)
    R = P1.build_history(wb)
    P1.build_bridge(wb, R)
    P1.build_costs(wb, R)
    build_assumptions(wb)
    build_forecast(wb)
    build_wacc(wb)
    build_dcf(wb)
    build_breakeven(wb)
    build_reverse(wb)
    build_scenarios(wb)
    build_comps(wb)
    slots = build_charts.build(wb, sys.modules[__name__])
    (HERE / "chart_slots.json").write_text(json.dumps(slots, indent=1, ensure_ascii=False))
    build_feb(wb)
    checks = [
        ("History: pre-tax profit rebuilt from its parts equals the reported figure in every half",
         '=IF(SUMPRODUCT(ABS(History!B36:P36-History!B37:P37))<0.5,"OK","CHECK")', "History rows 36 and 37"),
        ("History: own cash at 30 Jun 2026 within €10m of Adyen's stated €4.9bn",
         '=IF(ABS(History!P48-4900)<100,"OK","CHECK")', "Adyen states €4.9bn (rounded)"),
        ("Take-rate bridge: start + mix + within = end", "=IF(ABS('Yield bridge'!D31-'Yield bridge'!D32)<0.001,\"OK\",\"CHECK\")", "Yield bridge rows 31–32"),
        ("Margin walk ends at Adyen's guided 50%", '=IF(ABS(Costs!B54-0.5)<0.0005,"OK","CHECK")', "Costs tab"),
        ("FY2026E EBITDA margin on the Forecast equals Adyen's guidance", f'=IF(ABS(Forecast!C11-0.5)<0.0005,"OK","CHECK")', ""),
        ("WACC above terminal growth", f'=IF({ref("w_spread")}>0,"OK","CHECK")', ""),
        ("WACC × growth grid: centre cell equals the DCF value per share",
         f'=IF(ABS(DCF!E{int(C["grid"].split("!C")[1]) + 2}-{ref("vps")})<0.01,"OK","CHECK")', "DCF tab"),
        ("Reverse DCF: value at the implied growth equals the price (Goal Seek holds)",
         f'=IF(ABS({ref("rv_diff")})<0.01,"OK","CHECK")', "Reverse DCF tab"),
        ("Reverse DCF: value at the break-even WACC equals the price", f'=IF(ABS({ref("rv_wd")})<0.01,"OK","CHECK")', ""),
        ("Scenarios: probabilities sum to 100%", f'=IF(ABS({ref("sc_psum")}-1)<0.0001,"OK","CHECK")', ""),
        ("Scenarios: stored value of the selected scenario equals the live DCF", f'=IF(ABS({ref("sc_live")}-{ref("sc_store")})<0.01,"OK","CHECK")',
         "Re-paste the scenario values if an input changes"),
        ("Chart data: every chart block reconciles to the model", f'=IF({ref("chart_chk")}="OK","OK","CHECK")', "Chart data tab"),
        ("Independent check: DCF value equals 01-model/check/dcf_check.py", "=IF(ABS(" + ref("vps") + "-B99)<0.01,\"OK\",\"CHECK\")",
         "Script value pasted in B99"),
    ]
    build_checks(wb, checks)
    ws = wb["Checks"]
    put(ws, "A99", "Value per share from dcf_check.py (pasted)")
    put(ws, "B99", 0.0, fmt=EUR2)
    name("chk_py", "Checks", "B99")
    build_sources(wb)
    build_cover(wb)
    finish(wb)
    wb.save(XLSX)
    CELLS.write_text(json.dumps(C, indent=1))
    return C


def paste_solved():
    """Run the independent Python model on the saved workbook and paste the solved values in."""
    import dcf_check as D
    res = D.solve_all(XLSX)
    wb = openpyxl.load_workbook(XLSX)
    for key, v in (("rv_g", res["implied_g27"]), ("rv_w", res["implied_wacc"]), ("chk_py", res["vps"])):
        sh, cell = C[key].split("!")
        wb[sh][cell].value = round(v, 10)
    sh, cell = C["sc_vals"].split("!")
    for col, v in zip("BCD", res["scen"]):
        wb[sh][f"{col}{cell[1:]}"].value = round(v, 6)
    wb.save(XLSX)
    return res


if __name__ == "__main__":
    build()
    res = paste_solved()
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}, indent=1))
