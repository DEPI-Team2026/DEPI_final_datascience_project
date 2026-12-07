"""Page 7: about the project, data, model and full reports."""
import pandas as pd
import streamlit as st

import helpers as h


def _show_markdown_file(path, missing_hint):
    if path.exists():
        st.markdown(path.read_text(encoding="utf-8"))
    else:
        st.info(f"{path.name} was not found. {missing_hint}")


def render(df, df_all, meta):
    st.header("About this project")
    st.markdown(
        f"""
This dashboard explores **{meta['rows']:,} LinkedIn job postings** listed between **{meta['date_min']}** and **{meta['date_max']}**
and includes a model that predicts the job family of a posting.

- **Data source:** [LinkedIn Job Postings (2023 - 2024)](https://www.kaggle.com/datasets/arshkon/linkedin-job-postings) on Kaggle (author: arshkon).
- **Pipeline:** data cleaning and feature building (notebook 01), exploratory and statistical analysis (notebook 02), machine learning (notebook 03), then this app.
- **Scope:** mostly US postings from a short window. It does not represent the job market of Egypt or any other country, and all relationships are associations.
        """
    )

    st.subheader("Model results (held-out test set)")
    metrics = h.ROOT / "reports" / "ml" / "test_metrics.csv"
    if metrics.exists():
        table = pd.read_csv(metrics)
        table = table.rename(columns={"model": "Model", "accuracy": "Accuracy", "macro_f1": "Macro F1",
                                      "weighted_f1": "Weighted F1", "balanced_accuracy": "Balanced accuracy"})
        keep = [c for c in ["Model", "Accuracy", "Macro F1", "Weighted F1", "Balanced accuracy"] if c in table.columns]
        st.dataframe(table[keep].round(3), hide_index=True)
    else:
        st.info("reports/ml/test_metrics.csv was not found. Run notebook 03 to create it.")

    st.subheader("Full reports")
    tabs = st.tabs(["Dataset report", "Insights", "Model evaluation", "Data dictionary"])
    with tabs[0]:
        _show_markdown_file(h.ROOT / "reports" / "dataset_report.md", "Add it to the reports/ folder.")
    with tabs[1]:
        _show_markdown_file(h.ROOT / "reports" / "insights.md", "Add it to the reports/ folder.")
    with tabs[2]:
        _show_markdown_file(h.ROOT / "reports" / "model_evaluation.md", "Add it to the reports/ folder.")
    with tabs[3]:
        _show_markdown_file(h.ROOT / "docs" / "data_dictionary.md", "Add it to the docs/ folder.")
