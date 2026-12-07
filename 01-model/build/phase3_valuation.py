"""Phase 3: Assumptions, Forecast, DCF and WACC tabs (the valuation engine).

Reads the History tab written by phase1_history.py (run that first). Blue cells on
Assumptions are the only hard-coded forecast inputs; everything else is a live formula.
Re-run any time:

    python3 01-model/build/phase3_valuation.py

Timing: cash flows are counted from 1 Jul 2026 (the H1 2026 balance sheet already holds
H1 cash), mid-period; value at 30 Jun 2026 is rolled forward to the valuation date at WACC.
Units: volume € bn, net revenue and cash flows € m, yields bps.
"""
from datetime import datetime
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
PCT, PCT2, N1, N0, BPS = "0.0%", "0.00%", '#,##0.0;(#,##0.0);"–"', '#,##0;(#,##0);"–"', "0.00"

# (row, label, value, number format, unit, source, note, is_estimate)
ASSUMPTIONS = [
    (5, "Valuation date", datetime(2026, 12, 7), "d mmm yyyy", "", "S7", "Close of Mon 7 Dec 2026 (Phase 4 re-pull; Phase 3 used the 4 Dec close). Re-pull again if the note is written on a later day", False),
    (6, "Share price", 848.0, "0.00", "EUR", "S7", "Close 7 Dec 2026 (Google Finance and stockanalysis.com agree; previous close 843.80 on 4 Dec). Re-pull on the day the note is written", False),
    (7, "Shares outstanding (diluted, m)", 31.686419, "0.000", "m", "S3", "31,566,677 outstanding at 30 Jun 2026 + 119,742 dilutive share-plan shares (H1 2026 EPS note)", False),
    (8, "Risk-free rate", 0.0322, PCT2, "", "S9", "10-year German Bund 3.215% on 7 Dec 2026 (Trading Economics), rounded to 3.22%. Phase 3 used 3.3% (mid-Nov)", True),
    (9, "Equity risk premium", 0.042, PCT2, "", "S9", "Damodaran implied S&P 500 ERP 4.20% (1 Oct 2026). Lower than the 5% many practitioners use: tested in Phase 4 grid", False),
    (10, "Beta used", 1.45, "0.00", "", "S9b", "Regressed: 5y weekly vs Euro Stoxx 50, raw 1.67 (se 0.18), Blume-adjusted 1.45. 2y: raw 1.44, Blume 1.29. See WACC tab", False),
    (11, "Beta (peer-derived), cross-check", None, "0.00", "", "", "Phase 4 (needs peer betas and leverage)", False),
    (12, "Pre-tax cost of debt", 0.05, PCT, "", "EST", "Only used on the WACC tab for completeness: equity weight is 100% (no financial debt); leases deducted as debt in the bridge", True),
    (13, "Tax rate", 0.245, PCT, "", "S3", "H1 2026 effective rate 24.44% (statutory 25.8%, innovation box)", False),
    (14, "Terminal growth", 0.03, PCT, "", "EST", "Below the risk-free rate; about euro-area nominal GDP growth", True),
    (15, "Exit EV/EBITDA multiple", 14.0, '0.0"x"', "x", "EST", "Cross-check only. Peer median EV/EBITDA is far lower (low-growth peers), so no single multiple is imposed: see Comps tab for the range", True),
    (16, "Volume growth FY2027E (base)", 0.22, PCT, "", "EST", "Q3 2026 volume +30%, H1 2026 +24%; FY27 steps down as the large-customer comparison and tiering bite. Base-case tuning is Phase 4", True),
    (17, "Yield decline per year", 0.033, PCT, "", "EST", "Phase 4 correction (was 2.5%, which understated F2). Take rate excl. the large customer fell 2.6% (H1 24 to H1 25) then 3.9% (H1 25 to H1 26): average 3.3%. About 0.5 bps a year, as Phase 1 concluded. Yield falls by this % each year in every segment", True),
    (18, "EBITDA margin FY2031E (base)", 0.53, PCT, "", "EST", "F4 verdict: recurring-led, borderline, so the old 'above 55%' objective is not assumed. Linear from FY2027E", True),
    (19, "Capex % net revenue (steady state)", 0.05, PCT, "", "S3", "Adyen: capex 'returns towards historical levels' after 2026 (5%)", False),
    (20, "D&A % net revenue FY2031E", 0.045, PCT, "", "EST", "Falls from 5.9% towards below capex (a growing business spends more than it depreciates)", True),
    (21, "Net working capital % net revenue", 0.02, PCT, "", "EST", "Change in NWC = this % of the year's rise in net revenue. Merchant balances excluded. Immaterial: tested in Phase 4", True),
    (22, "Volume growth fade per year", 0.02, PCT, "", "EST", "Total volume growth falls by this many points each year after FY2027E (22% → 14% by FY2031E before segment spreads)", True),
    (23, "FY2026E net revenue growth (guidance 21-23% cc)", 0.215, PCT, "", "S1", "Lower half of guidance, consistent with H1 +21% cc and Q3 +22% cc. Includes Talon.One/Orb (~1 pp)", False),
    (24, "Q4 2026 volume growth y/y", 0.28, PCT, "", "EST", "Q3 2026 +30%, H1 +24%; the large-customer comparison eases", True),
    (25, "Q3 2026 volume (EUR bn)", 451.1, N1, "EUR bn", "S1", "Q3 2026 business update", False),
    (26, "Q3 2025 volume (EUR bn)", 346.9, N1, "EUR bn", "S12", "Q3 2025 business update (used to derive Q4 2025 = H2 2025 less Q3 2025)", False),
    (27, "EBITDA margin FY2026E", 0.50, PCT, "", "S1", "Adyen guidance, Q3 2026 update", False),
    (28, "EBITDA margin FY2027E", 0.50, PCT, "", "EST", "Held at 2026 level: no recovery assumed until 2027 objectives (11 Feb 2027)", True),
    (29, "Capex % net revenue FY2026E", 0.07, PCT, "", "S1", "Adyen guidance (5% before; 2027 spend pulled into H2 2026)", False),
    (30, "D&A % net revenue FY2026E", 0.059, PCT, "", "S3", "H1 2026 actual (77.2 / 1,302.9)", False),
    (31, "Volume growth spread Digital", -0.03, PCT, "", "EST", "Added to total base growth. Digital grew 17% in H1 2026 vs 24% total", True),
    (32, "Volume growth spread Unified Commerce", 0.03, PCT, "", "EST", "Unified Commerce volume +30% in H2 2025, ahead of total", True),
    (33, "Volume growth spread Platforms", 0.07, PCT, "", "EST", "Platforms net revenue +37% in H1 2026; smallest base", True),
    (34, "Deposit yield terminal", 0.02, PCT, "", "EST", "Yield on merchant float fades from the H1 2026 implied 2.5% to this by FY2031E (roughly the ECB deposit-rate neutral level). F5 sensitivity in Phase 4", True),
    (35, "Own cash pro forma for acquisitions (EUR m)", 4600, N0, "EUR m", "S3", "Adyen: €4.9bn own cash; 'net of the acquisitions of Talon.One and Orb approximately €4.6 billion'. Reconciles: €655m was already prepaid before 30 Jun (balance sheet and cash flow, 'Prepaid acquisition consideration'), so only ~€0.3bn of the ~€1.04bn price was still to pay", False),
    (36, "Lease liabilities (EUR m)", 409.363, N1, "EUR m", "S3", "Non-current 338.307 + current 71.056 at 30 Jun 2026; treated as debt", False),
    (37, "Balance sheet date", datetime(2026, 6, 30), "d mmm yyyy", "", "S3", "Cash flows from 1 Jul 2026 are valued; net cash is as at this date", False),
]

YEARS = ["FY2025A", "FY2026E", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"]
COLS = "BCDEFGH"  # Forecast: B = FY2025A, C..H = FY2026E..FY2031E


def clear(ws, rows=80, cols=12):
    for r in range(1, rows):
        for c in range(1, cols):
            cell = ws.cell(r, c)
            cell.value = None
            cell.font = Font()
            cell.fill = PatternFill()
            cell.number_format = "General"


def head(ws, row, labels):
    for i, t in enumerate(labels, 1):
        c = ws.cell(row, i, t)
        c.font = HEAD
        c.fill = HEAD_FILL
        c.alignment = Alignment(horizontal="center" if i > 1 else "left", wrap_text=True)


def main():
    wb = openpyxl.load_workbook(XLSX)

    # ------------------------------------------------------------------ Assumptions
    a = wb["Assumptions"]
    clear(a, 90, 8)
    a["A1"], a["A1"].font = "Assumptions", TITLE
    a["A2"] = "All forecast and valuation inputs. Blue = input. Yellow = my estimate. Each row has a Source ID or EST."
    a["A2"].font = NOTE
    head(a, 4, ["Input", "Value", "Unit", "Source ID", "Note"])
    for row, label, val, fmt, unit, src, note, est in ASSUMPTIONS:
        a.cell(row, 1, label)
        c = a.cell(row, 2, val)
        c.number_format = fmt
        c.font = BLUE
        if est:
            c.fill = EST_FILL
        a.cell(row, 3, unit)
        a.cell(row, 4, src)
        n = a.cell(row, 5, note)
        n.font = NOTE
        n.alignment = Alignment(wrap_text=True, vertical="top")
    a.column_dimensions["A"].width = 52
    a.column_dimensions["B"].width = 14
    a.column_dimensions["C"].width = 9
    a.column_dimensions["D"].width = 10
    a.column_dimensions["E"].width = 110
    A = lambda r: f"Assumptions!$B${r}"

    # ------------------------------------------------------------------ Forecast
    f = wb["Forecast"]
    clear(f, 60, 10)
    f["A1"], f["A1"].font = "Segment driver forecast", TITLE
    f["A2"] = ("Volume by segment × yield by segment = net revenue; margin → EBITDA. FY2026E net revenue is anchored on Adyen's guidance; "
               "volume = H1 actual + Q3 actual + Q4E; segments split as in H1 2026.")
    f["A2"].font = NOTE
    head(f, 4, ["€ m unless stated"] + YEARS + ["Note"])
    R = {}
    rows = [
        ("t", "Years after FY2026E (t)"),
        ("gbase", "Base volume growth before segment spread"),
        ("sec_v", "Volume (€ bn)"), ("vd", "  Digital"), ("vu", "  Unified Commerce"), ("vp", "  Platforms"),
        ("v", "Total volume"), ("vg", "  growth y/y"),
        ("sec_y", "Yield (bps)"), ("yd", "  Digital"), ("yu", "  Unified Commerce"), ("yp", "  Platforms"),
        ("y", "Effective (blended) yield = take rate"),
        ("sec_r", "Net revenue"), ("rd", "  Digital"), ("ru", "  Unified Commerce"), ("rp", "  Platforms"),
        ("nr", "Net revenue"), ("nrg", "  growth y/y"),
        ("sec_p", "Profit and cash items"), ("m", "EBITDA margin"), ("ebitda", "EBITDA"),
        ("dap", "D&A % net revenue"), ("da", "D&A"), ("ebit", "EBIT"),
        ("cxp", "Capex % net revenue"), ("cx", "Capex"), ("nwc", "Change in NWC (excl. merchant funds)"),
        ("sec_f", "Interest on merchant float (below EBITDA; valued separately, F5)"),
        ("ratio", "Merchant float (payables − receivables) ÷ annualised volume"),
        ("dy", "Deposit yield on float"), ("fi", "Finance income on merchant float, pre-tax"),
        ("fit", "  after tax"),
    ]
    for i, (k, lab) in enumerate(rows):
        R[k] = 5 + i
        c = f.cell(R[k], 1, lab)
        if k.startswith("sec"):
            c.font = SECTION
    for k in ("v", "y", "nr", "ebitda", "ebit"):
        f.cell(R[k], 1).font = BOLD

    def put(k, col, formula, fmt=N1):
        c = f[f"{col}{R[k]}"]
        c.value = formula
        c.number_format = fmt

    H = "History!"
    # FY2025A column (B)
    put("v", "B", f"={H}N7+{H}O7")
    put("nr", "B", f"={H}N18+{H}O18")
    put("y", "B", f"=B{R['nr']}/B{R['v']}*10", BPS)
    put("ebitda", "B", f"=({H}N18-{H}N27-{H}N28+{H}N29)+({H}O18-{H}O27-{H}O28+{H}O29)")
    put("m", "B", f"=B{R['ebitda']}/B{R['nr']}", PCT)
    for j, col in enumerate(COLS[1:]):  # C..H = FY2026E..FY2031E
        prev = COLS[j]
        put("t", col, j, "0")
        if j >= 1:
            put("gbase", col, f"={A(16)}-{A(22)}*({col}{R['t']}-1)", PCT)
        # volume
        if j == 0:
            put("v", col, f"={H}P7+{A(25)}+({H}O7-{A(26)})*(1+{A(24)})")
            put("vd", col, f"=C{R['v']}*{H}P8/{H}P7")
            put("vu", col, f"=C{R['v']}*{H}P9/{H}P7")
            put("vp", col, f"=C{R['v']}*{H}P10/{H}P7")
        else:
            put("vd", col, f"={prev}{R['vd']}*(1+{col}{R['gbase']}+{A(31)})")
            put("vu", col, f"={prev}{R['vu']}*(1+{col}{R['gbase']}+{A(32)})")
            put("vp", col, f"={prev}{R['vp']}*(1+{col}{R['gbase']}+{A(33)})")
            put("v", col, f"=SUM({col}{R['vd']}:{col}{R['vp']})")
        put("vg", col, f"={col}{R['v']}/{prev}{R['v']}-1", PCT)
        # net revenue and yields
        if j == 0:
            put("nr", col, f"=B{R['nr']}*(1+{A(23)})")
            put("rd", col, f"=C{R['nr']}*{H}P19/{H}P18")
            put("ru", col, f"=C{R['nr']}*{H}P20/{H}P18")
            put("rp", col, f"=C{R['nr']}*{H}P21/{H}P18")
            for yk, rk, vk in (("yd", "rd", "vd"), ("yu", "ru", "vu"), ("yp", "rp", "vp")):
                put(yk, col, f"={col}{R[rk]}/{col}{R[vk]}*10", BPS)
        else:
            for yk, rk, vk in (("yd", "rd", "vd"), ("yu", "ru", "vu"), ("yp", "rp", "vp")):
                put(yk, col, f"={prev}{R[yk]}*(1-{A(17)})", BPS)
                put(rk, col, f"={col}{R[vk]}*{col}{R[yk]}/10")
            put("nr", col, f"=SUM({col}{R['rd']}:{col}{R['rp']})")
        put("y", col, f"={col}{R['nr']}/{col}{R['v']}*10", BPS)
        put("nrg", col, f"={col}{R['nr']}/{prev}{R['nr']}-1", PCT)
        # margin, D&A, capex, NWC
        if j == 0:
            put("m", col, f"={A(27)}", PCT)
            put("dap", col, f"={A(30)}", PCT)
            put("cxp", col, f"={A(29)}", PCT)
        else:
            put("m", col, f"={A(28)}+({A(18)}-{A(28)})*({col}{R['t']}-1)/4", PCT)
            put("dap", col, f"={A(30)}+({A(20)}-{A(30)})*{col}{R['t']}/5", PCT)
            put("cxp", col, f"={A(19)}", PCT)
        put("ebitda", col, f"={col}{R['nr']}*{col}{R['m']}")
        put("da", col, f"={col}{R['nr']}*{col}{R['dap']}")
        put("ebit", col, f"={col}{R['ebitda']}-{col}{R['da']}")
        put("cx", col, f"={col}{R['nr']}*{col}{R['cxp']}")
        put("nwc", col, f"={A(21)}*({col}{R['nr']}-{prev}{R['nr']})")
        # float income
        put("ratio", col, f"=$C${R['ratio']}" if j else f"=({H}P45-{H}P46)/({H}P7*2*1000)", "0.000%")
        put("dy", col, (f"={H}P33*2/AVERAGE({H}O44,{H}P44)" if j == 0 else f"=$C${R['dy']}+({A(34)}-$C${R['dy']})*{col}{R['t']}/5"), PCT2)
        put("fi", col, f"={col}{R['ratio']}*{col}{R['v']}*1000*{col}{R['dy']}")
        put("fit", col, f"={col}{R['fi']}*(1-{A(13)})")
    notes = {
        "v": "FY26E = H1 actual + Q3 actual + Q4E (Q4 2025 = H2 2025 − Q3 2025, grown at Q4 growth input)",
        "nr": "FY26E = FY25 × (1 + guidance growth); later years = Σ segment volume × yield",
        "y": "Take rate: Adyen's term (net revenue ÷ volume). Falls with tiering; F3 floor ≈ 7 bps",
        "m": "FY26E 50% guided; FY27E held; FY28E–31E linear to FY31E input",
        "cx": "7% in 2026 (guided), then 5%",
        "nwc": "Method: % of the year's rise in net revenue; merchant balances excluded (they are the merchants' money)",
        "fi": "Interest on the merchant float. Interest on own cash is not forecast: own cash is added at face value in the DCF bridge",
    }
    for k, t in notes.items():
        n = f.cell(R[k], 9, t)
        n.font = NOTE
    f.column_dimensions["A"].width = 56
    for col in COLS:
        f.column_dimensions[col].width = 12
    f.column_dimensions["I"].width = 90
    f.freeze_panes = "B5"

    # ------------------------------------------------------------------ WACC
    w = wb["WACC"]
    clear(w, 40, 8)
    w["A1"], w["A1"].font = "WACC", TITLE
    w["A2"] = "Cost of equity from CAPM; beta regressed on a stated index and window, cross-checked against shorter windows and third-party figures."
    w["A2"].font = NOTE
    head(w, 4, ["Item", "Value", "Source / note"])
    wrows = [
        (5, "Risk-free rate", f"={A(8)}", PCT2, "10-year Bund, S9 (re-pull on valuation day)"),
        (6, "Equity risk premium", f"={A(9)}", PCT2, "Damodaran implied ERP, 1 Oct 2026 (S9)"),
        (7, "Beta used", f"={A(10)}", "0.00", "Blume-adjusted 5-year weekly beta vs Euro Stoxx 50 (S9b); see below"),
        (8, "Cost of equity", "=B5+B7*B6", PCT2, "CAPM: risk-free + beta × ERP"),
        (9, "After-tax cost of debt", f"={A(12)}*(1-{A(13)})", PCT2, "Shown for completeness; weight is zero"),
        (10, "Weight of equity", 1, "0%", "No financial debt; lease liabilities are deducted as debt in the DCF bridge instead"),
        (12, "WACC", "=B10*B8+(1-B10)*B9", PCT2, "Discount rate for FCFF and float income"),
    ]
    for r, lab, v, fmt, note in wrows:
        w.cell(r, 1, lab)
        c = w.cell(r, 2, v)
        c.number_format = fmt
        if r == 10:
            c.font = BLUE
        w.cell(r, 3, note).font = NOTE
    w["A12"].font = BOLD
    w["B12"].fill = KEY_FILL
    w["A15"] = "Beta evidence (weekly log returns; script 01-model/build/beta_regression.py; data/extracted/beta-prices-weekly.csv)"
    w["A15"].font = SECTION
    head(w, 16, ["Measure", "Beta", "Note"])
    bt = [
        ("Adyen vs Euro Stoxx 50, 5 years, raw", 1.671, "se 0.175, R² 0.26, 260 weeks"),
        ("  Blume-adjusted (0.67 × raw + 0.33): USED", 1.450, "Pulls the raw estimate toward 1; standard practice"),
        ("Adyen vs Euro Stoxx 50, 2 years, raw", 1.435, "se 0.237, 104 weeks"),
        ("  Blume-adjusted", 1.292, "Close to StockCharts' 1.29 for the US line"),
        ("Third-party figures (secondary, not reproduced): Yahoo 2.11 (US OTC line), TradingView 1.76 (1y), Simply Wall St 1.48", None, "Window and index differ; shown only to bracket the range"),
    ]
    for i, (lab, v, note) in enumerate(bt):
        r = 17 + i
        w.cell(r, 1, lab)
        if v is not None:
            c = w.cell(r, 2, v)
            c.number_format = "0.000"
            c.font = BLUE
        w.cell(r, 3, note).font = NOTE
    w["A23"] = "Cost of equity at beta 1.29 / 1.45 / 1.67:"
    w["B23"] = "=B5+1.292*B6"
    w["C23"] = "=B5+B7*B6"
    w["D23"] = "=B5+1.671*B6"
    for c in ("B23", "C23", "D23"):
        w[c].number_format = PCT2
    w["A25"] = "Peer-beta cross-check (unlever, relever): Phase 4, with the comps."
    w["A25"].font = NOTE
    w.column_dimensions["A"].width = 60
    w.column_dimensions["B"].width = 12
    w.column_dimensions["C"].width = 70

    # ------------------------------------------------------------------ DCF
    d = wb["DCF"]
    clear(d, 60, 10)
    d["A1"], d["A1"].font = "DCF (FCFF)", TITLE
    d["A2"] = ("FCFF = EBIT × (1 − t) + D&A − capex − ΔNWC, counted from 1 Jul 2026 (FY2026E column = H2 only). Mid-period discounting from the 30 Jun 2026 balance sheet; "
               "value rolled forward to the valuation date. Merchant funds excluded from NWC and net cash.")
    d["A2"].font = NOTE
    head(d, 4, ["€ m", "H2 2026E", "FY2027E", "FY2028E", "FY2029E", "FY2030E", "FY2031E"])
    FC = "CDEFGH"  # forecast columns FY26E..FY31E; DCF columns B..G
    DR = dict(ebitda=5, da=6, ebit=7, tax=8, nopat=9, da2=10, cx=11, nwc=12, fcff=13, time=14, df=15, pv=16, fi=17, pvfi=18)
    labels = {5: "EBITDA", 6: "D&A", 7: "EBIT", 8: "Tax on EBIT", 9: "NOPAT", 10: "+ D&A", 11: "− Capex", 12: "− Change in NWC",
              13: "FCFF", 14: "Years from 30 Jun 2026 (mid-period)", 15: "Discount factor", 16: "PV of FCFF",
              17: "Float income after tax (FY26E: half-year)", 18: "PV of float income"}
    for r, t in labels.items():
        d.cell(r, 1, t)
    for r in (13, 16):
        d.cell(r, 1).font = BOLD
    for i, col in enumerate("BCDEFG"):
        fc = FC[i]
        if i == 0:
            d[f"{col}5"] = f"=Forecast!C{R['ebitda']}-{H}P30"
            d[f"{col}6"] = f"=Forecast!C{R['da']}-{H}P31"
            d[f"{col}11"] = f"=-(Forecast!C{R['cx']}-{H}P40)"
            d[f"{col}12"] = f"=-Forecast!C{R['nwc']}*(1-{H}P18/Forecast!C{R['nr']})"
            d[f"{col}14"] = 0.25
            d[f"{col}17"] = f"=Forecast!C{R['fit']}/2"
        else:
            d[f"{col}5"] = f"=Forecast!{fc}{R['ebitda']}"
            d[f"{col}6"] = f"=Forecast!{fc}{R['da']}"
            d[f"{col}11"] = f"=-Forecast!{fc}{R['cx']}"
            d[f"{col}12"] = f"=-Forecast!{fc}{R['nwc']}"
            d[f"{col}14"] = i
            d[f"{col}17"] = f"=Forecast!{fc}{R['fit']}"
        d[f"{col}7"] = f"={col}5-{col}6"
        d[f"{col}8"] = f"=-{col}7*{A(13)}"
        d[f"{col}9"] = f"={col}7+{col}8"
        d[f"{col}10"] = f"={col}6"
        d[f"{col}13"] = f"={col}9+{col}10+{col}11+{col}12"
        d[f"{col}15"] = f"=1/(1+WACC!$B$12)^{col}14"
        d[f"{col}16"] = f"={col}13*{col}15"
        d[f"{col}18"] = f"={col}17*{col}15"
        for r in range(5, 19):
            d[f"{col}{r}"].number_format = "0.00" if r == 14 else ("0.0000" if r == 15 else N1)
    S = {}
    summ = [
        ("sumpv", "Sum of PV of FCFF", "=SUM(B16:G16)", N1),
        ("tv", "Terminal value, Gordon growth (at end FY2031E)", f"=G13*(1+{A(14)})/(WACC!B12-{A(14)})", N1),
        ("pvtv", "PV of terminal value (discounted 5.0 years: flows arrive mid-year)", "=B{tv}/(1+WACC!B12)^5", N1),
        ("tvx", "Terminal value, exit multiple (cross-check)", f"=Forecast!H{R['ebitda']}*{A(15)}", N1),
        ("pvtvx", "PV of exit-multiple terminal value (5.5 years)", "=B{tvx}/(1+WACC!B12)^5.5", N1),
        ("ev", "Enterprise value of operations (Gordon)", "=B{sumpv}+B{pvtv}", N1),
        ("pvfi", "PV of float income, explicit years", "=SUM(B18:G18)", N1),
        ("tvfi", "Float income terminal value (Gordon growth)", f"=G17*(1+{A(14)})/(WACC!B12-{A(14)})", N1),
        ("pvtvfi", "PV of float income terminal value (5.0 years)", "=B{tvfi}/(1+WACC!B12)^5", N1),
        ("cash", "+ Own cash, pro forma for acquisitions (excl. merchant funds)", f"={A(35)}", N1),
        ("lease", "− Lease liabilities", f"=-{A(36)}", N1),
        ("eq0", "Equity value at 30 Jun 2026", "=B{ev}+B{pvfi}+B{pvtvfi}+B{cash}+B{lease}", N1),
        ("roll", "Roll-forward factor to valuation date (at WACC)", f"=(1+WACC!B12)^(({A(5)}-{A(37)})/365)", "0.0000"),
        ("eq", "Equity value at valuation date", "=B{eq0}*B{roll}", N1),
        ("vps", "Value per share (€)", f"=B{{eq}}/{A(7)}", "0.00"),
        ("up", "Upside vs share price", f"=B{{vps}}/{A(6)}-1", PCT),
        ("tvpct", "Terminal value % of EV", "=B{pvtv}/B{ev}", PCT),
        ("fipct", "F5: interest-dependent value (float income) % of equity value", "=(B{pvfi}+B{pvtvfi})*B{roll}/B{eq}", PCT),
        ("vpsx", "Value per share, exit-multiple cross-check (€)", f"=(B{{sumpv}}+B{{pvtvx}}+B{{pvfi}}+B{{pvtvfi}}+B{{cash}}+B{{lease}})*B{{roll}}/{A(7)}", "0.00"),
        ("impl", "Market EV of operations implied by price (€ m)", f"={A(6)}*{A(7)}/B{{roll}}-B{{pvfi}}-B{{pvtvfi}}-B{{cash}}-B{{lease}}", N1),
        ("wg", "WACC − terminal growth (must be > 0)", f"=WACC!B12-{A(14)}", PCT2),
    ]
    for i, (k, *_r) in enumerate(summ):
        S[k] = 20 + i
    for k, lab, fm, fmt in summ:
        r = S[k]
        d.cell(r, 1, lab)
        c = d.cell(r, 2, fm.format(**S))
        c.number_format = fmt
    for k in ("vps", "eq", "ev"):
        d.cell(S[k], 1).font = BOLD
    d.cell(S["vps"], 2).fill = KEY_FILL
    d.cell(S["vps"], 2).font = BOLD
    d[f"A{S['wg'] + 2}"] = ("Float income is interest Adyen earns on merchants' money in transit. It sits below EBITDA, so it is valued here separately from operations "
                            "(F5) and falls if rates fall. Interest on own cash is not forecast: own cash is added at face value.")
    d[f"A{S['wg'] + 2}"].font = NOTE
    d[f"A{S['wg'] + 3}"] = "Gordon growth is the selected method; the exit multiple (Phase 4 comps) is a cross-check."
    d[f"A{S['wg'] + 3}"].font = NOTE
    d.column_dimensions["A"].width = 66
    for col in "BCDEFG":
        d.column_dimensions[col].width = 12

    # ------------------------------------------------------------------ Checks
    c = wb["Checks"]
    vps = f"DCF!B{S['vps']}"
    c["B7"] = f'=IF(B9="","PENDING",IF(ABS(B9-{vps})<0.01,"OK","FAIL"))'
    c["A7"] = "Independent DCF check matches the DCF tab (script value in B9, tolerance €0.01)"
    c["A9"] = "Value per share from 01-model/check/dcf_check.py (paste from the script output)"
    base = c["A13"]
    new = [
        (14, "WACC exceeds terminal growth (Gordon formula valid)", f'=IF(DCF!B{S["wg"]}>0.005,"OK","FAIL")'),
        (15, "Segment volumes tie: FY2026E total = H1 actual + Q3 actual + Q4E; implied Q4 net revenue growth between 15% and 30%",
         f'=IF(AND(ABS(Forecast!C{R["v"]}-SUM(Forecast!C{R["vd"]}:C{R["vp"]}))<0.001,(Forecast!C{R["nr"]}-History!P18-738.1)/(History!O18-598.4)-1>0.15,(Forecast!C{R["nr"]}-History!P18-738.1)/(History!O18-598.4)-1<0.30),"OK","FAIL")'),
        (16, "FY2026E EBITDA margin on the Forecast tab = Adyen's guided 50%", f'=IF(ABS(Forecast!C{R["m"]}-0.5)<0.0001,"OK","FAIL")'),
        (17, "Own cash on History (H1 2026) within €10m of Adyen's stated €4.9bn; pro forma input within €400m below it",
         f'=IF(AND(ABS(History!P48-4900)<10,Assumptions!B35<History!P48,Assumptions!B35>History!P48-400),"OK","FAIL")'),
    ]
    for r, lab, fm in new:
        c[f"A{r}"] = lab
        c[f"B{r}"] = fm
        c[f"A{r}"]._style = base._style
        c[f"B{r}"]._style = c["B13"]._style
    c["A18"] = "Overall"
    c["A18"]._style = c["A14"]._style if False else base._style
    c["A18"].font = BOLD
    c["B18"] = '=IF(COUNTIF(B5:B17,"FAIL")>0,"FAIL",IF(COUNTIF(B5:B17,"PENDING")>0,"PENDING","OK"))'
    c["B18"]._style = c["B13"]._style
    c["B18"].font = BOLD

    # ------------------------------------------------------------------ Sources, Start here
    so = wb["Sources"]
    last = so.max_row
    adds = [
        ("S9", "Risk-free rate (10y Bund ~3.3%, mid-Nov 2026) and equity risk premium (Damodaran implied 4.20%, 1 Oct 2026)", "Trading Economics; NYU Stern (Damodaran)",
         "https://tradingeconomics.com/germany/government-bond-yield · https://pages.stern.nyu.edu/~adamodar/", "7 Dec 2026", "Secondary market data", "Re-pull on valuation day"),
        ("S9b", "Weekly closes: Adyen (ADYEN.AS) and Euro Stoxx 50, Dec 2021 to 30 Nov 2026, for the beta regression", "Yahoo Finance",
         "https://finance.yahoo.com/quote/ADYEN.AS", "7 Dec 2026", "Secondary market data", "In data/extracted/beta-prices-weekly.csv"),
    ]
    have = {so.cell(r, 1).value: r for r in range(5, last + 1)}
    for row in adds:  # idempotent: update in place if the ID is already there, else append
        r = have.get(row[0])
        if r is None:
            last += 1
            r = last
        for j, v in enumerate(row, 1):
            so.cell(r, j, v)
    st = wb["Start here"]
    st["A3"] = ("Status: Phases 1–3 done (History, Yield bridge, Costs, Pricing break-even, Forecast, DCF, WACC). "
                "Reverse DCF, comps, scenarios and sensitivities come in Phase 4.")
    # F5 now measured on equity value (Phase 3); Checks B9 takes the independent script's value
    fd = wb["Findings & actions"]
    fd["B9"] = "Interest-dependent share of equity value: PV of float income ÷ equity value (DCF)"
    fd["C9"] = f"=DCF!B{S['fipct']}"
    fd["C9"].number_format = "0.0%"
    fd["D9"] = ('="Proxy (Phase 1): "&TEXT(History!P69,"0%")&" of LTM net income; finance income = "&TEXT(History!P65,"0.0%")'
                '&" of H1 26 pre-tax profit"')
    fd["I9"] = "DCF"
    import importlib.util
    spec = importlib.util.spec_from_file_location("dcf_check", ROOT / "01-model" / "check" / "dcf_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    c["B9"] = round(mod.run(XLSX)["vps"], 4)
    c["B9"].font = BLUE
    c["B9"].number_format = "0.0000"
    wb.save(XLSX)
    print("saved; DCF value per share cell:", vps, "| forecast rows:", R)


if __name__ == "__main__":
    main()
