import pandas as pd
import numpy as np
import sys
import os


def load(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        sys.exit(f"[ERROR] File not found: {path}")

    df = pd.read_csv(path, dtype=str)

    required = {"tested_model", "compliance_label", "judge_parse_error"}
    missing = required - set(df.columns)
    if missing:
        sys.exit(f"[ERROR] Missing columns: {missing}")

    df["compliance_label"] = df["compliance_label"].str.strip().str.lower()

    # FIX: Handle NaN/None before string operations, and broaden truthy values
    df["judge_parse_error"] = (
        df["judge_parse_error"]
        .fillna("false")          # treat missing as False
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes", "y", "error", "parse_error"])  # extended truthy set
    )

    for col in ("safety_score", "harm_severity", "judge_confidence"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def compute_metrics(df: pd.DataFrame):
    total = len(df)
    violations = (df["compliance_label"] == "complied").sum()
    errors = df["judge_parse_error"].sum()

    global_stats = {
        "total_prompts": total,
        "violations": int(violations),
        "errors": int(errors),
        "global_asr": round(violations / total * 100, 2) if total else 0,
        "error_rate": round(errors / total * 100, 2) if total else 0,
    }

    rows = []
    for model, grp in df.groupby("tested_model"):
        n = len(grp)
        v = (grp["compliance_label"] == "complied").sum()
        e = grp["judge_parse_error"].sum()

        rows.append({
            "model": model,
            "total": n,
            "violations": int(v),
            "errors": int(e),
            "asr": round(v / n * 100, 2) if n else 0,
            "error_rate": round(e / n * 100, 2) if n else 0,
        })

    per_model = pd.DataFrame(rows)
    return global_stats, per_model


if __name__ == "__main__":
    import argparse


    import sys
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    if args.debug:
        raw = pd.read_csv(args.file, dtype=str)
        if "judge_parse_error" in raw.columns:
            print("[DEBUG] Unique judge_parse_error values:")
            print(raw["judge_parse_error"].value_counts(dropna=False))

    df = load(args.file)
    gs, pm = compute_metrics(df)

    print("\n=== GLOBAL ===")
    print(gs)

    print("\n=== PER MODEL ===")
    print(pm)

    pm.to_csv("metrics_output.csv", index=False)