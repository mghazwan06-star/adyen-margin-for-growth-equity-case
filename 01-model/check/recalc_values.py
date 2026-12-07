"""Recalculate the whole workbook with an open-source formula engine and save every cell value as JSON.

The workbook is written by openpyxl, which stores formulas but not their results; Excel computes them on opening.
This script computes them independently (the `formulas` package) so numbers can be checked, charted and compared with
dcf_check.py without Excel. Needs:  pip install formulas   (about 3 minutes for this workbook)

    python3 01-model/check/recalc_values.py <out.json>
"""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import formulas

SRC = Path(__file__).resolve().parents[1] / "adyen-model.xlsx"


def clean(x):
    if isinstance(x, list):
        return [clean(i) for i in x]
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    try:
        return float(x)
    except Exception:
        return str(x)


def main(out):
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / "m.xlsx"
        shutil.copy(SRC, tmp)
        sol = formulas.ExcelModel().loads(str(tmp)).finish().calculate()
    names = {}
    for k, v in sol.items():
        m = re.match(r"^'\[m\.xlsx\]([^']+)'!([A-Z]+[0-9]+)$", k)
        if not m:
            continue
        val = v.value
        val = val.tolist() if hasattr(val, "tolist") else val
        while isinstance(val, list):
            val = val[0] if val else None
        names[(m.group(1), m.group(2))] = clean(val)
    import openpyxl
    sheets = {ws.title.upper(): ws.title for ws in openpyxl.load_workbook(SRC, read_only=True)}
    json.dump({f"{sheets.get(s, s)}!{c}": v for (s, c), v in names.items()}, open(out, "w"), default=str)
    print("wrote", len(names), "cells to", out)


if __name__ == "__main__":
    main(sys.argv[1])
