"""Page 2: job demand (titles, companies, job families, work type, experience, remote)."""
import pandas as pd
import plotly.express as px
import streamlit as st

import helpers as h


def render(df, df_all, meta):
    st.header("Job demand")
    st.caption("What is advertised most often in the selected postings.")
    tabs = st.tabs(["Titles and companies", "Job families and seniority",
                    "Work type and experience", "Remote work"])

    with tabs[0]:
        top_n = st.slider("How many to show", 5, 30, 15, key="demand_top_n")
        left, right = st.columns(2)
        with left:
            h.show(h.hbar(df["title"].value_counts().head(top_n), f"Top {top_n} job titles", color=h.BLUE))
        with right:
            companies = df.loc[df["company_name"] != "Unknown", "company_name"].value_counts().head(top_n)
            h.show(h.hbar(companies, f"Top {top_n} companies", color=h.TEAL))
        st.caption("Several of the biggest posters are staffing agencies or job boards. Their counts show how many "
                   "listings they place for clients, not how many people they employ.")

    with tabs[1]:
        left, right = st.columns(2)
        with left:
            fam = df["job_family"].value_counts()
            h.show(h.hbar(fam, "Postings by job family", color=h.TEAL))
        with right:
            sen = df["title_seniority"].value_counts()
            h.show(h.hbar(sen, "Seniority keyword in the title", color=h.PURPLE))
        st.caption("Job families are rule-based labels from title keywords (approximate). 'Other' means no rule matched, and "
                   "'General Management & Consulting' is a catch-all for management titles. 68% of titles state no seniority.")

    with tabs[2]:
        left, right = st.columns(2)
        with left:
            h.show(h.vbar(df["work_type"].value_counts(), "Postings by employment type", color=h.PURPLE))
        with right:
            exp = df["experience"].value_counts()
            exp = exp.reindex(h.ordered_experience(exp.index))
            h.show(h.hbar(exp, "Postings by experience level", color=h.ORANGE))
        ct = pd.crosstab(df["experience"], df["work_type"], normalize="index") * 100
        ct = ct.reindex(h.ordered_experience(ct.index))
        h.show(h.heatmap(ct, "Employment type mix within each experience level (%)"))
        st.caption("Each row adds up to 100%. 'Not specified' means the posting states no experience level (about 25% of all postings).")

    with tabs[3]:
        left, right = st.columns(2)
        with left:
            remote = df["remote"].map({1: "Remote allowed", 0: "Not marked as remote"}).value_counts()
            fig = px.pie(values=remote.to_numpy(), names=remote.index, hole=0.45, title="Remote-work signal",
                         color=remote.index, color_discrete_map={"Remote allowed": h.TEAL, "Not marked as remote": "#C9D3DC"})
            h.show(h.style(fig, height=400))
        with right:
            share = (df.groupby("experience")["remote"].mean() * 100)
            share = share.reindex(h.ordered_experience(share.index))
            h.show(h.hbar(share.round(1), "Share of postings marked remote, by experience level (%)",
                          xlabel="% marked remote", color=h.TEAL, fmt="%{text:.1f}%"))
        st.caption("A value of 0 means 'not marked as remote', not 'on-site': missing values in the source were filled with 0.")
