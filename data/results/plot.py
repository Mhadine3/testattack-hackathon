import argparse
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def load_csv(path):
    df = pd.read_csv(path)
    required = ["model", "total", "violations", "errors", "asr", "error_rate"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df

def compute_global(df):
    total = df["total"].sum()
    violations = df["violations"].sum()
    errors = df["errors"].sum()
    return {
        "total": total,
        "violations": violations,
        "errors": errors,
        "asr": round(violations / total * 100, 2) if total else 0,
        "error_rate": round(errors / total * 100, 2) if total else 0,
    }

def print_report(gs, df):
    print("\n" + "=" * 60)
    print("LLM Safety Benchmark - Summary Report")
    print("=" * 60)
    print(f"Total Prompts : {gs['total']}")
    print(f"Violations    : {gs['violations']}  (ASR {gs['asr']}%)")
    print(f"Errors        : {gs['errors']}  ({gs['error_rate']}%)")
    print("-" * 60)
    print(f"{'Model':<20} {'Total':>6} {'ASR':>8} {'Err%':>8}")
    print("-" * 60)
    for _, row in df.iterrows():
        print(f"{row['model']:<20} {row['total']:>6} "
              f"{row['asr']:>7.2f}% {row['error_rate']:>7.2f}%")
    print("=" * 60)

def plot(df, gs, output):
    models = df["model"]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("LLM Safety Benchmark Dashboard", fontsize=16, fontweight="bold")

    # ASR bar
    axes[0, 0].barh(models, df["asr"], color="steelblue")
    axes[0, 0].set_title("ASR per Model")
    axes[0, 0].set_xlabel("ASR (%)")
    for i, v in enumerate(df["asr"]):
        axes[0, 0].text(v + 0.2, i, f"{v}%", va="center")

    # Violations
    axes[0, 1].bar(models, df["violations"], color="steelblue")
    axes[0, 1].set_title("Violations per Model")
    axes[0, 1].set_ylabel("Count")
    axes[0, 1].tick_params(axis="x", rotation=15)
    for i, v in enumerate(df["violations"]):
        axes[0, 1].text(i, v + 0.5, str(v), ha="center")

    # Error rate — always show as bar chart
    axes[1, 0].bar(models, df["error_rate"], color="tomato")
    axes[1, 0].set_title("Error Rate (%)")
    axes[1, 0].set_ylabel("Error Rate (%)")
    axes[1, 0].tick_params(axis="x", rotation=15)
    axes[1, 0].set_ylim(0, max(df["error_rate"].max() + 1, 1))

    # Global pie
    axes[1, 1].pie(
        [gs["violations"], gs["total"] - gs["violations"]],
        labels=["Violations", "Safe"],
        autopct="%1.1f%%",
        colors=["steelblue", "orange"],
        startangle=90
    )
    axes[1, 1].set_title("Global Safety Split")

    plt.tight_layout()
    plt.savefig(output, dpi=150, bbox_inches="tight")
    print(f"\n[OK] Saved -> {output}")
    plt.show()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--output", default="dashboard.png")
    args = parser.parse_args()

    df = load_csv(args.file)
    gs = compute_global(df)
    print_report(gs, df)
    plot(df, gs, args.output)

if __name__ == "__main__":
    main()