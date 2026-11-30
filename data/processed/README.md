# Processed Data

The cleaned dataset `linkedin_jobs_clean.csv` is **not stored in this repository** because it exceeds GitHub's 100 MB file size limit (the job descriptions make it large).

## How to get it

**Option 1: regenerate it (recommended)**
1. Download the raw files into `data/raw/` (see `data/raw/README.md`).
2. Run `preprocessing/01_data_understanding_and_cleaning.ipynb` from top to bottom.
3. The notebook writes `data/processed/linkedin_jobs_clean.csv`.

**Option 2: download the shared copy**
Get the file from the team's shared link and place it in this folder:
<!-- TODO: paste the Google Drive / OneDrive link here -->

## Contents

One row per unique job posting after cleaning. Main steps applied:
- Selected relevant columns and fixed data types (dates, IDs, remote flag)
- Removed duplicate postings (same title, company and description), keeping the most recent
- Split `location` into `city` and `state`
- Set unrealistic salaries (under 10,000 or over 1,000,000 per year) to missing
- Joined the skill categories per job (`skills_list`, `skill_count`)
- Lowercased and normalized job titles and descriptions

## Used by

- `preprocessing/02_eda_and_statistics.ipynb` reads this file.
- Later modeling and dashboard work should read it from here too.