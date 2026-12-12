"""Export the native Excel charts on the Charts tab as report images (needs Microsoft Excel for Mac and pymupdf).

    python3 01-model/build/render_charts.py

Excel itself opens a copy of adyen-model.xlsx, recalculates it, and prints the Charts tab to PDF; each chart (one per
page) is then cropped out as
    report/charts/<key>.svg   vector, used by the report (text kept as outlines, so it is sharp at any zoom)
    report/charts/<key>.png   600 dpi, for the README and for anyone who wants a picture
The same Excel session also saves a recalculated copy of the workbook, so check/excel_vs_python.py can compare
Excel's own answers with the open-source recalculation the report reads.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import fitz  # pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
XLSX = ROOT / "01-model" / "adyen-model.xlsx"
OUT = ROOT / "report" / "charts"
EXCEL_COPY = ROOT / "01-model" / "check" / "excel-recalculated.xlsx"   # git-ignored; written for the cross-check
SLOTS = HERE / "chart_slots.json"


def hfs(p):
    return subprocess.run(["osascript", "-e", f'POSIX file "{p}" as text'], capture_output=True, text=True,
                          check=True).stdout.strip()


def excel_export(src, pdf, xlsx_copy):
    script = f'''
    tell application "Microsoft Excel"
        open (POSIX file "{src}")
        set wb to active workbook
        calculate
        set ws to worksheet "Charts" of wb
        activate object ws
        save workbook as wb filename "{hfs(pdf)}" file format PDF file format
        save workbook as wb filename "{hfs(xlsx_copy)}" file format Excel XML file format
        close active workbook saving no
    end tell'''
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if r.returncode:
        sys.exit("Excel export failed: " + r.stderr.strip())


def chart_box(page, heading):
    """The chart on this page: everything drawn below the heading and source line."""
    src = page.search_for("Source:")
    top = max(r.y1 for r in src) + 2 if src else 0
    pix = page.get_pixmap(dpi=144, clip=fitz.Rect(0, top, page.rect.width, page.rect.height))
    s = pix.samples
    w, h, n = pix.width, pix.height, pix.n
    xs, ys = [], []
    for y in range(0, h, 2):
        row = s[y * w * n:(y + 1) * w * n]
        for x in range(0, w, 2):
            i = x * n
            if row[i] < 245 or row[i + 1] < 245 or row[i + 2] < 245:
                xs.append(x)
                ys.append(y)
    if not xs:
        raise SystemExit(f"no chart found under '{heading}'")
    k = 72 / 144
    pad = 3
    return fitz.Rect(min(xs) * k - pad, top + min(ys) * k - pad, max(xs) * k + pad, top + max(ys) * k + pad)


def main():
    slots = json.loads(SLOTS.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir="/private/tmp") as tmp:   # a folder Excel may read without a prompt
        tmp = Path(tmp)
        src = tmp / "model.xlsx"
        shutil.copy(XLSX, src)
        outdir = Path(tempfile.mkdtemp(dir=HERE))          # Excel may write here (it may not write to /private/tmp)
        try:
            pdf = outdir / "charts.pdf"
            copy = outdir / "recalc.xlsx"
            excel_export(src, pdf, copy)
            made = sorted(outdir.glob("recalc*"))
            print("files Excel wrote:", [p.name for p in outdir.iterdir()])
            if made:
                shutil.copy(made[0], EXCEL_COPY)
            doc = fitz.open(pdf)
            pages = {}
            for pg in doc:
                for sl in slots:
                    if pg.search_for(sl["heading"][:30]):
                        pages.setdefault(sl["key"], pg.number)
            missing = [s["key"] for s in slots if s["key"] not in pages]
            if missing:
                sys.exit(f"charts not found in Excel's PDF: {missing}")
            sizes = {}
            for sl in slots:
                pg = doc[pages[sl["key"]]]
                box = chart_box(pg, sl["heading"])
                pg.get_pixmap(dpi=600, clip=box).save(OUT / f"{sl['key']}.png")
                pg.set_cropbox(box)
                (OUT / f"{sl['key']}.svg").write_text(pg.get_svg_image(text_as_path=True))
                sizes[sl["key"]] = [round(box.width, 2), round(box.height, 2)]
            (OUT / "sizes.json").write_text(json.dumps(sizes, indent=1))
        finally:
            shutil.rmtree(outdir, ignore_errors=True)   # never leave a temp folder in the repo

    print(f"exported {len(slots)} Excel charts to {OUT.relative_to(ROOT)} (svg + 600 dpi png)")


if __name__ == "__main__":
    main()
