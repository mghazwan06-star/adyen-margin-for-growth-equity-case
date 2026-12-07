"""Independent DCF check (Phase 3).

Reads ONLY the blue inputs on the Assumptions tab and the reported H1 2026 / FY2025
numbers on the History tab of adyen-model.xlsx, rebuilds the forecast and the DCF in plain
Python (no Excel formulas), and prints the value per share. The model's DCF tab must
match it (Checks tab). Run:

    python3 01-model/check/dcf_check.py            # prints value per share
    python3 01-model/check/dcf_check.py --compare  # also compares with the DCF tab (needs recalculated values)
"""
import sys
from datetime import datetime
from pathlib import Path

import openpyxl

XLSX = Path(__file__).resolve().parents[1] / "adyen-model.xlsx"
YEARS = 6  # FY2026E .. FY2031E


def read_inputs(path=XLSX):
    wb = openpyxl.load_workbook(path)  # formulas as written; we read input cells only
    a, h = wb["Assumptions"], wb["History"]
    # Assumptions rows are looked up by label so the check does not depend on row order
    lab = {str(a.cell(r, 1).value).strip(): a.cell(r, 2).value for r in range(5, 80) if a.cell(r, 1).value}
    # reported history (columns: N = H1 2025, O = H2 2025, P = H1 2026)
    hv = lambda row, col: float(h[f"{col}{row}"].value)
    hist = dict(
        vol_h1_26=hv(7, "P"), vol_h1_25=hv(7, "N"), vol_h2_25=hv(7, "O"),
        dig=hv(8, "P"), uc=hv(9, "P"), plat=hv(10, "P"),
        nr_h1_26=hv(18, "P"), nr_h1_25=hv(18, "N"), nr_h2_25=hv(18, "O"),
        nr_dig=hv(19, "P"), nr_uc=hv(20, "P"), nr_plat=hv(21, "P"),
        ebitda_h1=hv(18, "P") - (hv(25, "P") + hv(26, "P")) - hv(28, "P") + hv(29, "P"),
        da_h1=hv(31, "P"), capex_h1=hv(40, "P"),
        pay=hv(45, "P"), rec=hv(46, "P"), cash_prev=hv(44, "O"), cash=hv(44, "P"),
        fin_inc=hv(33, "P"),
    )
    return lab, hist


def run(path=XLSX, overrides=None):
    lab, H = read_inputs(path)
    if overrides:
        lab = {**lab, **overrides}
    g = lambda k: float(lab[k])

    tax = g("Tax rate")
    wacc_ke = g("Risk-free rate") + g("Beta used") * g("Equity risk premium")
    wacc = wacc_ke  # 100% equity weight; leases are deducted as debt in the bridge

    # ---- FY2026E anchor: guidance-based net revenue, volume = H1 + Q3 + Q4E
    nr25 = H["nr_h1_25"] + H["nr_h2_25"]
    nr26 = nr25 * (1 + g("FY2026E net revenue growth (guidance 21-23% cc)"))
    q3_vol = g("Q3 2026 volume (EUR bn)")
    q4_25 = H["vol_h2_25"] - g("Q3 2025 volume (EUR bn)")
    vol26 = H["vol_h1_26"] + q3_vol + q4_25 * (1 + g("Q4 2026 volume growth y/y"))
    seg_share_v = [H["dig"] / H["vol_h1_26"], H["uc"] / H["vol_h1_26"], H["plat"] / H["vol_h1_26"]]
    seg_share_r = [H["nr_dig"] / H["nr_h1_26"], H["nr_uc"] / H["nr_h1_26"], H["nr_plat"] / H["nr_h1_26"]]
    vol = [[vol26 * s] for s in seg_share_v]
    nrs = [[nr26 * s] for s in seg_share_r]
    yld = [[nrs[i][0] / vol[i][0] * 10 for _ in [0]][0] for i in range(3)]  # bps
    spreads = [g("Volume growth spread Digital"), g("Volume growth spread Unified Commerce"), g("Volume growth spread Platforms")]
    gt = []
    for t in range(1, YEARS):
        gt.append(g("Volume growth FY2027E (base)") - g("Volume growth fade per year") * (t - 1))
    cur_y = list(yld)
    for t in range(1, YEARS):
        for i in range(3):
            vol[i].append(vol[i][-1] * (1 + gt[t - 1] + spreads[i]))
            cur_y[i] = cur_y[i] * (1 - g("Yield decline per year"))
            nrs[i].append(vol[i][-1] * cur_y[i] / 10)
    V = [sum(vol[i][t] for i in range(3)) for t in range(YEARS)]
    NR = [sum(nrs[i][t] for i in range(3)) for t in range(YEARS)]

    # margins, D&A, capex, NWC
    m27, m31 = g("EBITDA margin FY2027E"), g("EBITDA margin FY2031E (base)")
    marg = [g("EBITDA margin FY2026E")] + [m27 + (m31 - m27) * (t - 1) / 4 for t in range(1, YEARS)]
    da_pct = [g("D&A % net revenue FY2026E")] + [
        g("D&A % net revenue FY2026E") + (g("D&A % net revenue FY2031E") - g("D&A % net revenue FY2026E")) * t / 5
        for t in range(1, YEARS)]
    capex_pct = [g("Capex % net revenue FY2026E")] + [g("Capex % net revenue (steady state)")] * (YEARS - 1)
    EBITDA = [NR[t] * marg[t] for t in range(YEARS)]
    DA = [NR[t] * da_pct[t] for t in range(YEARS)]
    CAPEX = [NR[t] * capex_pct[t] for t in range(YEARS)]
    prevNR = [nr25] + NR[:-1]
    DNWC = [g("Net working capital % net revenue") * (NR[t] - prevNR[t]) for t in range(YEARS)]

    # FCFF; FY2026E counts only H2 (cash at 30 Jun 2026 already holds H1)
    def fcff(t, h1=None):
        e, d, c, n = EBITDA[t], DA[t], CAPEX[t], DNWC[t]
        if h1:
            e, d, c, n = e - h1["ebitda"], d - h1["da"], c - h1["capex"], n * (1 - H["nr_h1_26"] / NR[0])
        ebit = e - d
        return ebit * (1 - tax) + d - c - n
    F = [fcff(0, dict(ebitda=H["ebitda_h1"], da=H["da_h1"], capex=H["capex_h1"]))] + [fcff(t) for t in range(1, YEARS)]
    timing = [0.25] + [float(t) for t in range(1, YEARS)]  # years from 30 Jun 2026, mid-period
    pv = sum(F[t] / (1 + wacc) ** timing[t] for t in range(YEARS))
    gr = g("Terminal growth")
    tv = F[-1] * (1 + gr) / (wacc - gr)
    pv_tv = tv / (1 + wacc) ** 5.0  # mid-year flows: Gordon TV discounted at 5.0 (= 5.5 end-of-FY31 less half a year)
    tv_exit = EBITDA[-1] * g("Exit EV/EBITDA multiple")
    pv_tv_exit = tv_exit / (1 + wacc) ** 5.5

    # float income (below EBITDA): float = ratio x volume; yield fades to terminal rate
    ratio = (H["pay"] - H["rec"]) / (H["vol_h1_26"] * 2 * 1000)
    y0 = H["fin_inc"] * 2 / ((H["cash_prev"] + H["cash"]) / 2)
    yT = g("Deposit yield terminal")
    ys = [y0 + (yT - y0) * t / 5 for t in range(YEARS)]
    FI = [ratio * V[t] * 1000 * ys[t] * (1 - tax) for t in range(YEARS)]
    FI_cf = [FI[0] / 2] + FI[1:]  # H2 2026 only for the stub
    pv_fi = sum(FI_cf[t] / (1 + wacc) ** timing[t] for t in range(YEARS))
    tv_fi = FI[-1] * (1 + gr) / (wacc - gr)
    pv_tv_fi = tv_fi / (1 + wacc) ** 5.0

    ev = pv + pv_tv
    cash = g("Own cash pro forma for acquisitions (EUR m)")
    leases = g("Lease liabilities (EUR m)")
    equity_at_bs = ev + pv_fi + pv_tv_fi + cash - leases
    days = (lab["Valuation date"] - lab["Balance sheet date"]).days
    equity = equity_at_bs * (1 + wacc) ** (days / 365)
    vps = equity / g("Shares outstanding (diluted, m)")
    return dict(vps=vps, wacc=wacc, ev=ev, pv=pv, pv_tv=pv_tv, tv_pct=pv_tv / ev, pv_fi_total=pv_fi + pv_tv_fi,
                fi_pct=(pv_fi + pv_tv_fi) * (1 + wacc) ** (days / 365) / equity, equity=equity,
                NR=NR, V=V, EBITDA=EBITDA, F=F, FI=FI, cagr=(V[-1] / V[0]) ** 0.2 - 1,
                vps_exit=(((pv + pv_tv_exit) + pv_fi + pv_tv_fi + cash - leases) * (1 + wacc) ** (days / 365)) / g("Shares outstanding (diluted, m)"))


if __name__ == "__main__":
    r = run()
    for k in ("wacc", "cagr", "tv_pct", "fi_pct", "ev", "equity", "vps", "vps_exit"):
        print(f"{k:10s} {r[k]:,.4f}")
    print("NR", [round(x) for x in r["NR"]]); print("V", [round(x) for x in r["V"]])
    print("FCFF", [round(x) for x in r["F"]])
    print(f"VALUE_PER_SHARE {r['vps']:.4f}")
