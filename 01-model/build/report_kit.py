"""House style, page frame, tables and SVG chart helpers for the equity research report (report.py).

Portrait A4, 794 x 1123 px at 96 dpi. Prose is set in Charter, exhibits and tables in Helvetica Neue.
Colour roles are fixed across every exhibit:
    HOUSE  our base case / Adyen            BRONZE  the share price and what it implies
    TEAL   secondary series, positive steps  RED     negative steps, downside, risk
    GREY   peers, history, context
"""
import html
import re

# ----------------------------------------------------------------------------------------------- palette

HOUSE, HOUSE2 = "#0B3A4A", "#134E61"
TEAL, TEAL2, TEAL3, TINT = "#2A7F8F", "#6FAAB4", "#B5D4D8", "#EAF2F3"
BRONZE, BRONZE_L = "#A86B1F", "#F3E7D5"
RED, RED_L = "#B4432F", "#EBC2B8"
GREY, GREY2, GREY_L, GRID = "#7D858B", "#A9B0B5", "#D9DDE0", "#E7EAEC"
INK, INK2, RULE = "#16191B", "#4A5359", "#C9CFD3"

SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "Charter, 'Iowan Old Style', Georgia, serif"

W_PAGE, H_PAGE = 794, 1123
M_L, M_R = 58, 58
CW = W_PAGE - M_L - M_R          # content width: 678
HALF = (CW - 24) // 2            # two exhibits side by side: 327

REPO = "github.com/mghazwan06-star/adyen-margin-for-growth-equity-case"
DATE = "7 December 2026"


def esc(s):
    return html.escape(str(s))


# ----------------------------------------------------------------------------------------------- formatting

MINUS = "\u2212"


def e(x, d=0):
    return f"€{x:,.{d}f}" if x >= 0 else f"{MINUS}€{-x:,.{d}f}"


def p(x, d=1, sign=False):
    return (f"{x * 100:+.{d}f}%" if sign else f"{x * 100:.{d}f}%").replace("-", MINUS)


def n(x, d=0):
    if x is None or x == "":
        return ""
    s = f"{abs(x):,.{d}f}"
    return f"({s})" if x < 0 and round(abs(x), d) != 0 else s


def pp(x, d=1):
    return f"{x * 100:+.{d}f} pp".replace("-", MINUS)


# ----------------------------------------------------------------------------------------------- CSS

CSS = f"""
@page {{ size: A4; margin: 0 }}
* {{ box-sizing: border-box; margin: 0; padding: 0 }}
html, body {{ background: #fff }}
body {{ font-family: {SANS}; color: {INK}; -webkit-print-color-adjust: exact; print-color-adjust: exact;
  font-variant-numeric: lining-nums tabular-nums }}
.page {{ width: {W_PAGE}px; height: {H_PAGE}px; position: relative; overflow: hidden; page-break-after: always; background: #fff }}
.topline {{ position: absolute; left: 0; right: 0; top: 0; height: 5px; background: {HOUSE} }}
.hdr {{ position: absolute; left: {M_L}px; right: {M_R}px; top: 22px; display: flex; justify-content: space-between;
  align-items: baseline; font-size: 8.6px; color: {INK2}; letter-spacing: .25px; padding-bottom: 6px; border-bottom: .8px solid {RULE} }}
.hdr b {{ color: {HOUSE}; font-weight: 700; letter-spacing: .4px }}
.body {{ position: absolute; left: {M_L}px; right: {M_R}px; top: 58px; bottom: 58px; overflow: hidden }}
.ftr {{ position: absolute; left: {M_L}px; right: {M_R}px; bottom: 24px; display: flex; justify-content: space-between;
  font-size: 7.6px; color: {GREY}; border-top: .8px solid {RULE}; padding-top: 6px }}
.ftr .pg {{ color: {HOUSE}; font-weight: 700; font-size: 8.6px }}

.sec {{ font-size: 8.4px; font-weight: 700; color: {TEAL}; letter-spacing: 1.6px; text-transform: uppercase; margin-bottom: 5px }}
h1 {{ font-size: 20.5px; line-height: 1.22; color: {HOUSE}; font-weight: 700; letter-spacing: -.25px; margin-bottom: 9px }}
h3 {{ font-size: 11.2px; color: {HOUSE}; font-weight: 700; margin: 14px 0 5px; letter-spacing: -.05px }}
h3:first-child {{ margin-top: 0 }}
.stand {{ font-family: {SERIF}; font-size: 11.8px; line-height: 1.52; color: {INK}; margin-bottom: 16px; font-weight: 700 }}
.prose {{ font-family: {SERIF}; font-size: 10.5px; line-height: 1.6; color: {INK}; hyphens: auto; -webkit-hyphens: auto; text-align: left }}
.prose p {{ margin-bottom: 9px }}
.prose p:last-child {{ margin-bottom: 0 }}
.prose b {{ font-family: {SANS}; font-size: 9.6px; color: {HOUSE}; font-weight: 700 }}
.prose ul {{ margin: 0 0 7px 14px }} .prose li {{ margin-bottom: 4px }}
.cols2 {{ column-count: 2; column-gap: 24px }}
.cols2 p {{ break-inside: avoid-column }}
.row {{ display: grid; gap: 0 24px; align-items: start }}
.gap {{ height: 24px }} .gap-s {{ height: 12px }} .gap-l {{ height: 32px }}

.ex {{ border-top: 1.6px solid {HOUSE}; padding-top: 6px; min-width: 0 }}
.ex .et {{ font-size: 9.6px; font-weight: 700; color: {HOUSE}; line-height: 1.3 }}
.ex .et span {{ color: {TEAL} }}
.ex .es {{ font-size: 8.2px; color: {INK2}; margin: 2px 0 9px; line-height: 1.3 }}
.ex .src {{ font-size: 7.4px; color: {GREY}; margin-top: 7px; line-height: 1.35; font-style: italic }}
.ex svg {{ display: block; overflow: visible }}

.take {{ background: {TINT}; border-left: 3px solid {TEAL}; padding: 11px 14px; font-size: 9.4px; line-height: 1.55; color: {INK} }}
.take .tt {{ font-size: 8px; font-weight: 700; color: {TEAL}; letter-spacing: 1.3px; text-transform: uppercase; margin-bottom: 4px }}
.take ul {{ margin-left: 13px }} .take li {{ margin-bottom: 3px }}
.take.br {{ background: {BRONZE_L}; border-left-color: {BRONZE} }} .take.br .tt {{ color: {BRONZE} }}
.take.rd {{ background: #F7E6E2; border-left-color: {RED} }} .take.rd .tt {{ color: {RED} }}
.rule-box {{ border: .8px solid {RULE}; padding: 8px 11px; font-size: 9px; line-height: 1.45 }}

table.t {{ width: 100%; border-collapse: collapse; font-size: 8.7px; line-height: 1.28 }}
table.t th {{ font-weight: 700; color: {HOUSE}; text-align: right; padding: 4px 5px 4px; border-bottom: 1.2px solid {HOUSE};
  white-space: nowrap; vertical-align: bottom }}
table.t td {{ padding: 4.6px 5px; text-align: right; border-bottom: .6px solid {GRID}; white-space: nowrap; vertical-align: top }}
table.t th:first-child, table.t td:first-child {{ text-align: left; padding-left: 0 }}
table.t th:last-child, table.t td:last-child {{ padding-right: 0 }}
table.t td.w, table.t th.w {{ white-space: normal; text-align: left }}
table.t tr.tot td {{ font-weight: 700; border-top: .9px solid {INK}; border-bottom: .9px solid {INK} }}
table.t tr.sub td {{ font-weight: 700; color: {HOUSE}; padding-top: 7px; border-bottom: .6px solid {RULE} }}
table.t tr.hl td {{ background: {TINT}; font-weight: 700 }}
table.t tr.it td:first-child {{ padding-left: 10px; color: {INK2} }}
table.t tr.it td {{ color: {INK2} }}
table.t td.est, table.t th.est {{ background: #F4F7F8 }}
table.t th.est {{ color: {TEAL} }}
table.t td.neg {{ color: {RED} }}
table.t td.pos {{ color: {TEAL} }}
table.t.lg {{ font-size: 9.2px }} table.t.lg td {{ padding: 5.4px 5px }}
.chip {{ display: inline-block; padding: 1px 6px; font-size: 7.6px; font-weight: 700; letter-spacing: .4px; color: #fff; border-radius: 2px }}
.small {{ font-size: 8px; color: {INK2}; line-height: 1.4 }}
svg text {{ font-family: {SANS} }}
"""

PAGES = []


def frame(body, page_no, left_hdr="Adyen N.V. (ADYEN NA)", right_hdr=None, top=None):
    rh = right_hdr or f"Equity research · Initiation of coverage · {DATE}"
    lead = top if top is not None else (f'<div class="topline"></div>'
                                        f'<div class="hdr"><div><b>{left_hdr}</b></div><div>{rh}</div></div>')
    return (f'<section class="page">{lead}'
            f'<div class="body">{body}</div>'
            f'<div class="ftr"><div>Muhammad Ghazwan · Independent equity research · Not investment advice. '
            f'See the disclosures and limits at the end of this report.</div><div class="pg">{page_no}</div></div></section>')


def page(body):
    PAGES.append(frame(body, len(PAGES) + 1))


def head(sec, title, stand=None):
    return (f'<div class="sec">{sec}</div><h1>{title}</h1>' + (f'<div class="stand">{stand}</div>' if stand else ""))


def prose(*paras, cls=""):
    return f'<div class="prose {cls}">' + "".join(x if x.startswith(("<ul", "<p", "<div", "<table")) else f"<p>{x}</p>" for x in paras) + "</div>"


def row(*cells, cols=None, style=""):
    cols = cols or " ".join(["1fr"] * len(cells))
    return f'<div class="row" style="grid-template-columns:{cols};{style}">' + "".join(cells) + "</div>"


def gap(kind=""):
    return f'<div class="gap{("-" + kind) if kind else ""}"></div>'


EXHIBITS = []


def ex(title, sub, inner, src, style=""):
    """An exhibit: numbered title, units line, content, source."""
    EXHIBITS.append(title)
    k = len(EXHIBITS)
    return (f'<div class="ex" style="{style}"><div class="et"><span>Exhibit {k}:</span> {title}</div>'
            f'<div class="es">{sub}</div>{inner}<div class="src">Source: {src}</div></div>')


def take(title, items, kind=""):
    inner = "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>" if isinstance(items, list) else items
    return f'<div class="take {kind}"><div class="tt">{title}</div>{inner}</div>'


def _mn(x):
    x = str(x)
    return x if "<" in x else re.sub(r"(?<![\w])-(?=[\d€.])", MINUS, x)


def table(head_, rows, est_from=None, cls="", widths=None, wrap=()):
    """rows: list of (cells, rowclass). est_from: first estimate column (shaded). wrap: column indexes allowed to wrap."""
    cg = ""
    if widths:
        cg = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    def cl(i, extra=""):
        c = []
        if est_from is not None and i >= est_from:
            c.append("est")
        if i in wrap:
            c.append("w")
        if extra:
            c.append(extra)
        return f' class="{" ".join(c)}"' if c else ""
    h = "".join(f"<th{cl(i)}>{x}</th>" for i, x in enumerate(head_)) if head_ else ""
    body = ""
    for cells, rc in rows:
        body += f'<tr class="{rc or ""}">' + "".join(f"<td{cl(i) if rc not in ('sub',) else ''}>{_mn(x)}</td>"
                                                    for i, x in enumerate(cells)) + "</tr>"
    return f'<table class="t {cls}">{cg}{("<tr>" + h + "</tr>") if h else ""}{body}</table>'


# ----------------------------------------------------------------------------------------------- SVG primitives

def T(x, y, s, size=8.4, fill=INK2, anchor="start", weight=400, extra=""):
    s = re.sub(r"(?<![\w])-(?=[\d€.])", MINUS, str(s))
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{esc(s)}</text>')


def svg(w, h, inner):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


def sc(v0, v1, p0, p1):
    return lambda v: p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def line(x1, y1, x2, y2, c=GRID, w=.8, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}/>'


def rect(x, y, w, h, c, extra=""):
    if w < 0:
        x, w = x + w, -w
    if h < 0:
        y, h = y + h, -h
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, .6):.1f}" height="{max(h, .6):.1f}" fill="{c}" {extra}/>'


def path(pts, c, w=1.8, dash=None, fill="none"):
    d = " ".join(f"{'M' if i == 0 else 'L'}{a:.1f},{b:.1f}" for i, (a, b) in enumerate(pts))
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{ds}/>'


def dot(x, y, c, r=2.6, stroke="#fff"):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width=".8"/>'


def yaxis(x0, x1, y, ticks, fmt, right=False, color=INK2):
    out = ""
    for v in ticks:
        yy = y(v)
        out += line(x0, yy, x1, yy, GRID, .7)
        out += T(x1 + 5 if right else x0 - 5, yy + 2.9, fmt(v), 7.8, color, "start" if right else "end")
    return out


def baseline(x0, x1, y0):
    return line(x0, y0, x1, y0, INK2, .9)


def legend(items, x, y, gap_=16, size=7.9):
    """items: (label, colour, kind) with kind box | line | dash | dot. Returns (svg, width)."""
    out, cx = "", x
    for lab, c, kind in items:
        if kind == "line":
            out += line(cx, y - 3, cx + 14, y - 3, c, 2)
            dx = 18
        elif kind == "dash":
            out += line(cx, y - 3, cx + 14, y - 3, c, 1.6, "3 2")
            dx = 18
        elif kind == "dot":
            out += dot(cx + 4, y - 3, c, 3.2)
            dx = 11
        else:
            out += rect(cx, y - 7.5, 8, 8, c)
            dx = 12
        out += T(cx + dx, y, lab, size, INK2)
        cx += dx + len(lab) * size * .5 + gap_
    return out


# ----------------------------------------------------------------------------------------------- charts

def line_chart(w, h, labels, series, lo, hi, ticks, fmt, show=None, left=34, right=12, top=14, bottom=20,
               shade=None, refs=(), leg=None, label_every=None):
    """series: dicts with ys, c, w, dash, dots (indexes), end (label), dy (end-label nudge), lab_at (index: label)."""
    lh = 16 if leg else 0
    x = sc(0, len(labels) - 1, left + 12, w - right)
    y = sc(lo, hi, h - bottom - lh, top)
    out = yaxis(left, w - right, y, ticks, fmt) + baseline(left, w - right, y(lo))
    ends = []
    for i, lab in enumerate(labels):
        if (show is None or i in show) and lab:
            out += T(x(i), h - bottom - lh + 13, lab, 7.8, INK2, "middle")
    if shade:
        a, b, c = shade
        pts = [(x(i), y(v)) for i, v in enumerate(a)] + [(x(i), y(v)) for i, v in reversed(list(enumerate(b)))]
        out += path(pts + [pts[0]], "none", 0, fill=c)
    for rf in refs:
        v, txt, c = rf[:3]
        lft = len(rf) > 3 and rf[3] == "left"
        out += line(left, y(v), w - right, y(v), c, 1, "4 3") + T(left + 4 if lft else w - right, y(v) - 4, txt, 7.6, c,
                                                                   "start" if lft else "end", 700)
    for s in series:
        pts = [(x(i), y(v)) for i, v in enumerate(s["ys"]) if v is not None]
        out += path(pts, s["c"], s.get("w", 1.8), s.get("dash"))
        for k in s.get("dots", []):
            if s["ys"][k] is not None:
                out += dot(x(k), y(s["ys"][k]), s["c"])
        for k, txt in s.get("lab_at", {}).items():
            ys_ = s["ys"]
            if isinstance(txt, tuple):
                txt, dx, dy, anc = txt
                out += T(x(k) + dx, y(ys_[k]) + dy, txt, 7.8, s["c"], anc, 700)
                continue
            low = 0 < k < len(ys_) - 1 and ys_[k] < ys_[k - 1] and ys_[k] < ys_[k + 1]
            out += T(x(k), y(ys_[k]) + (13 if low else -7), txt, 7.8, s["c"], "middle", 700)
        if s.get("end"):
            a, b = pts[-1]
            ends.append([b + 3 + s.get("dy", 0), a + 6, s["end"], s["c"]])
    ends.sort()                                   # end labels: keep at least 10px apart
    for i in range(1, len(ends)):
        if ends[i][0] - ends[i - 1][0] < 10:
            ends[i][0] = ends[i - 1][0] + 10
    for yy, xx, txt, c in ends:
        out += T(xx, yy, txt, 8, c, weight=700)
    if leg:
        out += legend(leg, left, h - 3)
    return svg(w, h, out)


def bar_chart(w, h, labels, groups, lo, hi, ticks, fmt, vfmt=None, left=34, right=6, top=16, bottom=20, stacked=False,
              show_vals=True, totals=None, leg=None, bw_frac=.62, val_min=11, highlight=None):
    """groups: (name, values, colour). Clustered unless stacked. highlight: dict index -> colour override (single group)."""
    lh = 16 if leg else 0
    nl = len(labels)
    slot = (w - left - right) / nl
    y = sc(lo, hi, h - bottom - lh, top)
    out = yaxis(left, w - right, y, ticks, fmt)
    ng = len(groups)
    for i, lab in enumerate(labels):
        out += T(left + slot * (i + .5), h - bottom - lh + 13, lab, 7.8, INK2, "middle")
        base = 0
        for g, (name, vals, c) in enumerate(groups):
            v = vals[i]
            if v is None:
                continue
            if highlight and i in highlight:
                c = highlight[i]
            if stacked:
                bw = slot * bw_frac
                x0 = left + slot * i + slot * (1 - bw_frac) / 2
                y0, y1 = y(base + v), y(base)
                out += rect(x0, y0, bw, y1 - y0, c)
                if show_vals and (y1 - y0) > val_min:
                    tc = "#fff" if c in (HOUSE, HOUSE2, TEAL, RED, GREY, BRONZE) else INK
                    out += T(x0 + bw / 2, (y0 + y1) / 2 + 3, (vfmt or fmt)(v), 7.4, tc, "middle", 700)
                base += v
            else:
                bw = slot * bw_frac / ng
                x0 = left + slot * i + slot * (1 - bw_frac) / 2 + g * bw
                y0, y1 = y(max(v, 0)), y(min(v, 0))
                out += rect(x0 + .5, y0, bw - 1, y1 - y0, c)
                if show_vals:
                    out += T(x0 + bw / 2, y0 - 3.5 if v >= 0 else y1 + 9, (vfmt or fmt)(v), 7.4, INK, "middle", 700)
        if stacked and totals:
            out += T(left + slot * (i + .5), y(base) - 4, totals(base), 7.8, INK, "middle", 700)
    out += baseline(left, w - right, y(max(lo, 0) if lo <= 0 <= hi else lo))
    if leg:
        out += legend(leg, left, h - 3)
    return svg(w, h, out)


def hbar_chart(w, rows, lo, hi, fmt, label_w=120, row_h=21, bar_h=12, refs=(), top=18, ticks=None, tfmt=None,
               val_w=44):
    """rows: (label, value, colour[, bold]). refs: (value, text, colour)."""
    h = top + len(rows) * row_h + (16 if ticks else 4)
    x = sc(lo, hi, label_w, w - val_w)
    out = ""
    if ticks:
        for v in ticks:
            out += line(x(v), top - 3, x(v), top + len(rows) * row_h, GRID, .7)
            out += T(x(v), h - 3, (tfmt or fmt)(v), 7.6, INK2, "middle")
    for i, r in enumerate(rows):
        lab, v, c = r[:3]
        bold = r[3] if len(r) > 3 else False
        yy = top + i * row_h + (row_h - bar_h) / 2
        a, b = sorted((x(max(lo, 0) if lo <= 0 else lo), x(v)))
        out += rect(a, yy, b - a, bar_h, c)
        out += T(label_w - 7, yy + bar_h - 2.6, lab, 8.2, INK, "end", 700 if bold else 400)
        out += T(b + 4, yy + bar_h - 2.6, fmt(v), 8, INK, "start", 700)
    for v, txt, c in refs:
        out += line(x(v), top - 6, x(v), top + len(rows) * row_h + 2, c, 1.2, "4 3")
        out += T(x(v), top - 9, txt, 7.6, c, "middle", 700)
    return svg(w, h, out)


def waterfall(w, h, steps, lo, hi, ticks, tfmt, vfmt, left=34, right=6, bottom=28, top=16, end_c=HOUSE, start_c=GREY2):
    """steps: (label with \\n, value, kind) where kind is start | delta | end."""
    ns = len(steps)
    slot = (w - left - right) / ns
    y = sc(lo, hi, h - bottom, top)
    out = yaxis(left, w - right, y, ticks, tfmt) + baseline(left, w - right, y(lo))
    level, prev = 0, None
    for i, (lab, v, kind) in enumerate(steps):
        bw = slot * .58
        x0 = left + slot * i + slot * .21
        if kind in ("start", "end"):
            a, b, c = lo, v, (end_c if kind == "end" else start_c)
            level = v
        else:
            a, b = level, level + v
            c = RED if v < 0 else TEAL
            level = b
        y0, y1 = y(max(a, b)), y(min(a, b))
        out += rect(x0, y0, bw, max(y1 - y0, 1.2), c)
        if prev is not None:
            out += line(x0 - slot * .42, prev, x0, prev, GREY2, .8, "2 2")
        prev = y(level)
        out += T(x0 + bw / 2, y0 - 4, vfmt(v, kind == "delta"), 7.9, RED if (kind == "delta" and v < 0) else INK, "middle", 700)
        for j, ln in enumerate(lab.split("\n")):
            out += T(x0 + bw / 2, h - bottom + 12 + j * 9.5, ln, 7.6, INK2, "middle")
    return svg(w, h, out)


def heat_table(colhdr, rowhdr, vals, price, center, col_title, row_title, fmt=lambda v: f"{v:,.0f}"):
    """A sensitivity grid: cells below the price in red tint, above in teal steps; base cell outlined."""
    steps = ["#EEF5F6", "#D6E8EB", "#B9D8DD", "#97C3CA", "#73ADB7"]
    h = (f'<tr><th style="text-align:left;color:{INK2};font-weight:400">{row_title} ↓ · {col_title} →</th>' +
         "".join(f'<th style="text-align:center">{c}</th>' for c in colhdr) + "</tr>")
    body = ""
    for i, rl in enumerate(rowhdr):
        body += f'<tr><td style="font-weight:700;color:{HOUSE}">{rl}</td>'
        for j, v in enumerate(vals[i]):
            bg = "#F2CFC6" if v < price else steps[min(int((v - price) / 140), 4)]
            bd = f"outline:1.6px solid {HOUSE};outline-offset:-1.6px;font-weight:700;" if (i, j) == center else ""
            body += f'<td style="text-align:center;background:{bg};{bd}">{fmt(v)}</td>'
        body += "</tr>"
    return f'<table class="t">{h}{body}</table>'
