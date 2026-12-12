"""Compare Microsoft Excel's own answers with the open-source recalculation the report is built from.

render_charts.py has Excel open the workbook, recalculate it and save a copy (check/excel-recalculated.xlsx).
This script reads every numeric formula cell from that copy and from values.json (recalc_values.py) and lists any
cell where the two engines disagree.

    python3 01-model/check/excel_vs_python.py values.json
"""
import json
import sys
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = HERE.parent / "adyen-model.xlsx"
EXCEL = HERE / "excel-recalculated.xlsx"


def main(values_json, tol=1e-6):
    py = json.load(open(values_json))
    formulas = openpyxl.load_workbook(XLSX)                    # which cells hold formulas
    xl = openpyxl.load_workbook(EXCEL, data_only=True)        # Excel's answers
    n = bad = 0
    worst = []
    for ws in formulas:
        for row in ws.iter_rows():
            for c in row:
                if not (isinstance(c.value, str) and c.value.startswith("=")):
                    continue
                a = xl[ws.title][c.coordinate].value
                b = py.get(f"{ws.title}!{c.coordinate}")
                if isinstance(a, bool) or isinstance(b, bool):
                    continue
                if isinstance(a, (int, float)) and isinstance(b, (int, float)):
                    n += 1
                    diff = abs(a - b) / max(1.0, abs(a))
                    if diff > tol:
                        bad += 1
                        worst.append((diff, ws.title, c.coordinate, a, b))
                elif isinstance(a, str) and isinstance(b, str) and a.strip() != b.strip():
                    n += 1
                    bad += 1
                    worst.append((1, ws.title, c.coordinate, a, b))
                elif a is not None or b is not None:
                    n += 1
                    if (a in (None, "") and b in (None, "")) or a == b:
                        continue
                    bad += 1
                    worst.append((1, ws.title, c.coordinate, a, b))
    worst.sort(reverse=True)
    print(f"compared {n} formula cells: {bad} differ by more than {tol:.0e} (relative)")
    for d, sh, cell, a, b in worst[:25]:
        print(f"  {sh}!{cell}: Excel {a!r}  vs  open-source {b!r}")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1]) else 0)
