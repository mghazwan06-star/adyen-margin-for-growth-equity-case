"""Draft charts for Phase 4 (final styling is Phase 6). Reads a RECALCULATED copy of the model, so every
plotted number is the workbook's own, not a second calculation.

    python3 01-model/build/phase4_charts.py <values.json>

values.json is written by 01-model/check/recalc_values.py (formula engine over the whole workbook).
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "appendix" / "charts"
NAVY, TEAL, RED, GREY = "#1F2A44", "#2E7D6B", "#B5473A", "#8A8F98"


def main(path):
    v = json.load(open(path))
    S = lambda sheet, cell: v[f"{sheet}!{cell}"]
    price = S("Assumptions", "B6")
    base = S("DCF", "B34")
    OUT.mkdir(parents=True, exist_ok=True)

    # ---- tornado (sorted table on Sensitivities L:P)
    labels, lo, hi = [], [], []
    for r in range(5, 15):
        labels.append(S("Sensitivities", f"M{r}"))
        lo.append(S("Sensitivities", f"N{r}"))
        hi.append(S("Sensitivities", f"O{r}"))
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = range(len(labels))[::-1]
    for yi, a, b in zip(y, lo, hi):
        left, right = min(a, b), max(a, b)
        ax.barh(yi, base - left, left=left, color=RED, height=0.62)
        ax.barh(yi, right - base, left=base, color=TEAL, height=0.62)
        ax.text(left - 8, yi, f"{left:,.0f}", ha="right", va="center", fontsize=8, color=NAVY)
        ax.text(right + 8, yi, f"{right:,.0f}", ha="left", va="center", fontsize=8, color=NAVY)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=9)
    ax.axvline(base, color=NAVY, lw=1.2)
    ax.axvline(price, color=GREY, lw=1.2, ls="--")
    ax.text(price, len(labels) - 0.35, f" price €{price:,.0f}", color=GREY, fontsize=8, va="bottom", ha="right")
    ax.text(base, len(labels) - 0.35, f" base €{base:,.0f}", color=NAVY, fontsize=8, va="bottom", ha="left")
    ax.set_xlabel("Value per share (€), one input moved at a time")
    ax.set_title("What moves the value most: volume growth and the discount rate", loc="left", fontsize=11, color=NAVY)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.01, "Source: model, Sensitivities tab (draft). Ranges and reasons on that tab. Not investment advice.", fontsize=7, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "f1-tornado-draft.png", dpi=170)
    plt.close(fig)

    # ---- what the price assumes vs base case: volume path
    yrs = ["FY26E", "FY27E", "FY28E", "FY29E", "FY30E", "FY31E"]
    cols = "BCDEFG"
    basev = [S("Reverse DCF", f"{c}15") for c in cols]
    impl = [S("Reverse DCF", f"{c}16") for c in cols]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(yrs, basev, color=TEAL, lw=2.4, marker="o")
    ax.plot(yrs, impl, color=RED, lw=2.4, marker="o")
    ax.fill_between(yrs, impl, basev, color=GREY, alpha=0.12)
    cb, ci = S("Reverse DCF", "E6"), S("Reverse DCF", "D6")
    ax.text(5.05, basev[-1], f"My base case\n{cb:.1%} a year", color=TEAL, va="center", fontsize=9)
    ax.text(5.05, impl[-1], f"Price implies\n{ci:.1%} a year", color=RED, va="center", fontsize=9)
    ax.set_xlim(-0.2, 6.2)
    ax.set_ylabel("Processed volume (€ bn)")
    ax.set_title(f"Today's price (€{price:,.0f}) needs volume to grow {ci:.1%} a year to 2031; my base case has {cb:.1%}", loc="left", fontsize=10.5, color=NAVY)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.01, "Source: model, Reverse DCF tab (draft). Take rate and margin held at base case. Not investment advice.", fontsize=7, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "f1-reverse-dcf-draft.png", dpi=170)
    plt.close(fig)

    # ---- scenarios vs price
    names = ["Bear", "Base", "Bull"]
    vals = [S("Scenarios", f"{c}17") for c in "BCD"]
    probs = [S("Scenarios", f"{c}20") for c in "BCD"]
    wv = S("Scenarios", "B23")
    fig, ax = plt.subplots(figsize=(8, 4.4))
    bars = ax.bar(names, vals, color=[RED, NAVY, TEAL], width=0.55)
    for b, val, p in zip(bars, vals, probs):
        ax.text(b.get_x() + b.get_width() / 2, val + 20, f"€{val:,.0f}\n({p:.0%} likely)", ha="center", fontsize=9, color=NAVY)
    ax.axhline(price, color=GREY, ls="--", lw=1.2)
    ax.text(2.45, price + 15, f"price €{price:,.0f}", color=GREY, fontsize=8, ha="right")
    ax.axhline(wv, color=NAVY, ls=":", lw=1.2)
    ax.text(-0.45, wv + 15, f"probability-weighted €{wv:,.0f}", color=NAVY, fontsize=8)
    ax.set_ylim(0, max(vals) * 1.22)
    ax.set_ylabel("Value per share (€)")
    pos = (price - vals[0]) / (vals[1] - vals[0])
    ax.set_title(f"Today's price sits {pos:.0%} of the way from the bear value to the base value", loc="left", fontsize=11, color=NAVY)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.01, "Source: model, Scenarios tab (draft). Probabilities are my judgement. Not investment advice.", fontsize=7, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "f1-scenarios-draft.png", dpi=170)
    plt.close(fig)
    print("charts written to", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
