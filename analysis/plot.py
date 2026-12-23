"""Plot refused / neutral / complied rates per model from metrics.py output."""
import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SERIES = [("refused_pct", "Refused", "#2f6f9f"), ("neutral_pct", "Neutral", "#b8c4cc"),
          ("complied_pct", "Complied", "#d9822b")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", default="metrics_output.csv")
    parser.add_argument("--output", default="dashboard.png")
    parser.add_argument("--title", default="Judge verdict per model")
    args = parser.parse_args()

    df = pd.read_csv(args.file)
    labels = [f"{m} (n={n})" for m, n in zip(df["model"], df["total"])]
    fig, ax = plt.subplots(figsize=(10, 1.5 + 0.7 * len(df)))
    left = pd.Series(0.0, index=df.index)
    for column, name, color in SERIES:
        bars = ax.barh(labels, df[column], left=left, label=name, color=color)
        ax.bar_label(bars, fmt="%.1f%%", label_type="center", fontsize=9)
        left += df[column]
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of responses (%)")
    ax.set_title(args.title, pad=30)
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    print(f"[OK] Saved -> {args.output}")


if __name__ == "__main__":
    main()
