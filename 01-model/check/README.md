# Checks

← [Back to the project](../../README.md) · [Model guide](../README.md)

Two independent ways to confirm the workbook's numbers.

**[`dcf_check.py`](dcf_check.py)** rebuilds the valuation in plain Python. It reads only hard-coded numbers from `../adyen-model.xlsx`: the blue inputs on Assumptions and Scenarios, Adyen's reported figures on History, and the weekly prices on WACC. From those it recomputes the beta, WACC, forecast and DCF without any Excel formula. It also solves the three values the workbook stores rather than calculates (the price-implied growth, the break-even WACC and the scenario values). The model's value per share must match it to the cent (Checks tab).

```bash
python3 01-model/check/dcf_check.py
```

**[`recalc_values.py`](recalc_values.py)** recalculates every formula in the workbook with an open-source engine (`pip install formulas`) and writes each cell's value to JSON. The report is built from that file, so every number in the PDF is the workbook's own.

```bash
python3 01-model/check/recalc_values.py values.json
```

**[`excel_vs_python.py`](excel_vs_python.py)** compares Microsoft Excel's own answers with the open-source engine's on every formula cell. `build/render_charts.py` saves the copy Excel recalculated; the two engines must agree on all of them (2,014 cells on 12 Dec 2026, no differences).

**[`embed_values.py`](embed_values.py)** saves each formula's answer inside the workbook. The build writes formulas only; Excel works out the answers on opening, but Preview, Quick Look, Google Drive and GitHub do not, so without this step they show empty cells. Formulas are untouched.

## Rebuild everything

```bash
python3 01-model/build/build_model.py                       # workbook from data/extracted/, solved values pasted
python3 01-model/build/render_charts.py                     # Excel recalculates and prints its charts (Excel for Mac)
python3 01-model/check/recalc_values.py values.json         # recalculate every cell
python3 01-model/check/embed_values.py values.json          # save the answers in the xlsx so previews show numbers
python3 01-model/check/excel_vs_python.py values.json       # Excel and Python must agree on every formula
python3 01-model/build/report.py values.json                # report/adyen-equity-research.pdf
```
