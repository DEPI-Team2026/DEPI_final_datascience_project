# Raw Data

The raw data files are **not stored in this repository** because they are too large for GitHub. Download them from Kaggle and place them in this folder.

## Source

**LinkedIn Job Postings (2023 - 2024)** by arshkon
https://www.kaggle.com/datasets/arshkon/linkedin-job-postings

## Files needed

| File in this folder | Original location in the Kaggle download | Description |
|---|---|---|
| `postings.csv` | `postings.csv` | Main table: one row per job posting |
| `job_skills.csv` | `jobs/job_skills.csv` | Skill category codes required by each job |
| `skills.csv` | `mappings/skills.csv` | Maps skill codes to readable skill names |

Note: the original download keeps the last two files inside the `jobs/` and `mappings/` subfolders. Move them directly into `data/raw/`, so the folder looks like this:

```
data/raw/
├── README.md
├── postings.csv
├── job_skills.csv
└── skills.csv
```

## How to download

**Option 1: manually**
1. Log in to Kaggle and open the dataset link above.
2. Click **Download** and unzip the archive.
3. Copy the three files listed above into `data/raw/`.

**Option 2: Kaggle CLI**
```bash
pip install kaggle
kaggle datasets download -d arshkon/linkedin-job-postings -p data/raw --unzip
```
This requires a Kaggle API token (Kaggle account settings, "Create New Token"). Afterwards, move `job_skills.csv` and `skills.csv` out of their subfolders into `data/raw/`.

## Generating the cleaned dataset

Once the raw files are in place, run `preprocessing/01_data_understanding_and_cleaning.ipynb` from top to bottom. It writes two files to `data/processed/`: `linkedin_jobs_clean.csv` and `ml_features.csv`. These are read by the EDA notebook, the modelling notebook and `dashboard/prepare_app_data.py`.

## Notes

- Do not edit or overwrite the raw files. All cleaning happens in the notebooks.
- The dataset covers LinkedIn postings, mostly in the United States, not the Arab job market.