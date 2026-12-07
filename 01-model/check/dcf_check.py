"""Independent check of the valuation model, in plain Python.

Reads only hard-coded numbers from adyen-model.xlsx (the blue inputs on Assumptions and Scenarios, Adyen's reported
figures on History, the weekly prices on WACC) and rebuilds the forecast, the WACC and the DCF without any Excel
formula. Used two ways:

    python3 01-model/check/dcf_check.py      # prints value per share, scenario values, reverse-DCF results

and by 01-model/build/build_model.py, which pastes the three solved numbers into the workbook (the price-implied
growth, the break-even WACC and the scenario values). The Checks tab then proves the workbook agrees.
"""
import json
import math
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
XLSX = ROOT / "01-model" / "adyen-model.xlsx"
CELLS = ROOT / "01-model" / "build" / "cells.json"
SCEN_ROWS = {"g27": 6, "dec": 7, "m31": 8, "capex_ss": 9}


def read(path=XLSX):
    wb = openpyxl.load_workbook(path)
    cells = json.loads(CELLS.read_text())

    def v(key):
        sh, c = cells[key].split("!")
        return wb[sh][c].value

    h = wb["History"]
    H = lambda row, col: float(h[f"{col}{row}"].value)
    I = {k: v(k) for k in ("price", "shares", "own_cash", "leases", "rf", "erp", "tax", "tg", "q3_26", "q3_25", "q4_g",
                           "nr_g26", "m26", "capex26", "da26", "scen", "fade", "m27", "da31", "nwc", "dyT")}
    I["days"] = (v("val_date") - v("bs_date")).days
    # History: N = H1 2025, O = H2 2025, P = H1 2026. Rows: 7 volume, 18 net revenue, 30 EBITDA, 31 D&A,
    # 25+26 staff (wages, social), 28 other costs, 29 other income, 33 finance income, 40 capex, 44 total cash, 45 payables to merchants, 46 receivables from merchants
    I["vol_h1_25"], I["vol_h2_25"], I["vol_h1_26"] = H(7, "N"), H(7, "O"), H(7, "P")
    I["nr25"] = H(18, "N") + H(18, "O")
    # EBITDA (row 30) is a formula on History, so rebuild it: net revenue − staff − other costs + other income
    I["h1_ebitda"] = H(18, "P") - H(25, "P") - H(26, "P") - H(28, "P") + H(29, "P")
    I["h1_da"], I["h1_capex"] = H(31, "P"), H(40, "P")
    I["float_pct"] = (H(45, "P") - H(46, "P")) / (H(7, "P") * 2 * 1000)  # € m ÷ (€ bn × 1,000)
    I["dy0"] = H(33, "P") * 2 / ((H(44, "P") + H(44, "O")) / 2)
    sc = wb["Scenarios"]
    I["cases"] = [{k: float(sc[f"{col}{r}"].value) for k, r in SCEN_ROWS.items()} for col in "BCD"]
    # WACC: beta regressed on weekly log returns
    w = wb["WACC"]
    px = [(w[f"F{r}"].value, w[f"G{r}"].value) for r in range(7, w.max_row + 1) if isinstance(w[f"F{r}"].value, (int, float))]
    ra = [math.log(px[i][0] / px[i - 1][0]) for i in range(1, len(px))]
    rm = [math.log(px[i][1] / px[i - 1][1]) for i in range(1, len(px))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    I["beta_raw"] = sum((a - ma) * (b - mm) for a, b in zip(ra, rm)) / sum((b - mm) ** 2 for b in rm)
    I["wacc"] = I["rf"] + (0.67 * I["beta_raw"] + 0.33) * I["erp"]
    return I


def cash_flows(I, case, g27=None):
    """Seven-year forecast -> the six cash flows the DCF discounts (H2 2026E, FY2027E..FY2031E)."""
    g27 = case["g27"] if g27 is None else g27
    t = I["tax"]
    vol = [I["vol_h1_25"] + I["vol_h2_25"],
           I["vol_h1_26"] + I["q3_26"] + (I["vol_h2_25"] - I["q3_25"]) * (1 + I["q4_g"])]
    nr = [I["nr25"], I["nr25"] * (1 + I["nr_g26"])]
    tr = [None, nr[1] / vol[1] * 10]
    for k in range(5):  # FY2027..FY2031
        vol.append(vol[-1] * (1 + g27 - k * I["fade"]))
        tr.append(tr[-1] * (1 - case["dec"]))
        nr.append(vol[-1] * tr[-1] / 10)
    m = [None, I["m26"], I["m27"]] + [I["m27"] + (case["m31"] - I["m27"]) * k / 4 for k in (1, 2, 3, 4)]
    dap = [None] + [I["da26"] + (I["da31"] - I["da26"]) * k / 5 for k in range(6)]
    cxp = [None, I["capex26"]] + [case["capex_ss"]] * 5
    dy = [None] + [I["dy0"] + (I["dyT"] - I["dy0"]) * k / 5 for k in range(6)]
    cf = []
    for y in range(1, 7):
        ebitda, da, capex = nr[y] * m[y], nr[y] * dap[y], nr[y] * cxp[y]
        dnwc = I["nwc"] * (nr[y] - nr[y - 1])
        fia = vol[y] * I["float_pct"] * 1000 * dy[y] * (1 - t)
        if y == 1:  # H2 2026 = FY2026 less the H1 actual; working capital and float interest halved
            ebitda, da, capex, dnwc, fia = ebitda - I["h1_ebitda"], da - I["h1_da"], capex - I["h1_capex"], dnwc / 2, fia / 2
        cf.append((ebitda - da) * (1 - t) + da - capex - dnwc + fia)
    return cf, vol


def value(I, cf, w=None, g=None):
    w = I["wacc"] if w is None else w
    g = I["tg"] if g is None else g
    ts = [0.25, 1, 2, 3, 4, 5]
    pv = sum(c / (1 + w) ** t for c, t in zip(cf, ts))
    tv = cf[-1] * (1 + g) / (w - g) / (1 + w) ** 5.5
    return (pv + tv + I["own_cash"] - I["leases"]) * (1 + w) ** (I["days"] / 365) / I["shares"]


def solve(f, lo, hi, tol=1e-12):
    flo = f(lo)
    for _ in range(200):
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2


def solve_all(path=XLSX):
    I = read(path)
    base = I["cases"][1]
    scen = [value(I, cash_flows(I, c)[0]) for c in I["cases"]]
    sel = I["cases"][int(I["scen"]) - 1]
    vps = value(I, cash_flows(I, sel)[0])
    g_imp = solve(lambda g: value(I, cash_flows(I, base, g)[0]) - I["price"], -0.05, 0.40)
    cf_base = cash_flows(I, base)[0]
    w_imp = solve(lambda w: value(I, cf_base, w=w) - I["price"], I["tg"] + 0.005, 0.30)
    vol_imp = cash_flows(I, base, g_imp)[1]
    vol_base = cash_flows(I, base)[1]
    cagr = lambda v: (v[6] / v[1]) ** (1 / 5) - 1
    return {"vps": vps, "wacc": I["wacc"], "beta_raw": I["beta_raw"], "scen": scen,
            "target": sum(p * s for p, s in zip((0.3, 0.5, 0.2), scen)),
            "implied_g27": g_imp, "implied_cagr": cagr(vol_imp), "base_cagr": cagr(vol_base), "implied_wacc": w_imp}


if __name__ == "__main__":
    r = solve_all()
    for k, v in r.items():
        print(f"{k:14s}", [round(x, 2) for x in v] if isinstance(v, list) else round(v, 4))
