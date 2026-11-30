# Insights and Interpretation

This file explains what the numbers in `reports/statistical_findings.md` mean. All figures come from `preprocessing/02_eda_and_statistics.ipynb` (111,185 LinkedIn postings, listed 2024-04-05 to 2024-04-20, almost entirely in the US). Charts are in `reports/figures/`, tables in `reports/tables/`.

**How to read this:** the data is a sample of LinkedIn listings, so findings describe this dataset, not the whole labour market or any other country. All relationships are associations, not causes.

---

## Key takeaways

1. **Demand is very spread out.** There are 68,176 distinct titles and 24,417 companies. The 10 most common titles make up only 2.3% of postings, and the top 10 companies 4.7%.
2. **Healthcare is the largest occupational group (12.9%)**, followed by Sales & Marketing (9.5%) and Customer Service & Admin (7.6%).
3. **Soft skills are mentioned far more than technical tools.** Communication appears in 30.8% of postings, while only 39.2% of postings mention any technical skill or tool.
4. **Salary rises clearly with experience and differs a lot by occupation.** The median is $48k for internships and $196k for executives, and $131k in Software & IT versus $42k in Hospitality & Retail. Both effects are large.
5. **Postings marked remote show a higher median salary ($112.5k vs $78k)**, but this likely reflects the types of jobs that are marked remote, not remote work itself.
6. **The country comparison is not possible and the time dimension is weak.** 99.99% of postings with an identifiable country are in the US, and 52% of postings fall on two days.

---

## 1. Job demand

**Titles and job families.** No single role dominates. The most advertised title, "project manager", has only 395 postings (0.4%), and 68,176 distinct titles exist for 111,185 postings. Demand is therefore a long tail of many specific roles, and grouping titles into job families is more useful than comparing individual titles. In the family view, Healthcare is largest at 14,312 postings (12.9%), then Sales & Marketing and Customer Service & Admin. 10.9% of postings fall in "Other", and "General Management & Consulting" (12.2%) is a broad catch-all, so those two groups should not be read as occupations.

**Companies.** Postings are spread across 24,417 companies, and the top 10 hold only 4.7% of postings with a known company. However, the top of the list includes organisations that appear to be staffing agencies or job boards (for example TEKsystems, Insight Global, Dice, The Job Network, Maxim Healthcare Staffing, CareerStaff Unlimited). Their high counts show how many listings they place for clients, not how many people they employ themselves, so company counts should not be read as company hiring size.

**Employment type and experience.** Full-time postings make up 80.0%, with Contract (10.2%) and Part-time (7.3%) far behind. For experience level, Mid-Senior (33.3%) and Entry level (28.4%) lead. A quarter of postings (25.0%) state no experience level at all, which limits any experience analysis.

**Seniority in titles.** 68% of titles contain no seniority keyword, so title-based seniority is a weak signal. The stated experience level is the better source where it exists.

**Remote work.** 11.9% of postings are marked remote. The flag is 0 for everything not marked, including postings where it was simply missing in the source, so the other 88% cannot be called on-site. The remote share varies from 5.1% at Entry level to 18.7% at Executive, and the association between remote and experience level is small (Cramer's V = 0.15). The link between remote and job family is slightly stronger (V = 0.23), so being marked remote depends more on the type of job than on seniority.

---

## 2. Geography and time

**Location.** 95.9% of all postings, and 99.99% of those with an identifiable country, are in the United States, so a country comparison would not be informative. Within the US, postings follow population and economic size: California (10,630), Texas (9,121), New York (5,587), Florida (5,246) and North Carolina (4,424) lead, and the top 5 states hold 37.3% of state-coded postings. The most frequent city is New York (2,600 postings). These counts reflect how many postings LinkedIn lists in each place, not job openings per resident.

**Time.** The data covers 16 days, but 52% of postings are listed on two days (April 18 and 19), and four days have no postings at all. This pattern most likely comes from when listings were collected or refreshed, not from real daily hiring activity. No trend, seasonality or weekday effect can be concluded from it.

---

## 3. Skills demand

**LinkedIn categories.** 98.4% of postings carry at least one broad category, led by Information Technology, Management and Sales. These are broad function labels, not tools.

**Specific skills.** 74.0% of postings mention at least one skill from the dictionary of about 60, and the median posting mentions one. Communication (30.8%) and Leadership are by far the most common, because they appear in generic posting text for all job types. Among technical skills and tools, Microsoft Office (13.5%), Project Management (8.7%) and Agile (5.1%) lead, followed by SQL (4.2%), Python (3.7%) and Statistics (3.3%). Microsoft Office and Project Management are business tools used across many jobs, and the programming and data skills are used in a much smaller group of roles. Because only skills in the dictionary are counted and 26% of postings match none, the true skill mix is broader than shown.

**Skills by job family.** Skill demand depends strongly on the job family:
- SQL appears in 28.4% of Data & Analytics postings and in none of the Social & Community Services postings.
- Project Management is the leading technical skill in General Management & Consulting (20.8%) and Engineering (15.5%).
- CRM leads in Sales & Marketing (15.8%), and Microsoft Office in Customer Service & Admin (26.6%).
- Healthcare postings rarely name any tool (Microsoft Office, the top one, appears in only 5.3% of them).

**Skills that appear together.** Cloud and data skills form clear clusters: Azure and AWS appear together in 1,275 postings (Jaccard 0.29, the strongest pair), and Python and SQL in 1,620 postings (Jaccard 0.22). Python also pairs with AWS and Java. These clusters suggest that employers ask for combined skill sets (cloud platforms together, or data analysis languages together) rather than isolated tools.

---

## 4. Experience, work type and salary

**Coverage.** Only 33,740 postings (30.3%) report a USD salary, and coverage varies by family from 21.9% (Social & Community Services) to 42.5% (Legal & Compliance), with Healthcare low at 23.7%. Salary results describe postings that publish a salary, which may differ from those that do not.

**Overall level.** The median annual salary is $82,500, and the middle half lies between $52,500 and $125,000. The distribution is skewed to the right, with a maximum of $960,000, so medians are more reliable than means ($96,761).

**By experience level.** The median rises with seniority: Internship $48,048, Entry level $52,926, Associate $75,000, Mid-Senior $108,324, Director $165,295, Executive $196,100. The test confirms a large effect (Kruskal-Wallis epsilon squared = 0.31, Spearman rho = 0.55). Notice that the step from Internship to Entry level is small, and that the Internship and Executive groups are small (347 and 357 salaries), so their medians are less certain.

**By job family.** Software & IT has the highest median ($131,020), followed by Legal & Compliance ($125,000) and Engineering ($117,500). The lowest are Hospitality & Retail ($41,600), Customer Service & Admin ($51,000) and Security & Facilities ($53,498). The effect is large (epsilon squared = 0.24), so occupation explains a considerable part of the salary differences. Hourly pay was converted to annual figures by the source, which can make occupations with many hourly jobs look different from those with posted yearly salaries.

**By work type.** Part-time jobs have a median of $43,680, against $85,000 for Full-time. Contract jobs have the highest median ($98,800), which probably reflects contract roles in well-paid fields and converted hourly rates, not that contracts pay more for the same work.

**By state.** Among the 37 states with at least 100 salaries, medians range from $54,540 (AR) to $98,150 (DC). California ($92,500) and Washington ($92,218) are next. State differences also reflect the mix of occupations posted in each state, so they are not a pure measure of local pay.

**Remote and salary.** Remote postings have a median of $112,500 (n = 4,468) against $78,000 for others (n = 29,272). A random remote posting pays more than a random non-remote one with probability 0.66, a moderate difference. The result should not be read as "remote work pays more", because remote postings are more common in some job families and at higher experience levels, and the test does not separate these.

**Skills and salary.** Postings that mention certain specialised skills have much higher median salaries: NLP (+$94,300), Machine Learning (+$81,750) and Kubernetes (+$68,411). Customer Service has the lowest gap (-$35,920). Of 48 skills tested, almost all show a statistically significant gap, but the gaps largely reflect the job family and seniority of the postings that mention them. The number of skills in a posting has a small positive link with salary (rho = 0.20), and description length a negligible one (rho = 0.10).

**Employment type and experience.** Employment type and experience level are associated (Cramer's V = 0.26): entry-level and internship postings contain more part-time and temporary work, and senior levels are almost entirely full-time.

---

## 5. What the statistical tests show

| Question | Result | Effect size | Reading |
|---|---|---|---|
| Does salary differ across experience levels? | yes | epsilon squared 0.31 | large |
| Does salary differ across job families? | yes | epsilon squared 0.24 | large |
| Are work type and experience related? | yes | Cramer's V 0.26 | small to moderate |
| Are the remote flag and job family related? | yes | Cramer's V 0.23 | small |
| Are the remote flag and experience related? | yes | Cramer's V 0.15 | small |
| Do remote postings pay differently? | yes | probability 0.66 | moderate |
| Number of skills vs salary | yes | rho 0.20 | small |
| Description length vs salary | yes | rho 0.10 | negligible |

With 100,000+ rows, every test returns a p-value close to zero, so p-values say little here. The effect sizes show which differences are large enough to matter: experience level and job family matter most for salary, and the remaining relationships are small.

---

## 6. Limitations to keep in the final report

- US dataset, not the Arab or Egyptian job market.
- 16-day window with most postings on two days: no trends.
- Salary known for 30% of postings only, and annualised from hourly and monthly pay for some.
- Specific skills come from a fixed keyword dictionary and do not cover all skills.
- `job_family` and `title_seniority` are rule-based approximations.
- Staffing agencies and job boards post on behalf of other employers.
- All results are associations, not causes.
