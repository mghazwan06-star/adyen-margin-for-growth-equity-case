"""Equity research report: report/adyen-equity-research.pdf, built from the recalculated workbook.

    python3 01-model/build/report.py <values.json> [--png <dir>] [--audit]

values.json is written by 01-model/check/recalc_values.py, so every number in the report is the workbook's own.
Named cells (price, vps, target, ...) are looked up through cells.json, which build_model.py writes.
Pages are HTML with inline SVG exhibits (house style in report_kit.py), printed to an A4 PDF by headless Chrome.
--png renders each page to a PNG (for review and the README). --audit prints a layout report: how full each page
is, any overflow, and any chart label that leaves its chart or collides with another label.
"""
import csv
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from report_kit import *  # noqa: E402,F401,F403
import report_kit as K  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "report"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CELLS = json.loads((Path(__file__).parent / "cells.json").read_text())

V = {}
HALVES = [f"H{h} {y}" for y in range(2019, 2027) for h in (1, 2)][:15]
HL = [f"H{h} ’{y % 100}" for y in range(2019, 2027) for h in (1, 2)][:15]
YF = ["FY25A", "FY26E", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E"]
SEC = {}          # section key -> page number (filled on the first pass, used by the contents page)


# ----------------------------------------------------------------------------------------------- data helpers

def S(sheet, cell):
    return V.get(f"{sheet}!{cell}")


def N(key):
    """A named cell from cells.json."""
    return V.get(CELLS[key].replace("$", ""))


def col(i):
    s = ""
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def hist(r):
    return [S("History", f"{col(c)}{r}") for c in range(2, 17)]


def fy(r):
    h = hist(r)
    return [h[2 * k] + h[2 * k + 1] for k in range(7)]


def fc(r):
    """Forecast row, FY2025A..FY2031E."""
    return [S("Forecast", f"{c}{r}") for c in "BCDEFGH"]


def rv(r):
    """Reverse DCF row, FY2026E..FY2031E."""
    return [S("Reverse DCF", f"{c}{r}") for c in "CDEFGH"]


def mark(key):
    SEC[key] = len(PAGES) + 1


def numbers():
    g = {k: N(k) for k in ("price", "vps", "target", "rating", "shares", "tg", "own_cash", "leases")}
    g["up"] = N("sc_up")
    g["ci"], g["cb"], g["gap"] = N("rv_cagr"), N("rv_base"), N("rv_gap")
    g["wacc"], g["flip"] = N("w_wacc"), N("rv_w")
    g["bear"], g["base"], g["bull"] = (S("Scenarios", f"{c}14") for c in "BCD")
    g["mcap"] = g["price"] * g["shares"]
    g["ev"] = N("cp_ev") * 1000
    g["f2"] = S("Yield bridge", "D34")
    g["be"], g["egr"] = N("be_1bp"), N("be_g")
    g["f4"] = S("Costs", "B56")
    g["f5"] = N("d_float")
    g["fi"] = S("History", "P65")
    return g


# ----------------------------------------------------------------------------------------------- 0 cover

def logo_svg(width):
    """Adyen's official logo (Wikimedia Commons, Adyen_Logo_2025.svg), cropped to the wordmark."""
    src = (Path(__file__).parent / "assets" / "adyen-logo.svg").read_text()
    paths = "".join(re.findall(r"<path[^>]*/>", src)).replace('class="st0"', 'fill="#00d16a"')
    return (f'<svg width="{width}" height="{width * 44 / 136:.1f}" viewBox="36 26 136 44" '
            f'xmlns="http://www.w3.org/2000/svg">{paths}</svg>')


def p_cover(g):
    mark("cover")
    cell = lambda a, b, big=False: (f'<div style="padding:12px 0 10px;border-top:2px solid {INK}">'
                                    f'<div style="font-size:9.4px;color:{INK2}">{a}</div>'
                                    f'<div style="font-size:{22 if big else 19}px;font-weight:700;color:{HOUSE if big else INK};'
                                    f'margin-top:3px">{b}</div></div>')
    finds = [(f"The price implies {p(g['ci'])} volume growth a year to 2031; we forecast {p(g['cb'])}.", "Thesis 1, F1"),
             (f"{p(g['f2'], 0)} of the take-rate fall is volume tiering, and the tiers pay back {N('be_x'):.1f} times.", "Thesis 2, F2–F3"),
             (f"{p(g['f4'], 0)} of the 2026 margin cut is recurring; we model {p(N('m31'), 0)} by 2031, not 55%.", "Thesis 3, F4")]
    keys = (f'<div style="margin-top:56px;font-size:9.4px;color:{INK2};margin-bottom:6px">Key findings</div>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0 22px">' + "".join(
                f'<div style="border-top:.9px solid {INK};padding-top:9px;font-family:{SERIF};font-size:12.4px;line-height:1.45;'
                f'color:{INK}">{t}<div style="font-family:{SANS};font-size:8.6px;color:{GREY};margin-top:6px">{w}</div></div>'
                for t, w in finds) + "</div>")
    strip = (f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:0 22px">' +
             cell("Rating", esc(g["rating"]), True) + cell("Target price", e(g["target"])) +
             cell(f"Share price, {DATE}", e(g["price"], 2)) + cell("Upside to target", p(g["up"], 1, True)) + "</div>")
    body = (
        f'<section class="page">'
        f'<div style="position:absolute;left:{M_L}px;right:{M_R}px;top:40px;display:flex;justify-content:space-between;'
        f'font-size:10px;color:{INK2};padding-bottom:10px;border-bottom:.9px solid {INK}">'
        f'<div><b style="color:{INK}">Equity research</b> | Initiation of coverage | Payments</div><div>{DATE}</div></div>'
        f'<div style="position:absolute;left:{M_L}px;right:{M_R}px;top:200px;text-align:center">'
        f'{logo_svg(300)}'
        f'<div style="font-size:15px;color:{INK2};margin-top:30px">Adyen N.V. | Euronext Amsterdam: ADYEN | Payments infrastructure, Netherlands</div>'
        f'</div>'
        f'<div style="position:absolute;left:{M_L}px;right:{M_R}px;top:470px">'
        f'<div style="font-size:44px;font-weight:700;color:{INK};letter-spacing:-.8px;line-height:1.08">Margin for growth</div>'
        f'<div style="font-family:{SERIF};font-size:19px;line-height:1.4;color:{INK2};margin:14px 0 34px;max-width:600px">'
        f'Priced for a slowdown that Adyen\'s own numbers do not show</div>' + strip +
        f'<div style="font-size:10px;color:{INK2};margin-top:10px">Base-case DCF {e(g["vps"])}; bear {e(g["bear"])}, '
        f'bull {e(g["bull"])}; target weighted 30/50/20. Prices at the close of {DATE}.</div>' + keys + '</div>'
        f'<div style="position:absolute;left:{M_L}px;right:{M_R}px;bottom:46px;display:flex;justify-content:space-between;'
        f'align-items:flex-end;border-top:.6px solid {RULE};padding-top:12px;font-size:9.6px;line-height:1.55;color:{INK2}">'
        f'<div><b style="color:{INK};font-size:11px">Muhammad Ghazwan</b><br>Equity research analyst (independent)<br>'
        f'BSc Economics and Business Economics (Finance), University of Amsterdam</div>'
        f'<div style="text-align:right">Model, data and method<br>{REPO}</div></div>'
        f'<div style="position:absolute;left:{M_L}px;right:{M_R}px;bottom:22px;font-size:8px;color:{GREY}">'
        f'Independent student research, not affiliated with Adyen N.V. Not investment advice; see the disclosures on the last page.</div>'
        f'</section>')
    PAGES.append(body)


# ----------------------------------------------------------------------------------------------- 1 front page

def p_front(g):
    mark("front")
    yrs = ["FY26E", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E"]
    b, pr = fc(5)[1:], rv(8)
    ch = line_chart(430, 250, yrs, [
        {"ys": b, "c": HOUSE, "w": 2.2, "dots": [5], "end": f"Our base: {p(g['cb'])} a year"},
        {"ys": pr, "c": BRONZE, "w": 2.2, "dots": [5], "end": f"Price-implied: {p(g['ci'])}"}],
        1500, 4500, [1500, 2500, 3500, 4500], lambda v: f"{v:,.0f}", right=128, shade=(b, pr, BRONZE_L))
    ev = g["ev"]
    eb = fc(12)
    kf = [(("Processed volume (€ bn)", n(fc(5)[0]), n(fc(5)[1]), n(fc(5)[2])), ""),
          (("Net revenue", n(fc(9)[0]), n(fc(9)[1]), n(fc(9)[2])), ""),
          (("  growth", p(fc(10)[0]), p(fc(10)[1]), p(fc(10)[2])), "it"),
          (("Take rate (bps)", f"{fc(7)[0]:.1f}", f"{fc(7)[1]:.1f}", f"{fc(7)[2]:.1f}"), ""),
          (("EBITDA", n(eb[0]), n(eb[1]), n(eb[2])), ""),
          (("  margin", p(fc(11)[0]), p(fc(11)[1]), p(fc(11)[2])), "it"),
          (("EV / EBITDA (x)", f"{ev / eb[0]:.1f}", f"{ev / eb[1]:.1f}", f"{ev / eb[2]:.1f}"), "")]
    lab = f'font-size:9.4px;font-weight:700;color:{INK};margin:0 0 2px'
    side = (
        f'<div style="border-top:3px solid {HOUSE};padding-top:8px">'
        f'<div style="font-size:9px;color:{INK2}">Rating</div>'
        f'<div style="font-size:28px;font-weight:700;color:{HOUSE};line-height:1.1;margin:1px 0 8px">{esc(g["rating"])}</div>' +
        table(None, [(("Target price", f"<b>{e(g['target'])}</b>"), ""), ((f"Share price, {DATE[:5].strip()}", e(g["price"], 2)), ""),
                     (("Upside to target", p(g["up"], 1, True)), ""), (("Base-case DCF", e(g["vps"])), "")]) + "</div>"
        + gap("s") +
        f'<div style="{lab}">Stock data</div>' +
        table(None, [(("Ticker", "ADYEN NA"), ""), (("Market cap", f"€{g['mcap'] / 1000:,.1f}bn"), ""),
                     (("EV, own-cash basis", f"€{ev / 1000:,.1f}bn"), ""),
                     (("Own cash, pro forma", f"€{g['own_cash'] / 1000:,.1f}bn"), ""),
                     (("Diluted shares", f"{g['shares']:,.1f}m"), ""),
                     (("52-week range", "€772 – €1,485"), ""), (("Change, 1 year", "−37%"), ""),
                     (("Beta (5y weekly, adj.)", f"{N('w_beta'):.2f}"), "")]) + gap("s") +
        f'<div style="{lab}">Key figures (€ m)</div>' +
        table(["", "FY25A", "FY26E", "FY27E"], kf, est_from=2) + gap("s") +
        f'<div style="{lab}">Value per share</div>' +
        table(None, [(("Bear (30%)", e(g["bear"])), ""), (("Base (50%)", e(g["base"])), ""),
                     (("Bull (20%)", e(g["bull"])), ""), (("Weighted = target", e(g["target"])), "tot")]) + gap("s") +
        f'<div style="font-size:8.2px;line-height:1.45;color:{INK2};border-top:.6px solid {RULE};padding-top:7px">'
        f'<b style="color:{INK}">Muhammad Ghazwan</b><br>BSc Economics and Business Economics (Finance), University of '
        f'Amsterdam<br>Model, data and method: {REPO}</div>')
    main = (
        f'<h1 style="font-size:24px;line-height:1.2;color:{INK};margin-bottom:10px">Priced for a slowdown that Adyen\'s own numbers do not show</h1>'
        f'<div class="stand">At {e(g["price"])} the market needs Adyen\'s processed volume to grow only {p(g["ci"])} a year to 2031. '
        f'Volume grew {p(S("History", "P55"), 0)} in H1 2026 and 30% in Q3. We initiate at {esc(g["rating"])} with a '
        f'{e(g["target"])} target price ({p(g["up"], 0, True)}).</div>' +
        prose(
            f"<b>The price needs half our growth.</b> Holding our take-rate and margin paths, a reverse DCF solves for the "
            f"growth today's price needs: {p(g['ci'])} a year against {p(g['cb'])} in our base case, a gap of "
            f"{abs(g['gap']) * 100:.1f} points. We required 5 before looking at the data. Our bear case, in which tiering "
            f"and costs go wrong together, is worth {e(g['bear'])}, {p(g['bear'] / g['price'] - 1, 0, True)} against the price.",
            f"<b>The take rate falls because the tiers work.</b> {p(g['f2'], 0)} of the last year's fall happened inside "
            f"segments, as large merchants moved into cheaper volume tiers. Each basis point given up needs {p(g['be'])} more "
            f"volume to pay for itself; existing merchants grew {p(g['egr'])}.",
            f"<b>About half the margin cut is here to stay.</b> {p(g['f4'], 0)} of the fall from 52.7% to 50% is recurring cost, "
            f"mostly non-staff spending, which rose 31%. We model a return to 53% by 2031, not the withdrawn objective of above 55%.",
            f"<b>A fifth of profit is interest.</b> Interest on merchants' money was {p(g['fi'])} of H1 2026 pre-tax profit. "
            f"We forecast it on its own line and count only Adyen's own cash in the bridge, not the €12.4bn total.",
            f"<b>Valuation and catalyst.</b> An FCFF DCF at a {p(g['wacc'])} WACC gives {e(g['vps'])}; weighting the bear, base and "
            f"bull cases 30/50/20 gives our {e(g['target'])} target. Our base case is worth only the current price at a {p(g['flip'])} WACC. "
            f"Adyen sets its 2027 objectives on 11 February 2027, and we publish our FY2026 forecasts before then.") +
        gap() +
        ex("The price needs volume to grow at half our base-case pace", "Processed volume, € bn, FY2026E–FY2031E",
           ch, "Forecast and Reverse DCF tabs, adyen-model.xlsx. FY2026E is common to both paths."))
    band = (f'<div style="position:absolute;left:{M_L}px;right:{M_R}px;top:30px;display:flex;justify-content:space-between;'
            f'align-items:flex-end;padding-bottom:12px;border-bottom:2px solid {INK}">'
            f'<div><div style="font-size:9.4px;color:{INK2}">Equity research | Payments | Initiation of coverage</div>'
            f'<div style="font-size:34px;font-weight:700;color:{INK};letter-spacing:-.5px;margin-top:6px;line-height:1">Adyen N.V.</div>'
            f'<div style="font-size:10px;color:{INK2};margin-top:6px">Euronext Amsterdam: ADYEN. Payments infrastructure, Netherlands</div></div>'
            f'<div style="text-align:right;font-size:9.4px;color:{INK2};line-height:1.6">{DATE}<br>'
            f'<span style="color:{INK};font-weight:700;font-size:11px">{esc(g["rating"])}, target price {e(g["target"])}</span></div></div>')
    body = f'<div style="height:78px"></div>' + row(f"<div>{main}</div>", f"<div>{side}</div>", cols="1fr 206px")
    PAGES.append(K.frame(body, len(PAGES) + 1, top=band))


# ----------------------------------------------------------------------------------------------- 2 contents and scorecard

GLOSSARY = [
    ("Processed volume", "The value of all payments Adyen handles for its merchants.",
     "Own cash", "Cash less merchants' money in transit (payables less receivables); what Adyen owns."),
    ("Net revenue", "The fees Adyen keeps after paying card schemes and issuers.",
     "Float", "Merchants' money held before payout; Adyen earns interest on it."),
    ("Take rate", "Net revenue ÷ processed volume, in basis points (1 bp = 0.01%).",
     "FCFF", "Free cash flow to the firm: EBIT after tax + D&A − capex − working capital."),
    ("Volume tiering", "Lower price per euro as a merchant processes more.",
     "Reverse DCF", "Running the DCF backwards: the growth at which value equals the share price."),
    ("Break-even", "The extra volume needed to recover one basis point of price given up.",
     "WACC", "The return investors require; here the cost of equity, as Adyen has no debt."),
]


def p_contents(g):
    mark("contents")
    items = [("1", "Investment summary", "summary"), ("2", "Company", "company"),
             ("3", "Thesis 1: the price implies too little growth (F1)", "f1"),
             ("4", "Thesis 2: the take rate is a pricing choice that pays (F2, F3)", "f2"),
             ("5", "Thesis 3: half the margin cut is recurring (F4)", "f4"),
             ("6", "Interest on merchants' money (F5)", "f5"), ("7", "Forecast and valuation", "forecast"),
             ("8", "Risks, catalysts and the February call (F6)", "risks"), ("9", "Recommendations", "reco"),
             ("A", "Appendix: financials, model, sources, disclosures", "appx")]
    toc = "".join(f'<div style="display:grid;grid-template-columns:22px 1fr 24px;padding:5.2px 0;border-bottom:.6px solid {GRID};'
                  f'font-size:9.6px"><div style="color:{INK2}">{a}</div><div>{b}</div>'
                  f'<div style="text-align:right;color:{INK}">{SEC.get(k, "")}</div></div>' for a, b, k in items)
    how = prose(
        "<b>One question.</b> Adyen cut its 2026 margin guidance and withdrew its 2028 objective to spend on growth, and the "
        "shares fell 37% in a year. Has Adyen traded margin for growth, and is that already in the price?",
        "<b>Six findings, each with a rule written first.</b> Every finding is one number compared with a benchmark. The "
        "rule that turns it into a verdict was written in the project plan before the data was collected, so the answer "
        "could not be bent to fit a view.",
        "<b>One model, checked twice.</b> Every number here is read from the recalculated Excel model, which uses standard "
        "tools only: a CAPM discount rate, one free-cash-flow DCF, Goal Seek for the reverse DCF. A separate Python script "
        "rebuilds the valuation from the inputs alone and must match it to the cent.",
        "<b>On the record.</b> Our FY2026 forecasts are locked before Adyen reports on 11 February 2027 and scored "
        "against the actuals and consensus afterwards (F6).")
    rows = [
        (("F1", "What growth does the price imply?", f"{p(g['ci'])} volume CAGR vs {p(g['cb'])} base ({pp(g['gap'])})",
          "≥5 pts below base → Buy", f"<b>{esc(g['rating'])}</b>"), ""),
        (("F2", "Why is the take rate falling?", f"{p(g['f2'], 0)} of the fall inside segments",
          "≥60% within segments → tiering", "<b>Tiering-driven</b>"), ""),
        (("F3", "Does volume tiering pay?", f"{p(g['be'])} break-even vs {p(g['egr'])} growth",
          "Growth above break-even → keep", "<b>Pays: keep tiers</b>"), ""),
        (("F4", "Where did the margin go?", f"{p(g['f4'], 0)} of the 2.7 pt fall recurring", ">50% recurring → margin risk",
          "<b>Margin risk</b>"), ""),
        (("F5", "How much profit is interest?", f"{p(g['fi'])} of H1 2026 pre-tax profit",
          "Material → own line, own cash only", "<b>Own line</b>"), ""),
        (("F6", "Can we call FY2026?", "Forecasts locked before 11 Feb 2027", "Beat consensus on ≥2 of 4 metrics",
          "<b>Pending</b>"), "")]
    sc_ = table(["", "Question", "Result", "Rule, set before the data", "Verdict"], rows, wrap=(1, 2, 3),
                widths=["4%", "25%", "30%", "26%", "15%"], cls="lg")
    body = (head("Contents", "Contents and findings scorecard") +
            row(f'<div><div class="sec" style="color:{INK};font-weight:700">Contents</div>{toc}</div>',
                f'<div><div class="sec" style="color:{INK};font-weight:700">How this report works</div>{how}</div>', cols="1fr 1fr") +
            gap() +
            ex("Findings scorecard", "Each finding, its result and the decision rule written in the plan before the data",
               sc_, "Cover tab of adyen-model.xlsx; PLAN.md (decision rules, set 7 Dec 2026).") + gap("s") +
            take("Three actions", [
                f"<b>Investors:</b> {esc(g['rating'])}, target {e(g['target'])}. The call turns Hold if the 2027 objectives imply "
                f"volume growth below {p(N('rv_hold'))} a year.",
                f"<b>Adyen, pricing:</b> keep the volume tiers; they cost about €{N('be_cost'):,.0f}m of net revenue a year "
                f"and existing merchants grow {N('be_x'):.1f} times the break-even.",
                "<b>Adyen, cost:</b> hold other operating expenses to net revenue growth; they drive the recurring part of "
                "the margin cut."]) + gap() +
            ex("Terms used in this report", "Plain definitions; Adyen's own terms where it has one",
               table(None, [((f"<b>{a}</b>", b, f"<b>{c}</b>", d), "") for a, b, c, d in GLOSSARY],
                     wrap=(1, 2, 3), widths=["15%", "35%", "13%", "37%"]),
               "Adyen shareholder letters for company terms; standard finance definitions otherwise."))
    page(body)


# ----------------------------------------------------------------------------------------------- 1 investment summary

def p_summary(g):
    mark("summary")
    w, h = HALF, 206
    ex_tr = [S("Yield bridge", f"{c}19") for c in "BCDEF"]
    rep = [S("Yield bridge", f"{c}17") for c in "BCDEF"]
    c1 = line_chart(w, h, ["H1 24", "H2 24", "H1 25", "H2 25", "H1 26"],
                    [{"ys": rep, "c": GREY2, "w": 1.6, "dash": "4 3", "end": f"{rep[-1]:.1f}", "dy": 5},
                     {"ys": ex_tr, "c": HOUSE, "w": 2.2, "dots": [0, 4], "end": f"{ex_tr[-1]:.1f}", "dy": -4}],
                    14, 18, [14, 15, 16, 17, 18], lambda v: f"{v:.0f}", right=30,
                    leg=[("Excl. one large customer (EST)", HOUSE, "line"), ("Reported", GREY2, "dash")])
    c2 = hbar_chart(w, [("Break-even, per 1 bp", g["be"], BRONZE, True),
                        ("Existing-merchant growth", g["egr"], HOUSE, True)],
                    0, .2, lambda v: p(v), label_w=130, row_h=52, bar_h=24, ticks=[0, .05, .1, .15, .2],
                    tfmt=lambda v: f"{v * 100:.0f}%", top=14)
    steps = [("FY25", S("Costs", "B48") * 100, "start"), ("Staff", S("Costs", "B49") * 100, "delta"),
             ("Other\nopex", S("Costs", "B50") * 100, "delta"), ("Acqui-\nsitions", S("Costs", "B51") * 100, "delta"),
             ("Deal\ncosts", (S("Costs", "B52") + S("Costs", "B53")) * 100, "delta"), ("FY26E", S("Costs", "B54") * 100, "end")]
    c3 = waterfall(w, h, steps, 48, 53.5, [48, 50, 52], lambda v: f"{v:.0f}%", lambda v, d: f"{v:+.1f}" if d else f"{v:.1f}%")
    fi = hist(65)[7:]
    c4 = bar_chart(w, h, [x.replace("’", "") for x in HL[7:]], [("", fi, HOUSE)], 0, .36, [0, .1, .2, .3],
                   lambda v: f"{v * 100:.0f}%", highlight={7: TEAL})
    rest = (5 * g["base"] + 2 * g["bull"]) / 7
    pbear = (rest - g["price"]) / (rest - g["bear"])
    body = (head("Investment summary", "At €848 the market is pricing in close to our bear case",
                 "The take rate is falling because of a pricing choice that pays for itself, about half of the margin cut is "
                 "recurring, and a fifth of profit is interest, which we forecast on its own line.") +
            row(ex("The take rate falls 3–4% a year once one customer is removed", "bps, half-years", c1,
                   "Yield bridge tab; large-customer volume is our estimate (EST)."),
                ex(f"Existing merchants grow {N('be_x'):.1f}x the tiering break-even", "Extra volume needed per 1 bp given "
                   "up vs existing-merchant volume growth, H1 2026", c2, "Pricing break-even tab; H1 2026 letter (S3).")) +
            gap("l") +
            row(ex(f"{p(g['f4'], 0)} of the 2026 margin cut is recurring cost", "EBITDA margin walk, FY2025 to FY2026E, pts",
                   c3, "Costs tab; FY2026E margin is Adyen's guidance (S1)."),
                ex("Interest on cash is a fifth of pre-tax profit", "Finance income as % of pre-tax profit, half-years", c4,
                   "History tab; Adyen half-year letters.")) + gap("l") +
            ex("Key debates: what the price needs against what we assume", "",
               table(["Debate", "What the price needs", "Our base case", "Evidence"], [
                   (("Volume growth", f"{p(g['ci'])} a year to 2031 (FY27 {p(rv(7)[1])})",
                     f"{p(g['cb'])} a year (FY27 {p(N('g27'), 0)}, fading 2 pts a year)",
                     f"H1 2026 +{S('History', 'P55') * 100:.0f}%, Q3 +30%; bear case {p(S('Scenarios', 'B10'))}"), ""),
                   (("Take rate", "Held at our path", f"Falls {p(N('dec'))} a year to {fc(7)[6]:.1f} bps",
                     f"{p(g['f2'], 0)} of the fall is tiering; tiers pay above ~{N('be_floor'):.0f} bps"), ""),
                   (("Margin", "Held at our path", f"50% in 2026–27, back to {p(N('m31'), 0)} by 2031",
                     "Half the 2026 cut is recurring; 53% = FY2025"), ""),
                   (("Discount rate", f"Base case worth the price at {p(g['flip'])} WACC", f"{p(g['wacc'])} (beta {N('w_beta'):.2f})",
                     "Own five-year regression, Blume-adjusted"), ""),
                   (("Probability of the bear case", f"About {p(pbear, 0)} for the price to be fair", "30%",
                     "F2 and F4 lean down; the bull gets 20%"), "")],
                     wrap=(1, 2, 3), widths=["17%", "27%", "27%", "29%"], cls="lg"),
               "Reverse DCF, Scenarios and WACC tabs; Adyen H1 2026 letter and Q3 2026 update (S1, S3)."))
    page(body)


# ----------------------------------------------------------------------------------------------- 2 company

def p_business(g):
    mark("company")
    vol, nr, eb = fy(7), fy(18), fy(30)
    yrs = [f"FY{y % 100}" for y in range(2019, 2026)]
    c1 = bar_chart(HALF, 196, yrs, [("Volume", vol, HOUSE)], 0, 1600, [0, 400, 800, 1200, 1600],
                   lambda v: f"{v:,.0f}", vfmt=lambda v: f"{v:,.0f}")
    c2 = bar_chart(HALF, 196, yrs, [("Net revenue", nr, HOUSE), ("EBITDA", eb, TEAL3)], 0, 2500,
                   [0, 500, 1000, 1500, 2000, 2500], lambda v: f"{v:,.0f}", show_vals=False,
                   leg=[("Net revenue", HOUSE, "box"), ("EBITDA", TEAL3, "box")], bw_frac=.7)
    tr = [nr[i] / vol[i] * 10 for i in range(7)]
    mg = [eb[i] / nr[i] for i in range(7)]
    c3 = line_chart(HALF, 180, yrs, [{"ys": tr, "c": HOUSE, "w": 2.2, "dots": list(range(7)),
                                      "lab_at": {0: f"{tr[0]:.1f}", 6: f"{tr[6]:.1f}"}}], 14, 24, [14, 16, 18, 20, 22, 24],
                    lambda v: f"{v:.0f}", right=14)
    c4 = line_chart(HALF, 180, yrs, [{"ys": [m * 100 for m in mg], "c": TEAL, "w": 2.2, "dots": list(range(7)),
                                      "lab_at": {0: f"{mg[0] * 100:.0f}%", 2: f"{mg[2] * 100:.0f}%", 4: f"{mg[4] * 100:.0f}%",
                                                 6: f"{mg[6] * 100:.0f}%"}}], 40, 70, [40, 50, 60, 70],
                    lambda v: f"{v:.0f}%", right=14)
    fte = [hist(42)[2 * k + 1] for k in range(7)]
    cx = fy(40)
    cagr_v = (vol[6] / vol[0]) ** (1 / 6) - 1
    cagr_r = (nr[6] / nr[0]) ** (1 / 6) - 1
    body = (head("Company", "Adyen earns a small fee on a fast-growing volume of payments",
                 f"Adyen's revenue is processed volume times a take rate. Since FY2019 volume has compounded {p(cagr_v, 0)} a "
                 f"year and net revenue {p(cagr_r, 0)}: the take rate has drifted down as merchants grew, and margins have "
                 f"stayed around half of revenue.") +
            prose("<b>What Adyen does.</b> Adyen runs a single global platform that lets merchants accept payments online, in "
                  "apps and in stores, and that pays them out. In most markets it is its own acquirer, so it keeps the chain "
                  "from checkout to settlement on one system. Customers are mostly large enterprises and platforms, reported in "
                  "three segments: Digital, Unified Commerce and Platforms.",
                  "<b>How it earns.</b> Net revenue is the fee Adyen keeps after paying card schemes and issuers. Divided by "
                  "processed volume it gives the take rate, the term Adyen itself uses. Prices are set in volume tiers: the "
                  "more a merchant processes, the lower its rate. That makes growth and price two sides of one decision, which "
                  "is the trade-off this report tests.", cls="cols2") + gap() +
            row(ex("Processed volume has grown five-fold since FY2019", "€ bn, financial years", c1,
                   "History tab: sum of Adyen's two half-year reports."),
                ex("Net revenue and EBITDA", "€ m, financial years", c2, "History tab.")) + gap("l") +
            row(ex(f"The take rate drifted down from {tr[0]:.1f} to {tr[6]:.1f} bps", "Net revenue ÷ processed volume, bps", c3,
                   "History tab. FY2023–24 were pulled down by one very large, near-zero-fee customer."),
                ex("EBITDA margin: high, but not rising", "EBITDA ÷ net revenue", c4,
                   "History tab. FY2022–23 reflect heavy hiring.")) + gap("l") +
            ex("Seven years in one table", "Financial years; growth year on year",
               table([""] + yrs, [
                   (("Volume growth", "") + tuple(p(vol[i] / vol[i - 1] - 1, 0) for i in range(1, 7)), ""),
                   (("Net revenue growth", "") + tuple(p(nr[i] / nr[i - 1] - 1, 0) for i in range(1, 7)), ""),
                   (("Employees (FTE, year end)",) + tuple(n(x) for x in fte), ""),
                   (("Capex % net revenue",) + tuple(p(-cx[i] / nr[i], 0) for i in range(7)), "")], cls="lg"),
               "History tab."))
    page(body)


# ----------------------------------------------------------------------------------------------- 3 F1

def p_f1(g):
    mark("f1")
    yrs = ["FY26E", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E"]
    b, pr = fc(5)[1:], rv(8)
    ch = line_chart(CW, 200, yrs, [
        {"ys": b, "c": HOUSE, "w": 2.4, "dots": list(range(6)), "end": f"Our base case: {p(g['cb'])} a year"},
        {"ys": pr, "c": BRONZE, "w": 2.4, "dots": list(range(6)), "end": f"What {e(g['price'])} needs: {p(g['ci'])} a year"}],
        1500, 4500, [1500, 2000, 2500, 3000, 3500, 4000, 4500], lambda v: f"{v:,.0f}", right=190, shade=(b, pr, BRONZE_L))
    yy = ["FY27E", "FY28E", "FY29E", "FY30E", "FY31E"]
    gr = [(("Volume growth, base case", *[p(v) for v in fc(6)[2:]]), ""),
          (("Volume growth, price-implied", *[p(v) for v in rv(7)[1:]]), "hl"),
          (("Net revenue, base case (€ m)", *[n(v) for v in fc(9)[2:]]), ""),
          (("Net revenue, price-implied (€ m)", *[n(v) for v in rv(10)[1:]]), ""),
          (("Cash flow valued, base (€ m)", *[n(v) for v in fc(28)[2:]]), ""),
          (("Cash flow valued, price-implied (€ m)", *[n(v) for v in rv(17)[1:]]), "")]
    t2 = table(["", *yy], gr, est_from=1, cls="lg")
    solve = [(("Price-implied FY2027E volume growth (Goal Seek)", p(N("rv_g"), 2)), ""),
             (("Volume CAGR FY2026–31 the price implies", p(g["ci"])), "hl"),
             (("Volume CAGR FY2026–31, our base case", p(g["cb"])), ""),
             (("Gap", pp(g["gap"])), "tot"),
             (("Net revenue CAGR the price implies", p(N("rv_nr"))), "it"),
             (("WACC at which our base case is worth the price", p(g["flip"])), ""),
             (("  headroom over our WACC", pp(N("rv_head"))), "it")]
    body = (head("Thesis 1: what the price implies (F1)", f"The share price implies {p(g['ci'])} volume growth a year; we forecast {p(g['cb'])}",
                 f"A reverse DCF runs our valuation backwards: it holds the take-rate and margin paths and lets Goal Seek find "
                 f"the volume growth that makes value equal the price. The answer leaves net revenue growing about "
                 f"{p(N('rv_nr'), 0)} a year, the pace of a mature payments company.") +
            ex("The gap between the price and our forecast", "Processed volume, € bn; the shaded area is the growth the price "
               "does not pay for", ch, "Forecast and Reverse DCF tabs.") + gap("l") +
            row(ex("The solve", "Goal Seek sets value per share minus price to zero", table(["", "Value"], solve, cls="lg"),
                   "Reverse DCF tab; checked by 01-model/check/dcf_check.py."),
                prose(f"<b>How it works.</b> The Reverse DCF tab copies the forecast with one change: FY2027E volume growth is "
                      f"a blue input, fading 2 points a year as in the base case. Goal Seek moves it until value per share "
                      f"equals {e(g['price'], 2)}. Growth then starts at {p(N('rv_g'))} instead of {p(N('g27'), 0)}.",
                      f"<b>Why the discount rate matters less than it seems.</b> The other way to read the price is to keep our "
                      f"forecast and ask what return it offers: {p(g['flip'])} a year, {pp(N('rv_head'))} above the "
                      f"{p(g['wacc'])} we require. That needs a beta of about "
                      f"{(g['flip'] - N('rf')) / N('erp'):.2f}, above even the raw regression's {N('w_raw'):.2f}.")) + gap("l") +
            ex("Year by year: what the price assumes", "Price-implied growth fades 2 pts a year, the same shape as our base case",
               t2, "Forecast and Reverse DCF tabs.") + gap() +
            take("Decision rule for F1, set before the data",
                 f"Buy if the implied growth is at least 5 points below our base case, Hold within 5 points, Sell if at least 5 above. "
                 f"<b>Result: a gap of {pp(g['gap'])}, so {esc(g['rating'])}.</b> The call turns Hold if the price-implied path rises "
                 f"above {p(N('rv_hold'))} a year, or if our base case falls to within 5 points of the price's."))
    page(body)


# ----------------------------------------------------------------------------------------------- 4 F2, F3

def p_f2(g):
    mark("f2")
    tr = hist(51)
    ex_ = [None] * 10 + [S("Yield bridge", f"{c}19") for c in "BCDEF"]
    ch = line_chart(CW, 196, HL, [{"ys": tr, "c": HOUSE, "w": 2.2, "dots": [10, 14], "end": f"Reported {tr[-1]:.1f}", "dy": 4},
                                  {"ys": ex_, "c": BRONZE, "w": 1.8, "dash": "4 3", "end": f"Excl. one customer {ex_[-1]:.1f}",
                                   "dy": -6}],
                    12, 24, [12, 15, 18, 21, 24], lambda v: f"{v:.0f}", right=128)
    st, en = S("Yield bridge", "D25"), S("Yield bridge", "D32")
    wf = waterfall(HALF, 214, [("H1 2025", st, "start"), ("Segment\nmix", S("Yield bridge", "D26"), "delta"),
                               ("Large\ncustomer", S("Yield bridge", "D28"), "delta"),
                               ("Currency\n(central)", S("Yield bridge", "D29"), "delta"),
                               ("Tiering and\nmerchant mix", S("Yield bridge", "D30"), "delta"), ("H1 2026", en, "end")],
                   15.6, 17.2, [15.6, 16.0, 16.4, 16.8, 17.2], lambda v: f"{v:.1f}",
                   lambda v, d: f"{v:+.2f}" if d else f"{v:.2f}")
    share = g["f2"]
    tw = [(("Segment mix (more volume in Platforms)", f"{S('Yield bridge', 'D26'):+.2f}", p(S('Yield bridge', 'D26') / (en - st), 0)), ""),
          (("Within segments", f"{S('Yield bridge', 'D27'):+.2f}", p(share, 0)), "hl"),
          (("  of which the single large customer (EST)", f"{S('Yield bridge', 'D28'):+.2f}", ""), "it"),
          (("  of which currency (central case)", f"{S('Yield bridge', 'D29'):+.2f}", ""), "it"),
          (("  of which tiering and merchant mix", f"{S('Yield bridge', 'D30'):+.2f}", p(S('Yield bridge', 'D35'), 0)), "it"),
          (("Total change", f"{en - st:+.2f}", "100%"), "tot")]
    body = (head("Thesis 2: why the take rate is falling (F2)", f"{p(share, 0)} of the take-rate fall came from lower prices within segments",
                 "The rise to 17.1 bps in 2024–25 was not pricing power: one very large customer that paid almost nothing shrank "
                 f"out of the mix. Without it the take rate falls steadily, and a bridge of the last year puts {p(share, 0)} of "
                 "the fall inside segments, where tiering works.") +
            ex("Take rate since 2019", "Net revenue ÷ processed volume, bps, half-years", ch,
               "History and Yield bridge tabs. The large customer's volume is our estimate, solved from Adyen's growth with and "
               "without it (EST).") + gap("l") +
            row(ex("What moved the take rate", "H1 2025 → H1 2026, bps", wf,
                   "Yield bridge tab. Mix = Σ change in volume share × old take rate; within = Σ new share × change in take rate."),
                ex("The bridge, line by line", "bps; share of the total change", table(["H1 25 → H1 26", "bps", "Share"], tw),
                   "Yield bridge tab.")) + gap("l") +
            row(prose("<b>How the bridge works.</b> The average take rate is each segment's take rate weighted by its share of "
                      "volume. It can fall for two reasons: volume shifts toward the cheaper segment (Platforms, about 12 bps), "
                      "or each segment's own rate falls. Splitting the change that way is a standard mix/rate decomposition.",
                      "<b>Currency is not the answer.</b> Volume and revenue are both translated into euros, so exchange rates "
                      f"largely cancel in the ratio; even if none cancelled it would explain at most {S('Yield bridge', 'D36'):+.2f} bps. "
                      "Adyen's own explanation is 'expected volume tiering as enterprise merchants process at larger scale'."),
                take("Decision rule for F2, set before the data",
                     f"If at least 60% of the fall is within segments, it is tiering: a pricing choice that keeps falling as merchants grow. "
                     f"If at least 60% is mix, it is structural. <b>Result: {p(share, 0)} within segments, so tiering-driven.</b> We model the take rate "
                     f"falling {p(N('dec'))} a year, to {fc(7)[6]:.1f} bps by 2031."), cols="1fr 250px"))
    page(body)


def p_f3(g):
    mark("f3")
    T0, gr, fl, be = N("be_t"), g["egr"], N("be_floor"), g["be"]
    w, h, left, right, top, bottom = CW, 250, 40, 14, 12, 30
    x = sc(4, 22, left, w - right)
    y = sc(0, .35, h - bottom, top)
    inner = yaxis(left, w - right, y, [0, .05, .1, .15, .2, .25, .3, .35], lambda v: f"{v * 100:.0f}%")
    for tv in range(4, 23, 2):
        inner += T(x(tv), h - bottom + 13, f"{tv}", 7.8, INK2, "middle")
    inner += T((left + w) / 2, h - 2, "Take rate before the cut (bps)", 7.8, INK2, "middle")
    inner += line(left, y(gr), w - right, y(gr), HOUSE, 1.3, "5 3")
    inner += T(w - right - 4, y(gr) - 5, f"Existing-merchant volume growth {p(gr)}", 8, HOUSE, "end", 700)
    pts, tv = [], 4.4
    while tv <= 22.001:
        pts.append((x(tv), y(min(1 / (tv - 1), .36))))
        tv += .1
    inner += path(pts, BRONZE, 2.2) + baseline(left, w - right, y(0))
    inner += dot(x(T0), y(be), RED, 4.2)
    inner += T(x(T0) + 2, y(be) + 17, f"Adyen, H1 2025: {T0:.2f} bps → {p(be)} per bp", 8, RED, "middle", 700)
    inner += line(x(fl), y(gr), x(fl), y(0), GREY, .9, "2 2")
    inner += T(x(fl) + 5, y(0) - 6, f"Floor ≈ {fl:.0f} bps", 8, INK2, weight=700)
    inner += T(x(5.4), y(.29), "Break-even curve: 1 ÷ (take rate − 1)", 8, BRONZE, weight=700)
    chart = svg(w, h, inner)
    rows = [(("Growth from customers onboarded by 2024 (Adyen)", p(N("be_share"), 1)), ""),
            (("Their share of H1 2025 volume (EST)", p(N("be_base"), 0)), ""),
            (("Their volume, H1 2025 (€ bn)", n(N("be_ev0"), 1)), ""),
            (("Their extra volume, H1 2026 (€ bn)", n(N("be_dv"), 1)), ""),
            (("Existing-merchant volume growth", p(gr)), "hl"),
            (("Break-even extra volume per 1 bp", p(be)), ""),
            (("Growth ÷ break-even", f"{N('be_x'):.1f}x"), "tot"),
            (("Take-rate floor (bps)", f"{fl:.1f}"), "")]
    cost = [(("Take-rate give-up inside segments (bps a year)", f"{N('be_give'):.2f}"), ""),
            (("Revenue given up per year (€ m)", n(N("be_cost"))), "hl"),
            (("  as % of FY2026E net revenue", p(N("be_pct"))), "it"),
            (("Value of 0.1 bp less give-up (€ m a year)", n(N("be_01"), 1)), "")]
    body = (head("Thesis 2: does volume tiering pay? (F3)", f"Each basis point given up needs {p(be)} more volume; existing merchants grew {p(gr)}",
                 "Tiering is a bet that a lower price wins more of a merchant's volume. It pays if that volume grows faster than "
                 f"the price falls. At Adyen's take rate the hurdle is low, and existing merchants clear it {N('be_x'):.1f} times over.") +
            ex("The break-even curve: extra volume needed to repay 1 bp of price", "% extra volume against the starting take "
               "rate; above the curve, tiering pays", chart,
               "Pricing break-even tab. Existing-merchant growth from Adyen's H1 2026 letter (S3).") + gap("l") +
            row(ex("The break-even test", "Existing merchants = customers onboarded in 2024 or earlier", table(["", "Value"], rows, cls="lg"),
                   "Pricing break-even tab; Adyen states 'roughly two thirds' of H1 2026 growth came from them (S3)."),
                ex("What the tiers cost", "Central case", table(["", "Value"], cost, cls="lg"),
                   "Pricing break-even and Yield bridge tabs.") + gap("s") +
                prose(f"<b>The arithmetic.</b> If the take rate falls by Δ from t, revenue is unchanged only if volume rises by "
                      f"Δ ÷ (t − Δ). At {T0:.2f} bps a 1 bp cut needs {p(be)}. The lower the rate, the more each basis point "
                      f"costs; below about {fl:.0f} bps one more basis point needs more volume than merchants add.")) + gap() +
            take("Decision rule for F3, set before the data",
                 f"If existing merchants grow faster than the break-even per basis point, keep the tiers; if slower, tighten them. "
                 f"<b>Result: {p(gr)} against {p(be)}, so keep them.</b> The caveat: some of that growth would come without any "
                 f"discount, so the test shows the tiers can pay, not that every tier does. Do not tier below ~{fl:.0f} bps."))
    page(body)


# ----------------------------------------------------------------------------------------------- 5 F4

def p_f4(g):
    mark("f4")
    emp, oth, volh = hist(27), hist(28), hist(7)
    per = lambda a: [a[i] / volh[i] for i in range(15)]
    nrpb = per(hist(18))
    lab = [h if i % 2 == 0 else "" for i, h in enumerate(HL)]
    c1 = bar_chart(HALF, 232, lab, [("Employee", per(emp), HOUSE), ("Other opex", per(oth), TEAL3)], 0, 2.4,
                   [0, .6, 1.2, 1.8, 2.4], lambda v: f"{v:.1f}", stacked=True, show_vals=False, bw_frac=.7,
                   leg=[("Employee benefits", HOUSE, "box"), ("Other opex", TEAL3, "box"), ("Net revenue", BRONZE, "line")])
    slot = (HALF - 34 - 6) / 15
    y = sc(0, 2.4, 232 - 20 - 16, 16)
    ov = path([(34 + slot * (i + .5), y(v)) for i, v in enumerate(nrpb)], BRONZE, 1.8)
    c1 = c1.replace("</svg>", ov + T(34 + slot * 14.5, y(nrpb[-1]) - 6, f"{nrpb[-1]:.2f}", 7.6, BRONZE, "middle", 700) + "</svg>")
    st = S("Costs", "B48")
    steps = [("FY2025", st * 100, "start"), ("Staff\n(organic)", S("Costs", "B49") * 100, "delta"),
             ("Other opex\n(organic)", S("Costs", "B50") * 100, "delta"), ("Acquisi-\ntions", S("Costs", "B51") * 100, "delta"),
             ("Deal\ncosts", S("Costs", "B52") * 100, "delta"), ("Other\nincome", S("Costs", "B53") * 100, "delta"),
             ("FY2026E", S("Costs", "B54") * 100, "end")]
    wf = waterfall(HALF, 232, steps, 48, 53.5, [48, 50, 52], lambda v: f"{v:.0f}%",
                   lambda v, d: f"{v:+.1f}" if d else f"{v:.1f}%")
    rows = []
    for lb, r in (("Processed volume", 55), ("Net revenue", 54), ("Employee benefits", 56), ("Other operating expenses", 57),
                  ("FTE", 58)):
        h_ = hist(r)
        rows.append(((lb, p(h_[10], 0), p(h_[11], 0), p(h_[12], 0), p(h_[13], 0), p(h_[14], 0)),
                     "hl" if r == 57 else ""))
    rows.append((("Other opex % of net revenue", *[p(hist(61)[i], 1) for i in range(10, 15)]), ""))
    t1 = table(["Growth y/y", "H1 2024", "H2 2024", "H1 2025", "H2 2025", "H1 2026"], rows, cls="lg")
    body = (head("Thesis 3: where the margin went (F4)", f"{p(g['f4'], 0)} of the 2026 margin cut is recurring cost",
                 f"The EBITDA margin falls from {p(st)} in FY2025 to the guided 50.0% in FY2026. Cost per euro processed is "
                 "still falling; what changed is that each euro earns less, and non-staff spend accelerated. Acquisitions and "
                 "deal costs explain the rest.") +
            row(ex("Cost and revenue per € bn processed", "€ m per € bn, half-years", c1,
                   "History tab. Net revenue per € bn = take rate ÷ 10."),
                ex("EBITDA margin walk, FY2025 to FY2026E", "Points of net revenue", wf,
                   "Costs tab. FY2026E is Adyen's guidance (S1); acquisitions about −1 pt is Adyen's estimate (S3).")) + gap("l") +
            ex("Costs against the business they serve", "Growth year on year; share of net revenue", t1,
               "History tab; Adyen half-year letters.") + gap("l") +
            prose(f"<b>Efficiency is intact.</b> FTE grew {p(hist(58)[14], 0)} and employee benefits {p(hist(56)[14], 0)} in H1 "
                  f"2026, both below net revenue growth. <b>The line to watch is other operating expenses</b>, up "
                  f"{p(hist(57)[14], 0)} to {p(hist(61)[14])} of net revenue: technology, hosting and marketing.",
                  "<b>Why the total is firm and the split is not.</b> The end point is Adyen's guided 50%, so the 2.7-point fall "
                  "does not depend on our estimates; only its split does (Q4 revenue growth and the H2 staff/other split). At "
                  "53% recurring against a 50% threshold the verdict is borderline: if the acquisitions cost more than about "
                  "1.1 points instead of Adyen's 'about 1', it flips to recoverable.", cls="cols2") + gap() +
            take("Decision rule for F4, set before the data",
                 "If recurring costs explain more than half of the fall, it is a margin risk and the long-run margin comes down; if "
                 f"one-off or acquired costs lead, it is recoverable. <b>Result: {p(g['f4'], 0)} recurring, so margin risk (borderline).</b> Our base case returns to "
                 f"{p(N('m31'), 0)} by 2031, not the withdrawn 'above 55%'."))
    page(body)


# ----------------------------------------------------------------------------------------------- 6 F5

def p_f5(g):
    mark("f5")
    fi_pct = hist(65)[6:]
    lab = [x for x in HL[6:]]
    c1 = bar_chart(HALF, 220, lab, [("", fi_pct, HOUSE)], 0, .36, [0, .1, .2, .3], lambda v: f"{v * 100:.0f}%",
                   highlight={8: TEAL})
    dy = fc(25)[1:]
    c2 = line_chart(HALF, 220, ["FY26E", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E"],
                    [{"ys": [v * 100 for v in dy], "c": BRONZE, "w": 2.2, "dots": [0, 5],
                      "lab_at": {0: f"{dy[0] * 100:.2f}%", 5: f"{dy[5] * 100:.1f}%"}}],
                    0, 3, [0, 1, 2, 3], lambda v: f"{v:.0f}%", right=14)
    halves = [2 * k + 1 for k in range(7)] + [14]
    hd = [HALVES[i].replace("H2 ", "Dec ").replace("H1 2026", "Jun 2026") for i in halves]
    rows = [(("Cash and cash equivalents, reported", *[n(hist(44)[i]) for i in halves]), ""),
            (("− Payables to merchants and FIs", *[n(-hist(45)[i]) for i in halves]), ""),
            (("+ Receivables from merchants and FIs", *[n(hist(46)[i]) for i in halves]), ""),
            (("Own cash, excl. merchant funds", *[n(hist(48)[i]) for i in halves]), "hl"),
            (("Merchant money, % of total cash", *[p(hist(49)[i], 0) for i in halves]), ""),
            (("Finance income, half-year", *[n(hist(33)[i], 0) for i in halves]), "")]
    t1 = table(["€ m", *hd], rows, cls="lg")
    fl = [(("Merchant float, % of annual volume", p(N("float_pct"), 2)), ""),
          (("Float FY2027E (€ bn)", n(fc(24)[2], 1)), ""),
          (("Yield: H1 2026 → FY2031E", f"{p(N('dy0'), 2)} → {p(N('dyT'), 1)}"), ""),
          (("Float interest after tax, FY2027E (€ m)", n(fc(27)[2])), "hl"),
          (("  share of PV of 2026–31 cash flows", p(g["f5"])), "it"),
          (("Pre-tax profit lost per 1 pt rate cut (€ m a year)", n(S("History", "P67"))), "")]
    body = (head("Interest on merchants' money (F5)", "Interest on merchants' money is a fifth of pre-tax profit",
                 f"Finance income on cash at banks was {p(g['fi'])} of pre-tax profit in H1 2026 and a third at its 2024 peak. "
                 "It is earned on all €12.4bn of cash, including the €7.5bn that belongs to merchants. We forecast it on its "
                 "own line, with its own yield, and count only Adyen's own cash in the valuation.") +
            row(ex("Finance income as % of pre-tax profit", "Half-years", c1, "History tab."),
                ex("Yield on the float in our forecast", "Straight line from the H1 2026 level", c2, "Forecast tab.")) + gap("l") +
            ex("Cash, shown both ways", "€ m at each balance sheet date", t1,
               "History tab; Adyen interim financial statements. Own cash matches Adyen's stated €4.9bn at June 2026.") + gap("l") +
            row(prose("<b>Two numbers for cash.</b> Total cash is what Adyen holds; own cash is what belongs to shareholders. "
                      "The difference is merchant money in transit, which Adyen must pay out. Only own cash goes into the "
                      "valuation bridge; using total cash would add about €240 a share that shareholders do not own.",
                      "<b>Why its own line.</b> The interest sits below EBITDA, so an EBITDA multiple misses it, and a lower rate "
                      "can cut profit without touching any payment metric. In the DCF the float grows with volume and its yield "
                      "fades to 2%, so a rate cut shows up as a smaller line, not hidden inside operating growth."),
                ex("The float line in the DCF", "", table(["", "Value"], fl, cls="lg"), "Assumptions, Forecast and DCF tabs."),
                cols="1fr 290px"))
    page(body)


# ----------------------------------------------------------------------------------------------- 7 forecast and valuation

def p_forecast(g):
    mark("forecast")
    drv = [(("Volume growth FY2027E", p(N("g27"), 0), "EST", "Q3 2026 +30%, H1 +24%; steps down as tiering bites"), ""),
           (("Volume growth fade per year", f"{N('fade') * 100:.0f} pts", "EST", f"To {p(fc(6)[6], 0)} by FY2031"), ""),
           (("Take-rate decline per year", p(N("dec")), "EST", "F2: 2.6% and 3.9% a year excluding the large customer"), "hl"),
           (("FY2026E net revenue growth", p(N("nr_g26")), "S1", "Lower half of the 21–23% constant-currency guidance"), ""),
           (("EBITDA margin FY2026E / FY2027E / FY2031E", f"{p(N('m26'), 0)} / {p(N('m27'), 0)} / {p(N('m31'), 0)}", "S1 / EST",
             "Guided 50%; F4: recurring-led"), "hl"),
           (("Capex % net revenue, FY2026E → FY2027E on", f"{p(N('capex26'), 0)} → {p(N('capex_ss'), 0)}", "S1", "Adyen: back to historical levels"), ""),
           (("D&A % net revenue, FY2026E → FY2031E", f"{p(N('da26'))} → {p(N('da31'))}", "S3 / EST", "Straight line"), ""),
           (("Working capital (excl. merchant money)", f"{p(N('nwc'), 0)} of revenue rise", "EST", "Immaterial"), ""),
           (("Tax rate", p(N("tax")), "S3", "H1 2026 effective rate"), "")]
    t1 = table(["Driver", "Base", "Source", "Reasoning"], drv, cls="lg", wrap=(3,), widths=["38%", "15%", "10%", "37%"])
    rows = [
        (("Processed volume (€ bn)", *[n(v) for v in fc(5)]), "sub"),
        (("  growth", *[p(v) for v in fc(6)]), "it"),
        (("Take rate (bps)", *[f"{v:.2f}" for v in fc(7)]), ""),
        (("Net revenue", *[n(v) for v in fc(9)]), "sub"),
        (("  growth", *[p(v) for v in fc(10)]), "it"),
        (("EBITDA", *[n(v) for v in fc(12)]), "sub"),
        (("  margin", *[p(v) for v in fc(11)]), "it"),
        (("D&A", *[n(-v) for v in fc(14)]), ""),
        (("EBIT", *[n(v) for v in fc(15)]), "tot"),
        (("Tax on EBIT", "", *[n(-v) for v in fc(16)[1:]]), ""),
        (("Capex", *[n(-v) for v in fc(19)]), ""),
        (("Change in working capital", "", *[n(-v) for v in fc(20)[1:]]), ""),
        (("Free cash flow to the firm", "", *[n(v) for v in fc(21)[1:]]), "tot"),
        (("Float interest after tax", "", *[n(v) for v in fc(27)[1:]]), ""),
        (("Cash flow valued", "", *[n(v) for v in fc(28)[1:]]), "hl")]
    t2 = table(["€ m unless stated", *YF], rows, est_from=2, cls="lg")
    q4vol = fc(5)[1] - S("History", "P7") - N("q3_26")
    body = (head("Forecast", f"Volume growth fades from {p(N('g27'), 0)} to {p(N('g27') - .08, 0)} a year and the margin recovers to {p(N('m31'), 0)} by 2031",
                 f"Volume grows from €{fc(5)[0] / 1000:,.2f}tn in FY2025 to €{fc(5)[6] / 1000:,.2f}tn in FY2031 "
                 f"({p(g['cb'])} a year from FY2026), while the take rate falls to {fc(7)[6]:.1f} bps. Net revenue grows from "
                 f"€{fc(9)[0] / 1000:,.1f}bn to €{fc(9)[6] / 1000:,.1f}bn and EBITDA from €{fc(12)[0] / 1000:,.1f}bn to "
                 f"€{fc(12)[6] / 1000:,.1f}bn.") +
            ex("Base-case drivers", "Inputs on the Assumptions tab; EST = our estimate, S = source in the appendix", t1,
               "Assumptions tab; sources.md.") + gap("l") +
            ex("Base-case financials, FY2025A to FY2031E", "€ m unless stated; shaded columns forecast", t2,
               "Forecast tab; FY2025A from Adyen's letters (History tab).") + gap("l") +
            prose(f"<b>FY2026 is mostly known.</b> Nine months are reported. Q4 volume is Q4 2025 plus {p(N('q4_g'), 0)} "
                  f"(€{q4vol:,.0f}bn), and net revenue growth is the lower half of Adyen's guidance. The margin is Adyen's "
                  "guided 50%.",
                  "<b>A conservative end point.</b> The forecast stops in 2031 while Adyen still grows about "
                  f"{p(fc(6)[6], 0)}, and the terminal value assumes {p(g['tg'], 0)} from there. A longer fade would add value, "
                  "so stopping here makes the Buy safer, not weaker.", cls="cols2"))
    page(body)


def _beta_scatter():
    rows = list(csv.DictReader(open(ROOT / "data" / "extracted" / "beta-prices-weekly.csv")))
    a = [float(r["adyen"]) for r in rows]
    s = [float(r["stoxx50"]) for r in rows]
    ra = [math.log(a[i] / a[i - 1]) for i in range(1, len(a))]
    rs = [math.log(s[i] / s[i - 1]) for i in range(1, len(s))]
    mx, my = sum(rs) / len(rs), sum(ra) / len(ra)
    b = N("w_raw")
    al = my - b * mx
    w, h, left, bottom = HALF, 236, 36, 28
    X = sc(-.08, .08, left, w - 8)
    Y = sc(-.25, .25, h - bottom, 8)
    inner = yaxis(left, w - 8, Y, [-.2, -.1, 0, .1, .2], lambda v: f"{v * 100:.0f}%")
    for v in (-.08, -.04, 0, .04, .08):
        inner += T(X(v), h - bottom + 12, f"{v * 100:.0f}%", 7.6, INK2, "middle")
    inner += T((left + w) / 2, h - 2, "Euro Stoxx 50 weekly return", 7.6, INK2, "middle")
    inner += line(X(0), 8, X(0), h - bottom, GREY2, .7)
    for x_, y_ in zip(rs, ra):
        if -.08 <= x_ <= .08 and -.25 <= y_ <= .25:
            inner += f'<circle cx="{X(x_):.1f}" cy="{Y(y_):.1f}" r="1.9" fill="{TEAL2}" fill-opacity=".55"/>'
    inner += path([(X(-.08), Y(al + b * -.08)), (X(.08), Y(al + b * .08))], HOUSE, 1.8)
    inner += T(w - 10, Y(-.17), f"Slope = raw beta {b:.2f}", 8, HOUSE, "end", 700)
    inner += T(w - 10, Y(-.17) + 11, f"{len(ra)} weeks · R² {N('w_r2'):.2f}", 7.4, INK2, "end")
    inner += T(left + 4, 14, "Adyen weekly return", 7.6, INK2)
    return svg(w, h, inner)


def p_wacc_dcf(g):
    mark("valuation")
    wr = [(("Risk-free rate (10-year Bund, 7 Dec 2026)", p(N("w_rf"), 2)), ""),
          (("Equity risk premium (Damodaran implied, 1 Oct 2026)", p(N("w_erp"), 2)), ""),
          (("Beta, raw: SLOPE of weekly returns", f"{N('w_raw'):.2f}"), ""),
          (("Beta used: 0.67 × raw + 0.33 (Blume)", f"{N('w_beta'):.2f}"), ""),
          (("Cost of equity = risk-free + beta × ERP", p(N("w_ke"), 2)), "tot"),
          (("Weight of equity (no financial debt)", "100%"), ""),
          (("WACC", p(g["wacc"], 2)), "hl"),
          (("Terminal growth", p(g["tg"], 1)), "")]
    cs = "CDEFGH"
    R = lambda r, f=n: [f(S("DCF", f"{c}{r}")) for c in cs]
    rows = [(("EBITDA", *R(5)), ""), (("− D&A", *[n(-S("DCF", f"{c}6")) for c in cs]), "it"), (("EBIT", *R(7)), ""),
            (("− Tax on EBIT", *[n(-S("DCF", f"{c}8")) for c in cs]), ""), (("NOPAT", *R(9)), "tot"), (("+ D&A", *R(10)), ""),
            (("− Capex", *[n(-S("DCF", f"{c}11")) for c in cs]), ""),
            (("− Change in working capital", *[n(-S("DCF", f"{c}12")) for c in cs]), ""),
            (("Free cash flow to the firm", *R(13)), "tot"), (("+ Float interest after tax", *R(14)), ""),
            (("Cash flow valued", *R(15)), "sub"),
            (("Years from 30 Jun 2026 (mid-period)", *R(16, lambda v: f"{v:.2f}")), "it"),
            (("Discount factor", *R(17, lambda v: f"{v:.3f}")), "it"), (("Present value", *R(18)), "hl")]
    t1 = table(["€ m", "H2 2026E", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E"], rows, est_from=1, cls="lg")
    body = (head("Valuation", f"We discount at {p(g['wacc'], 2)}, from a regressed beta of {N('w_beta'):.2f}",
                 f"Adyen has no financial debt, so the WACC is the cost of equity: {p(N('w_rf'), 2)} plus {N('w_beta'):.2f} × "
                 f"{p(N('w_erp'), 1)}. Beta is regressed in the workbook with Excel's SLOPE on five years of weekly returns. "
                 f"Cash flows run from 1 July 2026, the day after the last balance sheet.") +
            row(ex("WACC build", "", table(["Component", "Value"], wr, cls="lg"),
                   "WACC tab; Bund yield, Trading Economics; ERP, NYU Stern (S9, secondary)."),
                ex("Our beta regression", "Weekly log returns, Dec 2021–Nov 2026", _beta_scatter(),
                   "Yahoo Finance weekly closes (S9b, secondary); WACC tab.")) + gap("l") +
            ex("Free cash flow to the firm, base case", "€ m; H2 2026 only, because the June balance sheet already holds H1's cash",
               t1, "DCF tab. Rebuilt independently by 01-model/check/dcf_check.py: same value to the cent.") + gap("l") +
            prose(f"<b>Why our own beta.</b> A cost of equity should reflect the risk shareholders bear. Regressing Adyen's "
                  f"weekly returns on the Euro Stoxx 50's gives {N('w_raw'):.2f}; the Blume adjustment pulls it a third of the "
                  f"way to 1, to {N('w_beta'):.2f}, because extreme betas tend to drift back. The market explains only "
                  f"{p(N('w_r2'), 0)} of Adyen's weekly moves, so the estimate is noisy; the grid on the next page shows what a "
                  "point either way does.",
                  "<b>Mid-period discounting.</b> Each year's cash arrives on average in the middle of the year, so FY2027 is "
                  "discounted one year from 30 June 2026 and H2 2026 a quarter of a year. The terminal value sits at the end "
                  "of FY2031, 5.5 years out.", cls="cols2"))
    page(body)


def p_dcf(g):
    B = lambda k: N(k)
    steps = [("PV of cash\nflows", B("d_pv") / 1000, "delta"), ("PV of\nterminal", B("d_pvtv") / 1000, "delta"),
             ("Own\ncash", B("d_cash") / 1000, "delta"), ("Leases", -B("d_lease") / 1000, "delta"),
             ("Equity\n30 Jun", B("d_eq0") / 1000, "end"),
             ("Roll to\n7 Dec", (B("d_eq") - B("d_eq0")) / 1000, "delta"), ("Equity\n7 Dec", B("d_eq") / 1000, "end")]
    wf = waterfall(HALF, 226, steps, 0, 40, [0, 10, 20, 30, 40], lambda v: f"{v:.0f}",
                   lambda v, d: f"{v:+.1f}" if d else f"{v:.1f}")
    keys = [(("Present value of cash flows, H2 2026–FY2031", n(B("d_pv"))), ""),
            (("Terminal value at end FY2031 (Gordon growth)", n(B("d_tv"))), ""),
            (("  × discount factor (5.5 years)", f"{B('d_tvdf'):.3f}"), "it"),
            (("Present value of the terminal value", n(B("d_pvtv"))), ""),
            (("Enterprise value at 30 Jun 2026", n(B("d_ev"))), "tot"),
            (("+ Own cash, pro forma − leases", n(B("d_cash") - B("d_lease"))), ""),
            (("× roll forward to 7 Dec 2026", f"{B('d_roll'):.4f}"), "it"),
            (("Equity value, 7 Dec 2026", n(B("d_eq"))), "tot"),
            (("÷ Diluted shares (m)", n(g["shares"], 2)), ""),
            (("Value per share", e(g["vps"], 2)), "hl"),
            (("Upside to the share price", p(B("d_up"), 1, True)), "")]
    g0 = int(CELLS["grid"].split("!C")[1])
    vals = [[S("DCF", f"{c}{g0 + i}") for c in "CDEFG"] for i in range(5)]
    grid = heat_table([p(S("DCF", f"{c}{g0 - 1}")) for c in "CDEFG"], [p(S("DCF", f"B{g0 + i}"), 2) for i in range(5)],
                      vals, g["price"], (2, 2), "terminal growth", "WACC")
    below = sum(1 for r_ in vals for v in r_ if v < g["price"])
    body = (head("Valuation", f"The base-case DCF gives {e(g['vps'])} per share",
                 f"Enterprise value is the present value of cash flows plus a terminal value, which is {p(B('d_tvpct'), 0)} of the "
                 f"total at an implied {B('d_tvx'):.1f}x FY2031 EBITDA. Only Adyen's own cash enters the bridge.") +
            row(ex("From cash flows to equity value", "€ bn", wf, "DCF tab."),
                ex("Value per share", "€ m unless stated", table(["", "Value"], keys, cls="lg"), "DCF tab.")) + gap("l") +
            ex("Value per share by WACC and terminal growth", "€; outlined = base case; red = below the share price. Every cell "
               "re-discounts the same cash flows", grid, "DCF tab: each cell is one live Excel formula.") + gap("l") +
            prose(f"<b>Most of the value is after 2031.</b> With {p(B('d_tvpct'), 0)} of enterprise value in the terminal value, "
                  f"the call rests on what Adyen earns once growth slows. The implied {B('d_tvx'):.1f}x FY2031 EBITDA is a "
                  "peer-like multiple reached only after five more years of growth.",
                  f"<b>The grid.</b> {below} of 25 cells {'is' if below == 1 else 'are'} below {e(g['price'])}. The value falls "
                  f"about €{(vals[1][2] - vals[3][2]) / 2:,.0f} per share for each half point on the WACC, which is why F1 "
                  f"is framed around growth and the WACC that would justify the price ({p(g['flip'])}).",
                  "<b>Rolled to the valuation date.</b> Cash flows are counted from 1 July 2026, so the 30 June equity value is "
                  f"carried forward 160 days to 7 December at the WACC, adding €{(B('d_eq') - B('d_eq0')) / 1000:,.1f}bn.",
                  cls="cols2") + gap() +
            take("What the DCF rests on, and how to test it", [
                f"<b>Growth to 2031:</b> {p(g['cb'])} a year in volume; the reverse DCF shows the price needs {p(g['ci'])}.",
                f"<b>The terminal value:</b> {p(B('d_tvpct'), 0)} of EV at {p(g['tg'], 0)} growth; the grid moves it ±1 point.",
                f"<b>The discount rate:</b> {p(g['wacc'])}; our base case is still worth the price at {p(g['flip'])}.",
                "<b>Reproduce it:</b> change any blue cell on the Assumptions tab and the value per share above updates."]))
    page(body)


SCEN_ROWS = [("Volume growth FY2027E", 6, lambda v: p(v)), ("Take-rate decline per year", 7, lambda v: p(v)),
             ("EBITDA margin FY2031E", 8, lambda v: p(v, 0)), ("Capex % net revenue", 9, lambda v: p(v, 0))]
STORIES = [("Bear", "Tiering race to the bottom", "Growth only from existing merchants (F3); the take rate falls faster; "
            "recurring costs keep pace with revenue (F4), so the margin drifts to 48%; capex stays at the 2026 level.", RED),
           ("Base", "Growth with a pricing bill", "Growth fades from today's pace; the take rate keeps falling at the observed "
            "3.3% a year (F2); the margin recovers only to FY2025's 53%.", HOUSE),
           ("Bull", "Platform compounding", "Q3's acceleration holds; tiering slows as Talon.One and Orb lift pricing; operating "
            "leverage restores the withdrawn 'above 55%' objective.", TEAL)]


def p_scen(g):
    rows = [((lab, *[f(S("Scenarios", f"{c}{r}")) for c in "BCD"]), "") for lab, r, f in SCEN_ROWS]
    rows += [(("Volume CAGR FY2026–31", *[p(S("Scenarios", f"{c}10")) for c in "BCD"]), "it"),
             (("Take rate FY2031E (bps)", *[f"{S('Scenarios', f'{c}11'):.1f}" for c in "BCD"]), "it"),
             (("Value per share", *[e(S("Scenarios", f"{c}14")) for c in "BCD"]), "hl"),
             (("vs share price", *[p(S("Scenarios", f"{c}14") / g["price"] - 1, 0, True) for c in "BCD"]), ""),
             (("Probability (judgement)", *[p(S("Scenarios", f"{c}15"), 0) for c in "BCD"]), "tot")]
    t1 = table(["", "Bear", "Base", "Bull"], rows, cls="lg")
    hb = hbar_chart(CW, [("Bear: tiering race to the bottom (30%)", g["bear"], RED_L),
                         ("Base: growth with a pricing bill (50%)", g["base"], HOUSE, True),
                         ("Bull: platform compounding (20%)", g["bull"], TEAL3),
                         ("Probability-weighted = target price", g["target"], TEAL, True),
                         ("Peer median EV / EBITDA (no-growth floor)", N("cp_val"), GREY_L)],
                    0, 1600, lambda v: e(v), label_w=230, row_h=27, bar_h=15, top=22,
                    refs=[(g["price"], f"Price {e(g['price'])}", BRONZE)], ticks=[0, 400, 800, 1200, 1600],
                    tfmt=lambda v: f"€{v:,.0f}")
    stories = "".join(
        f'<div style="display:grid;grid-template-columns:78px 1fr;gap:10px;padding:6px 0;border-bottom:.6px solid {GRID}">'
        f'<div><div style="font-weight:700;color:{c};font-size:9.4px">{nm}</div>'
        f'<div style="font-weight:700;font-size:12px;color:{HOUSE};margin-top:2px">{e(S("Scenarios", f"{k}14"))}</div></div>'
        f'<div class="prose" style="font-size:9.4px;line-height:1.45"><b>{t}.</b> {d}</div></div>'
        for (nm, t, d, c), k in zip(STORIES, "BCD"))
    pbs = [k / 10 for k in range(11)]
    rest = (5 * g["base"] + 2 * g["bull"]) / 7
    vals = [pb * g["bear"] + (1 - pb) * rest for pb in pbs]
    lo = math.floor(min(vals + [g["price"]]) / 100) * 100
    hi = math.ceil(max(vals) / 100) * 100
    pch = line_chart(HALF, 176, [f"{int(pb * 100)}%" for pb in pbs],
                     [{"ys": vals, "c": HOUSE, "w": 2.2, "dots": [3], "lab_at": {3: (f"Our 30%: {e(g['target'])}", 6, -8, "start")}}],
                     lo, hi, list(range(lo, hi + 1, 100 if hi - lo <= 600 else 200)), lambda v: f"€{v:,.0f}",
                     show=[0, 2, 4, 6, 8, 10], left=40, refs=[(g["price"], f"Price {e(g['price'])}", BRONZE, "left")])
    body = (head("Valuation", f"Weighting three scenarios gives a {e(g['target'])} target price",
                 f"Three named stories move volume, take rate, margin and capex together, each run through the whole model with "
                 f"the switch on the Assumptions tab. Bear {e(g['bear'])}, base {e(g['base'])}, bull {e(g['bull'])}; weighted "
                 f"30/50/20 they give our target, {p(g['up'], 0, True)} from the price.") +
            ex("Three stories, the target and the floor", "Value per share, €; probability in brackets (our judgement)", hb,
               "Scenarios and Comps tabs.") + gap("l") +
            row(ex("Inputs and outputs by story", "Top four rows are the drivers; the rest are model outputs", t1, "Scenarios tab."),
                ex("If the bear case is more likely", "Weighted value as the bear probability rises; base and bull keep a 5 : 2 ratio",
                   pch + f'<div class="small" style="text-align:center;margin-top:2px">Probability of the bear case →</div>',
                   "Scenarios tab.")) + gap("l") +
            ex("What each story says", "Drivers move together, so faster growth comes with a slower price fall and a higher margin",
               stories, "Scenarios tab. Probabilities are our judgement, written before the target was set.") + gap() +
            take("Reading the price", [
                f"For {e(g['price'])} to be fair, the bear story needs about {p(N('sc_be'), 0)} probability. We give it 30%, more "
                f"than the bull, because F2 and F4 point that way.",
                f"The peer multiple gives {e(N('cp_val'))}: what Adyen is worth if it stopped growing today. It is a floor, not a "
                "value (next page)."]))
    page(body)


def p_comps(g):
    rows = []
    for r in range(5, 10):
        rows.append(((S("Comps", f"A{r}"), S("Comps", f"B{r}"), S("Comps", f"C{r}"), n(S("Comps", f"D{r}"), 1),
                      n(S("Comps", f"E{r}"), 1), n(S("Comps", f"F{r}"), 1), n(S("Comps", f"G{r}"), 2),
                      f"{S('Comps', f'H{r}'):.1f}x", f"{S('Comps', f'I{r}'):.1f}x", f"{S('Comps', f'J{r}'):.1f}x",
                      p(S("Comps", f"K{r}"), 1, True)), ""))
    rows.append((("Peer median", "", "", "", "", "", "", f"{S('Comps', 'H10'):.1f}x", f"{S('Comps', 'I10'):.1f}x",
                  f"{S('Comps', 'J10'):.1f}x", p(S("Comps", "K10"), 1, True)), "tot"))
    rows.append((("Adyen, own-cash EV", "ADYEN", "EUR", n(S("Comps", "D11"), 1), n(S("Comps", "E11"), 1), n(S("Comps", "F11"), 1),
                  n(S("Comps", "G11"), 2), f"{S('Comps', 'H11'):.1f}x", f"{S('Comps', 'I11'):.1f}x", "",
                  p(S("Comps", "K11"), 1, True)), "hl"))
    rows.append((("Memo: Adyen, aggregator EV", "", "", "", n(S("Comps", "E12"), 1), "", n(S("Comps", "G12"), 2), "",
                  f"{S('Comps', 'I12'):.1f}x", "", ""), "it"))
    t1 = table(["Company", "Ticker", "Ccy", "Mkt cap bn", "EV bn", "LTM rev. bn", "LTM EBITDA bn", "EV/Rev", "EV/EBITDA",
                "Fwd P/E", "Rev. growth"], rows, cls="lg")
    nt = table(["Peer", "Business model and comparability"],
               [((f"<b>{S('Comps', f'A{r}')}</b>", S("Comps", f"L{r}")), "") for r in range(5, 10)], wrap=(1,), widths=["20%", "80%"])
    pts = [(S("Comps", f"A{r}"), S("Comps", f"K{r}"), S("Comps", f"I{r}")) for r in range(5, 10)] + [("Adyen", S("Comps", "K11"), S("Comps", "I11"))]
    w, h, left, bottom = HALF, 226, 34, 30
    X = sc(-.2, .3, left, w - 10)
    Y = sc(4, 20, h - bottom, 10)
    inner = yaxis(left, w - 10, Y, [4, 8, 12, 16, 20], lambda v: f"{v:.0f}x")
    for v in (-.2, -.1, 0, .1, .2, .3):
        inner += T(X(v), h - bottom + 12, f"{v * 100:.0f}%", 7.6, INK2, "middle")
    inner += T((w + left) / 2, h - 2, "Consensus revenue growth, next year", 7.6, INK2, "middle")
    inner += line(X(0), 10, X(0), h - bottom, GREY2, .7, "2 2")
    nudge = {"Fiserv": (6, 12, "start"), "PayPal": (7, -6, "start"), "Worldline": (-7, -6, "end"), "Nexi": (7, 4, "start"),
             "Global Payments": (0, -9, "middle")}
    for nm, gx, my in pts:
        c = HOUSE if nm == "Adyen" else GREY
        inner += dot(X(gx), Y(my), c, 5.5 if nm == "Adyen" else 4)
        dx, dy, anc = nudge.get(nm, (9, 3, "start"))
        inner += T(X(gx) + dx, Y(my) + dy, nm + (" (acq.)" if nm == "Global Payments" else ""), 8, c,
                   anc, 700 if nm == "Adyen" else 400)
    scat = svg(w, h, inner)
    imp = [(("Peer median EV / LTM EBITDA", f"{N('cp_med'):.1f}x"), ""),
           (("× Adyen LTM EBITDA (€ bn)", n(N("cp_ltm"), 2)), ""),
           (("+ own cash − leases, ÷ shares", ""), "it"),
           (("Value per share at the peer multiple", e(N("cp_val"))), "hl"),
           (("  vs the share price", p(N("cp_vs"), 0, True)), "it"),
           (("Adyen's own multiple (own-cash EV)", f"{N('cp_ady'):.1f}x"), ""),
           (("Terminal value in our DCF ÷ FY2031E EBITDA", f"{N('d_tvx'):.1f}x"), "")]
    body = (head("Valuation", "Adyen trades at twice the peer EV/EBITDA multiple, with much faster growth",
                 "The listed payment peers are mature acquirers and wallets, several levered or restructuring. None combines "
                 "Adyen's growth, net cash and single platform, so multiples are a cross-check, not the valuation.") +
            ex("Payment peers, last twelve months", "Local currency; Adyen on our own-cash basis", t1,
               "stockanalysis.com (S&P Global Market Intelligence data), 7 Dec 2026, secondary (S8); Comps tab.") + gap("l") +
            row(ex("EV / EBITDA against growth", "LTM EV/EBITDA vs consensus revenue growth", scat,
                   "Comps tab. Global Payments' growth is inflated by an acquisition; Nexi's reflects disposals."),
                ex("What the peer multiple implies for Adyen", "€ per share unless stated", table(["", "Value"], imp, cls="lg"),
                   "Comps and DCF tabs.") + gap("s") +
                prose(f"<b>A floor, not a value.</b> At the peer median Adyen is worth {e(N('cp_val'))}, "
                      f"{p(-N('cp_vs'), 0)} below the price: roughly what Adyen is worth if it stopped growing today.")) + gap("l") +
            ex("Why each peer is only a partial match", "", nt, "Comps tab; company filings as summarised by the aggregator."))
    page(body)


# ----------------------------------------------------------------------------------------------- 8 risks, catalysts, F6

def p_risks(g):
    mark("risks")
    rk = [("R1", "Tiering accelerates", f"Take rate falls {p(S('Scenarios', 'B7'))} a year, not {p(N('dec'))}", "Bear case",
           "F2 shows tiering is ongoing; a price war would speed it up"),
          ("R2", "Volume growth fades faster", f"FY2027 growth {p(S('Scenarios', 'B6'))}, not {p(N('g27'), 0)}", "Bear case",
           "Largest single driver of value (F1)"),
          ("R3", "Costs keep outgrowing revenue", f"FY2031 margin {p(S('Scenarios', 'B8'), 0)}, not {p(N('m31'), 0)}", "Bear case",
           "Other opex +31% in H1 2026; F4 borderline"),
          ("R4", "Rate cuts on merchant float", "Yield on the float below 2%", "Float line",
           f"1 pt off rates ≈ €{S('History', 'P67'):,.0f}m pre-tax a year"),
          ("R5", "Discount rate rises (de-rating)", f"WACC toward {p(g['flip'])}", "DCF grid", "Growth stocks de-rate regardless of execution"),
          ("R6", "Acquisitions under-deliver", "Talon.One and Orb cost ~1 pt of 2026 margin", "Not modelled",
           "Payback not modelled either way")]
    t1 = table(["", "Risk", "How the model tests it", "Where", "Evidence"],
               [((f"<b>{a}</b>", f"<b>{b}</b>", c, d, e_), "") for a, b, c, d, e_ in rk],
               wrap=(1, 2, 4), widths=["5%", "23%", "30%", "11%", "31%"], cls="lg")
    cats = [(("28 Jan 2027", "Extraordinary general meeting", "New CFO from 1 Feb 2027"), ""),
            (("~6 Feb 2027", "Our preview published and locked", "FY2026 forecasts on the record before results"), "hl"),
            (("11 Feb 2027", "H2 2026 results and 2027 objectives", "Volume, take rate, margin, capex: the main test"), "hl"),
            (("By 13 Feb 2027", "Our reaction note", "Score the forecasts; say where the model was wrong"), "")]
    t2 = table(["Date", "Event", "Why it matters"], cats, wrap=(1, 2), widths=["16%", "38%", "46%"], cls="lg")
    f6 = [(("Processed volume (€ bn)", n(fc(5)[1]), "On lock date", ""), ""),
          (("Net revenue (€ m)", n(fc(9)[1]), "", ""), ""),
          (("Take rate (bps)", f"{fc(7)[1]:.2f}", "", ""), ""),
          (("EBITDA margin", p(fc(11)[1]), "", ""), "")]
    t3 = table(["FY2026E", "Ours", "Consensus", "Actual"], f6, cls="lg")
    watch = [(("2027 volume growth objective", f"Implied path below {p(N('rv_hold'))} a year → Hold", "F1"), ""),
             (("H2 2026 take rate", "Falling faster than 5% a year → bear case", "F2"), ""),
             (("Existing-merchant growth (if disclosed)", f"Toward the {p(g['be'])} break-even → tighten tiers", "F3"), ""),
             (("2027 EBITDA margin objective", "Back above 52% → F4 was a one-off; below 50% → bear", "F4"), "")]
    t4 = table(["What to watch", "What would change our view", ""], watch, wrap=(1,), widths=["36%", "56%", "8%"], cls="lg")
    body = (head("Risks, catalysts and the February call (F6)", "The main risks are deeper tiering, slower volume and rising costs",
                 "The first three risks run together in our bear case, which is worth close to the price. On 11 February Adyen "
                 "reports H2 2026 and sets its 2027 objectives; our FY2026 forecasts go on the record first.") +
            ex("Key risks", "Each tested in the model or stated as outside it", t1, "Scenarios, DCF and History tabs.") + gap("l") +
            row(ex("Catalyst calendar", "", t2, "Adyen investor calendar (S10)."),
                ex("The February call: forecasts to be scored", "Consensus (secondary) added on the lock date; actuals on 11 Feb",
                   t3, "February call tab.")) + gap("l") +
            ex("What we will watch on the day", "Each line maps to a finding", t4, "This report.") + gap() +
            row(take("Decision rule for F6, set before the data",
                     "If we beat consensus on at least two of the four metrics, the model shows an edge. Otherwise, report where the model "
                     "was wrong and fix it. Either way, the scorecard is published."),
                take("What we did not model", ["Interchange or scheme-fee regulation (net revenue is after these).",
                                               "Loss of a top-ten merchant (concentration is not disclosed).",
                                               "Returns on the acquisitions."], "rd")))
    page(body)


def p_reco(g):
    mark("reco")
    blocks = [
        ("1", "For investors", f"{esc(g['rating'])}, target price {e(g['target'])} ({p(g['up'], 0, True)})",
         [f"The price assumes {p(g['ci'])} volume growth a year to 2031; Adyen grew {p(S('History', 'P55'), 0)} in H1 2026 and "
          f"30% in Q3. Our base case is {p(g['cb'])}, and even our bear case grows {p(S('Scenarios', 'B10'))} a year.",
          "The target is scenario-weighted and already carries a 30% bear case."],
         [f"2027 objectives implying volume growth below {p(N('rv_hold'))} a year (the Hold boundary).",
          f"A required return near {p(g['flip'])}."],
         "F1, scenarios"),
        ("2", "For Adyen management: pricing", "Keep the volume tiers, with a floor",
         [f"Existing merchants grew {p(g['egr'])}, {N('be_x'):.1f}x the {p(g['be'])} break-even per bp. The tiers cost about "
          f"€{N('be_cost'):,.0f}m of net revenue a year ({p(N('be_pct'))} of FY2026E).",
          f"Do not tier below ~{N('be_floor'):.0f} bps, where one more bp needs more volume than merchants add. Each 0.1 bp less "
          f"give-up is worth €{N('be_01'):,.1f}m a year.",
          "Measure the share of growth the tiers cause; public data cannot."],
         ["Existing-merchant growth falling toward the break-even.",
          "Merchants reaching a lower tier growing no faster than those that do not."],
         "F2, F3"),
        ("3", "For Adyen management: cost", "Hold other operating expenses to net revenue growth",
         [f"Other operating expenses grew {p(hist(57)[14], 0)} in H1 2026 against net revenue {p(hist(54)[14], 0)}, and are the "
          f"largest recurring line in the margin cut ({abs(S('Costs', 'B50')) * 100:.1f} pts).",
          "Holding them to revenue growth from 2027 is what our base case needs to return to 53% by 2031."],
         ["2027 guidance showing the spend lifts growth (volume above 25%).", "A 2027 margin objective back above 52%."],
         "F4")]
    out = ""
    for k, who, head_, why, mind, ev in blocks:
        out += (f'<div style="display:grid;grid-template-columns:34px 1fr;gap:14px;padding:12px 0 14px;border-top:.9px solid {INK}">'
                f'<div style="font-size:22px;font-weight:700;color:{HOUSE};line-height:1">{k}</div><div>'
                f'<div class="sec" style="margin-bottom:2px">{who}</div>'
                f'<div style="font-size:14px;font-weight:700;color:{INK};margin-bottom:7px">{head_}</div>' +
                row(prose("<ul>" + "".join(f"<li>{x}</li>" for x in why) + "</ul>"),
                    take("What would change our mind", mind, "side") +
                    f'<div class="small" style="margin-top:6px">Evidence: {ev}</div>', cols="1fr 210px") + "</div></div>")
    body = (head("Recommendations", "Buy the shares; Adyen should keep its volume tiers and hold cost growth",
                 "The findings lead to a rating for investors and to two decisions for management, one on pricing and one on cost. "
                 "Each comes with the number that would change it.") + out + gap("s") +
            ex("Each action in numbers", "The number behind each action, its benchmark and what is at stake",
               table(["Action", "Our number", "Benchmark", "At stake"], [
                   ((f"<b>Investors:</b> {esc(g['rating'])}", f"Price implies {p(g['ci'])} volume growth a year",
                     f"Our base case {p(g['cb'])}", f"{e(g['target'] - g['price'])} a share to the target"), ""),
                   (("<b>Pricing:</b> keep the tiers", f"Existing merchants grew {p(g['egr'])}",
                     f"Break-even {p(g['be'])} per bp; floor ~{N('be_floor'):.0f} bps",
                     f"Tiers cost €{N('be_cost'):,.0f}m a year; €{N('be_01'):,.1f}m per 0.1 bp"), ""),
                   (("<b>Cost:</b> hold other opex", f"Other opex +{hist(57)[14] * 100:.0f}% in H1 2026",
                     f"Net revenue +{hist(54)[14] * 100:.0f}%", f"{abs(S('Costs', 'B50')) * 100:.1f} pts of 2026 margin"), "")],
                     wrap=(0, 1, 2, 3), widths=["22%", "27%", "24%", "27%"], cls="lg"),
               "Cover, Pricing break-even and Costs tabs."))
    page(body)


# ----------------------------------------------------------------------------------------------- appendix

def p_appx_pl(g):
    mark("appx")
    yrs = [f"FY{y % 100}A" for y in range(2019, 2026)] + [f"FY{y % 100}E" for y in range(26, 32)]
    vol = fy(7) + fc(5)[1:]
    nr = fy(18) + fc(9)[1:]
    eb = fy(30) + fc(12)[1:]
    da = fy(31) + fc(14)[1:]
    ebit = fy(32) + fc(15)[1:]
    cx = fy(40) + fc(19)[1:]
    bl = [""] * 6
    rows = [
        (("Processed volume (€ bn)", *[n(v) for v in vol]), ""),
        (("Take rate (bps)", *[f"{nr[i] / vol[i] * 10:.1f}" for i in range(13)]), ""),
        (("Net revenue", *[n(v) for v in nr]), "sub"),
        (("  growth", "", *[p(nr[i] / nr[i - 1] - 1) for i in range(1, 13)]), "it"),
        (("Employee benefits", *[n(-v) for v in fy(27)], *bl), ""),
        (("Other operating expenses", *[n(-v) for v in fy(28)], *bl), ""),
        (("Other income / (expenses)", *[n(v) for v in fy(29)], *bl), ""),
        (("EBITDA", *[n(v) for v in eb]), "sub"),
        (("  margin", *[p(eb[i] / nr[i]) for i in range(13)]), "it"),
        (("Amortisation and depreciation", *[n(-v) for v in da]), ""),
        (("EBIT", *[n(v) for v in ebit]), "tot"),
        (("Finance income", *[n(v) for v in fy(33)], *bl), ""),
        (("Finance expense and other", *[n(-fy(34)[i] + fy(35)[i]) for i in range(7)], *bl), ""),
        (("Pre-tax profit", *[n(v) for v in fy(36)], *bl), "tot"),
        (("Income taxes", *[n(-v) for v in fy(38)], *bl), ""),
        (("Net income", *[n(v) for v in fy(39)], *bl), "tot"),
        (("Capex", *[n(-v) for v in cx]), ""),
        (("FTE (year end)", *[n(hist(42)[2 * k + 1]) for k in range(7)], *bl), "")]
    t1 = table(["€ m", *yrs], rows, est_from=8)
    tax = [fy(38)[i] / fy(36)[i] for i in range(7)]
    ni = [fy(39)[i] / fy(18)[i] for i in range(7)]
    rat = [(("EBIT margin", *[p(ebit[i] / nr[i]) for i in range(13)]), ""),
           (("D&A % net revenue", *[p(da[i] / nr[i]) for i in range(13)]), ""),
           (("Capex % net revenue", *[p(cx[i] / nr[i]) for i in range(13)]), ""),
           (("Capex ÷ D&A (x)", *[f"{cx[i] / da[i]:.1f}" for i in range(13)]), ""),
           (("Effective tax rate", *[p(t) for t in tax], *bl), ""),
           (("Net income margin", *[p(v) for v in ni], *bl), "")]
    body = (head("Appendix 1", "Income statement, FY2019A–FY2025A and base-case projections",
                 "Actuals are the sum of Adyen's two half-year reports (H2 2019 and H1 2020 restated). Projections are the base "
                 "case; below EBIT the model forecasts only the interest on the float, so tax and net income are not projected.") +
            ex("Income statement", "€ m unless stated; shaded columns forecast", t1,
               "Adyen shareholder letters H1 2019–H2 2025 (History tab); Forecast tab.") + gap("l") +
            ex("Margins, investment and tax", "Shaded columns forecast", table(["", *yrs], rat, est_from=8),
               "History and Forecast tabs. Capex includes POS rental terminals.") + gap("l") +
            prose("<b>Restatement.</b> In H2 2020 Adyen corrected an error that changed H2 2019 and H1 2020 (H2 2019 net "
                  "revenue €275.6m → €296.6m). The model uses restated figures; H1 2019 is as first reported.",
                  "<b>Capex</b> here is cash capex including POS rental terminals, slightly above Adyen's own definition. "
                  "<b>Pre-tax profit</b> is rebuilt from its parts and ties to the reported figure in every half (Checks tab).",
                  cls="cols2"))
    page(body)


def p_appx_cash(g):
    ocf, cap, ni, da = fy(41), fy(40), fy(39), fy(31)
    rows2 = [(("Operating cash flow, reported", *[n(v) for v in ocf]), ""),
             (("  of which merchant-fund swings (OCF − net income − D&A)", *[n(ocf[i] - ni[i] - da[i]) for i in range(7)]), "it"),
             (("Capex", *[n(-v) for v in cap]), ""),
             (("Net income + D&A − capex (clean proxy)", *[n(ni[i] + da[i] - cap[i]) for i in range(7)]), "tot"),
             (("  as % of net revenue", *[p((ni[i] + da[i] - cap[i]) / fy(18)[i], 0) for i in range(7)]), "it")]
    t2 = table(["€ m", *[f"FY{y % 100}A" for y in range(2019, 2026)]], rows2, cls="lg")
    cch = bar_chart(CW, 200, [f"FY{y % 100}" for y in range(2019, 2026)],
                    [("Operating cash flow, reported", ocf, GREY2), ("Clean proxy", [ni[i] + da[i] - cap[i] for i in range(7)], HOUSE)],
                    0, 2500, [0, 500, 1000, 1500, 2000, 2500], lambda v: f"{v:,.0f}", vfmt=lambda v: f"{v:,.0f}", bw_frac=.66,
                    leg=[("Operating cash flow, reported", GREY2, "box"), ("Net income + D&A − capex", HOUSE, "box")])
    br = [(("Own cash at 30 Jun 2026 (Adyen: €4.9bn)", n(S("History", "P48"))), ""),
          (("− Acquisition consideration still to pay (Talon.One, Orb)", n(g["own_cash"] - S("History", "P48"))), ""),
          (("Own cash, pro forma (Adyen: about €4.6bn)", n(g["own_cash"])), "tot"),
          (("− Lease liabilities", n(-g["leases"])), "")]
    body = (head("Appendix 2", "Cash: why reported cash flow is not used",
                 "Reported operating cash flow swings with merchant balances in transit, so it can be several times net income in "
                 "a strong half. The DCF builds free cash flow from EBIT instead, and the bridge uses only own cash.") +
            ex("Reported operating cash flow against a clean proxy", "€ m, financial years", t2,
               "History tab; Adyen interim financial statements.") + gap("l") +
            ex("Reported cash flow swings with merchant balances; the proxy does not", "€ m, financial years", cch,
               "History tab.") + gap("l") +
            row(ex("Own cash, pro forma for the acquisitions", "€ m", table(["", "€ m"], br, cls="lg"),
                   "H1 2026 letter (S3); Assumptions tab."),
                prose("<b>Why pro forma.</b> Talon.One (€750m) and Orb ($335m) closed on 1 July 2026, after the balance sheet "
                      "date. Most of the price had been paid before 30 June; the rest takes own cash from €4.9bn to Adyen's "
                      "stated €4.6bn.",
                      "<b>Why not reported cash flow.</b> In FY2021 operating cash flow was €1.8bn against net income of €0.5bn "
                      "because merchant payables rose. That cash belongs to merchants. Building FCFF from EBIT × (1 − tax) + D&A − "
                      "capex − working capital avoids counting it.")))
    page(body)


TAB_MAP = [("Cover", "Rating, target, the six findings, tab map"), ("Assumptions", "Every input with its source; scenario switch"),
           ("History", "15 half-years of reported figures and KPIs"), ("Yield bridge", "Take-rate bridge: mix vs within (F2)"),
           ("Costs", "Cost per € bn and the margin walk (F4)"), ("Pricing break-even", "Tiering break-even (F3)"),
           ("Forecast", "Volume × take rate → EBITDA → FCFF"), ("WACC", "CAPM; beta by SLOPE on weekly returns"),
           ("DCF", "Discounting, terminal value, bridge, WACC × g grid"), ("Reverse DCF", "Goal Seek for implied growth (F1)"),
           ("Scenarios", "Bear, base, bull and the target"), ("Comps", "Five payment peers"),
           ("February call", "FY2026 forecasts to score (F6)"), ("Checks", "12 checks; overall must read OK"),
           ("Sources", "Mirrored from sources.md")]


def p_appx_model(g):
    checks = [(S("Checks", f"A{r}"), S("Checks", f"B{r}")) for r in range(5, 17) if S("Checks", f"A{r}")]
    ck = table(["Check", "Result"], [((f'<span style="white-space:normal">{esc(a)}</span>', f"<b>{b}</b>"), "")
                                     for a, b in checks], wrap=(0,), widths=["92%", "8%"])
    rows = []
    for ln in open(ROOT / "sources.md", encoding="utf-8"):
        if ln.startswith("| S"):
            pt = [x.strip() for x in ln.strip().strip("|").split("|")]
            if len(pt) >= 7:
                what = re.sub(r"\*\*", "", pt[1])
                what = what if len(what) <= 84 else what[:what.rfind(" ", 0, 82)] + " …"
                kind = "Primary" if pt[5].lower().startswith("primary") else "Secondary"
                rows.append(((f"<b>{pt[0]}</b>", esc(what), esc(pt[2].split(";")[0][:30]), kind), ""))
    t2 = table(["ID", "What it supports", "Publisher", "Type"], rows, wrap=(1, 2), widths=["5%", "62%", "21%", "12%"])
    txt = [
        "<b>About this report.</b> An independent student research project by Muhammad Ghazwan. It is not investment advice, "
        "not a recommendation to buy or sell any security, and not produced by or affiliated with Adyen N.V. or any financial "
        "institution. The author holds no position in Adyen shares.",
        "<b>Rating and target.</b> The rating follows the F1 rule set before the data: Buy if the volume growth implied by the "
        "share price is at least 5 points below our base case; Hold within ±5; Sell if at least 5 above. The target price is "
        "the probability-weighted value of three scenarios on a twelve-month view.",
        "<b>How the numbers are checked.</b> A separate Python script rebuilds the forecast, WACC and DCF from the inputs "
        "alone and must match the workbook to the cent.",
        "<b>Limits.</b> Public data only: no management access, no merchant-level data, and tier schedules are not disclosed. "
        "Estimates are marked in the model (yellow). The beta is noisy: the market explains only a quarter of Adyen's weekly "
        f"moves. Peer, consensus and market data are secondary and dated (close of {DATE}). Everything is public at {REPO}."]
    body = (head("Appendix 3", "Checks, sources and disclosures") +
            ex("Checks", f"Overall: {N('chk')}. The tab map is in the repository README.", ck, "Checks tab.") + gap("s") +
            ex("Sources", "Primary = Adyen's own documents; secondary = aggregators and third parties. Full links and read dates "
               "are in sources.md", t2, "sources.md.") +
            gap("s") + f'<div class="sec" style="color:{INK};font-weight:700">Disclosures</div>' + prose(*txt, cls="cols2"))
    page(body)


# ----------------------------------------------------------------------------------------------- build

EXPORT = {                     # README exhibit images: report/exhibits/<name>.png, matched on the exhibit title
    "f1-price-implied": "The gap between the price and our forecast",
    "f2-take-rate-bridge": "What moved the take rate",
    "f3-break-even": "The break-even curve",
    "f4-margin-walk": "EBITDA margin walk, FY2025 to FY2026E",
    "f5-interest": "Finance income as % of pre-tax profit",
    "company-volume": "Processed volume has grown five-fold",
    "valuation-scenarios": "Three stories, the target and the floor",
    "dcf-grid": "Value per share by WACC and terminal growth",
    "comps": "EV / EBITDA against growth",
}

RECT_JS = r"""
<script>
window.addEventListener('load', () => {
  const out = [];
  document.querySelectorAll('.page').forEach((pg, i) => {
    const p = pg.getBoundingClientRect();
    pg.querySelectorAll('.ex').forEach(ex => {
      const r = ex.getBoundingClientRect();
      out.push({page: i, title: ex.querySelector('.et').textContent, x: r.left - p.left, y: r.top - p.top, w: r.width, h: r.height});
    });
  });
  const pre = document.createElement('pre'); pre.id = 'rects'; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
});
</script>"""


def export_exhibits(doc, pdf, tmp):
    """Crop the EXPORT exhibits out of the PDF as PNGs (needs pymupdf; skipped if missing)."""
    try:
        import fitz
    except ImportError:
        print("pymupdf not installed: exhibit images not exported")
        return
    import html as H
    a = Path(tmp) / "rects.html"
    a.write_text(doc.replace("</body>", RECT_JS + "</body>"), encoding="utf-8")
    dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--virtual-time-budget=4000", "--dump-dom", a.as_uri()],
                         check=True, capture_output=True, text=True).stdout
    rects = json.loads(H.unescape(re.search(r'<pre id="rects">(.*?)</pre>', dom, re.S).group(1)))
    d, out = fitz.open(pdf), OUT / "exhibits"
    out.mkdir(exist_ok=True)
    k = 72 / 96                                    # CSS px -> PDF points
    for name, title in EXPORT.items():
        r = next(x for x in rects if title in x["title"])
        clip = fitz.Rect((r["x"] - 10) * k, (r["y"] - 8) * k, (r["x"] + r["w"] + 10) * k, (r["y"] + r["h"] + 8) * k)
        d[r["page"]].get_pixmap(dpi=200, clip=clip).save(out / f"{name}.png")


PREVIEW_PAGE = {"cover.png": 1, "front.png": 2, "summary.png": 4, "thesis-1.png": 6, "dcf.png": 13}
PREVIEWS = {k: 1 for k in PREVIEW_PAGE}

ORDER = [p_cover, p_front, p_contents, p_summary, p_business, p_f1, p_f2, p_f3, p_f4, p_f5, p_forecast, p_wacc_dcf, p_dcf, p_scen,
         p_comps, p_risks, p_reco, p_appx_pl, p_appx_cash, p_appx_model]

AUDIT_JS = r"""
<script>
window.addEventListener('load', () => {
  const out = [];
  document.querySelectorAll('.page').forEach((pg, i) => {
    const body = pg.querySelector('.body');
    if (!body) { out.push({page: i + 1, fill: 100, issues: []}); return; }
    const r = body.getBoundingClientRect();
    let bottom = r.top;
    body.querySelectorAll('*').forEach(el => { const b = el.getBoundingClientRect(); if (b.height > 0 && b.bottom > bottom) bottom = b.bottom; });
    const issues = [];
    if (body.scrollHeight > body.clientHeight + 1) issues.push('OVERFLOW ' + (body.scrollHeight - body.clientHeight) + 'px');
    body.querySelectorAll('.prose, .take, table, .ex').forEach(el => {
      if (el.scrollWidth > el.clientWidth + 1) issues.push('WIDE ' + el.className + ' +' + (el.scrollWidth - el.clientWidth));
    });
    pg.querySelectorAll('svg').forEach((s, k) => {
      const sb = s.getBoundingClientRect();
      const texts = [...s.querySelectorAll('text')].filter(t => t.textContent.trim());
      const boxes = texts.map(t => t.getBoundingClientRect());
      boxes.forEach((b, j) => {
        if (b.left < sb.left - 1 || b.right > sb.right + 1 || b.top < sb.top - 1 || b.bottom > sb.bottom + 1)
          issues.push('CLIP svg' + k + ' "' + texts[j].textContent + '"');
      });
      for (let a = 0; a < boxes.length; a++) for (let b = a + 1; b < boxes.length; b++) {
        const A = boxes[a], B = boxes[b];
        const ox = Math.min(A.right, B.right) - Math.max(A.left, B.left), oy = Math.min(A.bottom, B.bottom) - Math.max(A.top, B.top);
        if (ox > 1.5 && oy > 1.5) issues.push('OVERLAP svg' + k + ' "' + texts[a].textContent + '" x "' + texts[b].textContent + '"');
      }
    });
    out.push({page: i + 1, fill: Math.round((bottom - r.top) / r.height * 100), issues});
  });
  const pre = document.createElement('pre'); pre.id = 'audit'; pre.textContent = JSON.stringify(out); document.body.appendChild(pre);
});
</script>"""


def build(values, png_dir=None, audit=False):
    V.update(json.load(open(values)))
    g = numbers()
    for _ in range(2):          # first pass fills SEC (page numbers for the contents page)
        PAGES.clear()
        K.EXHIBITS.clear()
        for fn in ORDER:
            fn(g)
    doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Adyen N.V. · Equity research</title><style>{CSS}</style></head><body>{"".join(PAGES)}</body></html>'
    OUT.mkdir(exist_ok=True)
    pdf = OUT / "adyen-equity-research.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "report.html"
        src.write_text(doc, encoding="utf-8")
        if audit:
            a = Path(tmp) / "audit.html"
            a.write_text(doc.replace("</body>", AUDIT_JS + "</body>"), encoding="utf-8")
            dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--virtual-time-budget=4000", "--dump-dom", a.as_uri()],
                                 check=True, capture_output=True, text=True).stdout
            m = re.search(r'<pre id="audit">(.*?)</pre>', dom, re.S)
            import html as H
            res = json.loads(H.unescape(m.group(1)))
            for r in res:
                flag = " <-- sparse" if r["fill"] < 80 else ""
                print(f"p{r['page']:02d} fill {r['fill']:3d}%{flag}", *r["issues"][:12], sep="\n      " if r["issues"] else "")
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", src.as_uri()],
                       check=True, capture_output=True)
        export_exhibits(doc, pdf, tmp)
        shots = {f"page-{i:02d}.png": (Path(png_dir) if png_dir else None, 2) for i in range(1, len(PAGES) + 1)} if png_dir else {}
        for name, k in PREVIEWS.items():            # README previews: report/pages/<name>.png
            shots[name] = (OUT / "pages", k)
        if shots:
            for i, pg in enumerate(PAGES, 1):
                one = Path(tmp) / f"p{i:02d}.html"
                one.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{pg}</body></html>',
                               encoding="utf-8")
                for name, (d, scale) in shots.items():
                    if d is None or (name.startswith("page-") and name != f"page-{i:02d}.png") or \
                            (not name.startswith("page-") and PREVIEW_PAGE[name] != i):
                        continue
                    d.mkdir(parents=True, exist_ok=True)
                    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                                    f"--force-device-scale-factor={scale}", f"--window-size={W_PAGE},{H_PAGE}",
                                    f"--screenshot={d / name}", one.as_uri()], check=True, capture_output=True)
    print(pdf.relative_to(ROOT), len(PAGES), "pages,", len(K.EXHIBITS), "exhibits")


if __name__ == "__main__":
    args = sys.argv[1:]
    png = args[args.index("--png") + 1] if "--png" in args else None
    build(args[0], png, "--audit" in args)
