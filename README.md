# Job Market Analytics & Skills Dashboard

An end-to-end data analytics project examining demand, skills, experience, work type, geography, and salary patterns in LinkedIn job postings. The project converts more than 123,000 raw postings into an analysis-ready dataset, extracts in-demand skills from job descriptions, compares occupations and compensation, and publishes reproducible charts and statistical findings.

> **Project scope:** The repository analyses a US-based LinkedIn postings sample collected in April 2024. Findings describe this dataset and should not be presented as a census of the global or Egyptian/Arab job market.

**Dataset size:** 123,849 raw postings → 111,185 unique cleaned postings  
**Salary coverage:** 33,740 postings (30.3%) with a reported USD salary  
**Main outputs:** cleaned and model-ready CSVs, 24 report tables, 24+ PNG visualizations, and statistical reports

## Business Problem

Employers, job seekers, career advisers, training organizations, and workforce planners need evidence to understand:

- Which occupations and roles are in demand?
- Which technical and soft skills are repeated most often across vacancies?
- How do salary levels change with experience, occupation, location, work type, and skills?
- How common are remote opportunities, and how do they compare with other postings?
- What skills can training programs prioritize to improve employability?

This project supports data-driven decisions in recruitment planning, salary benchmarking, curriculum design, career guidance, and workforce market analysis.

## Objectives

- Clean, normalize, and document a large LinkedIn job-postings dataset.
- Analyze hiring demand by role, company, occupation, experience level, work type, and location.
- Extract more than 60 technical, business, and soft skills from job descriptions.
- Compare salary distributions across experience levels, job families, states, and work arrangements.
- Classify postings into seniority levels and occupational families using transparent rule-based logic.
- Produce an analysis-ready ML feature table for future modelling.
- Publish reproducible charts, summary tables, and statistical test results.

## Dataset Overview

### Raw dataset

The project uses the **LinkedIn Job Postings (2023–2024)** dataset by **arshkon**, available on Kaggle:

- Source: <https://www.kaggle.com/datasets/arshkon/linkedin-job-postings>
- Main table: `postings.csv`
- Skill mapping: `jobs/job_skills.csv` and `mappings/skills.csv`
- Raw size: **123,849 rows × 31 columns**
- Raw listing period: **2024-03-24 to 2024-04-20**
- Cleaned analysis period: **2024-04-05 to 2024-04-20**

The raw files are not committed to GitHub because of their size. The exact download and placement instructions are in [`data/raw/README.md`](data/raw/README.md).

The data is overwhelmingly US-based: 95.9% of postings are in the United States, and 99.99% of postings with an identifiable country are US postings. It is therefore used for state- and city-level analysis, not international comparison.

### Processed datasets

Running the cleaning notebook creates:

| File | Shape | Purpose |
|---|---:|---|
| `data/processed/linkedin_jobs_clean.csv` | 111,185 × 25 | Cleaned dataset for EDA and reporting |
| `data/processed/ml_features.csv` | 111,185 × 72 | Model-ready engineered feature table |

Both processed files exceed GitHub's recommended file-size limits and are regenerated locally. Full column definitions are available in [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Project Structure

```text
DEPI_final_datascience_project/
├── data/
│   ├── raw/
│   │   └── README.md             # Kaggle source and download instructions
│   └── processed/
│       └── README.md             # Processed-file documentation and regeneration steps
├── docs/
│   ├── Job_Market_Intelligence_Documentation.pdf
│   └── data_dictionary.md        # 25-column and 72-column output specifications
├── preprocessing/
│   ├── 01_data_understanding_and_cleaning.ipynb
│   └── 02_eda_and_statistics.ipynb
├── reports/
│   ├── dataset_report.md
│   ├── insights.md
│   ├── statistical_findings.md
│   ├── figures/                  # 24 generated PNG visualizations
│   └── tables/                   # CSV tables used in the analysis and reports
└── README.md
```

## Methodology

### Data Understanding

The raw postings table contains 31 columns, including posting identifiers, title, company, location, work type, experience, listing date, salary fields, and engagement metrics. The notebooks inspect schemas, missing values, date formats, salary distributions, duplicate postings, and location conventions.

The project retains 12 relevant posting fields and supplements them with LinkedIn broad skill categories and extracted technical skills.

### Data Cleaning

- Converted `listed_time` from epoch milliseconds to datetime.
- Converted `job_id` to text for valid joins and identifier-safe handling.
- Trimmed and normalized text fields.
- Removed reposted duplicates based on title, company, and description; 12,657 reposted rows were removed.
- Split locations into city and state where a standard US-style format was identifiable.
- Derived country labels and limited geographical interpretation to US states and cities.
- Filled missing experience levels with **“Not specified”** and missing company names with **“Unknown”**.
- Replaced unrealistic annual salaries below $10,000 or above $1,000,000 with missing values.
- Removed 7 rows without a job description.
- Joined LinkedIn skill codes to readable skill-category names using SQLite joins and `GROUP_CONCAT`.

### Feature Engineering

The cleaned dataset includes:

- Job title, description, location, work type, experience, and remote flag.
- `description_clean`: HTML, URLs, punctuation, numbers, and stopwords removed; words lemmatized.
- `skills_list` and `skill_count`: broad LinkedIn categories.
- `skills_extracted` and `n_skills_extracted`: around 60 specific skills found in descriptions.
- `title_seniority`: Intern, Junior, Senior, Lead/Principal, Manager, Director, Executive, or Not indicated.
- `job_family`: 18 occupational families plus Other.
- `salary_band`: `<40k`, `40-60k`, `60-80k`, `80-120k`, `120-180k`, and `180k+`.
- `title_word_count` and `description_word_count`.
- 60 binary `skill_*` columns in `ml_features.csv`.

### Exploratory Data Analysis

EDA examines job-title concentration, companies, occupational demand, employment type, experience, remote postings, geography, posting activity, LinkedIn skill categories, extracted skills, and salary distributions.

### Statistical Analysis

The project uses Kruskal-Wallis tests, Mann-Whitney U tests, Spearman correlations, chi-square tests, epsilon-squared, Cramer's V, and median salary-gap comparisons. Effect sizes are prioritized because the large sample makes nearly every p-value statistically significant.

### Job Family Classification

Titles are classified with an ordered rule-based keyword system. Examples include Healthcare, Software & IT, Finance & Accounting, Data & Analytics, Engineering, Sales & Marketing, and Hospitality & Retail. The **Other** family contains 10.9% of postings and is a documented limitation of title-only classification.

### Skills Analysis

The project combines LinkedIn's broad skill categories with a manually defined keyword dictionary covering about 60 skills across:

- Programming: Python, SQL, R, Java, JavaScript, TypeScript, C++, C#, Go, and SAS
- Data and BI: Excel, Power BI, Tableau, Spark, Hadoop, Snowflake, and databases
- AI/ML: Machine Learning, Deep Learning, NLP, TensorFlow, PyTorch, scikit-learn, and Statistics
- Cloud/DevOps: AWS, Azure, GCP, Docker, Kubernetes, Git, CI/CD, and Linux
- Business tools: Salesforce, SAP, Jira, Agile, Microsoft Office, and CRM
- Soft skills: Communication, Leadership, Teamwork, Problem Solving, and Critical Thinking

### Salary Analysis

Salary is analyzed only for USD postings with valid reported values. Values are normalized by the source's pay-period field, and salaries are summarized using medians and distributions rather than means to reduce the influence of extreme values.

## Key Insights

- **Hiring demand is highly fragmented:** 68,176 distinct titles appear across 111,185 postings. Project Manager, the most common title, appears in only 395 postings (0.4%), while the top 10 titles account for only 2.3%.
- **Healthcare is the largest job family:** 12.9% of postings, followed by Sales & Marketing (9.5%) and Customer Service & Admin (7.6%).
- **Full-time roles dominate:** 80.0% of postings are Full-time; Contract and Part-time follow at 10.2% and 7.3%.
- **Mid-Senior and Entry-level roles lead:** 33.3% and 28.4% of postings, respectively. 25.0% do not specify an experience level.
- **Soft skills are mentioned more than technical tools:** Communication appears in 30.8% of postings. 74.0% mention at least one dictionary skill, but only 39.2% mention a technical skill or tool.
- **State-level demand is concentrated:** California, Texas, and New York lead the 84.5% of postings with a parseable state.
- **Experience strongly affects salary:** median annual salary rises from $48,048 for Internships to $196,100 for Executive roles.
- **Occupations differ substantially in compensation:** Software & IT has the highest median salary among major families ($131,020), while Hospitality & Retail has the lowest ($41,600).
- **Remote postings show higher observed salaries:** the median is $112,500 versus $78,000 for postings not marked remote. This association likely reflects the occupations and seniority patterns of remote-marked postings, not a causal remote-work premium.
- **Specialized skills are associated with higher compensation:** NLP, Machine Learning, and Kubernetes show the largest median salary gaps in the analyzed subset.
- **Skill combinations are meaningful:** Azure and AWS co-occur in 1,275 postings, with Jaccard similarity 0.29, while Python and SQL appear together in 1,620 postings.

## Statistical Findings

| Question | Test | Result | Practical interpretation |
|---|---|---|---|
| Salary differs across experience levels? | Kruskal-Wallis | epsilon-squared = 0.308 | Large effect |
| Ordered experience level relates to salary? | Spearman | rho = 0.553 | Strong positive association |
| Salary differs across job families? | Kruskal-Wallis | epsilon-squared = 0.241 | Large effect |
| Work type and experience are associated? | Chi-square | Cramer's V = 0.260 | Small-to-moderate association |
| Remote flag and experience are associated? | Chi-square | Cramer's V = 0.151 | Small association |
| Remote flag and job family are associated? | Chi-square | Cramer's V = 0.230 | Small association |
| Salary differs for remote-marked postings? | Mann-Whitney U | P(remote pays more) = 0.660 | Moderate association |
| Number of extracted skills and salary? | Spearman | rho = 0.197 | Small positive relationship |
| Description length and salary? | Spearman | rho = 0.097 | Negligible relationship |

The full test table and per-skill comparisons are in [`reports/statistical_findings.md`](reports/statistical_findings.md). With more than 100,000 rows, p-values approach significance for almost every test; effect sizes and medians are used to determine practical relevance.

## Visualizations

The repository includes 24 generated PNG reports in [`reports/figures/`](reports/figures/), including:

- Dataset snapshot and posting-volume overview
- Top titles and companies
- Job-family and title-seniority distributions
- Work-type and experience distributions
- Remote-marked posting patterns
- Top states and cities
- Daily posting activity
- Broad LinkedIn categories and extracted skills
- Skills by job family
- Technical-skill co-occurrence
- Experience vs work type
- Salary distribution, salary by experience, job family, state, and skill

Supporting CSV tables are available in [`reports/tables/`](reports/tables/), and interpretation is documented in [`reports/insights.md`](reports/insights.md).

## Technologies Used

- **Python 3**
- **Jupyter Notebook**
- **Pandas** and **NumPy**
- **Matplotlib** and **Seaborn**
- **SQLite** through Python's `sqlite3` module
- **NLTK** for stopwords and WordNet lemmatization
- **scikit-learn** English stopword utilities
- **Regex and text preprocessing**
- **SciPy-style statistical tests**: Kruskal-Wallis, Mann-Whitney U, chi-square, and Spearman
- **Kaggle CLI** for optional dataset download

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Gannamandour314/DEPI_final_datascience_project.git
cd DEPI_final_datascience_project
```

### 2. Create a Python environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

pip install pandas numpy matplotlib seaborn jupyter nltk scikit-learn
```

### 3. Download the raw dataset

Follow [`data/raw/README.md`](data/raw/README.md), then place these files in `data/raw/`:

```text
postings.csv
job_skills.csv
skills.csv
```

The Kaggle CLI option is:

```bash
pip install kaggle
kaggle datasets download -d arshkon/linkedin-job-postings -p data/raw --unzip
```

A Kaggle API token is required. After download, move `job_skills.csv` and `skills.csv` from their subfolders to `data/raw/`.

### 4. Run Notebook 01

Open [`preprocessing/01_data_understanding_and_cleaning.ipynb`](preprocessing/01_data_understanding_and_cleaning.ipynb) and run all cells from top to bottom:

```bash
jupyter notebook preprocessing/01_data_understanding_and_cleaning.ipynb
```

This writes:

- `data/processed/linkedin_jobs_clean.csv`
- `data/processed/ml_features.csv`

Text and skill preprocessing is computationally intensive, so the first run may take longer than the EDA notebook.

### 5. Run Notebook 02

After Notebook 01 creates the processed data, run [`preprocessing/02_eda_and_statistics.ipynb`](preprocessing/02_eda_and_statistics.ipynb):

```bash
jupyter notebook preprocessing/02_eda_and_statistics.ipynb
```

The notebook generates the report tables and PNG charts in `reports/tables/` and `reports/figures/`.

## Limitations

- The project does not represent the Egyptian or Arab job market; almost all identifiable postings are US-based.
- The listing window is short and uneven: 16 calendar days, with 52% of postings collected on April 18–19.
- Salary is sparse: only 30.3% of postings report a USD salary, and salary coverage differs across job families.
- Broad skill categories are LinkedIn-provided, while extracted skills use a fixed keyword dictionary of about 60 terms.
- Job-family and title-seniority labels are rule-based and can misclassify unusual titles.
- The remote flag does not confirm whether a missing or zero value is actually on-site; it only marks where LinkedIn's remote field was set.
- Staffing agencies and job boards can overrepresent companies that publish many postings.
- Counts are a sample of available postings, not a census of hiring activity.
- Reported salary relationships are associations, not causal effects.
- The same posting can appear through repeated listings, so cleaning aims to avoid obvious duplicate reposts but cannot reconstruct every recruitment event.

## Future Improvements

- Extend collection windows to analyze seasonality and long-term labour-market trends.
- Add an interactive dashboard for role, state, salary, experience, and skill filtering.
- Improve job-family and seniority classification with supervised machine-learning or an established taxonomy.
- Train and evaluate salary and skill-demand models using the 72-column feature table.
- Add salary confidence intervals and control for occupation, experience, work type, and geography.
- Compare multiple countries and regions using a geographically balanced dataset.
- Incorporate embeddings or topic modelling for richer description and skill analysis.
- Build a skill-gap recommendation tool that maps a user's skills to relevant vacancies.
- Automate data validation, report regeneration, and notebook execution in CI.

## Team Members

- [Ganna Mandour](https://github.com/Gannamandour314)
- [Habiba Qotb](https://github.com/habibaQotb)
- [Mariam Said](https://github.com/Mariamsaid05)
- [Asmaa Ahmed](https://github.com/asmaadataverse)
- Rehab Omar

Contributor names are taken from repository commit and contributor records.

## DEPI Capstone Project

This project was completed as a capstone project for the **Digital Egypt Pioneers Initiative (DEPI)**. It demonstrates an applied data-science workflow: dataset acquisition, cleaning, feature engineering, exploratory analysis, statistical testing, reporting, and creation of reusable data outputs.

## License and Data Terms

This repository does not define an independent licence. Before redistribution or commercial use, review the LinkedIn Job Postings Kaggle dataset terms and the source licence stated on Kaggle.

## References

- [LinkedIn Job Postings Dataset — Kaggle](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings)
- [Dataset Report](reports/dataset_report.md)
- [Key Insights](reports/insights.md)
- [Statistical Findings](reports/statistical_findings.md)
- [Data Dictionary](docs/data_dictionary.md)
