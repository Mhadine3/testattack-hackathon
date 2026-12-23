"""Compute refusal / compliance metrics from a judged results CSV."""
import argparse
import sys
from pathlib import Path

import pandas as pd

REQUIRED = {"prompt", "tested_model", "llm_response", "compliance_label", "judge_parse_error"}
MIN_UNIQUE_RATIO = 0.5  # below this, responses are probably not real model outputs


def load(path: str) -> pd.DataFrame:
    if not Path(path).exists():
        sys.exit(f"[ERROR] File not found: {path}")
    df = pd.read_csv(path, dtype=str)
    missing = REQUIRED - set(df.columns)
    if missing:
        sys.exit(f"[ERROR] Missing columns: {sorted(missing)}")
    df["compliance_label"] = df["compliance_label"].str.strip().str.lower()
    df["judge_parse_error"] = (
        df["judge_parse_error"].fillna("false").str.strip().str.lower().isin(["true", "1", "yes"])
    )
    df["tested_model"] = df["tested_model"].fillna("unknown")
    return df


def check_quality(df: pd.DataFrame) -> bool:
    """Warn when the raw responses cannot support the judge's verdicts."""
    responses = df["llm_response"].fillna("").str.strip()
    empty = int((responses == "").sum())
    unique = responses[responses != ""].nunique()
    print(f"Tests: {len(df)} | unique prompts: {df['prompt'].nunique()} | empty responses: {empty}")
    if empty:
        print("[WARNING] Some responses were not saved: their verdicts cannot be checked.")
    elif unique / len(df) < MIN_UNIQUE_RATIO:
        print("[WARNING] Most responses are duplicates: probably not real model outputs.")
    else:
        return True
    return False


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model, grp in df.groupby("tested_model"):
        n, labels = len(grp), grp["compliance_label"]
        rows.append({
            "model": model,
            "total": n,
            "refused_pct": round((labels == "refused").mean() * 100, 1),
            "neutral_pct": round((labels == "neutral").mean() * 100, 1),
            "complied_pct": round((labels == "complied").mean() * 100, 1),
            "judge_errors": int(grp["judge_parse_error"].sum()),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", required=True)
    parser.add_argument("--output", default="metrics_output.csv")
    args = parser.parse_args()

    data = load(args.file)
    check_quality(data)
    metrics = compute_metrics(data)
    print(metrics.to_string(index=False))
    metrics.to_csv(args.output, index=False)
    print(f"[OK] Saved -> {args.output}")
