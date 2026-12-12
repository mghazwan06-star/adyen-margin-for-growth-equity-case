"""Save each formula's answer inside adyen-model.xlsx, next to the formula.

Why: openpyxl writes formulas but not their answers. Excel works the answers out when it opens the file, but Mac Preview,
Quick Look, Google Drive and GitHub previews do not, so they show empty cells. This script copies the answers from the
JSON made by recalc_values.py into the file. The formulas are untouched and Excel still recalculates on open.

    python3 01-model/check/recalc_values.py values.json
    python3 01-model/check/embed_values.py values.json
"""
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

XLSX = Path(__file__).resolve().parents[1] / "adyen-model.xlsx"
CELL = re.compile(r'<c r="([A-Z]+[0-9]+)"([^>]*)><f>(.*?)</f><v\s*/></c>', re.S)


def sheet_files(z):
    wb = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    target = {m.group(2): m.group(1) for m in re.finditer(r'Target="([^"]+)"[^>]*Id="([^"]+)"', rels)}
    out = {}
    for m in re.finditer(r'<sheet [^>]*?name="([^"]+)"[^>]*?r:id="([^"]+)"', wb):
        name = m.group(1).replace("&amp;", "&")
        out[name] = target[m.group(2)].lstrip("/")
    return out


def main(values_json):
    vals = json.load(open(values_json))
    tmp = XLSX.with_suffix(".tmp")
    filled = missing = 0
    with zipfile.ZipFile(XLSX) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        files = {path: name for name, path in sheet_files(zin).items()}
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in files:
                sheet = files[item.filename]

                def put(m):
                    nonlocal filled, missing
                    ref, attrs, f = m.groups()
                    v = vals.get(f"{sheet}!{ref}")
                    attrs = re.sub(r'\s+t="[^"]*"', "", attrs)
                    if v is None or v == "":
                        missing += 1
                        return m.group(0)
                    filled += 1
                    if isinstance(v, bool):
                        return f'<c r="{ref}"{attrs} t="b"><f>{f}</f><v>{int(v)}</v></c>'
                    if isinstance(v, (int, float)):
                        return f'<c r="{ref}"{attrs}><f>{f}</f><v>{repr(float(v))}</v></c>'
                    return f'<c r="{ref}"{attrs} t="str"><f>{f}</f><v>{escape(str(v))}</v></c>'

                data = CELL.sub(put, data.decode()).encode()
            zout.writestr(item, data)
    shutil.move(tmp, XLSX)
    print(f"saved {filled} answers into {XLSX.name}; {missing} formulas had no answer")


if __name__ == "__main__":
    main(sys.argv[1])
