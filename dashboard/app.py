"""
Job Market Dashboard (Streamlit).

Run from the project root:
    streamlit run dashboard/app.py
"""
import streamlit as st

import helpers as h
from views import about, demand, geography, overview, predictor, salary, skills

st.set_page_config(page_title="Job Market Dashboard", layout="wide")

df_all = h.load_data()
if df_all is None:
    st.error("The app data file is missing. Create it first by running:  python dashboard/prepare_app_data.py")
    st.stop()
meta = h.load_meta()

PAGES = {
    "Overview": overview,
    "Job demand": demand,
    "Geography and time": geography,
    "Skills": skills,
    "Salary": salary,
    "Job family predictor": predictor,
    "About": about,
}

FILTER_DEFAULTS = {"f_families": [], "f_experience": [], "f_work": [], "f_states": [], "f_skills": [],
                   "f_remote": "All", "f_match": "All of them"}
for key, value in FILTER_DEFAULTS.items():
    st.session_state.setdefault(key, value)


def reset_filters():
    for key, value in FILTER_DEFAULTS.items():
        st.session_state[key] = value


st.sidebar.title("Job Market Dashboard")
page = st.sidebar.radio("Page", list(PAGES), key="page")

st.sidebar.header("Filters")
st.sidebar.caption("Leave a filter empty to include everything. Filters apply to the analysis pages (not to the predictor or About).")
families = st.sidebar.multiselect("Job family", sorted(df_all["job_family"].unique()), key="f_families")
experience = st.sidebar.multiselect("Experience level", h.ordered_experience(df_all["experience"].unique()), key="f_experience")
work_types = st.sidebar.multiselect("Employment type", sorted(df_all["work_type"].unique()), key="f_work")
states = st.sidebar.multiselect("State", sorted(df_all["state"].dropna().unique()), key="f_states")
remote = st.sidebar.selectbox("Remote", ["All", "Remote allowed", "Not marked as remote"], key="f_remote")
skills_pick = st.sidebar.multiselect("Skills mentioned", meta["skills"], key="f_skills")
match = st.sidebar.radio("Match skills", ["All of them", "Any of them"], horizontal=True, key="f_match",
                         disabled=len(skills_pick) < 2)
st.sidebar.button("Reset filters", on_click=reset_filters)

filters = {"families": families, "experience": experience, "work_types": work_types, "states": states,
           "remote": remote, "skills": skills_pick, "match": match}
df = h.apply_filters(df_all, filters)
st.sidebar.divider()
st.sidebar.metric("Postings selected", f"{len(df):,}")
st.sidebar.caption(f"out of {len(df_all):,} postings in the dataset")

if df.empty and page not in ("Job family predictor", "About"):
    st.warning("No postings match these filters. Change or reset the filters in the sidebar.")
    st.stop()

PAGES[page].render(df, df_all, meta)
