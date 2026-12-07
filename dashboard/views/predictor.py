"""Page 6: predict the job family of a new posting with the trained model (Person 4)."""
import json
import re

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

import helpers as h

MODEL_FILE = h.ROOT / "models" / "job_classifier.joblib"
META_FILE = h.ROOT / "models" / "metadata.json"

# Same cleaning as in notebook 01, used only to compute the 'description_word_count' feature
STOPWORDS = set(ENGLISH_STOP_WORDS) | {"etc", "will", "must", "also", "including", "ability"}
HTML = re.compile(r"<[^>]+>")
URL_EMAIL = re.compile(r"https?://\S+|www\.\S+|\S+@\S+")
NON_LETTERS = re.compile(r"[^a-z\s]")

EXAMPLES = {
    "Data analyst": dict(
        text="We are looking for a data analyst to analyze datasets, build dashboards, write SQL queries and prepare "
             "business reports using Python, Excel and Power BI. You will work with stakeholders to turn data into insights.",
        skills=["Python", "SQL", "Excel", "Power BI"], work="Full-time", exp="Entry level", state="CA", remote=True),
    "Registered nurse": dict(
        text="Registered nurse needed to provide patient care in our medical-surgical unit. Responsibilities include "
             "assessing patients, administering medication, coordinating with physicians and documenting care. "
             "A valid RN license and BLS certification are required.",
        skills=[], work="Full-time", exp="Mid-Senior level", state="TX", remote=False),
    "Sales representative": dict(
        text="Outside sales representative to grow our customer base. You will prospect new accounts, present products, "
             "negotiate contracts and reach monthly revenue targets using our CRM.",
        skills=["CRM", "Negotiation", "Communication"], work="Full-time", exp="Associate", state="FL", remote=False),
    "Accountant": dict(
        text="Staff accountant to prepare financial statements, reconcile accounts, support the monthly close and audits, "
             "and assist with tax filings. Experience with Excel and accounting software required.",
        skills=["Excel"], work="Full-time", exp="Mid-Senior level", state="NY", remote=False),
    "Warehouse associate": dict(
        text="Warehouse associate to pick, pack and ship orders, operate a forklift, keep inventory accurate and follow "
             "safety procedures. Must be able to lift 50 pounds and work in a fast-paced environment.",
        skills=[], work="Full-time", exp="Entry level", state="IL", remote=False),
}


def clean_word_count(text):
    text = HTML.sub(" ", text.lower())
    text = URL_EMAIL.sub(" ", text)
    text = NON_LETTERS.sub(" ", text)
    return sum(1 for w in text.split() if len(w) > 2 and w not in STOPWORDS)


def skill_column(name):
    """Same naming rule as ml_features.csv (C++ -> skill_cpp, C# -> skill_csharp)."""
    return "skill_" + re.sub(r"\W+", "_", name.strip().replace("++", "pp").replace("#", "sharp")).strip("_").lower()


@st.cache_resource(show_spinner="Loading model ...")
def load_model():
    meta = json.loads(META_FILE.read_text(encoding="utf-8"))
    model = joblib.load(MODEL_FILE)   # only load model files created by this project
    return model, meta


def _load_example():
    ex = EXAMPLES.get(st.session_state.get("pred_example"))
    if ex:
        st.session_state["pred_text"] = ex["text"]
        st.session_state["pred_skills"] = ex["skills"]
        st.session_state["pred_work"] = ex["work"]
        st.session_state["pred_exp"] = ex["exp"]
        st.session_state["pred_state"] = ex["state"]
        st.session_state["pred_remote"] = ex["remote"]


def render(df, df_all, meta):
    st.header("Job family predictor")
    st.caption("Paste a job description and the model predicts which of the 19 job families it belongs to. "
               "This page ignores the sidebar filters.")

    if not MODEL_FILE.exists() or not META_FILE.exists():
        st.error("The trained model was not found in the models/ folder. Run modeling/03_ml_job_family_classification.ipynb first.")
        return
    try:
        model, model_meta = load_model()
    except Exception as exc:    # most often a scikit-learn version mismatch
        st.error(f"The model could not be loaded: {exc}")
        st.info("Install the library versions listed in models/model_requirements.txt (especially scikit-learn).")
        return

    import sklearn
    trained_with = model_meta.get("sklearn_version")
    if trained_with and trained_with != sklearn.__version__:
        st.warning(f"The model was trained with scikit-learn {trained_with} but this app runs {sklearn.__version__}. "
                   "Predictions may differ slightly or fail.")

    all_skills = meta["skills"]
    work_options = sorted(df_all["work_type"].unique())
    exp_options = h.EXP_ORDER
    state_options = ["Not stated"] + sorted(df_all["state"].dropna().unique())

    st.session_state.setdefault("pred_text", "")
    st.session_state.setdefault("pred_skills", [])
    st.session_state.setdefault("pred_work", "Full-time" if "Full-time" in work_options else work_options[0])
    st.session_state.setdefault("pred_exp", "Not specified")
    st.session_state.setdefault("pred_state", "Not stated")
    st.session_state.setdefault("pred_remote", False)

    st.selectbox("Start from an example", ["Write my own"] + list(EXAMPLES), key="pred_example", on_change=_load_example)
    left, right = st.columns([3, 2])
    with left:
        text = st.text_area("Job description", height=230, key="pred_text",
                            placeholder="Paste the full job description here ...")
        picked = st.multiselect("Skills mentioned in the posting (optional)", all_skills, key="pred_skills")
    with right:
        work = st.selectbox("Employment type", work_options, key="pred_work")
        exp = st.selectbox("Experience level", exp_options, key="pred_exp")
        state = st.selectbox("State", state_options, key="pred_state")
        remote = st.checkbox("Marked as remote", key="pred_remote")

    if len(text.split()) < 8:
        st.info("Write or paste a description of at least 8 words to get a prediction.")
        return

    skill_cols = {skill_column(s) for s in picked}
    row = {col: int(col in skill_cols) for col in model_meta["input_columns"] if col.startswith("skill_")}
    row.update({
        "job_text": " ".join(text.lower().split()),
        "formatted_work_type": work,
        "formatted_experience_level": exp,
        "state": np.nan if state == "Not stated" else state,
        "remote_allowed": int(remote),
        "description_word_count": clean_word_count(text),
        "n_skills_extracted": len(skill_cols & set(row)),
    })
    new_job = pd.DataFrame([row], columns=model_meta["input_columns"])
    probs = model.predict_proba(new_job)[0]
    order = np.argsort(probs)[::-1][:5]
    top = pd.DataFrame({"Job family": model.classes_[order], "Score (%)": (probs[order] * 100).round(1)})

    st.divider()
    st.subheader(f"Predicted job family: {top.iloc[0]['Job family']}")
    st.caption(f"Model score: {top.iloc[0]['Score (%)']:.1f}%")
    fig = px.bar(top.sort_values("Score (%)"), x="Score (%)", y="Job family", orientation="h", text="Score (%)",
                 title="Top 5 predicted families")
    fig.update_traces(marker_color=h.BLUE, texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    fig.update_layout(yaxis_title="", xaxis_range=[0, 105])
    h.show(h.style(fig, height=360))

    metrics = model_meta.get("test_metrics", {})
    with st.expander("How reliable is this model?"):
        st.markdown(
            f"- **Model:** {model_meta.get('model', 'n/a')} trained on description text (TF-IDF), skills, work type, "
            f"experience level, state and remote flag.\n"
            f"- **Test accuracy:** {metrics.get('accuracy', float('nan')):.1%} and macro F1 {metrics.get('macro_f1', float('nan')):.3f} "
            f"on held-out postings (a baseline that always guesses the biggest class scores 13.1%).\n"
            "- **What 'correct' means:** the job families are labels created from job-title keywords, so the model "
            "learns to reproduce those keyword rules from the description. It is weakest on the catch-all classes "
            "'Other' and 'General Management & Consulting'.\n"
            "- **Scores** are the model's relative confidence, not guaranteed probabilities.\n"
            "- Trained on mostly US postings from about two weeks of 2024."
        )
