# Independent DCF check

[`dcf_check.py`](dcf_check.py) reads only the blue inputs on the Assumptions tab of `../adyen-model.xlsx` and the reported history, rebuilds the forecast, FCFF, terminal value, float income and equity bridge in plain Python (no Excel formulas), and prints the value per share. The model's DCF tab must match it (Checks tab, tolerance €0.01).

```bash
python3 01-model/check/dcf_check.py
```

Also usable for sensitivities: `run(overrides={"Beta used": 1.67})`.

**Phase 4.** `python3 01-model/check/dcf_check.py --phase4` reproduces the reverse DCF (volume, take rate and margin solves, five discount-rate cases, fade cases, the flip point) and the three scenarios in plain Python; the Checks tab holds its implied CAGR and weighted value. `recalc_values.py` (needs `pip install formulas`) recalculates the whole workbook with an open-source formula engine and writes every cell value to JSON, so the workbook's own numbers can be compared with the script and charted without Excel.
