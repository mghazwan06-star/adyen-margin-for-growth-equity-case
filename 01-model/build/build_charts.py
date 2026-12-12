"""Chart data and Charts tabs: every chart in the report is a native Excel chart built here.

Two tabs are added to the workbook:
  Chart data  one block per chart; every figure is a live link (green) or a formula on the model's other tabs
  Charts      the native Excel charts, one per printed page, numbered E1..E11

The report's chart images are these Excel charts, exported by render_charts.py, so every chart in the PDF traces to a
block on Chart data and from there to a cell in the model.

Waterfalls are stacked columns on an invisible base (Base / Total / Up / Down helper columns), the standard analyst
construction; the value of each step is written under its category name by a TEXT formula. The football field is a
stacked bar on an invisible base (Base = low, Range = high − low).
"""
from openpyxl.chart import BarChart, LineChart, Reference, ScatterChart, Series
from openpyxl.chart.axis import ChartLines
from openpyxl.chart.data_source import NumFmt, StrRef
from openpyxl.chart.label import DataLabel, DataLabelList
from openpyxl.chart.marker import DataPoint, Marker
from openpyxl.chart.series import SeriesLabel
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText, Text
from openpyxl.chart.title import Title
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.text import CharacterProperties, Paragraph, ParagraphProperties, RegularTextRun, RichTextProperties
from openpyxl.drawing.text import Font as DFont
from openpyxl.worksheet.pagebreak import Break

# report palette (same hex values as report_kit.py)
HOUSE, TEAL, TEAL2, TEAL3 = "0B3A4A", "2A7F8F", "6FAAB4", "B5D4D8"
BRONZE, RED, RED_L = "A86B1F", "B4432F", "EBC2B8"
GREY, GREY_L, GRID, INK, INK2, RULE = "A9B0B5", "D9DDE0", "E7EAEC", "16191B", "4A5359", "C9CFD3"
LINK = "2E7D32"       # green font: a link to another tab

HALVES = [f"H{h} ’{y % 100}" for y in range(2019, 2027) for h in (1, 2)][:15]
HCOL = "BCDEFGHIJKLMNOP"          # History columns of the fifteen half-years
FWD = "BCDEFGH"                   # Forecast columns FY2025A..FY2031E

CHART_ROWS = 24                   # rows reserved per chart on the Charts tab (one chart per printed page)
FULL, HALF_W = 17.6, 8.6          # chart widths in cm (full report width, half width)


# ---------------------------------------------------------------------------------------------- styling helpers

def rt(sz=800, bold=False, color=INK2, flat=False):
    """Text properties; flat=True keeps category labels horizontal (Excel wraps them instead of rotating)."""
    cp = CharacterProperties(sz=sz, b=bold, solidFill=color, latin=DFont(typeface="Arial"))
    body = RichTextProperties(rot=0, vert="horz") if flat else RichTextProperties()
    return RichText(bodyPr=body, p=[Paragraph(pPr=ParagraphProperties(defRPr=cp), endParaRPr=cp)])


def axis_title(text, sz=800):
    cp = CharacterProperties(sz=sz, b=False, solidFill=INK2, latin=DFont(typeface="Arial"))
    para = Paragraph(pPr=ParagraphProperties(defRPr=cp), r=[RegularTextRun(rPr=cp, t=text)])
    return Title(tx=Text(rich=RichText(bodyPr=RichTextProperties(), p=[para])), overlay=False)


def line_props(color, w=1.5, dash=None):
    return LineProperties(solidFill=color, w=int(w * 12700), prstDash=dash)


def fill_props(color=None):
    gp = GraphicalProperties()
    if color is None:
        gp.noFill = True
    else:
        gp.solidFill = color
    gp.line = LineProperties(noFill=True)
    return gp


def base_chart(ch, w, h, legend=None, sz=800):
    ch.width, ch.height = w, h
    ch.title = None
    ch.roundedCorners = False
    ch.graphical_properties = GraphicalProperties(solidFill="FFFFFF", ln=LineProperties(noFill=True))
    ch.plot_area.graphicalProperties = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))
    if legend:
        ch.legend.position = legend
        ch.legend.txPr = rt(sz)
        ch.legend.overlay = False
    else:
        ch.legend = None
    ch.display_blanks = "gap"
    return ch


def style_cat(ax, sz=800, line=True):
    ax.delete = False
    ax.txPr = rt(sz, flat=True)
    ax.majorTickMark = "none"
    ax.minorTickMark = "none"
    ax.majorGridlines = None
    ax.tickLblPos = "low"
    ax.tickLblSkip = 1            # every category labelled (Excel would otherwise drop some)
    ax.spPr = GraphicalProperties(ln=line_props(RULE, .75) if line else LineProperties(noFill=True))


def style_val(ax, fmt, lo=None, hi=None, major=None, sz=800, grid=True):
    ax.delete = False
    ax.txPr = rt(sz)
    ax.majorTickMark = "none"
    ax.minorTickMark = "none"
    ax.numFmt = NumFmt(formatCode=fmt, sourceLinked=False)
    ax.scaling.min, ax.scaling.max = lo, hi
    if major:
        ax.majorUnit = major
    ax.majorGridlines = ChartLines(spPr=GraphicalProperties(ln=line_props(GRID, .75))) if grid else None
    ax.spPr = GraphicalProperties(ln=LineProperties(noFill=True))


def _flags(o, val, ser=False):
    o.showVal, o.showSerName, o.showCatName, o.showLegendKey, o.showPercent = val, ser, False, False, False


def labels(ser, fmt, pos="outEnd", sz=750, color=INK, bold=False):
    d = DataLabelList()
    _flags(d, True)
    d.numFmt = fmt
    d.position = pos
    d.txPr = rt(sz, bold, color)
    d.spPr = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))
    ser.dLbls = d


def point_label(ser, idx, fmt, pos="r", sz=800, color=INK, bold=True, name=False):
    """A label on one point of a series: its value, or (name=True) the series name."""
    d = DataLabelList()
    _flags(d, False)
    lb = DataLabel(idx=idx)
    _flags(lb, not name, name)
    lb.numFmt = fmt
    lb.position = pos
    lb.txPr = rt(sz, bold, color)
    lb.spPr = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))
    d.dLbl = [lb]
    ser.dLbls = d


def override_label(ser, idx, color=None, hide=False, fmt="#,##0", sz=750):
    """Change one point's label inside an all-points label list: recolour it, or hide it."""
    lb = DataLabel(idx=idx)
    _flags(lb, not hide)
    lb.numFmt = fmt
    lb.txPr = rt(sz, True, color or INK)
    lb.spPr = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))
    ser.dLbls.dLbl = list(ser.dLbls.dLbl or []) + [lb]


def colour_points(ser, colours):
    for i, c in enumerate(colours):
        ser.dPt.append(DataPoint(idx=i, spPr=fill_props(c)))


def style_line(ser, color, w=2.25, dash=None, marker=False, cap=None):
    """Lines carry no markers: Excel for Mac misplaces markers when it prints a chart to PDF."""
    ser.smooth = False
    ln = line_props(color, w, dash)
    if cap:
        ln.cap = cap
    ser.graphicalProperties = GraphicalProperties(ln=ln)
    ser.marker = Marker(symbol="none")


# ---------------------------------------------------------------------------------------------- the tabs

def build(wb, M):
    """M is the build_model module (put, title, header, section, note, widths, ref, name, NAVY)."""
    put, section, note, widths, ref = M.put, M.section, M.note, M.widths, M.ref
    d, cs = wb["Chart data"], wb["Charts"]
    M.title(d, "Chart data", "One block per chart. Green = link to another tab, black = formula, blue = axis position "
                             "typed in. The Charts tab plots these blocks; the report's charts are those charts.")
    M.title(cs, "Charts", "Native Excel charts plotted from the Chart data tab, one per printed page. "
                          "Each heading gives the exhibit's number in the Chart data tab (E1–E11).")
    st = {"r": 4, "n": 0}
    book, slots = {}, []

    def start(text, src):
        r = st["r"]
        section(d, r, text, 9)
        note(d, f"A{r + 1}", src)
        return r + 2

    def end(key, first, last):
        book[key] = (first, last)
        st["r"] = last + 3

    def link(cell, f, fmt=None):
        put(d, cell, f, fmt=fmt, color=LINK)

    def calc(cell, f, fmt=None):
        put(d, cell, f, fmt=fmt, color="000000")

    def txt(cell, s):
        put(d, cell, s, color="000000")

    def slot(key, heading, source, chart):
        n = st["n"]
        top = 4 + n * CHART_ROWS
        put(cs, f"A{top}", heading, bold=True, size=11, color=M.NAVY)
        note(cs, f"A{top + 1}", "Source: " + source)
        cs.add_chart(chart, f"A{top + 3}")
        if n:
            cs.row_breaks.append(Break(id=top - 1))
        slots.append({"key": key, "heading": heading, "row": top})
        st["n"] = n + 1

    # ============================================================================= E1 volume since FY2019
    r = start("E1 · Processed volume, € bn", "History row 7: the two half-years of each financial year added together.")
    M.header(d, r, ["Year", "Volume (€ bn)"])
    for k in range(7):
        txt(f"A{r + 1 + k}", f"FY{19 + k}")
        link(f"B{r + 1 + k}", f"=History!{HCOL[2 * k]}7+History!{HCOL[2 * k + 1]}7", "#,##0")
    end("vol", r + 1, r + 7)
    ch = base_chart(BarChart(), HALF_W, 7.0)
    ch.type, ch.gapWidth = "col", 50
    ch.add_data(Reference(d, min_col=2, min_row=r, max_row=r + 7), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=1, min_row=r + 1, max_row=r + 7))
    s = ch.series[0]
    s.graphicalProperties = fill_props(HOUSE)
    labels(s, "#,##0", "outEnd", 750, INK, True)
    style_cat(ch.x_axis, 750)
    style_val(ch.y_axis, "#,##0", 0, 1600, 400, 750)
    slot("vol", "E1 · Processed volume, FY2019 to FY2025 (€ bn)", "Adyen shareholder letters; History tab.", ch)

    # ============================================================================= E2 net revenue and margin
    r = start("E2 · Net revenue and EBITDA margin, FY2025A to FY2031E",
              "Forecast rows 9 and 11: the live case (base unless the scenario switch on Assumptions is changed).")
    M.header(d, r, ["Year", "Net revenue (€ m)", "EBITDA margin"])
    for k, c in enumerate(FWD):
        txt(f"A{r + 1 + k}", "FY25A" if k == 0 else f"FY{25 + k}E")
        link(f"B{r + 1 + k}", f"=Forecast!{c}9", "#,##0")
        link(f"C{r + 1 + k}", f"=Forecast!{c}11", "0.0%")
    end("rev", r + 1, r + 7)
    bar = base_chart(BarChart(), HALF_W, 7.4, legend="t", sz=750)
    bar.type, bar.gapWidth = "col", 55
    bar.add_data(Reference(d, min_col=2, min_row=r, max_row=r + 7), titles_from_data=True)
    bar.set_categories(Reference(d, min_col=1, min_row=r + 1, max_row=r + 7))
    s = bar.series[0]
    s.graphicalProperties = fill_props(HOUSE)
    colour_points(s, [GREY] + [HOUSE] * 6)
    labels(s, "#,##0", "inEnd", 650, "FFFFFF", True)
    override_label(s, 0, INK, sz=650)                 # the grey reported bar takes a dark label
    style_cat(bar.x_axis, 700)
    style_val(bar.y_axis, "#,##0", 0, 8000, 2000, 750)
    ln = LineChart()
    ln.add_data(Reference(d, min_col=3, min_row=r, max_row=r + 7), titles_from_data=True)
    style_line(ln.series[0], BRONZE, 2.25)
    labels(ln.series[0], "0%", "t", 700, BRONZE, True)
    ln.y_axis.axId = 200
    style_val(ln.y_axis, "0%", 0.2, 0.6, 0.1, 750, grid=False)
    ln.y_axis.crosses = "max"
    bar += ln
    slot("rev", "E2 · Net revenue (€ m, bars; grey = reported) and EBITDA margin (line), FY2025A to FY2031E",
         "Forecast tab; FY2025A from History.", bar)

    # ============================================================================= E3 price-implied vs base volume
    r = start("E3 · Processed volume: our base case against the path the price implies, € bn",
              "Forecast row 5 and Reverse DCF row 8 (the Goal Seek solve).")
    M.header(d, r, ["Year", "Our base case", "Implied by the share price"])
    for k, c in enumerate("CDEFGH"):
        txt(f"A{r + 1 + k}", f"FY{26 + k}E")
        link(f"B{r + 1 + k}", f"=Forecast!{c}5", "#,##0")
        link(f"C{r + 1 + k}", f"='Reverse DCF'!{c}8", "#,##0")
    end("gap", r + 1, r + 6)
    ch = base_chart(LineChart(), FULL, 7.0, legend="t")
    ch.add_data(Reference(d, min_col=2, max_col=3, min_row=r, max_row=r + 6), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=1, min_row=r + 1, max_row=r + 6))
    style_line(ch.series[0], HOUSE, 2.5)
    style_line(ch.series[1], BRONZE, 2.5)
    labels(ch.series[0], "#,##0", "t", 750, HOUSE, True)
    labels(ch.series[1], "#,##0", "b", 750, BRONZE, True)
    override_label(ch.series[1], 0, hide=True)        # both lines start at the same point: label it once
    style_cat(ch.x_axis)
    style_val(ch.y_axis, "#,##0", 1500, 4500, 500)
    slot("gap", "E3 · Processed volume: our base case against the path today's price implies (€ bn)",
         "Forecast and Reverse DCF tabs.", ch)

    # ============================================================================= E4 take rate
    r = start("E4 · Take rate since 2019, bps",
              "History row 51 (net revenue ÷ volume); Yield bridge row 19 for the series without the single large customer (EST).")
    M.header(d, r, ["Half-year", "Reported", "Excluding one large customer (EST)"])
    for k in range(15):
        txt(f"A{r + 1 + k}", HALVES[k])
        link(f"B{r + 1 + k}", f"=History!{HCOL[k]}51", "0.0")
        if k >= 10:
            link(f"C{r + 1 + k}", f"='Yield bridge'!{'BCDEF'[k - 10]}19", "0.0")
    end("take", r + 1, r + 15)
    ch = base_chart(LineChart(), FULL, 7.0, legend="t")
    ch.add_data(Reference(d, min_col=2, max_col=3, min_row=r, max_row=r + 15), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=1, min_row=r + 1, max_row=r + 15))
    style_line(ch.series[0], HOUSE, 2.5)
    style_line(ch.series[1], BRONZE, 2.0, "dash")
    point_label(ch.series[0], 14, "0.0", "b", 850, HOUSE)
    point_label(ch.series[1], 14, "0.0", "t", 850, BRONZE)
    style_cat(ch.x_axis, 750)
    style_val(ch.y_axis, "0", 12, 24, 3)
    slot("take", "E4 · Take rate since 2019 (net revenue ÷ processed volume, bps, half-years)",
         "History and Yield bridge tabs. The large customer's volume is our estimate (EST).", ch)

    # ============================================================================= waterfall builder
    def waterfall(key, text, src, steps, fmt, w, h, lo, hi, major, axfmt):
        """steps: [(label, 'start'|'delta'|'end', formula)]: stacked columns on an invisible base."""
        r = start(text, src)
        M.header(d, r, ["Step", "Type", "Value", "Running total", "Base (hidden)", "Total", "Up", "Down", "Axis label"])
        for i, (lab, typ, f) in enumerate(steps):
            rr = r + 1 + i
            txt(f"A{rr}", lab)
            txt(f"B{rr}", typ)
            link(f"C{rr}", f, fmt)
            calc(f"D{rr}", f"=D{rr - 1}+C{rr}" if typ == "delta" and i else f"=C{rr}", fmt)
            calc(f"E{rr}", f"=MIN(D{rr - 1},D{rr})" if typ == "delta" and i else "=0", fmt)
            calc(f"F{rr}", "=0" if typ == "delta" else f"=C{rr}", fmt)
            calc(f"G{rr}", f"=MAX(C{rr},0)" if typ == "delta" else "=0", fmt)
            calc(f"H{rr}", f"=MAX(-C{rr},0)" if typ == "delta" else "=0", fmt)
            sign = f'IF(C{rr}>=0,"+","")&' if typ == "delta" else ""      # one TEXT format: both engines read it alike
            calc(f"I{rr}", f'=A{rr}&CHAR(10)&{sign}TEXT(C{rr},"{fmt}")')
        n = len(steps)
        end(key, r + 1, r + n)
        ch = base_chart(BarChart(), w, h)
        ch.type, ch.grouping, ch.overlap, ch.gapWidth = "col", "stacked", 100, 40
        for col in (5, 6, 7, 8):
            ch.add_data(Reference(d, min_col=col, min_row=r, max_row=r + n), titles_from_data=True)
        ch.set_categories(Reference(d, min_col=9, min_row=r + 1, max_row=r + n))
        for s, c in zip(ch.series, (None, HOUSE, TEAL, RED)):
            s.graphicalProperties = fill_props(c)
        style_cat(ch.x_axis, 700)
        style_val(ch.y_axis, axfmt, lo, hi, major, 750)
        return ch

    # ============================================================================= E5 take-rate bridge
    ch = waterfall("tbridge", "E5 · Take-rate bridge, H1 2025 to H1 2026, bps",
                   "Yield bridge D25:D32. Mix = Σ change in volume share × old take rate; within = Σ new share × change in take rate.",
                   [("H1 2025", "start", "='Yield bridge'!D25"), ("Segment mix", "delta", "='Yield bridge'!D26"),
                    ("Large customer", "delta", "='Yield bridge'!D28"), ("Currency", "delta", "='Yield bridge'!D29"),
                    ("Tiering, merchant mix", "delta", "='Yield bridge'!D30"), ("H1 2026", "end", "='Yield bridge'!D32")],
                   "0.00", HALF_W, 7.4, 15.6, 17.2, 0.4, "0.0")
    slot("tbridge", "E5 · What moved the take rate, H1 2025 to H1 2026 (bps)", "Yield bridge tab.", ch)

    # ============================================================================= E6 break-even curve
    r = start("E6 · Break-even curve: extra volume needed to repay 1 bp of price",
              "Pricing break-even tab. Curve = 1 ÷ (take rate − 1); the dot is Adyen at H1 2025; "
              "the dashed line is existing-merchant growth; the floor is where the two meet.")
    M.header(d, r, ["Take rate before the cut (bps)", "Break-even extra volume"])
    xs = [4.5 + 0.5 * i for i in range(36)]          # 4.5 .. 22.0
    for i, x in enumerate(xs):
        put(d, f"A{r + 1 + i}", x, fmt="0.0", color="0000FF")
        calc(f"B{r + 1 + i}", f"=1/(A{r + 1 + i}-1)", "0.0%")
    last = r + len(xs)
    h0 = last + 2
    M.header(d, h0, ["Helper series", "x", "y"])
    rows = [("Adyen, H1 2025", "='Pricing break-even'!B14", "='Pricing break-even'!B15"),
            ("Existing-merchant growth: left end", 4, "='Pricing break-even'!B12"),
            ("Existing-merchant growth: right end", 22, f"=C{h0 + 2}"),
            ("Floor: bottom", "='Pricing break-even'!B18", 0),
            ("Floor: top", f"=B{h0 + 4}", f"=C{h0 + 2}"),
            ("Adyen dot: left (a short round-capped line drawn as a dot)", f"=B{h0 + 1}-0.06", f"=C{h0 + 1}"),
            ("Adyen dot: right", f"=B{h0 + 1}+0.06", f"=C{h0 + 1}")]
    for i, (lab, x, y) in enumerate(rows):
        rr = h0 + 1 + i
        txt(f"A{rr}", lab)
        for cell, v, fm in ((f"B{rr}", x, "0.00"), (f"C{rr}", y, "0.0%")):
            if isinstance(v, (int, float)):
                put(d, cell, v, fmt=fm, color="0000FF")
            elif "!" in v:
                link(cell, v, fm)
            else:
                calc(cell, v, fm)
    L = h0 + 9   # label rows: series names that carry the numbers
    lab_rows = [("Label: Adyen", f'="Adyen, H1 2025: "&TEXT(B{h0 + 1},"0.00")&" bps → "&TEXT(C{h0 + 1},"0.0%")&" per bp"'),
                ("Label: growth", f'="Existing-merchant volume growth "&TEXT(C{h0 + 2},"0.0%")'),
                ("Label: floor", f'="Floor ≈ "&TEXT(B{h0 + 4},"0")&" bps"'),
                ("Label: curve", '="Break-even curve: 1 ÷ (take rate − 1)"')]
    for i, (lab, f) in enumerate(lab_rows):
        txt(f"A{L + i}", lab)
        calc(f"B{L + i}", f)
    end("be", r + 1, L + 3)

    def sref(row):
        return SeriesLabel(strRef=StrRef(f"'Chart data'!$B${row}"))

    sc = base_chart(ScatterChart(), FULL, 7.8)
    sc.scatterStyle = "lineMarker"
    curve = Series(Reference(d, min_col=2, min_row=r + 1, max_row=last), Reference(d, min_col=1, min_row=r + 1, max_row=last))
    curve.tx = sref(L + 3)
    style_line(curve, BRONZE, 2.5)
    point_label(curve, 2, "0", "r", 850, BRONZE, True, name=True)
    gr = Series(Reference(d, min_col=3, min_row=h0 + 2, max_row=h0 + 3), Reference(d, min_col=2, min_row=h0 + 2, max_row=h0 + 3))
    gr.tx = sref(L + 1)
    style_line(gr, HOUSE, 1.5, "dash")
    point_label(gr, 1, "0", "t", 850, HOUSE, True, name=True)
    fl = Series(Reference(d, min_col=3, min_row=h0 + 4, max_row=h0 + 5), Reference(d, min_col=2, min_row=h0 + 4, max_row=h0 + 5))
    fl.tx = sref(L + 2)
    style_line(fl, GREY, 1.25, "sysDash")
    point_label(fl, 0, "0", "r", 850, INK2, True, name=True)
    ad = Series(Reference(d, min_col=3, min_row=h0 + 6, max_row=h0 + 7), Reference(d, min_col=2, min_row=h0 + 6, max_row=h0 + 7))
    ad.tx = sref(L)
    style_line(ad, RED, 8, cap="rnd")
    point_label(ad, 1, "0", "b", 850, RED, True, name=True)
    for s in (curve, gr, fl, ad):
        sc.series.append(s)
    style_val(sc.x_axis, "0", 4, 22, 2, grid=False)
    sc.x_axis.title = axis_title("Take rate before the cut (bps)")
    sc.x_axis.spPr = GraphicalProperties(ln=line_props(RULE, .75))
    style_val(sc.y_axis, "0%", 0, 0.35, 0.05)
    slot("be", "E6 · The break-even curve: extra volume needed to repay 1 bp of price",
         "Pricing break-even tab; existing-merchant growth is Adyen's own disclosure.", sc)

    # ============================================================================= E7 margin walk
    ch = waterfall("mwalk", "E7 · EBITDA margin walk, FY2025 to FY2026E, % of net revenue",
                   "Costs rows 48–54, in points of net revenue; the end equals Adyen's guided 50%.",
                   [("FY2025", "start", "=Costs!B48*100"), ("Staff", "delta", "=Costs!B49*100"),
                    ("Other opex", "delta", "=Costs!B50*100"), ("Acquired", "delta", "=Costs!B51*100"),
                    ("Deal costs", "delta", "=Costs!B52*100"), ("Other income", "delta", "=Costs!B53*100"),
                    ("FY2026E", "end", "=Costs!B54*100")],
                   "0.0", HALF_W, 7.4, 48, 54, 2, '0"%"')
    slot("mwalk", "E7 · EBITDA margin walk, FY2025 to FY2026E (points of net revenue)", "Costs tab.", ch)

    # ============================================================================= E8 finance income share
    r = start("E8 · Finance income as % of pre-tax profit, half-years", "History row 65 (finance income ÷ pre-tax profit).")
    M.header(d, r, ["Half-year", "Finance income ÷ pre-tax profit"])
    for k in range(9):
        txt(f"A{r + 1 + k}", HALVES[6 + k].replace(" ", "\n"))        # two lines, so nine labels fit half a page
        link(f"B{r + 1 + k}", f"=History!{HCOL[6 + k]}65", "0.0%")
    end("fi", r + 1, r + 9)
    ch = base_chart(BarChart(), HALF_W, 7.4)
    ch.type, ch.gapWidth = "col", 45
    ch.add_data(Reference(d, min_col=2, min_row=r, max_row=r + 9), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=1, min_row=r + 1, max_row=r + 9))
    s = ch.series[0]
    s.graphicalProperties = fill_props(HOUSE)
    colour_points(s, [HOUSE] * 8 + [TEAL])
    labels(s, "0%", "outEnd", 750, INK, True)
    style_cat(ch.x_axis, 700)
    style_val(ch.y_axis, "0%", 0, 0.36, 0.1, 750)
    slot("fi", "E8 · Finance income as a share of pre-tax profit (half-years)", "History tab.", ch)

    # ============================================================================= E9 EV to equity bridge
    ch = waterfall("dcf", "E9 · From cash flows to equity value, € bn", "DCF rows 21–33.",
                   [("PV of cash flows", "start", f"={ref('d_pv')}/1000"), ("PV of terminal", "delta", f"={ref('d_pvtv')}/1000"),
                    ("Own cash", "delta", f"={ref('d_cash')}/1000"), ("Leases", "delta", f"=-{ref('d_lease')}/1000"),
                    ("Equity 30 Jun", "end", f"={ref('d_eq0')}/1000"),
                    ("Roll to 7 Dec", "delta", f"=({ref('d_eq')}-{ref('d_eq0')})/1000"),
                    ("Equity 7 Dec", "end", f"={ref('d_eq')}/1000")],
                   "0.0", HALF_W, 7.4, 0, 40, 10, "0")
    slot("dcf", "E9 · From cash flows to equity value (€ bn)", "DCF tab.", ch)

    # ============================================================================= E10 football field
    r = start("E10 · Valuation football field, € per share",
              "Each bar is a low-to-high range from the model; the two short bars mark the target and the share price.")
    M.header(d, r, ["Method", "Low", "High", "Base (hidden)", "Range", "Axis label", "Kind", "Base + range = high?"])
    cash, lease, sh = ref("own_cash"), ref("leases"), ref("shares")
    ff = [("DCF: WACC ±1 pt, terminal growth ±1 pt", "=MIN(DCF!C42:G46)", "=MAX(DCF!C42:G46)", "range"),
          ("Scenarios: bear to bull", "=MIN(Scenarios!B14:D14)", "=MAX(Scenarios!B14:D14)", "range"),
          ("Peers' EV / EBITDA, lowest to highest (no growth)",
           f"=(MIN(Comps!I5:I9)*Comps!G11*1000+{cash}-{lease})/{sh}",
           f"=(MAX(Comps!I5:I9)*Comps!G11*1000+{cash}-{lease})/{sh}", "range"),
          ("Target price, probability-weighted", f"={ref('target')}", f"={ref('target')}", "mark"),
          ("Share price, 7 Dec 2026", f"={ref('price')}", f"={ref('price')}", "mark")]
    for i, (lab, lo, hi, kind) in enumerate(ff):
        rr = r + 1 + i
        txt(f"A{rr}", lab)
        link(f"B{rr}", lo, "#,##0")
        link(f"C{rr}", hi, "#,##0")
        calc(f"D{rr}", f"=B{rr}" if kind == "range" else f"=B{rr}-6", "#,##0")    # a mark is a 12-euro bar centred on the value
        calc(f"E{rr}", f"=C{rr}-B{rr}" if kind == "range" else "=12", "#,##0")
        calc(f"F{rr}", f'=A{rr}&CHAR(10)&TEXT(B{rr},"€#,##0")&" – "&TEXT(C{rr},"€#,##0")' if kind == "range"
             else f'=A{rr}&CHAR(10)&TEXT(B{rr},"€#,##0")')
        txt(f"G{rr}", kind)
        calc(f"H{rr}", f'=IF(ABS(D{rr}+E{rr}-IF(G{rr}="range",C{rr},C{rr}+6))<0.001,"OK","CHECK")')
    end("ff", r + 1, r + len(ff))
    ch = base_chart(BarChart(), FULL, 7.6)
    ch.type, ch.grouping, ch.overlap, ch.gapWidth = "bar", "stacked", 100, 40
    ch.add_data(Reference(d, min_col=4, max_col=5, min_row=r, max_row=r + len(ff)), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=6, min_row=r + 1, max_row=r + len(ff)))
    ch.series[0].graphicalProperties = fill_props(None)
    ch.series[1].graphicalProperties = fill_props(HOUSE)
    colour_points(ch.series[1], [HOUSE, TEAL, GREY, TEAL, BRONZE])
    ch.x_axis.scaling.orientation = "maxMin"
    style_cat(ch.x_axis, 800)
    style_val(ch.y_axis, '"€"#,##0', 300, 1800, 300)
    ch.y_axis.crosses = "max"
    slot("ff", "E10 · Value per share by method, with the target and the share price (€)",
         "DCF, Scenarios and Comps tabs. Peer multiples are secondary data; the peer bar is a no-growth floor, not a value.", ch)

    # ============================================================================= E11 peer multiples
    r = start("E11 · EV / EBITDA, last twelve months", "Comps rows 5–11 (peer data: stockanalysis.com, secondary).")
    M.header(d, r, ["Company", "EV / EBITDA (x)"])
    for i, row_ in enumerate(range(5, 12)):
        # names wrap at their spaces so the axis labels stay readable; Adyen's row is labelled plainly
        if row_ == 11:
            txt(f"A{r + 1 + i}", "Adyen")                       # short label; Comps!A11 reads "Adyen, own-cash EV"
        else:
            link(f"A{r + 1 + i}", f'=SUBSTITUTE(Comps!A{row_}," ",CHAR(10))')
        link(f"B{r + 1 + i}", f"=Comps!I{row_}", '0.0"x"')
    end("peer", r + 1, r + 7)
    ch = base_chart(BarChart(), HALF_W, 7.4)
    ch.type, ch.gapWidth = "col", 45
    ch.add_data(Reference(d, min_col=2, min_row=r, max_row=r + 7), titles_from_data=True)
    ch.set_categories(Reference(d, min_col=1, min_row=r + 1, max_row=r + 7))
    s = ch.series[0]
    s.graphicalProperties = fill_props(GREY)
    colour_points(s, [GREY] * 5 + [BRONZE, HOUSE])
    labels(s, '0.0"x"', "outEnd", 750, INK, True)
    style_cat(ch.x_axis, 650)
    style_val(ch.y_axis, '0"x"', 0, 20, 5, 750)
    slot("peer", "E11 · Payment peers and Adyen on EV / EBITDA (last twelve months; Adyen on own-cash EV)", "Comps tab.", ch)

    # ============================================================================= checks
    r = st["r"]
    section(d, r, "Checks on this tab (all must read OK)", 9)
    tb, mw, dc, f0, vb = book["tbridge"], book["mwalk"], book["dcf"], book["ff"], book["vol"]
    chk = [("Take-rate bridge: running total lands on the H1 2026 bar", f'=IF(ABS(D{tb[1] - 1}-C{tb[1]})<0.0005,"OK","CHECK")'),
           ("Margin walk: running total lands on the guided 50%", f'=IF(ABS(D{mw[1] - 1}-50)<0.05,"OK","CHECK")'),
           ("Equity bridge: steps add up to equity at 30 Jun and at 7 Dec",
            f'=IF(AND(ABS(D{dc[0] + 3}-C{dc[0] + 4})<0.0005,ABS(D{dc[1] - 1}-C{dc[1]})<0.0005),"OK","CHECK")'),
           ("Football field: base + range equals the high on every row", f'=IF(COUNTIF(H{f0[0]}:H{f0[1]},"OK")={len(ff)},"OK","CHECK")'),
           ("Football field: every low is at or below its high",
            f'=IF(SUMPRODUCT(--(B{f0[0]}:B{f0[1]}>C{f0[0]}:C{f0[1]}))=0,"OK","CHECK")'),
           ("Football field: the DCF range contains the base-case value per share",
            f'=IF(AND(B{f0[0]}<={ref("vps")},C{f0[0]}>={ref("vps")}),"OK","CHECK")'),
           ("Volume chart: FY2025 ties to the Forecast tab", f'=IF(ABS(B{vb[1]}-Forecast!B5)<0.001,"OK","CHECK")'),
           ("Break-even dot sits on the curve", f'=IF(ABS(C{h0 + 1}-1/(B{h0 + 1}-1))<0.000001,"OK","CHECK")')]
    for i, (lab, f) in enumerate(chk):
        put(d, f"A{r + 1 + i}", lab, color="000000")
        put(d, f"B{r + 1 + i}", f, color="000000", bold=True)
    tot = r + len(chk) + 1
    put(d, f"A{tot}", "All chart checks", bold=True, color=M.NAVY)
    put(d, f"B{tot}", f'=IF(COUNTIF(B{r + 1}:B{tot - 1},"OK")={len(chk)},"OK","CHECK")', bold=True)
    M.name("chart_chk", "Chart data", f"B{tot}")

    widths(d, {"A": 46, "B": 15, "C": 15, "D": 14, "E": 14, "F": 14, "G": 10, "H": 10, "I": 26})
    d.freeze_panes = "A4"
    widths(cs, {c: 9 for c in "ABCDEFGHIJKL"})
    cs.page_setup.orientation = "portrait"
    cs.page_setup.paperSize = 9
    cs.page_setup.fitToWidth, cs.page_setup.fitToHeight = 1, 0
    cs.page_margins.left = cs.page_margins.right = 0.3
    cs.page_margins.top = cs.page_margins.bottom = 0.4
    # no print area: Excel for Mac fails silently to print this tab to PDF when one is set
    return slots
