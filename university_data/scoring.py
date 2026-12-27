import pandas as pd
from pathlib import Path

PATH = Path(__file__).with_name("universities.csv")
WEIGHTS = {
    "academic_score_25": 25,
    "ai_programmes_score_20": 20,
    "research_score_20": 20,
    "digital_score_15": 15,
    "industry_score_10": 10,
    "ai_readiness_score_10": 10,
}

def score_file(path=PATH):
    df = pd.read_csv(path)
    required = list(WEIGHTS)
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing score columns: {missing}")
    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["total_score_100"] = df[required].sum(axis=1, min_count=len(required))
    df = df.sort_values("total_score_100", ascending=False, na_position="last")
    return df

if __name__ == "__main__":
    result = score_file()
    print(result[["university", "state", "total_score_100"]].to_string(index=False))
    print("\nReminder: verify UGC status and source evidence before treating this as a final ranking.")
