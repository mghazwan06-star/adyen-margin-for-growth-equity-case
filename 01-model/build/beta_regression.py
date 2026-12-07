"""Regress Adyen's weekly returns on the Euro Stoxx 50 (5 years), then apply the Blume adjustment.

Inputs: data/extracted/beta-prices-weekly.csv (weekly closes, Yahoo Finance, pulled 7 Dec 2026, source S9b).
    python3 01-model/build/beta_regression.py
Outputs raw beta, standard error, R-squared and the Blume-adjusted beta (0.67 x raw + 0.33).
"""
import csv
import math
from pathlib import Path

CSV = Path(__file__).resolve().parents[2] / "data" / "extracted" / "beta-prices-weekly.csv"


def regress(rows):
    ra = [math.log(rows[i][1] / rows[i - 1][1]) for i in range(1, len(rows))]
    rb = [math.log(rows[i][2] / rows[i - 1][2]) for i in range(1, len(rows))]
    n = len(ra)
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((a - ma) * (b - mb) for a, b in zip(ra, rb)) / (n - 1)
    va = sum((a - ma) ** 2 for a in ra) / (n - 1)
    vb = sum((b - mb) ** 2 for b in rb) / (n - 1)
    beta = cov / vb
    r2 = cov ** 2 / (va * vb)
    se = math.sqrt((1 - r2) / (n - 2)) * math.sqrt(va / vb)
    return beta, se, r2, n


if __name__ == "__main__":
    with open(CSV) as f:
        rows = [(r["week"], float(r["adyen"]), float(r["stoxx50"])) for r in csv.DictReader(f)]
    for label, sub in (("5 years", rows), ("2 years", rows[-105:])):
        b, se, r2, n = regress(sub)
        print(f"{label}: raw beta {b:.3f} (se {se:.3f}), R2 {r2:.3f}, n={n}, Blume {0.67 * b + 0.33:.3f}")
