# Model Evaluation Report

Task: predict the job family of a LinkedIn posting.
Notebook: `modeling/03_ml_job_family_classification.ipynb`
Saved model: `models/job_classifier.joblib` (with `models/metadata.json`)
Result files: `reports/ml/` (metrics, per-class report, predictions, figures)

---

## 1. Problem definition

**Question:** can the job family of a posting be predicted from its description and structured fields?

- **Type:** multi-class classification with 19 classes.
- **Target:** `job_family`, the occupational group created in the cleaning notebook from title keywords (Healthcare, Software & IT, Sales & Marketing, ..., and the catch-all classes `Other` and `General Management & Consulting`).
- **Data:** 111,185 postings (`ml_features.csv` joined with the job descriptions from `linkedin_jobs_clean.csv` by `job_id`).
- **Why it is useful:** a model that assigns a family to a new posting can be used to categorise postings that have no clear title, and it is a model page for the dashboard.

The title and `title_seniority` are **not** used as features, because the target was built from the title. Salary columns are also excluded, since they are missing for about 70% of postings.

---

## 2. Features

| Group | Columns | Treatment |
|---|---|---|
| Text | job description (`description`) | TF-IDF on words and word pairs (1-2 grams), at most 16,000 terms, `min_df=3`, `max_df=0.95`, sublinear term frequency |
| Categorical | `formatted_work_type`, `formatted_experience_level`, `state` | missing filled with "Unknown", one-hot encoded |
| Numeric | `description_word_count`, `n_skills_extracted` | median imputation, min-max scaling |
| Binary | 60 skill flags (`skill_python`, `skill_sql`, ...) and `remote_allowed` | used as 0/1 |

The final matrix has 16,130 columns. All imputers, scalers, encoders and the TF-IDF vocabulary are fitted on the training set only.

---

## 3. Method

### 3.1 Train, validation and test split
- Split sizes: **79,051 training (71.1%), 16,081 validation (14.5%), 16,053 test (14.4%)**.
- Splitting is stratified by class and **grouped**: postings with identical structured features, or with the same description after normalising text, are placed in the same group (98,036 groups, largest group 96 postings). A whole group goes to one split only. This matters because 3,657 postings repeat another description, and an ordinary random split would let the model see copies of test postings during training and overstate its accuracy.
- Every class appears in all three splits.

### 3.2 Class imbalance
The largest class (Healthcare) is much larger than the smallest (Social & Community Services, about 0.8%). Training uses sample weights equal to the square root of the "balanced" weights, which range from 0.70 (Healthcare) to 2.79 (Social & Community Services). The square root is a mild correction that raises the recall of small classes without ignoring the large ones. Validation and test samples are not weighted.

### 3.3 Models

| Model | Role | Settings |
|---|---|---|
| Dummy Classifier | baseline | always predicts the most frequent class |
| Logistic Regression | linear model on sparse text | `C=2`, `lbfgs`, `max_iter=300` |
| Random Forest | tree ensemble | 60 trees, `max_depth=30`, `min_samples_leaf=3`, `max_features='sqrt'` |

### 3.4 Selection rule
The model with the best **validation macro F1** is chosen (macro F1 gives each class equal weight, so small classes count as much as large ones). The test set is used only after the choice is made. Hyperparameter tuning was switched off (`RUN_TUNING = False`); the parameters come from earlier experiments.

---

## 4. Results

### 4.1 Model comparison (accuracy and macro F1)

| Model | Train acc. | Validation acc. | Test acc. | Train macro F1 | Validation macro F1 | Test macro F1 | Fit time |
|---|---|---|---|---|---|---|---|
| Dummy Classifier | 12.8% | 13.1% | 13.1% | 0.012 | 0.012 | 0.012 | - |
| Random Forest | 80.1% | 63.4% | 63.6% | 0.822 | 0.614 | 0.615 | 177 s |
| **Logistic Regression** | 82.6% | **69.7%** | **69.4%** | 0.839 | **0.686** | **0.686** | 393 s |

**Selected model: Logistic Regression.** It beats the Random Forest by about 6 points of accuracy and 0.07 of macro F1, and the baseline by more than 55 points of accuracy.

Test scores of the selected model: accuracy 0.694, macro F1 0.686, weighted F1 0.690, balanced accuracy 0.709.

Validation and test scores are almost identical (0.686 vs 0.686 macro F1), so the choice of model was not tuned to the test set by accident.

### 4.2 Overfitting

| Model | Train - validation macro F1 | Train - validation accuracy |
|---|---|---|
| Logistic Regression | 0.153 | 12.9 points |
| Random Forest | 0.208 | 16.8 points |

Both models fit the training data better than new data. The gap is moderate for Logistic Regression and larger for the Random Forest, which is another reason to prefer Logistic Regression. The gap is expected with 16,000 text features.

### 4.3 Results by class (test set, Logistic Regression)

| Job family | Precision | Recall | F1 | Test postings |
|---|---|---|---|---|
| Healthcare | 0.813 | 0.840 | **0.826** | 2,105 |
| Finance & Accounting | 0.793 | 0.806 | 0.799 | 1,088 |
| Sales & Marketing | 0.753 | 0.843 | 0.795 | 1,454 |
| Engineering | 0.762 | 0.762 | 0.762 | 1,162 |
| Education | 0.710 | 0.800 | 0.752 | 205 |
| Legal & Compliance | 0.687 | 0.773 | 0.727 | 233 |
| Skilled Trades & Maintenance | 0.705 | 0.737 | 0.721 | 1,173 |
| HR & Recruiting | 0.695 | 0.744 | 0.718 | 199 |
| Hospitality & Retail | 0.659 | 0.777 | 0.713 | 470 |
| Software & IT | 0.690 | 0.714 | 0.702 | 1,001 |
| Creative & Media | 0.663 | 0.719 | 0.690 | 249 |
| Data & Analytics | 0.669 | 0.658 | 0.663 | 722 |
| Customer Service & Admin | 0.668 | 0.656 | 0.662 | 1,256 |
| Science & Research | 0.574 | 0.720 | 0.639 | 118 |
| Operations & Logistics | 0.641 | 0.634 | 0.638 | 752 |
| Social & Community Services | 0.559 | 0.721 | 0.630 | 111 |
| General Management & Consulting | 0.582 | 0.546 | 0.563 | 1,918 |
| Security & Facilities | 0.514 | 0.617 | 0.561 | 120 |
| **Other** | 0.558 | 0.412 | **0.474** | 1,717 |

Reading the table:
- **Strongest:** Healthcare, Finance & Accounting and Sales & Marketing (F1 about 0.80). Their vocabulary is distinctive.
- **Weakest:** the two catch-all classes. `Other` (F1 0.47, recall 0.41) is defined by "no keyword matched", so it has no consistent vocabulary to learn, and `General Management & Consulting` (F1 0.56) mixes management titles from many fields.
- **Small classes** (Science & Research, Security & Facilities, Social & Community Services, about 110-120 test postings each) have recall above precision (0.62-0.72 vs 0.51-0.57). This is the effect of the class weights: the model finds most of them but also labels some other postings with these classes. Their scores are also less certain because the test counts are small.
- The macro averages are precision 0.668, recall 0.709, F1 0.686.

`reports/ml/confusion_matrix.png` shows which families are confused with each other, and `reports/ml/test_predictions.csv` lists every test posting with its actual and predicted family for error analysis.

### 4.4 Effect of skills
| Test group | Postings | Accuracy |
|---|---|---|
| No detected skills | 4,164 | 70.8% |
| Detected skills | 11,889 | 68.9% |

Accuracy is similar in both groups, which suggests the model does not depend on the skill flags. The description text probably carries most of the signal, and postings without detected skills are not harder to classify.

---

## 5. Limitations

1. **The target is a rule-based label.** `job_family` comes from title keywords, so the accuracy measures how well the model reproduces those keyword rules from the description, not how well it recovers the "true" occupation. Wrong or missing rules in the labelling directly limit the score.
2. **Titles can appear inside descriptions.** Many descriptions repeat the job title (for example "title: ..." at the start), and the label was derived from the title. The model can therefore partly recover the label from that text. The effect was not measured separately, and results on postings without such text may be lower.
3. **Catch-all classes.** `Other` and `General Management & Consulting` together make up 23% of postings and are the least reliable predictions.
4. **Near duplicates may remain.** Grouping removes identical structured features and identical descriptions, but postings that differ only slightly (for example the same text with a different location) can still fall into different splits and flatter the test score.
5. **Logistic Regression did not fully converge.** In the original run it stopped at the 300-iteration limit. Allowing more iterations might improve scores slightly but would increase training time (about 6.5 minutes now).
6. **No hyperparameter tuning in this run.** The settings come from earlier experiments, and only two model families were compared in the final notebook. A grid search, or other models such as linear SVM or gradient boosting, could be tried.
7. **The test split was seen before.** According to the notebook, the same internal split was used during earlier experiments, so the test score is an internal estimate and not a fully independent benchmark. The model was chosen on validation scores only.
8. **US data, short time window.** The model was trained on 16 days of mostly US postings and may not transfer to other countries, languages or periods.
9. **Environment.** The saved model depends on the scikit-learn version used for training (see `models/model_requirements.txt`). Load only files created by the project, as joblib files can run code when opened.

---

## 6. How to reproduce

1. Run `preprocessing/01_data_understanding_and_cleaning.ipynb` to create `data/processed/ml_features.csv` and `linkedin_jobs_clean.csv`.
2. Run `modeling/03_ml_job_family_classification.ipynb` (about 15 to 40 minutes). It writes the model to `models/` and the metrics and figures to `reports/ml/`.

The splits and models use a fixed random seed (42), so results are repeatable with the same data and library versions. A second run on a local machine reproduced the Logistic Regression accuracy (69.4%) and moved the Random Forest by about half a point (63.1% to 63.6%), so small differences between runs are normal.

---

## 7. Conclusion

A Logistic Regression on TF-IDF text features and structured fields classifies postings into 19 job families with **69.4% accuracy and 0.686 macro F1** on held-out test data, against 13.1% and 0.012 for the baseline. It performs well for families with distinctive vocabulary and poorly for the catch-all classes, and the results depend on the keyword rules used to create the labels. It is good enough to power a prediction demo in the app, with the limitations above stated clearly.
