# Data Dictionary

Describes the two files produced by `preprocessing/01_data_understanding_and_cleaning.ipynb`. Both have one row per unique job posting (111,185 rows).

- [`linkedin_jobs_clean.csv`](#1-linkedin_jobs_cleancsv-25-columns): cleaned dataset
- [`ml_features.csv`](#2-ml_featurescsv-72-columns): model-ready table

---

## 1. `linkedin_jobs_clean.csv` (25 columns)

| # | Column | Type | Description | Origin | Missing / notes |
|---|---|---|---|---|---|
| 1 | `job_id` | text | Unique LinkedIn posting id | raw `job_id`, converted to text | none |
| 2 | `company_name` | text | Name of the hiring company | raw | missing values filled with `Unknown` (1.5%). Staffing agencies and job boards appear as companies |
| 3 | `title` | text | Job title | raw, then lowercased, brackets and salary amounts removed, spaces collapsed | 68,176 distinct values |
| 4 | `description` | text | Full job description | raw, lowercased, whitespace collapsed | 7 rows without description were dropped |
| 5 | `location` | text | Location as written on the posting (for example `Olney, MD`) | raw | formats vary, see `city`, `state`, `country` |
| 6 | `remote_allowed` | integer | 1 = posting marked as remote, 0 = not marked as remote | raw, missing values filled with 0 | 0 does not prove the job is on-site. 11.9% are 1 |
| 7 | `formatted_work_type` | text | Employment type: Full-time, Contract, Part-time, Temporary, Internship, Volunteer, Other | raw | none |
| 8 | `formatted_experience_level` | text | Stated experience level: Internship, Entry level, Associate, Mid-Senior level, Director, Executive, or `Not specified` | raw, missing values filled | `Not specified` = 25.0% |
| 9 | `listed_time` | datetime | When the posting was listed | raw epoch milliseconds, converted | range 2024-04-05 to 2024-04-20. 52% of rows fall on 2 days (Apr 18-19) |
| 10 | `pay_period` | text | Pay period of the posted salary: YEARLY, HOURLY, MONTHLY, WEEKLY, BIWEEKLY | raw | missing for about 69% (no salary posted) |
| 11 | `currency` | text | Currency of the posted salary (mostly USD) | raw | missing for about 69%. 33,740 rows are USD with a valid salary |
| 12 | `normalized_salary` | float | Annual salary, converted by the source from the posted pay period | raw, values under 10,000 or over 1,000,000 set to missing | missing for about 69.6%. Converted hourly or monthly figures are less reliable than posted yearly salaries |
| 13 | `city` | text | City part of `location` | derived: text before the last comma | missing when `location` is not "City, ST" (15.5%) |
| 14 | `state` | text | Two-letter US state code | derived: text after the last comma, kept only if exactly two capital letters | same rows as `city`. Canadian province codes may appear |
| 15 | `skills_list` | text | LinkedIn's broad skill categories for the job, comma-separated (for example `Information Technology, Management`) | joined from `job_skills.csv` and `skills.csv` | missing for 1.6% of rows |
| 16 | `skill_count` | float | Number of LinkedIn categories attached to the job (1 to 3) | derived | missing where `skills_list` is missing |
| 17 | `country` | text | Country of the posting | derived from the last part of `location` | 95.9% United States, 4.1% missing (vague labels), 0.01% other countries |
| 18 | `skills_extracted` | text | Specific skills found in the description, comma-separated, standardised names (for example `Python, SQL, Power BI`) | derived: keyword dictionary of about 60 skills | missing when no dictionary skill is found (26.0%) |
| 19 | `n_skills_extracted` | integer | Number of specific skills found | derived | 0 when none found, maximum 26 |
| 20 | `description_clean` | text | Description for NLP: HTML, URLs, punctuation, numbers and stopwords removed, words lemmatised | derived from `description` | none |
| 21 | `title_seniority` | text | Seniority keyword found in the title: Intern, Junior, Senior, Lead/Principal, Manager, Director, Executive, or `Not indicated` | derived from `title`, first matching rule wins | `Not indicated` = 68.0% |
| 22 | `job_family` | text | Occupational group from title keywords (18 families plus `Other`) | derived from `title`, first matching rule wins | rule-based and approximate. `Other` = 10.9%. `General Management & Consulting` is a catch-all for management titles |
| 23 | `salary_band` | text | USD salary band: `<40k`, `40-60k`, `60-80k`, `80-120k`, `120-180k`, `180k+` | derived from `normalized_salary`, USD rows only | missing when there is no USD salary (about 69.7%) |
| 24 | `title_word_count` | integer | Number of words in `title` | derived | none |
| 25 | `description_word_count` | integer | Number of words in `description_clean` (after stopword removal) | derived | none |

### Values of the main categorical columns

**`job_family`:** Healthcare, General Management & Consulting, Sales & Marketing, Customer Service & Admin, Engineering, Skilled Trades & Maintenance, Finance & Accounting, Software & IT, Data & Analytics, Operations & Logistics, Hospitality & Retail, Creative & Media, Legal & Compliance, HR & Recruiting, Education, Science & Research, Social & Community Services, Security & Facilities, Other.

**`formatted_experience_level` (counts):** Mid-Senior level 36,977; Entry level 31,603; Not specified 27,827; Associate 8,962; Director 3,358; Internship 1,329; Executive 1,129.

**`formatted_work_type` (counts):** Full-time 88,967; Contract 11,304; Part-time 8,083; Temporary 1,011; Internship 902; Volunteer 486; Other 432.

### Skill dictionary (`skills_extracted`)

About 60 skills in six groups. Variants are merged into one standard name (for example "powerbi" and "power bi" become `Power BI`).

| Group | Skills |
|---|---|
| Programming | Python, SQL, R, Java, JavaScript, TypeScript, C++, C#, Go, Scala, SAS, MATLAB, Bash/Shell |
| Data and BI tools | Excel, Power BI, Tableau, Looker, Spark, Hadoop, Snowflake, MySQL, PostgreSQL, MongoDB, Oracle, Pandas, NumPy |
| ML and AI | Machine Learning, Deep Learning, NLP, TensorFlow, PyTorch, scikit-learn, Statistics |
| Cloud and DevOps | AWS, Azure, GCP, Docker, Kubernetes, Git, CI/CD, Linux, REST APIs |
| Software and web | React, Angular, HTML/CSS |
| Business tools | Salesforce, SAP, Jira, Agile, Microsoft Office, Project Management, CRM |
| Soft skills | Communication, Leadership, Teamwork, Problem Solving, Time Management, Critical Thinking, Customer Service, Negotiation |

Only skills in this dictionary can be found. Soft skills are matched through phrases (for example "communication skills"), so they are counted only when written that way.

---

## 2. `ml_features.csv` (72 columns)

Same rows as the clean file, with only the columns useful for modelling. Categorical columns are left as text, so encoding is done in the modelling pipeline.

| Group | Columns | Notes |
|---|---|---|
| Id | `job_id` | for joining back to the clean file, not a feature |
| Categorical | `title_seniority`, `job_family`, `formatted_work_type`, `formatted_experience_level`, `state` | `state` is missing for 15.5% |
| Binary | `remote_allowed` | 1 = marked remote |
| Numeric | `title_word_count`, `description_word_count`, `n_skills_extracted` | |
| Salary | `normalized_salary`, `salary_band` | missing for about 69.6%. If salary is the prediction target, train only on rows where it is present |
| Skill flags | 60 columns named `skill_<name>` (for example `skill_python`, `skill_sql`, `skill_power_bi`, `skill_cpp`, `skill_csharp`) | 1 = skill found in the description, 0 = not found |

### Notes for modelling
- **Leakage:** `salary_band` is built from `normalized_salary`, so never use both as features when predicting salary. Likewise, `title_seniority` and `formatted_experience_level` both express seniority, so avoid using one to predict the other.
- **Missing salary is not random.** Postings that publish a salary differ by occupation (coverage ranges from about 22% to 43% across job families), so a salary model describes postings that publish salaries.
- **Class imbalance:** 80% of postings are Full-time, and 68% of titles state no seniority.
- **Skill flags are sparse:** most are 1 in under 5% of rows.
