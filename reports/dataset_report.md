# Dataset Report

Project: Job Market Analysis (LinkedIn Job Postings)
Covers: data collection, data understanding, initial inspection, and the cleaning summary.
Related files: `preprocessing/01_data_understanding_and_cleaning.ipynb`, `docs/data_dictionary.md`, `reports/statistical_findings.md`

---

## 1. Dataset overview

| Item | Value |
|---|---|
| Name | LinkedIn Job Postings (2023 - 2024) |
| Author on Kaggle | arshkon |
| Link | https://www.kaggle.com/datasets/arshkon/linkedin-job-postings |
| Files used | `postings.csv` (main table), `jobs/job_skills.csv`, `mappings/skills.csv` |
| Raw size (`postings.csv`) | 123,849 rows x 31 columns |
| Listing dates | 2024-03-24 to 2024-04-20 in the raw file (2024-04-05 to 2024-04-20 after cleaning, see section 6) |
| Geography | Almost entirely the United States (see section 5) |
| Final cleaned size | 111,185 rows x 25 columns (`linkedin_jobs_clean.csv`) and 111,185 rows x 72 columns (`ml_features.csv`) |

The dataset contains job postings collected from LinkedIn. Each row is one posting with its title, company, description, location, work type, experience level, remote flag, and (for a minority of postings) salary. The two extra files describe which broad skill categories LinkedIn attached to each posting.

Licence and terms of use are stated on the Kaggle page and should be checked there before the data is shared or republished.

### Dataset choice note
The project brief mentions an Arabic job-market dataset (ArabJobs). This project uses the LinkedIn Job Postings dataset instead. Because this dataset is US-based, results describe the US postings in this sample and must not be presented as findings about Egypt or the Arab job market. This limitation is repeated in the final section.

---

## 2. Raw tables

| File | Rows describe | Used for |
|---|---|---|
| `postings.csv` | one job posting (31 columns) | all analysis: 12 columns were kept (see below) |
| `job_skills.csv` | one (job, skill code) pair | linking each job to LinkedIn skill categories |
| `skills.csv` | one skill code | mapping each code to its readable category name |

**Columns kept from `postings.csv` (12 of 31):** `job_id`, `company_name`, `title`, `description`, `location`, `remote_allowed`, `formatted_work_type`, `formatted_experience_level`, `listed_time`, `pay_period`, `currency`, `normalized_salary`.

The other 19 columns (for example view and application counts, posting and application URLs, expiry and closing times, company id, zip code, and the raw min/med/max salary fields) were not needed for the analysis questions and were dropped. `normalized_salary` is the source's own annualised salary, so the separate salary columns were not needed.

---

## 3. Initial data inspection

### 3.1 Data types

| Column | Raw type | Issue | Fix |
|---|---|---|---|
| `listed_time` | integer (epoch milliseconds) | not readable as a date | converted to datetime |
| `job_id` | integer | an identifier, not a number to calculate with; the skills file reads it as text | converted to text |
| `remote_allowed` | float with missing values | missing means "not stated as remote" | filled with 0, converted to integer (1 = remote allowed, 0 = not marked) |
| `title`, `company_name`, `location` | text | leading and trailing spaces would split identical values | stripped |
| `description` | text | mixed case, line breaks, HTML-like text | lowercased and whitespace collapsed; a separate cleaned copy was built for NLP |

### 3.2 Missing values (after duplicate removal, 111,192 rows)

| Column | Missing | Decision |
|---|---|---|
| `normalized_salary`, `pay_period`, `currency` | about 69% | kept missing, imputing a salary would invent data |
| `formatted_experience_level` | 25.0% | filled with "Not specified" (missing is itself informative) |
| city / state (derived) | 15.5% | kept missing, the location was not a standard "City, ST" value |
| country (derived) | 4.1% | kept missing, vague labels such as "Greater Boston" cannot be placed |
| `skills_list` (LinkedIn categories) | 1.6% | kept missing |
| `company_name` | 1.5% | filled with "Unknown" |
| `description` | 0.01% (7 rows) | rows dropped, there is no text to analyse |

### 3.3 Duplicates

- No `job_id` appears twice.
- The same job was posted several times under different ids: **12,657 rows (10.2% of the raw rows)** had the same title, company and description as another row. These were removed, keeping the most recent listing of each.

### 3.4 Unrealistic values

Annual salaries under 10,000 or over 1,000,000 (about 440 values, roughly 1.3% of the reported salaries) are very likely entry mistakes. They were set to missing instead of deleting the whole posting.

### 3.5 Location format

Locations follow several patterns, for example `Olney, MD`, `Texas, United States`, `Dallas, Texas Metropolitan Area`, `Greater Boston`, `Canada`. A city and state were extracted only when the text matched "City, ST"; a country column was added with explicit rules for US state codes and names, Canadian province codes, and vague regional labels.

---

## 4. Cleaning summary

| Step | What was done | Result |
|---|---|---|
| 1 | Kept 12 relevant columns | 123,849 x 12 |
| 2 | Fixed data types (dates, ids, remote flag) | consistent types |
| 3 | Trimmed text columns | identical values now match |
| 4 | Removed re-posted duplicates | 12,657 rows removed, 111,192 left |
| 5 | Split location into city, state, country | state available for 84.5% of rows |
| 6 | Set unrealistic salaries to missing | about 440 values |
| 7 | Joined LinkedIn skill categories per job (SQL joins and `GROUP_CONCAT`) | `skills_list`, `skill_count` |
| 8 | Missing-value policy | 7 rows dropped, 111,185 rows left |
| 9 | Extracted about 60 specific skills from descriptions and standardised their names | 74% of postings mention at least one |
| 10 | Text preprocessing (HTML, URLs, punctuation, stopwords, lemmatisation) | `description_clean` |
| 11 | Engineered ML features | `title_seniority`, `job_family`, `salary_band`, word counts, skill flags |
| 12 | Saved the outputs | `linkedin_jobs_clean.csv`, `ml_features.csv` |

All steps are in `preprocessing/01_data_understanding_and_cleaning.ipynb`, in this order.

---

## 5. Initial distribution by country

`postings.csv` has no country column, so one was derived from the last part of `location`.

| Country | Postings | Share of all postings |
|---|---|---|
| United States | 106,590 | 95.9% |
| Not identifiable (vague labels such as "Greater Boston") | 4,583 | 4.1% |
| All other countries combined (Canada 5, Philippines 2, and one each for Netherlands, Argentina, South Africa, The Gambia, Brazil) | 12 | 0.01% |

Of the postings with an identifiable country, 99.99% are in the United States. A country-by-country comparison is therefore not informative, and geography is analysed at state and city level instead.

Top states by number of postings (postings with a parseable state, 84.5% of the data):

| State | Postings |
|---|---|
| CA | 10,630 |
| TX | 9,121 |
| NY | 5,587 |
| FL | 5,246 |
| NC | 4,424 |
| IL | 4,046 |
| PA | 3,613 |
| VA | 3,174 |

---

## 6. Time coverage

The raw file starts on 2024-03-24. After duplicate removal the earliest remaining listing is 2024-04-05. Because the most recent copy of each repeated posting was kept, this most likely means the earlier listings were older copies of postings that were listed again later. The final data covers 16 calendar days (2024-04-05 to 2024-04-20).

The distribution across those days is very uneven: 52% of postings are listed on just two days (2024-04-18 and 2024-04-19), and four days have no postings at all. The dates therefore reflect when listings were collected or refreshed, not a steady daily flow of hiring. The data supports no trend analysis over time.

---

## 7. Final dataset

| File | Rows | Columns | Purpose |
|---|---|---|---|
| `data/processed/linkedin_jobs_clean.csv` | 111,185 | 25 | cleaned dataset for EDA and the dashboard |
| `data/processed/ml_features.csv` | 111,185 | 72 | model-ready table (engineered features and 60 skill flags) |

Both files are too large for GitHub and are regenerated by running notebook 01 (see `data/processed/README.md`). Column-level details are in `docs/data_dictionary.md`.

---

## 8. Limitations

1. **Not the Arab or Egyptian job market.** 99.99% of postings with an identifiable country are in the US.
2. **Short and uneven time window.** 16 days, with more than half of the postings listed on two days.
3. **Salary is sparse.** Only 30.3% of postings report a USD salary, and salary coverage differs by occupation (about 22% to 43%).
4. **Skills are approximate.** Specific skills come from a keyword dictionary of about 60 skills, so skills outside the dictionary are not counted, and 26% of postings mention none of them. LinkedIn's own skill categories are broad (for example "Information Technology"), not individual tools.
5. **Rule-based labels.** `job_family` and `title_seniority` come from title keywords and can be wrong for unusual titles. 10.9% of postings are in the "Other" family.
6. **The remote flag is weak evidence.** A value of 0 means "not marked as remote", not "on-site", because missing values were filled with 0.
7. **Sample, not census.** Counts describe this dataset. Companies with many postings (including staffing agencies and job boards) are over-represented compared with their real hiring.
