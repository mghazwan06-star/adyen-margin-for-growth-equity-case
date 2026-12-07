"""Phase 4: what the price implies. Builds Engine, Reverse DCF, Scenarios, Sensitivities and Comps.

Run order: phase1_history.py, phase2_break_even.py, phase3_valuation.py, then this file. Re-runnable.

The Engine tab re-runs the whole DCF (volume by segment, yield, margin, FCFF, float income, terminal value,
equity bridge) once per ROW with its own set of inputs, as live formulas. Every sensitivity, grid, scenario and
reverse-DCF solve is a block of Engine rows, so nothing is pasted: change an Assumptions cell and every
result recalculates. The reverse DCF is a bisection written out row by row (28 halvings per solve), because a
spreadsheet cannot Goal Seek by formula.

Row 6 of Engine (BASE) must equal the DCF tab; Checks tab tests that, and the independent script
01-model/check/dcf_check.py reproduces the solves and scenarios in plain Python.
"""
import csv
import importlib.util
from pathlib import Path

import openpyxl
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L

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
GREEN = PatternFill("solid", bgColor="C6EFCE", fgColor="C6EFCE")
RED = PatternFill("solid", bgColor="F8CBAD", fgColor="F8CBAD")
PCT, PCT1, PCT2, N1, N0, BPS, EUR = "0.0%", "0.0%", "0.00%", '#,##0.0;(#,##0.0);"–"', '#,##0;(#,##0);"–"', "0.00", "#,##0.00"
A = lambda r: f"Assumptions!$B${r}"
ITER = 28


def clear(ws, rows=120, cols=26):
    for r in range(1, rows):
        for c in range(1, cols):
            cell = ws.cell(r, c)
            cell.value = None
            cell.font = Font()
            cell.fill = PatternFill()
            cell.number_format = "General"
            cell.alignment = Alignment()
    ws.conditional_formatting = type(ws.conditional_formatting)()


def head(ws, row, labels, col0=1):
    for i, t in enumerate(labels):
        c = ws.cell(row, col0 + i, t)
        c.font = HEAD
        c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center" if (i or col0 > 1) else "left", wrap_text=True, vertical="center")


def put(ws, ref, value, fmt=None, font=None, fill=None, wrap=False):
    c = ws[ref]
    c.value = value
    if fmt:
        c.number_format = fmt
    if font:
        c.font = font
    if fill:
        c.fill = fill
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    return c


# ============================================================================ ENGINE
PARAMS = ["g27", "fade", "dec", "mT", "capex", "gT", "rf", "beta", "erp", "wo", "dyT", "nwc"]
PARAM_DEFAULT = {  # Assumptions row for each default
    "g27": 16, "fade": 22, "dec": 17, "mT": 18, "capex": 19, "gT": 14, "rf": 8, "beta": 10, "erp": 9, "dyT": 34, "nwc": 21,
}
SEG = [("d", 8, 14, 31), ("u", 9, 15, 32), ("p", 10, 16, 33)]  # key, Forecast vol row, Forecast yield row, Assumptions spread row
DA_COL = {1: "D", 2: "E", 3: "F", 4: "G", 5: "H"}  # Forecast column for FY2027E..FY2031E
COLNAMES = (["label", "blk", "iter"] + PARAMS + ["wacc", "lo", "hi", "dir", "met", "tgt"]
            + [f"v{s}{t}" for s, *_ in SEG for t in range(1, 6)] + [f"V{t}" for t in range(6)] + [f"N{t}" for t in range(6)]
            + [f"F{t}" for t in range(6)] + [f"I{t}" for t in range(6)]
            + ["pvF", "TV", "pvTV", "pvFI", "TVFI", "pvTVFI", "eq0", "roll", "vps", "cagr", "nrcagr", "y31", "tvpct", "fipct", "tvmult"])
CI = {n: L(i + 1) for i, n in enumerate(COLNAMES)}
ENG_FIRST = 6


def engine_row(ws, r, label, blk, over=None, iter_=None):
    """Write one full DCF run on row r. `over` maps parameter name -> formula string (without '=') or number."""
    over = over or {}
    X = lambda n: f"{CI[n]}{r}"          # relative to this row
    ws[X("label")] = label
    ws[X("blk")] = blk
    if iter_ is not None:
        ws[X("iter")] = iter_
    for p in PARAMS:
        if p in over:
            v = over[p]
            ws[X(p)] = v if isinstance(v, (int, float)) else f"={v}"
        elif p == "wo":
            ws[X(p)] = None
        else:
            ws[X(p)] = f"={A(PARAM_DEFAULT[p])}"
    ws[X("wacc")] = f'=IF({X("wo")}="",{X("rf")}+{X("beta")}*{X("erp")},{X("wo")})'
    W = X("wacc")
    tax = A(13)
    # volumes by segment
    for s, vrow, yrow, sprow in SEG:
        for t in range(1, 6):
            prev = f"Forecast!$C${vrow}" if t == 1 else X(f"v{s}{t-1}")
            ws[X(f"v{s}{t}")] = f"={prev}*(1+{X('g27')}-{X('fade')}*{t-1}+{A(sprow)})"
    ws[X("V0")] = "=Forecast!$C$11"
    for t in range(1, 6):
        ws[X(f"V{t}")] = f"={X(f'vd{t}')}+{X(f'vu{t}')}+{X(f'vp{t}')}"
    ws[X("N0")] = "=Forecast!$C$22"
    for t in range(1, 6):
        ws[X(f"N{t}")] = (f"=({X(f'vd{t}')}*Forecast!$C$14+{X(f'vu{t}')}*Forecast!$C$15+{X(f'vp{t}')}*Forecast!$C$16)"
                          f"*(1-{X('dec')})^{t}/10")
    # FCFF: H2 2026 stub, then FY2027E..FY2031E
    ws[X("F0")] = (f"=((Forecast!$C$26-History!$P$30)-(Forecast!$C$28-History!$P$31))*(1-{tax})+(Forecast!$C$28-History!$P$31)"
                   f"-(Forecast!$C$31-History!$P$40)-{X('nwc')}*(Forecast!$C$22-Forecast!$B$22)*(1-History!$P$18/Forecast!$C$22)")
    for t in range(1, 6):
        n, npv = X(f"N{t}"), X(f"N{t-1}")
        m = f"({A(28)}+({X('mT')}-{A(28)})*{t-1}/4)"
        da = f"Forecast!${DA_COL[t]}$27"
        ws[X(f"F{t}")] = f"=({n}*{m}-{n}*{da})*(1-{tax})+{n}*{da}-{n}*{X('capex')}-{X('nwc')}*({n}-{npv})"
    # float income, after tax (full-year basis; the stub counts half of FY2026E)
    for t in range(6):
        ws[X(f"I{t}")] = (f"=Forecast!$C$34*{X(f'V{t}')}*1000*(Forecast!$C$35+({X('dyT')}-Forecast!$C$35)*{t}/5)*(1-{tax})")
    pv = lambda pre, half: "+".join(
        [f"{('(' + X('I0') + '/2)') if half else X('F0')}/(1+{W})^0.25"] + [f"{X(f'{pre}{t}')}/(1+{W})^{t}" for t in range(1, 6)])
    ws[X("pvF")] = "=" + pv("F", False)
    ws[X("TV")] = f"={X('F5')}*(1+{X('gT')})/({W}-{X('gT')})"
    ws[X("pvTV")] = f"={X('TV')}/(1+{W})^5"
    ws[X("pvFI")] = "=" + pv("I", True)
    ws[X("TVFI")] = f"={X('I5')}*(1+{X('gT')})/({W}-{X('gT')})"
    ws[X("pvTVFI")] = f"={X('TVFI')}/(1+{W})^5"
    ws[X("eq0")] = f"={X('pvF')}+{X('pvTV')}+{X('pvFI')}+{X('pvTVFI')}+{A(35)}-{A(36)}"
    ws[X("roll")] = f"=(1+{W})^(({A(5)}-{A(37)})/365)"
    ws[X("vps")] = f"={X('eq0')}*{X('roll')}/{A(7)}"
    ws[X("cagr")] = f"=({X('V5')}/{X('V0')})^(1/5)-1"
    ws[X("nrcagr")] = f"=({X('N5')}/{X('N0')})^(1/5)-1"
    ws[X("y31")] = f"={X('N5')}/{X('V5')}*10"
    ws[X("tvpct")] = f"={X('pvTV')}/({X('pvF')}+{X('pvTV')})"
    ws[X("fipct")] = f"=({X('pvFI')}+{X('pvTVFI')})/{X('eq0')}"
    ws[X("tvmult")] = f"={X('TV')}/({X('N5')}*{X('mT')})"


def solve_block(ws, r0, blk, label, param, lo0, hi0, direction, metric, target, over=None):
    """28 bisection rows. The solved parameter on row k is (lo+hi)/2; lo/hi on row k+1 follow the sign of (metric - target)."""
    for k in range(ITER):
        r = r0 + k
        o = dict(over or {})
        o[param] = f"({CI['lo']}{r}+{CI['hi']}{r})/2"
        engine_row(ws, r, f"{label} · step {k + 1}", blk, o, k + 1)
        ws[f"{CI['dir']}{r}"] = direction
        ws[f"{CI['met']}{r}"] = f"={CI[metric]}{r}"
        ws[f"{CI['tgt']}{r}"] = f"={target}"
        if k == 0:
            ws[f"{CI['lo']}{r}"] = lo0
            ws[f"{CI['hi']}{r}"] = hi0
        else:
            p = r - 1
            cond = f"({CI['met']}{p}-{CI['tgt']}{p})*{CI['dir']}{p}<0"
            mid = f"{CI[param]}{p}"
            ws[f"{CI['lo']}{r}"] = f"=IF({cond},{mid},{CI['lo']}{p})"
            ws[f"{CI['hi']}{r}"] = f"=IF({cond},{CI['hi']}{p},{mid})"
    return r0 + ITER - 1  # last row


def main():
    wb = openpyxl.load_workbook(XLSX)
    # ------------------------------------------------------------------ sheets
    for name in ("Engine",):
        if name in wb.sheetnames:
            del wb[name]
    eng = wb.create_sheet("Engine", wb.sheetnames.index("Sensitivities") + 1)
    rd, sc, se, cp = wb["Reverse DCF"], wb["Scenarios"], wb["Sensitivities"], wb["Comps"]
    for ws in (rd, sc, se, cp):
        clear(ws)

    # ================================================================== SENSITIVITIES inputs (referenced by Engine)
    se["A1"], se["A1"].font = "Sensitivities", TITLE
    se["A2"] = ("Every value below is a full DCF re-run on the Engine tab, one row per case, as live formulas (nothing pasted). "
                "Blue = range I chose; change it and the table updates.")
    se["A2"].font = NOTE
    head(se, 4, ["Input (one at a time)", "Low input", "High input", "Base input", "Value / share at low", "Value / share at high", "Swing (€)",
                 "Low vs base", "High vs base", "Why this range"])
    TORN = [  # label, param, low, high, base-ref, fmt, why
        ("Volume growth FY2027E (fade fixed)", "g27", 0.17, 0.27, A(16), PCT, "±5 pp around 22%: Q3 2026 volume +30%, F3 existing-merchant growth 16.7%"),
        ("Equity risk premium", "erp", 0.035, 0.05, A(9), PCT2, "4.2% Damodaran implied; 5.0% is the practitioner norm many use; 3.5% low"),
        ("Beta", "beta", 1.29, 1.67, A(10), "0.00", "WACC tab: 2y Blume 1.29, 5y raw 1.67 (used: 5y Blume 1.45)"),
        ("Take rate decline per year", "dec", 0.015, 0.05, A(17), PCT, "Observed 2.6% and 3.9% ex-large customer; 1.5% = tiering saturates, 5% = pace accelerates"),
        ("EBITDA margin FY2031E", "mT", 0.48, 0.58, A(18), PCT, "48% = costs keep outgrowing revenue (F4); 58% = old >55% objective plus operating leverage"),
        ("Terminal growth", "gT", 0.025, 0.035, A(14), PCT, "±0.5 pp; euro-area nominal growth ~3%; Bund 3.2% is the ceiling in spirit"),
        ("Capex % net revenue (steady state)", "capex", 0.04, 0.07, A(19), PCT, "7% = 2026 pulled-forward level persists; 4% = below Adyen's 5% 'historical'"),
        ("Deposit yield, long run (F5)", "dyT", 0.01, 0.03, A(34), PCT, "Rate cuts vs higher-for-longer; float yield now ~2.5%"),
        ("Volume growth fade per year", "fade", 0.01, 0.03, A(22), PCT, "1 pp = growth holds up longer; 3 pp = fades faster"),
        ("Working capital % of net revenue rise", "nwc", 0.0, 0.05, A(21), PCT, "Immaterial: tested only to confirm it"),
    ]
    TR0 = 5
    for i, (lab, p, lo, hi, base, fmt, why) in enumerate(TORN):
        r = TR0 + i
        se.cell(r, 1, lab)
        for col, v in ((2, lo), (3, hi)):
            c = se.cell(r, col, v)
            c.font, c.fill, c.number_format = BLUE, EST_FILL, fmt
        se.cell(r, 4, f"={base}").number_format = fmt
        se.cell(r, 10, why).font = NOTE
    GA = 20  # WACC x g grid header row
    GB = 31  # take-rate decline x volume grid header row
    se.cell(GA - 2, 1, "WACC × terminal growth (value per share, €). Centre row = model WACC; green = above today's price, red = below").font = SECTION
    se.cell(GA - 1, 1, "WACC (rows) / terminal growth (columns)").font = NOTE
    GA_G = [0.015, 0.02, 0.025, 0.03, 0.035]
    GA_W = [-0.01, -0.005, 0, 0.005, 0.01]
    for j, g in enumerate(GA_G):
        c = se.cell(GA, 2 + j, g)
        c.number_format, c.font, c.fill = PCT, BLUE, EST_FILL
    for i, dw in enumerate(GA_W):
        se.cell(GA + 1 + i, 1, f"=WACC!$B$12+({dw})").number_format = PCT2
    se.cell(GB - 2, 1, "Take-rate decline per year × FY2027E volume growth (value per share, €); FY2031E take rate and volume CAGR beside each axis").font = SECTION
    se.cell(GB - 1, 1, "Take-rate decline per year (rows) / FY2027E volume growth (columns)").font = NOTE
    GB_V = [0.14, 0.18, 0.22, 0.26, 0.30]
    GB_D = [0.005, 0.015, 0.033, 0.045, 0.06]
    for j, v in enumerate(GB_V):
        c = se.cell(GB, 2 + j, v)
        c.number_format, c.font, c.fill = PCT, BLUE, EST_FILL
    for i, d in enumerate(GB_D):
        c = se.cell(GB + 1 + i, 1, d)
        c.number_format, c.font, c.fill = PCT, BLUE, EST_FILL

    # ================================================================== SCENARIOS inputs
    sc["A1"], sc["A1"].font = "Scenarios", TITLE
    sc["A2"] = "Three named, internally consistent stories. Drivers in blue are my estimates (yellow); every value is a full DCF re-run on the Engine tab. Probabilities and their reasoning are my judgement."
    sc["A2"].font = NOTE
    head(sc, 4, ["Driver", "Bear", "Base", "Bull", "Evidence behind the numbers"])
    sc["A5"], sc["B5"], sc["C5"], sc["D5"] = "Name", "Tiering race to the bottom", "Growth with a pricing bill", "Platform compounding"
    for c in ("B5", "C5", "D5"):
        sc[c].font = BOLD
        sc[c].alignment = Alignment(wrap_text=True, vertical="top")
    sc["A6"] = "Story"
    stories = (
        "Merchants keep scaling into lower tiers and new-merchant wins fade, so growth is only what existing merchants bring (F3: 16.7%). The take rate falls faster than now, "
        "and recurring costs (F4: other opex +31%) keep growing as fast as revenue, so the margin drifts to 48% and capex stays at the 2026 level.",
        "Growth fades from the current pace, the take rate keeps falling at the observed 3.3% a year (F2), and the margin recovers only to FY2025's 53% because F4 found the cut recurring-led.",
        "Q3's acceleration holds (volume +30%, Platforms net revenue +46%), tiering saturates as value-added products (Talon.One, Orb) lift pricing, and operating leverage restores the "
        "withdrawn objective of above 55%.")
    for col, t in zip("BCD", stories):
        put(sc, f"{col}6", t, wrap=True)
    sc.row_dimensions[6].height = 150
    head(sc, 7, ["Inputs to the model", "Bear", "Base", "Bull", "Source / logic"])
    SCI = [  # label, param, bear, bull, base-ref, fmt, why
        ("Volume growth FY2027E", "g27", 0.167, 0.25, A(16), PCT, "Bear = F3 existing-merchant growth (16.7%); bull = Q3 pace partly held (Q3 +30%, H1 +24%)"),
        ("Volume growth fade per year", "fade", 0.02, 0.02, A(22), PCT, "Held at base so the three stories differ in level, not in shape"),
        ("Take rate decline per year", "dec", 0.05, 0.015, A(17), PCT, "Bear 5% (0.7 bps a year, above the 3.9% of H1 26); bull 1.5% (tiering saturates)"),
        ("EBITDA margin FY2031E", "mT", 0.48, 0.57, A(18), PCT, "Bear 48% (below FY26 guide: F4 recurring costs); bull 57% (old >55% objective with leverage)"),
        ("Capex % net revenue (steady state)", "capex", 0.07, 0.05, A(19), PCT, "Bear: 2026's 7% persists; others: Adyen's 5%"),
    ]
    SC0 = 8
    for i, (lab, p, bear, bull, base, fmt, why) in enumerate(SCI):
        r = SC0 + i
        sc.cell(r, 1, lab)
        for col, v in ((2, bear), (4, bull)):
            c = sc.cell(r, col, v)
            c.font, c.fill, c.number_format = BLUE, EST_FILL, fmt
        c = sc.cell(r, 3, f"={base}")
        c.number_format = fmt
        sc.cell(r, 5, why).font = NOTE
    SCP = {p: SC0 + i for i, (_, p, *_r) in enumerate(SCI)}

    # ================================================================== REVERSE DCF inputs
    rd["A1"], rd["A1"].font = "Reverse DCF: what does the price already assume?", TITLE
    rd["A2"] = ("Fix two of (volume growth, take rate, margin), solve the third so that value per share equals today's price. Solved by 28 bisection steps per solve on the Engine tab "
                "(live formulas, no Goal Seek). F1 uses the volume solve.")
    rd["A2"].font = NOTE
    # discount-rate cases (inputs) at rows 24..28
    DR0 = 24
    DISC = [("Low beta (2y Blume)", 1.292, None), ("Model: 5y Blume beta, Damodaran ERP", None, None), ("High beta (5y raw)", 1.671, None),
            ("ERP 5.0% (practitioner norm)", None, 0.05), ("High beta and ERP 5.0%", 1.671, 0.05)]
    FADE0 = 34
    FADES = [("Flat growth path (no fade)", 0.0), ("Model: fade 2 pp a year", None), ("Faster fade (4 pp a year)", 0.04)]

    # ================================================================== ENGINE layout
    eng["A1"], eng["A1"].font = "Engine: one full DCF per row", TITLE
    eng["A2"] = ("Each row below re-runs volume → yield → net revenue → EBITDA → FCFF → float income → terminal value → equity bridge with its own inputs (columns C onward, "
                 "default = Assumptions). Row 6 is the base case and must equal the DCF tab. Sensitivities, grids, scenarios and every reverse-DCF solve read from here.")
    eng["A2"].font = NOTE
    eng["A3"] = "Solver columns: lo / hi bracket the unknown; each step halves the bracket depending on the sign of (metric − target) × dir. 28 halvings give ~1e-8 precision."
    eng["A3"].font = NOTE
    head(eng, 5, [n for n in COLNAMES])
    RW = {}
    r = ENG_FIRST
    engine_row(eng, r, "BASE (model inputs)", "BASE")
    RW["base"] = r
    r += 1
    # tornado
    RW["tornado"] = {}
    for i, (lab, p, lo, hi, base, fmt, why) in enumerate(TORN):
        for side, col in (("low", "B"), ("high", "C")):
            engine_row(eng, r, f"{lab} · {side}", "TORNADO", {p: f"Sensitivities!${col}${TR0 + i}"})
            RW["tornado"][(i, side)] = r
            r += 1
    # grid 1: WACC x g
    RW["gridA"] = {}
    for i in range(5):
        for j in range(5):
            engine_row(eng, r, f"Grid WACC×g [{i},{j}]", "GRID_A",
                       {"wo": f"Sensitivities!$A${GA + 1 + i}", "gT": f"Sensitivities!${L(2 + j)}${GA}"})
            RW["gridA"][(i, j)] = r
            r += 1
    # grid 2: decline x volume
    RW["gridB"] = {}
    for i in range(5):
        for j in range(5):
            engine_row(eng, r, f"Grid decline×volume [{i},{j}]", "GRID_B",
                       {"dec": f"Sensitivities!$A${GB + 1 + i}", "g27": f"Sensitivities!${L(2 + j)}${GB}"})
            RW["gridB"][(i, j)] = r
            r += 1
    # scenarios
    RW["scen"] = {}
    for col, nm in (("B", "Bear"), ("C", "Base"), ("D", "Bull")):
        o = {p: f"Scenarios!${col}${SCP[p]}" for p in SCP}
        engine_row(eng, r, f"Scenario {nm}", "SCEN", o)
        RW["scen"][nm] = r
        r += 1
    # discount-rate cases: value with base operating drivers
    RW["disc_val"] = {}
    for i, (lab, b, e) in enumerate(DISC):
        engine_row(eng, r, f"Discount case {i + 1}: {lab}", "DISC_VAL",
                   {"beta": f"'Reverse DCF'!$B${DR0 + i}", "erp": f"'Reverse DCF'!$C${DR0 + i}"})
        RW["disc_val"][i] = r
        r += 1
    # solves
    price = A(6)
    RW["solve"] = {}

    def block(key, label, param, lo, hi, direction, metric, target, over=None):
        nonlocal r
        last = solve_block(eng, r, key, label, param, lo, hi, direction, metric, target, over)
        RW["solve"][key] = (r, last)
        r = last + 1

    block("VOL", "Solve volume growth", "g27", -0.30, 0.80, +1, "vps", price)
    block("YLD", "Solve take-rate decline", "dec", -0.10, 0.60, -1, "vps", price)
    block("MAR", "Solve FY31 margin", "mT", -0.50, 0.95, +1, "vps", price)
    for i, (lab, b, e) in enumerate(DISC):
        if b is None and e is None:
            continue
        block(f"DISC{i}", f"Solve volume growth, {lab}", "g27", -0.30, 0.80, +1, "vps", price,
              {"beta": f"'Reverse DCF'!$B${DR0 + i}", "erp": f"'Reverse DCF'!$C${DR0 + i}"})
    for i, (lab, f) in enumerate(FADES):
        if f is None:
            continue
        block(f"FADE{i}", f"Solve volume growth, {lab}", "g27", -0.30, 0.80, +1, "vps", price, {"fade": f"'Reverse DCF'!$B${FADE0 + i}"})
    # flip point: A) volume path whose CAGR is exactly 5 pp below base; B) WACC at which that path is worth today's price
    block("FLIPA", "Solve volume path with CAGR = base - 5 pp", "g27", -0.30, 0.80, +1, "cagr", f"({CI['cagr']}${RW['base']}-0.05)")
    fa_last = RW["solve"]["FLIPA"][1]
    block("FLIPB", "Solve WACC where that path = price", "wo", 0.035, 0.40, -1, "vps", price, {"g27": f"${CI['g27']}${fa_last}"})
    eng.freeze_panes = eng.cell(ENG_FIRST, 4)
    for i in range(1, len(COLNAMES) + 1):
        eng.column_dimensions[L(i)].width = 11
    eng.column_dimensions["A"].width = 52
    for n in ("vps", "eq0"):
        pass
    # number formats on engine (readable)
    pct_cols = ["g27", "fade", "dec", "mT", "capex", "gT", "rf", "erp", "wo", "dyT", "nwc", "wacc", "lo", "hi", "cagr", "nrcagr", "tvpct", "fipct", "met", "tgt"]
    for rr in range(ENG_FIRST, r):
        for n in pct_cols:
            eng[f"{CI[n]}{rr}"].number_format = "0.000%"
        eng[f"{CI['beta']}{rr}"].number_format = "0.000"
        for n in COLNAMES:
            if n in ("pvF", "TV", "pvTV", "pvFI", "TVFI", "pvTVFI", "eq0") or n[0] in "VNFI" and n[1:].isdigit():
                eng[f"{CI[n]}{rr}"].number_format = N1
        eng[f"{CI['vps']}{rr}"].number_format = EUR
        eng[f"{CI['y31']}{rr}"].number_format = BPS
        eng[f"{CI['tvmult']}{rr}"].number_format = '0.0"x"'
        eng[f"{CI['roll']}{rr}"].number_format = "0.0000"
    # met/tgt for vps blocks show in euros
    for key, (a, b) in RW["solve"].items():
        for rr in range(a, b + 1):
            if key != "FLIPA":
                eng[f"{CI['met']}{rr}"].number_format = EUR
                eng[f"{CI['tgt']}{rr}"].number_format = EUR
    ENGR = lambda name, rr: f"Engine!${CI[name]}${rr}"

    # ================================================================== SENSITIVITIES outputs
    base_v = ENGR("vps", RW["base"])
    for i, (lab, p, lo, hi, base, fmt, why) in enumerate(TORN):
        r_ = TR0 + i
        se.cell(r_, 5, f"={ENGR('vps', RW['tornado'][(i, 'low')])}").number_format = EUR
        se.cell(r_, 6, f"={ENGR('vps', RW['tornado'][(i, 'high')])}").number_format = EUR
        se.cell(r_, 7, f"=ABS(F{r_}-E{r_})").number_format = EUR
        se.cell(r_, 8, f"=E{r_}/{base_v}-1").number_format = PCT
        se.cell(r_, 9, f"=F{r_}/{base_v}-1").number_format = PCT
    nT = len(TORN)
    se.cell(TR0 + nT, 1, "Base case value per share (€)").font = BOLD
    se.cell(TR0 + nT, 5, f"={base_v}").number_format = EUR
    se.cell(TR0 + nT + 1, 1, "Price (€)")
    se.cell(TR0 + nT + 1, 5, f"={A(6)}").number_format = EUR
    # sorted table (for the tornado chart): rank by swing
    SR = 5
    head(se, 4, ["Rank", "Input", "Value at low", "Value at high", "Swing"], col0=12)
    for k in range(nT):
        r_ = SR + k
        se.cell(r_, 12, k + 1)
        m = f"MATCH(LARGE($G${TR0}:$G${TR0 + nT - 1},{k + 1}),$G${TR0}:$G${TR0 + nT - 1},0)"
        se.cell(r_, 13, f"=INDEX($A${TR0}:$A${TR0 + nT - 1},{m})")
        se.cell(r_, 14, f"=INDEX($E${TR0}:$E${TR0 + nT - 1},{m})").number_format = EUR
        se.cell(r_, 15, f"=INDEX($F${TR0}:$F${TR0 + nT - 1},{m})").number_format = EUR
        se.cell(r_, 16, f"=INDEX($G${TR0}:$G${TR0 + nT - 1},{m})").number_format = EUR
    # grids outputs
    for i in range(5):
        for j in range(5):
            c = se.cell(GA + 1 + i, 2 + j, f"={ENGR('vps', RW['gridA'][(i, j)])}")
            c.number_format = "#,##0"
            c = se.cell(GB + 1 + i, 2 + j, f"={ENGR('vps', RW['gridB'][(i, j)])}")
            c.number_format = "#,##0"
    se.cell(GB, 7, "FY31 take rate (bps)").font = HEAD
    se.cell(GB, 7).fill = HEAD_FILL
    for i in range(5):
        se.cell(GB + 1 + i, 7, f"={ENGR('y31', RW['gridB'][(i, 2)])}").number_format = BPS
    se.cell(GB + 6, 1, "Volume CAGR FY26–31 for each column").font = NOTE
    for j in range(5):
        se.cell(GB + 6, 2 + j, f"={ENGR('cagr', RW['gridB'][(2, j)])}").number_format = PCT
    for rng in (f"B{GA + 1}:F{GA + 5}", f"B{GB + 1}:F{GB + 5}"):
        se.conditional_formatting.add(rng, CellIsRule(operator="greaterThanOrEqual", formula=[A(6)], fill=GREEN))
        se.conditional_formatting.add(rng, CellIsRule(operator="lessThan", formula=[A(6)], fill=RED))
    se.cell(GB + 8, 1, "Reading the grids: the base case sits in the middle; the cells are what the value would be if that one pair of assumptions were different.").font = NOTE
    se.column_dimensions["A"].width = 46
    for col in "BCDEFGHI":
        se.column_dimensions[col].width = 13
    se.column_dimensions["J"].width = 70
    se.column_dimensions["M"].width = 40
    for col in "NOP":
        se.column_dimensions[col].width = 13

    # ================================================================== SCENARIOS outputs
    OUT0 = 14
    head(sc, OUT0 - 1, ["Results (model output)", "Bear", "Base", "Bull", ""])
    out_rows = [("Volume CAGR FY26–31", "cagr", PCT), ("Take rate FY2031E (bps)", "y31", BPS), ("Net revenue CAGR FY26–31", "nrcagr", PCT),
                ("Value per share (€)", "vps", EUR)]
    for i, (lab, key, fmt) in enumerate(out_rows):
        sc.cell(OUT0 + i, 1, lab)
        for col, nm in zip("BCD", ("Bear", "Base", "Bull")):
            sc[f"{col}{OUT0 + i}"] = f"={ENGR(key, RW['scen'][nm])}"
            sc[f"{col}{OUT0 + i}"].number_format = fmt
    rV = OUT0 + 3
    sc.cell(rV, 1).font = BOLD
    sc.cell(OUT0 + 4, 1, "vs share price")
    for col in "BCD":
        sc[f"{col}{OUT0 + 4}"] = f"={col}{rV}/{A(6)}-1"
        sc[f"{col}{OUT0 + 4}"].number_format = PCT
    rP = OUT0 + 6
    sc.cell(rP, 1, "Probability (my judgement)").font = BOLD
    for col, p in zip("BCD", (0.30, 0.50, 0.20)):
        c = sc[f"{col}{rP}"]
        c.value, c.font, c.fill, c.number_format = p, BLUE, EST_FILL, "0%"
    sc[f"E{rP}"] = f"=SUM(B{rP}:D{rP})"
    sc[f"E{rP}"].number_format = "0%"
    sc[f"F{rP}"] = "← must equal 100%"
    sc.cell(rP + 1, 1, "Why this probability")
    why = (
        "30%: the market has already cut the price 37% and Adyen withdrew its margin objective; F2 shows tiering is ongoing and F4 found the margin fall recurring-led (borderline), so a bear path is a live risk, "
        "not a tail.",
        "50%: Q3 2026 growth accelerated (+30% volume, +23% net revenue) and the 21–23% guidance was reaffirmed; the take-rate path continues at the observed pace; margin recovers to its FY2025 level only.",
        "20%: needs the margin to beat FY2025's 53% after management dropped the objective, and tiering to saturate. Lower than the bear because the evidence (F2, F4) points the other way.")
    for col, t in zip("BCD", why):
        put(sc, f"{col}{rP + 1}", t, wrap=True)
    sc.row_dimensions[rP + 1].height = 135
    rW = rP + 3
    sc.cell(rW, 1, "Probability-weighted value per share (€)").font = BOLD
    sc[f"B{rW}"] = f"=SUMPRODUCT(B{rV}:D{rV},B{rP}:D{rP})"
    sc[f"B{rW}"].number_format = EUR
    sc[f"B{rW}"].fill = KEY_FILL
    sc.cell(rW + 1, 1, "  vs share price")
    sc[f"B{rW + 1}"] = f"=B{rW}/{A(6)}-1"
    sc[f"B{rW + 1}"].number_format = PCT
    sc.cell(rW + 2, 1, "Price as share of the way from bear to base value")
    sc[f"B{rW + 2}"] = f"=({A(6)}-B{rV})/(C{rV}-B{rV})"
    sc[f"B{rW + 2}"].number_format = "0%"
    sc.cell(rW + 3, 1, "Probability of bear (vs base only) that the price equals")
    sc[f"B{rW + 3}"] = f"=(C{rV}-{A(6)})/(C{rV}-B{rV})"
    sc[f"B{rW + 3}"].number_format = "0%"
    sc[f"C{rW + 3}"] = "A two-state world, bear v base: the bear probability at which probability-weighted value = price"
    sc[f"C{rW + 3}"].font = NOTE
    head(sc, rW + 5, ["Weighted value if P(bear) is…", "P(bear)", "P(base)", "P(bull)", "Weighted value (€)"])
    for i, pb in enumerate((0.20, 0.30, 0.40, 0.50)):
        rr = rW + 6 + i
        sc[f"A{rr}"] = "Base:bull kept at the ratio above" if i == 0 else None
        sc[f"B{rr}"] = pb
        sc[f"B{rr}"].number_format = "0%"
        sc[f"B{rr}"].font = BLUE
        sc[f"C{rr}"] = f"=(1-B{rr})*$C${rP}/($C${rP}+$D${rP})"
        sc[f"D{rr}"] = f"=(1-B{rr})*$D${rP}/($C${rP}+$D${rP})"
        sc[f"E{rr}"] = f"=B{rr}*$B${rV}+C{rr}*$C${rV}+D{rr}*$D${rV}"
        for col in "CD":
            sc[f"{col}{rr}"].number_format = "0%"
        sc[f"E{rr}"].number_format = EUR
    SC_R = dict(rV=rV, rP=rP, rW=rW)
    sc.column_dimensions["A"].width = 50
    for col in "BCD":
        sc.column_dimensions[col].width = 38
    sc.column_dimensions["E"].width = 80

    # ================================================================== REVERSE DCF outputs
    rd["A3"] = f'="Price €"&TEXT({A(6)},"0.00")&" (close "&TEXT({A(5)},"d mmm yyyy")&"). Base case: model inputs on Assumptions."'
    rd["A3"].font = NOTE
    head(rd, 5, ["Driver solved", "Held fixed (1)", "Held fixed (2)", "Value the price implies", "My base case", "Gap (implied − base)", "Detail"])
    vol_a, vol_b = RW["solve"]["VOL"]
    yl_b, mr_b = RW["solve"]["YLD"][1], RW["solve"]["MAR"][1]
    base_r = RW["base"]
    rd["A6"] = "Volume CAGR FY26–31 (F1)"
    rd["B6"] = f'="Take rate falls "&TEXT({A(17)},"0.0%")&" a year to "&TEXT({ENGR("y31", base_r)},"0.0")&" bps"'
    rd["C6"] = f'="EBITDA margin "&TEXT({A(28)},"0%")&" in FY27 to "&TEXT({A(18)},"0%")&" in FY31"'
    rd["D6"] = f"={ENGR('cagr', vol_b)}"
    rd["E6"] = f"={ENGR('cagr', base_r)}"
    rd["F6"] = "=D6-E6"
    rd["G6"] = (f'="Implied FY2027E growth "&TEXT({ENGR("g27", vol_b)},"0.0%")&" fading "&TEXT({A(22)},"0%")&" a year (base "&TEXT({A(16)},"0.0%")&"); '
                f'implied net revenue CAGR "&TEXT({ENGR("nrcagr", vol_b)},"0.0%")&" vs base "&TEXT({ENGR("nrcagr", base_r)},"0.0%")')
    for c in ("D6", "E6"):
        rd[c].number_format = PCT
    rd["F6"].number_format = '+0.0%;-0.0%'
    rd["A7"] = "Take rate FY2031E (bps)"
    rd["B7"] = f'="Base volume path ("&TEXT({ENGR("cagr", base_r)},"0.0%")&" CAGR)"'
    rd["C7"] = f'="EBITDA margin "&TEXT({A(18)},"0%")&" in FY31"'
    rd["D7"] = f"={ENGR('y31', yl_b)}"
    rd["E7"] = f"={ENGR('y31', base_r)}"
    rd["F7"] = "=D7-E7"
    rd["G7"] = f'="Implied decline "&TEXT({ENGR("dec", yl_b)},"0.0%")&" a year vs "&TEXT({A(17)},"0.0%")&" in base; F3 floor about 7 bps"'
    for c in ("D7", "E7", "F7"):
        rd[c].number_format = BPS
    rd["A8"] = "EBITDA margin FY2031E"
    rd["B8"] = f'="Base volume path ("&TEXT({ENGR("cagr", base_r)},"0.0%")&" CAGR)"'
    rd["C8"] = f'="Take rate falls "&TEXT({A(17)},"0.0%")&" a year"'
    rd["D8"] = f"={ENGR('mT', mr_b)}"
    rd["E8"] = f"={A(18)}"
    rd["F8"] = "=D8-E8"
    rd["G8"] = f'="FY2025A margin "&TEXT(Forecast!B25,"0.0%")&"; FY2026E guided "&TEXT({A(27)},"0%")'
    for c in ("D8", "E8"):
        rd[c].number_format = PCT
    rd["F8"].number_format = '+0.0%;-0.0%'
    for r_ in (6, 7, 8):
        rd[f"A{r_}"].font = BOLD
    rd["D6"].fill = KEY_FILL
    rd["D6"].font = BOLD
    # F1 verdict
    rd["A10"] = "F1 decision rule"
    rd["B10"] = "Implied CAGR at least 5 pp below base → Buy · within ±5 pp → Hold · at least 5 pp above → Sell"
    rd["A11"] = "F1 result"
    rd["B11"] = '=IF(D6<=E6-0.05,"Buy",IF(D6>=E6+0.05,"Sell","Hold"))'
    rd["B11"].font = BOLD
    rd["B11"].fill = KEY_FILL
    rd["C11"] = '="Price needs "&TEXT(D6,"0.0%")&" a year against "&TEXT(E6,"0.0%")&" in the base case: "&TEXT(-F6*100,"0.0")&" pp of cushion (rule: 5 pp)"'
    # implied path table
    rd["A13"] = "What the price assumes, year by year (volume, € bn)"
    rd["A13"].font = SECTION
    head(rd, 14, ["", "FY2026E", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"])
    labs = [("Base case volume", base_r, "V"), ("Price-implied volume", vol_b, "V"), ("Base case net revenue (€ m)", base_r, "N"), ("Price-implied net revenue (€ m)", vol_b, "N")]
    for i, (lab, rr, k) in enumerate(labs):
        rd.cell(15 + i, 1, lab)
        for t in range(6):
            c = rd.cell(15 + i, 2 + t, f"={ENGR(f'{k}{t}', rr)}")
            c.number_format = N0
    rd["A19"] = "  volume growth, base"
    rd["A20"] = "  volume growth, price-implied"
    for t in range(1, 6):
        rd.cell(19, 2 + t, f"={L(2 + t)}15/{L(1 + t)}15-1").number_format = PCT
        rd.cell(20, 2 + t, f"={L(2 + t)}16/{L(1 + t)}16-1").number_format = PCT
    # discount-rate robustness
    rd[f"A{DR0 - 2}"] = "Does the F1 call survive a harsher discount rate? (volume solved again for each case)"
    rd[f"A{DR0 - 2}"].font = SECTION
    head(rd, DR0 - 1, ["Case", "Beta", "ERP", "WACC", "Value / share, base drivers (€)", "Volume CAGR the price implies", "Base case CAGR", "Gap", "F1 rule"])
    for i, (lab, b, e) in enumerate(DISC):
        r_ = DR0 + i
        rd.cell(r_, 1, lab)
        cb = rd.cell(r_, 2, b if b is not None else f"={A(10)}")
        ce = rd.cell(r_, 3, e if e is not None else f"={A(9)}")
        cb.number_format, ce.number_format = "0.00", PCT2
        if b is not None:
            cb.font, cb.fill = BLUE, EST_FILL
        if e is not None:
            ce.font, ce.fill = BLUE, EST_FILL
        rd.cell(r_, 4, f"={A(8)}+B{r_}*C{r_}").number_format = PCT2
        rd.cell(r_, 5, f"={ENGR('vps', RW['disc_val'][i])}").number_format = EUR
        key = "VOL" if (b is None and e is None) else f"DISC{i}"
        rd.cell(r_, 6, f"={ENGR('cagr', RW['solve'][key][1])}").number_format = PCT
        rd.cell(r_, 7, f"=$E$6").number_format = PCT
        rd.cell(r_, 8, f"=F{r_}-G{r_}").number_format = '+0.0%;-0.0%'
        rd.cell(r_, 9, f'=IF(F{r_}<=G{r_}-0.05,"Buy",IF(F{r_}>=G{r_}+0.05,"Sell","Hold"))')
    # shape robustness
    rd[f"A{FADE0 - 2}"] = "Does the answer depend on the shape of the growth path? (same price, different fade)"
    rd[f"A{FADE0 - 2}"].font = SECTION
    head(rd, FADE0 - 1, ["Case", "Fade (pp a year)", "Implied FY2027E growth", "Implied volume CAGR FY26–31", "Implied net revenue CAGR"])
    for i, (lab, f) in enumerate(FADES):
        r_ = FADE0 + i
        rd.cell(r_, 1, lab)
        cf = rd.cell(r_, 2, f if f is not None else f"={A(22)}")
        cf.number_format = PCT
        if f is not None:
            cf.font, cf.fill = BLUE, EST_FILL
        key = "VOL" if f is None else f"FADE{i}"
        last = RW["solve"][key][1]
        rd.cell(r_, 3, f"={ENGR('g27', last)}").number_format = PCT
        rd.cell(r_, 4, f"={ENGR('cagr', last)}").number_format = PCT
        rd.cell(r_, 5, f"={ENGR('nrcagr', last)}").number_format = PCT
    # flip point
    FL = FADE0 + 5
    rd[f"A{FL}"] = "The one number that flips F1 (Buy → Hold)"
    rd[f"A{FL}"].font = SECTION
    fa, fb = RW["solve"]["FLIPA"][1], RW["solve"]["FLIPB"][1]
    rd[f"A{FL + 1}"] = "Volume CAGR exactly 5 pp below the base case (the Hold boundary)"
    rd[f"B{FL + 1}"] = f"={ENGR('cagr', fa)}"
    rd[f"B{FL + 1}"].number_format = PCT
    rd[f"A{FL + 2}"] = "WACC at which that path is worth exactly today's price (above this, F1 reads Hold)"
    rd[f"B{FL + 2}"] = f"={ENGR('wacc', fb)}"
    rd[f"B{FL + 2}"].number_format = PCT2
    rd[f"B{FL + 2}"].fill = KEY_FILL
    rd[f"C{FL + 2}"] = f'="Model WACC "&TEXT(WACC!B12,"0.00%")&"; headroom "&TEXT(B{FL + 2}-WACC!B12,"0.0%")&" of discount rate"'
    rd[f"A{FL + 3}"] = "Equivalent beta at the model's ERP (WACC − risk-free) ÷ ERP"
    rd[f"B{FL + 3}"] = f"=(B{FL + 2}-{A(8)})/{A(9)}"
    rd[f"B{FL + 3}"].number_format = "0.00"
    rd[f"A{FL + 5}"] = ("Method note: each solve moves only the named driver (FY2027E volume growth, take-rate decline, or FY2031E margin) and reads the outputs; "
                        "FY2026E is anchored on guidance and reported data, so it does not move.")
    rd[f"A{FL + 5}"].font = NOTE
    RD_R = dict(DR0=DR0, FADE0=FADE0, FL=FL)
    rd.column_dimensions["A"].width = 56
    for col in "BCDEFGHI":
        rd.column_dimensions[col].width = 24
    rd.column_dimensions["G"].width = 80

    # ================================================================== COMPS
    cp["A1"], cp["A1"].font = "Comparables", TITLE
    cp["A2"] = ("Secondary data (stockanalysis.com, S&P Global Market Intelligence), 7 Dec 2026; LTM not NTM (no consensus EBITDA access); not reconciled to filings. Read as context, not as a valuation: "
                "peers are low-growth and mostly levered, and revenue definitions differ (net vs gross).")
    cp["A2"].font = NOTE
    head(cp, 4, ["Company", "Ticker", "Ccy", "Price", "Market cap (bn)", "EV reported (bn)", "Net debt and other (bn)", "LTM revenue (bn)", "LTM EBITDA (bn)",
                 "EV / revenue", "EV / EBITDA (own calc)", "EV / EBITDA (site)", "Forward P/E", "Revenue growth, consensus 3y", "Beta 5y", "Net debt / mkt cap",
                 "Unlevered beta", "Business model and comparability", "Data date"])
    rows = list(csv.DictReader(open(ROOT / "data" / "extracted" / "comps-2026-12-07.csv")))
    peers = [x for x in rows if not x["company"].startswith("Adyen")]
    ad_site = [x for x in rows if x["company"].startswith("Adyen")][0]
    for i, x in enumerate(peers):
        r_ = 5 + i
        cp.cell(r_, 1, x["company"])
        cp.cell(r_, 2, x["ticker"])
        cp.cell(r_, 3, x["currency"])
        vals = [(4, float(x["price"]), "0.00"), (5, float(x["market_cap_bn"]), "0.00"), (6, float(x["ev_reported_bn"]), "0.00"),
                (8, float(x["ltm_revenue_bn"]), "0.00"), (9, float(x["ltm_ebitda_bn"]), "0.000"), (12, float(x["ev_ebitda_site"]), '0.0"x"'),
                (13, float(x["forward_pe"]), '0.0"x"'), (14, float(x["revenue_growth_3y_consensus"]), PCT), (15, float(x["beta_5y"]), "0.00")]
        for col, v, fmt in vals:
            c = cp.cell(r_, col, v)
            c.font, c.number_format = BLUE, fmt
        cp.cell(r_, 7, f"=F{r_}-E{r_}").number_format = "0.00"
        cp.cell(r_, 10, f"=F{r_}/H{r_}").number_format = '0.00"x"'
        cp.cell(r_, 11, f"=F{r_}/I{r_}").number_format = '0.0"x"'
        cp.cell(r_, 16, f"=G{r_}/E{r_}").number_format = "0.00"
        cp.cell(r_, 17, f"=O{r_}/(1+(1-{A(13)})*P{r_})").number_format = "0.00"
        n = cp.cell(r_, 18, x["comparability_note"])
        n.font = NOTE
        cp.cell(r_, 19, x["data_date"])
    r_med = 5 + len(peers)
    cp.cell(r_med, 1, "Peer median").font = BOLD
    for col in (10, 11, 12, 13, 14, 15, 16, 17):
        cl = L(col)
        c = cp.cell(r_med, col, f"=MEDIAN({cl}5:{cl}{r_med - 1})")
        c.number_format = cp.cell(5, col).number_format
        c.font = BOLD
    cp.cell(r_med + 1, 1, "Peer range (low – high), EV / EBITDA")
    cp.cell(r_med + 1, 11, f'=TEXT(MIN(K5:K{r_med - 1}),"0.0")&"x – "&TEXT(MAX(K5:K{r_med - 1}),"0.0")&"x"')
    # Adyen, own-cash basis
    ra = r_med + 3
    cp.cell(ra - 1, 1, "Adyen on the model's basis (own cash, excluding merchant funds)").font = SECTION
    cp.cell(ra, 1, "Adyen (model basis)").font = BOLD
    cp.cell(ra, 2, "ADYEN")
    cp.cell(ra, 3, "EUR")
    cp.cell(ra, 4, f"={A(6)}").number_format = "0.00"
    cp.cell(ra, 5, f"={A(6)}*{A(7)}/1000").number_format = "0.00"
    cp.cell(ra, 6, f"=E{ra}-{A(35)}/1000+{A(36)}/1000").number_format = "0.00"
    cp.cell(ra, 7, f"=F{ra}-E{ra}").number_format = "0.00"
    cp.cell(ra, 8, "=(History!O18+History!P18)/1000").number_format = "0.00"
    cp.cell(ra, 9, "=(History!O30+History!P30)/1000").number_format = "0.000"
    cp.cell(ra, 10, f"=F{ra}/H{ra}").number_format = '0.00"x"'
    cp.cell(ra, 11, f"=F{ra}/I{ra}").number_format = '0.0"x"'
    cp.cell(ra, 13, float(ad_site["forward_pe"])).number_format = '0.0"x"'
    cp.cell(ra, 13).font = BLUE
    cp.cell(ra, 14, float(ad_site["revenue_growth_3y_consensus"])).number_format = PCT
    cp.cell(ra, 14).font = BLUE
    cp.cell(ra, 18, "EV = market cap − own cash €4.6bn pro forma + leases. LTM = H2 2025 + H1 2026 (reported). P/E and growth are aggregator consensus (secondary).").font = NOTE
    cp.cell(ra + 1, 1, "Adyen on FY2026E / FY2027E EBITDA (my forecast)")
    cp.cell(ra + 1, 11, f"=F{ra}*1000/Forecast!C26").number_format = '0.0"x"'
    cp.cell(ra + 1, 12, f"=F{ra}*1000/Forecast!D26").number_format = '0.0"x"'
    cp.cell(ra + 1, 18, "K = EV / FY2026E EBITDA, L = EV / FY2027E EBITDA").font = NOTE
    cp.cell(ra + 2, 1, "Adyen as the aggregator shows it (EV nets total cash incl. merchant funds)")
    cp.cell(ra + 2, 6, float(ad_site["ev_reported_bn"])).number_format = "0.00"
    cp.cell(ra + 2, 6).font = BLUE
    cp.cell(ra + 2, 8, float(ad_site["ltm_revenue_bn"])).number_format = "0.00"
    cp.cell(ra + 2, 9, float(ad_site["ltm_ebitda_bn"])).number_format = "0.000"
    cp.cell(ra + 2, 11, f"=F{ra + 2}/I{ra + 2}").number_format = '0.0"x"'
    cp.cell(ra + 2, 18, "Shows why EV must use own cash: counting merchants' money as Adyen's cut EV by ~€8bn and the multiple by ~6x").font = NOTE
    # what the comps say
    rc = ra + 5
    cp.cell(rc, 1, "What the peers imply (cross-checks, not the valuation)").font = SECTION
    head(cp, rc + 1, ["Cross-check", "Multiple", "Adyen EBITDA base (€ m)", "Implied value / share (€)", "vs price", "Read"])
    ltm = f"(History!O30+History!P30)"
    xs = [
        ("Peer median EV / LTM EBITDA applied to Adyen LTM EBITDA", f"=K{r_med}", f"={ltm}",
         f"=(B{rc + 2}*C{rc + 2}+{A(35)}-{A(36)})/{A(7)}",
         "What Adyen would be worth as a mature, low-growth acquirer"),
        ("Adyen's own current EV / LTM EBITDA (model basis)", f"=K{ra}", f"={ltm}", f"=(B{rc + 3}*C{rc + 3}+{A(35)}-{A(36)})/{A(7)}",
         "By construction equals today's price"),
        ("Exit multiple placeholder (Assumptions) at end FY2031E, DCF cross-check", f"={A(15)}", "=Forecast!H26",
         "=(DCF!B20+B{r}*C{r}/(1+WACC!B12)^5.5+DCF!B26+DCF!B28+DCF!B29+DCF!B30)*DCF!B32/" + A(7), "DCF with an exit multiple instead of Gordon growth"),
        ("Gordon terminal value, implied EV / FY2031E EBITDA", f"={ENGR('tvmult', base_r)}", "=Forecast!H26", f"={ENGR('vps', base_r)}",
         "What the primary DCF assumes about the business at 2031"),
    ]
    for i, (lab, mult, base, val, read) in enumerate(xs):
        rr = rc + 2 + i
        cp.cell(rr, 1, lab)
        cp.cell(rr, 2, mult).number_format = '0.0"x"'
        cp.cell(rr, 3, base).number_format = N0
        cp.cell(rr, 4, val.replace("{r}", str(rr))).number_format = EUR
        cp.cell(rr, 5, f"=D{rr}/{A(6)}-1").number_format = PCT
        cp.cell(rr, 6, read).font = NOTE
    # peer-derived beta
    rb = rc + 8
    cp.cell(rb, 1, "Peer-beta cross-check (WACC tab)").font = SECTION
    cp.cell(rb + 1, 1, "Median unlevered peer beta (Hamada, tax per Assumptions; relevered at Adyen's zero debt = same)")
    cp.cell(rb + 1, 2, f"=Q{r_med}").number_format = "0.00"
    cp.cell(rb + 2, 1, "Cost of equity at that beta")
    cp.cell(rb + 2, 2, f"={A(8)}+B{rb + 1}*{A(9)}").number_format = PCT2
    cp.cell(rb + 3, 1, "Adyen's own regressed beta (used)")
    cp.cell(rb + 3, 2, f"={A(10)}").number_format = "0.00"
    cp.cell(rb + 4, 1, ("Read: mature, levered, low-growth peers have far lower equity risk than Adyen's own return history. The peer figure is a floor for the discount rate, "
                        "not an estimate for Adyen; the beta range tested is 1.29–1.67 (Reverse DCF and Sensitivities)."))
    cp.cell(rb + 4, 1).font = NOTE
    CP_R = dict(r_med=r_med, ra=ra, rc=rc, rb=rb)
    cp.column_dimensions["A"].width = 58
    cp.column_dimensions["R"].width = 110
    for i in range(2, 18):
        cp.column_dimensions[L(i)].width = 13
    cp.freeze_panes = "B5"

    # ================================================================== WACC cross-check, Assumptions row 11
    w = wb["WACC"]
    w["A25"] = "Peer-beta cross-check (unlever peers' betas, relever at Adyen's zero debt): see Comps tab. A floor for the discount rate, not an estimate for Adyen."
    w["A25"].font = NOTE
    w["A26"], w["B26"] = "Median unlevered peer beta (5 payment peers)", f"=Comps!B{rb + 1}"
    w["A27"], w["B27"] = "Cost of equity at that beta", f"=Comps!B{rb + 2}"
    w["B26"].number_format, w["B27"].number_format = "0.00", PCT2
    w["C26"] = "Mature, levered, mostly ex-growth peers: lower bound only"
    w["C26"].font = NOTE
    a = wb["Assumptions"]
    a["B11"] = f"=Comps!B{rb + 1}"
    a["B11"].font = Font(color="000000")
    a["B11"].number_format = "0.00"
    a["D11"] = "S8"
    a["E11"] = "Median unlevered beta of Nexi, Worldline, PayPal, Global Payments, Fiserv (stockanalysis.com 5y betas, 7 Dec 2026). A floor, not used in the DCF (see Comps tab)"
    a["E11"].font = NOTE

    # ================================================================== CHECKS
    c = wb["Checks"]
    base_style_a, base_style_b = c["A13"]._style, c["B13"]._style
    for rr in range(5, 40):  # clear the old 'overall' row and anything below the original checks
        if rr >= 18:
            c[f"A{rr}"].value = None
            c[f"B{rr}"].value = None
    c["B5"] = f'=IF(COUNT(Scenarios!B{rP}:D{rP})=0,"PENDING",IF(ABS(Scenarios!E{rP}-1)<0.0001,"OK","FAIL"))'
    sl = RW["solve"]
    conv_terms = ",".join(f"ABS({ENGR('vps', sl[k][1])}-{A(6)})<0.01" for k in sl if k not in ("FLIPA",))
    edge_terms = ",".join(f"{ENGR(p, sl[k][1])}>{ENGR('lo', sl[k][0])}+0.0001,{ENGR(p, sl[k][1])}<{ENGR('hi', sl[k][0])}-0.0001"
                          for k, p in (("VOL", "g27"), ("YLD", "dec"), ("MAR", "mT")))
    # independent script values are pasted below after computing them
    new = [
        (18, "Engine base case equals the DCF tab (|difference| < €0.001)", f'=IF(ABS({base_v}-DCF!B34)<0.001,"OK","FAIL")'),
        (19, "All 10 price-solving reverse-DCF blocks land on today's price within €0.01 (28 bisection steps each)", f'=IF(AND({conv_terms}),"OK","FAIL")'),
        (20, "The three main solves end strictly inside their starting brackets (the answer is not a bracket edge)", f'=IF(AND({edge_terms}),"OK","FAIL")'),
        (21, "Flip-point solves converged: CAGR path within 0.001 pp of the target, WACC path worth the price within €0.01",
         f'=IF(AND(ABS({ENGR("cagr", fa)}-({ENGR("cagr", base_r)}-0.05))<0.00001,ABS({ENGR("vps", fb)}-{A(6)})<0.01),"OK","FAIL")'),
        (22, "Scenario values ordered bear < base < bull, and the base scenario equals the DCF tab",
         f'=IF(AND(Scenarios!B{rV}<Scenarios!C{rV},Scenarios!C{rV}<Scenarios!D{rV},ABS(Scenarios!C{rV}-DCF!B34)<0.001),"OK","FAIL")'),
        (23, "Grid centres equal the base value (WACC × g at model WACC and g; take rate × volume at model inputs)",
         f'=IF(AND(ABS(Sensitivities!E{GA + 3}-DCF!B34)<0.001,ABS(Sensitivities!D{GB + 3}-DCF!B34)<0.001),"OK","FAIL")'),
        (24, "Independent script (dcf_check.py) implied volume CAGR matches the Reverse DCF tab (paste in B25, tolerance 0.0001)",
         '=IF(B25="","PENDING",IF(ABS(B25-\'Reverse DCF\'!D6)<0.0001,"OK","FAIL"))'),
        (25, "Value from the independent script: implied volume CAGR (paste from the script output)", None),
        (26, "Independent script probability-weighted value matches the Scenarios tab (paste in B27, tolerance €0.01)",
         f'=IF(B27="","PENDING",IF(ABS(B27-Scenarios!B{rW})<0.01,"OK","FAIL"))'),
        (27, "Value from the independent script: probability-weighted value (paste from the script output)", None),
        (28, "Comps: every peer has price, market cap, EV, LTM revenue and EBITDA, forward P/E and beta filled", f'=IF(COUNT(Comps!D5:F9,Comps!H5:I9,Comps!M5:M9,Comps!O5:O9)=5*7,"OK","FAIL")'),
        (29, "Adyen on the model basis: EV = market cap − own cash + leases (Comps row vs Assumptions)",
         f'=IF(ABS(Comps!F{ra}-(Comps!E{ra}-{A(35)}/1000+{A(36)}/1000))<0.0001,"OK","FAIL")'),
        (30, "Price used in the model equals the price in the Comps tab and the valuation date is not before the balance sheet date",
         f'=IF(AND(Comps!D{ra}={A(6)},{A(5)}>{A(37)}),"OK","FAIL")'),
    ]
    for rr, lab, fm in new:
        c[f"A{rr}"] = lab
        c[f"A{rr}"]._style = base_style_a
        c[f"B{rr}"]._style = base_style_b
        if fm is not None:
            c[f"B{rr}"] = fm
    c["A31"] = "Overall"
    c["A31"]._style = base_style_a
    c["A31"].font = BOLD
    c["B31"] = '=IF(COUNTIF(B5:B30,"FAIL")>0,"FAIL",IF(COUNTIF(B5:B30,"PENDING")>0,"PENDING","OK"))'
    c["B31"]._style = base_style_b
    c["B31"].font = BOLD
    for rr in (25, 27):
        c[f"B{rr}"].font = BLUE
    # independent script values (plain Python, no Excel)
    spec = importlib.util.spec_from_file_location("dcf_check", ROOT / "01-model" / "check" / "dcf_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _, rr_ = mod.solve("Volume growth FY2027E (base)", -0.30, 0.80)
    c["B25"] = round(rr_["cagr"], 6)
    c["B25"].number_format = "0.000000"
    c["B27"] = None  # filled by the check script's probability-weighted value
    probs = (0.30, 0.50, 0.20)
    scen_over = [
        {"Volume growth FY2027E (base)": 0.167, "Volume growth fade per year": 0.02, "Yield decline per year": 0.05, "EBITDA margin FY2031E (base)": 0.48, "Capex % net revenue (steady state)": 0.07},
        {},
        {"Volume growth FY2027E (base)": 0.25, "Volume growth fade per year": 0.02, "Yield decline per year": 0.015, "EBITDA margin FY2031E (base)": 0.57, "Capex % net revenue (steady state)": 0.05},
    ]
    vals = [mod.run(overrides=o)["vps"] for o in scen_over]
    c["B27"] = round(sum(p * v for p, v in zip(probs, vals)), 4)
    c["B27"].number_format = "0.0000"

    # ================================================================== FINDINGS, START HERE, SOURCES
    fd = wb["Findings & actions"]
    fd["C5"] = "='Reverse DCF'!D6"
    fd["C5"].number_format = PCT
    fd["D5"] = "=\"Base case \"&TEXT('Reverse DCF'!E6,\"0.0%\")&\"; gap \"&TEXT('Reverse DCF'!F6*100,\"0.0\")&\" pp\""
    fd["F5"] = "='Reverse DCF'!B11"
    st = wb["Start here"]
    st["A3"] = ("Status: Phases 1–4 done (History, Yield bridge, Costs, Pricing break-even, Forecast, DCF, WACC, Engine, Reverse DCF, Scenarios, Sensitivities, Comps). "
                "Conclusions (rating, target) are Phase 5.")
    tabs = {
        "A18": "  Reverse DCF – what growth, take rate or margin today's price implies (F1)",
        "A19": "  Comps – five payment peers, peer-beta cross-check, what multiples imply",
        "A20": "  Scenarios – bear / base / bull as named stories, probabilities with reasoning",
        "A21": "  Sensitivities – tornado, WACC × g grid, take rate × volume grid",
    }
    for k, v in tabs.items():
        st[k] = v
    st["A26"] = "  Engine – one full DCF per row; every sensitivity, scenario and reverse-DCF solve is a block of rows (live formulas)"
    so = wb["Sources"]
    have = {so.cell(r_, 1).value: r_ for r_ in range(5, so.max_row + 1)}
    upd = [
        ("S7", "Share price €848.00 (close 7 Dec 2026; previous close 843.80 on 4 Dec); 1Y −36.75% at 4 Dec; 52-week range €772.40–€1,485.00", "Google Finance; stockanalysis.com",
         "https://www.google.com/finance/quote/ADYEN:AMS · https://stockanalysis.com/quote/ams/ADYEN/", "7 Dec 2026", "Secondary market data", "Verified on the day; re-pull when the note is written"),
        ("S8", "Peer data: market cap, EV, LTM revenue and EBITDA, forward P/E, 5y beta, 3y consensus growth for PayPal, Fiserv, Global Payments, Nexi, Worldline (S&P Global MI via stockanalysis.com)",
         "stockanalysis.com statistics pages", "https://stockanalysis.com/stocks/pypl/statistics/ (and fisv, gpn; /quote/bit/NEXI; /quote/epa/WLN)", "7 Dec 2026", "Secondary market data",
         "In data/extracted/comps-2026-12-07.csv; not reconciled to filings; LTM not NTM"),
        ("S9", "Risk-free rate: 10-year Bund 3.215% (7 Dec 2026). Equity risk premium: Damodaran implied 4.20% (1 Oct 2026; the December figure could not be retrieved)", "Trading Economics; NYU Stern",
         "https://tradingeconomics.com/germany/government-bond-yield · https://pages.stern.nyu.edu/~adamodar/", "7 Dec 2026", "Secondary market data", "Bund re-pulled 7 Dec; ERP still 1 Oct"),
        ("S11", "Analyst consensus: average 12-month target €1,221 (35 analysts, Strong Buy); 3y revenue growth 21.0% a year", "stockanalysis.com; Google Finance (TipRanks summary)",
         "https://stockanalysis.com/quote/ams/ADYEN/statistics/", "7 Dec 2026", "Secondary", "Compare only; never an input"),
    ]
    last = so.max_row
    for row in upd:
        r_ = have.get(row[0])
        if r_ is None:
            last += 1
            r_ = last
        for j, v in enumerate(row, 1):
            so.cell(r_, j, v)
    wb.save(XLSX)
    print("saved. Engine rows:", ENG_FIRST, "to", r - 1, "| solve blocks:", {k: v for k, v in RW["solve"].items()})
    print("layout:", dict(GA=GA, GB=GB, TR0=TR0, SC=SC_R, RD=RD_R, CP=CP_R))


if __name__ == "__main__":
    main()
