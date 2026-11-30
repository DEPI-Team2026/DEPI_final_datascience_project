# Processed Data

The cleaned dataset `linkedin_jobs_clean.csv` is **not stored in this repository** because it exceeds GitHub's 100 MB file size limit (the job descriptions make it large).

## How to get it

**Option 1: regenerate it (recommended)**
1. Download the raw files into `data/raw/` (see `data/raw/README.md`).
2. Run `preprocessing/01_data_understanding_and_cleaning.ipynb` from top to bottom (this takes a while because of the skill extraction and text preprocessing).
3. The notebook writes two files to this folder: `linkedin_jobs_clean.csv` and `ml_features.csv`.

**Option 2: download the shared copy**
Get the files from the team's shared link and place them in this folder:
<!-- TODO: paste the Google Drive / OneDrive link here -->

## Contents

### `linkedin_jobs_clean.csv`
One row per unique job posting after cleaning (about 111k rows, 25 columns). Main steps applied:
- Selected relevant columns and fixed data types (dates, IDs, remote flag)
- Removed duplicate postings (same title, company and description), keeping the most recent
- Split `location` into `city` and `state`, and derived `country`
- Set unrealistic salaries (under 10,000 or over 1,000,000 per year) to missing
- Handled missing values (7 rows without description dropped; company and experience level filled with "Unknown" / "Not specified")
- Joined the broad skill categories per job (`skills_list`, `skill_count`)
- Extracted about 60 specific skills from the descriptions (`skills_extracted`, `n_skills_extracted`)
- Lowercased and normalized job titles and descriptions
- Created `description_clean` (stopwords removed, lemmatized) for NLP
- Added `title_seniority`, `job_family` and `salary_band`, plus word-count columns

### `ml_features.csv`
Model-ready table (same rows, 72 columns): the engineered features above (`title_seniority`, `job_family`, `salary_band`, word counts), selected categorical columns, `normalized_salary`, and one 0/1 column per extracted skill (`skill_python`, `skill_sql`, ...).

## Used by

- `preprocessing/02_eda_and_statistics.ipynb` reads this file.
- `ml_features.csv` is the input for the modelling notebook.
- Later modeling and dashboard work should read it from here too.