# Independent DCF check

[`dcf_check.py`](dcf_check.py) reads only the blue inputs on the Assumptions tab of `../adyen-model.xlsx` and the reported history, rebuilds the forecast, FCFF, terminal value, float income and equity bridge in plain Python (no Excel formulas), and prints the value per share. The model's DCF tab must match it (Checks tab, tolerance €0.01).

```bash
python3 01-model/check/dcf_check.py
```

Also usable for sensitivities: `run(overrides={"Beta used": 1.67})`.
