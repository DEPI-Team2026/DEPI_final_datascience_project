"""
Create the compact data file used by the Streamlit app.

The cleaned dataset (data/processed/linkedin_jobs_clean.csv) is over 100 MB because of
the job descriptions. The app does not need the text, so this script keeps only the
columns the dashboard uses and saves them as a small Parquet file.

Run from the project root (the folder that contains data/, dashboard/, models/ ...):

    python dashboard/prepare_app_data.py

Output:
    data/app/jobs_app.parquet   one row per posting, no long text
    data/app/meta.json          row count, date range and skill lists used by the app
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "processed" / "linkedin_jobs_clean.csv"
OUT_DIR = ROOT / "data" / "app"

# Same list as notebook 02, used to tell soft skills from technical skills
SOFT_SKILLS = ["Communication", "Leadership", "Teamwork", "Problem Solving",
               "Time Management", "Critical Thinking", "Customer Service", "Negotiation"]

KEEP = [
    "title", "company_name", "job_family", "title_seniority",
    "formatted_work_type", "formatted_experience_level", "remote_allowed",
    "state", "city", "listed_time", "currency", "normalized_salary",
    "skills_extracted", "n_skills_extracted",
]


def main():
    if not SRC.exists():
        sys.exit(f"Cannot find {SRC}\nRun preprocessing/01_data_understanding_and_cleaning.ipynb first.")

    print(f"Reading {SRC.name} (without the long text columns) ...")
    df = pd.read_csv(SRC, usecols=KEEP, parse_dates=["listed_time"])
    n_rows = len(df)

    out = pd.DataFrame({
        "title": df["title"],
        "company_name": df["company_name"],
        "job_family": df["job_family"],
        "title_seniority": df["title_seniority"],
        "work_type": df["formatted_work_type"],
        "experience": df["formatted_experience_level"].fillna("Not specified"),
        "remote": df["remote_allowed"].astype("int8"),
        "state": df["state"],
        "city": df["city"],
        "listed_date": df["listed_time"].dt.floor("D"),
        # annual salary in USD only, so every salary chart compares the same unit
        "salary_usd": df["normalized_salary"].where(df["currency"] == "USD").astype("float32"),
        "n_skills": df["n_skills_extracted"].astype("int16"),
    })

    # one 0/1 column per extracted skill, named skill_<Name> (for example skill_Python)
    flags = df["skills_extracted"].fillna("").str.get_dummies(sep=", ")
    flags = flags.drop(columns=[c for c in flags.columns if c == ""], errors="ignore").astype("uint8")
    flags.columns = ["skill_" + c for c in flags.columns]
    out = pd.concat([out, flags], axis=1)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parquet_path = OUT_DIR / "jobs_app.parquet"
    out.to_parquet(parquet_path, index=False, compression="zstd")

    skills = sorted(c[len("skill_"):] for c in flags.columns)
    meta = {
        "rows": int(n_rows),
        "date_min": str(out["listed_date"].min().date()),
        "date_max": str(out["listed_date"].max().date()),
        "skills": skills,
        "soft_skills": [s for s in SOFT_SKILLS if s in skills],
    }
    (OUT_DIR / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    size_mb = parquet_path.stat().st_size / 1024 ** 2
    print("\nDone.")
    print(f"  rows:                  {n_rows:,}")
    print(f"  columns:               {out.shape[1]}  ({len(skills)} skill columns)")
    print(f"  date range:            {meta['date_min']} to {meta['date_max']}")
    print(f"  job families:          {out['job_family'].nunique()}")
    print(f"  states:                {out['state'].nunique()}")
    print(f"  postings with salary:  {int(out['salary_usd'].notna().sum()):,}")
    print(f"  file size:             {size_mb:.1f} MB  -> {parquet_path}")
    if size_mb > 90:
        print("  WARNING: GitHub rejects files over 100 MB. Tell me the size and we will shrink it.")


if __name__ == "__main__":
    main()
