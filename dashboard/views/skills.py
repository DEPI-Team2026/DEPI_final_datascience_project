"""Page 4: skills demand, skills by job family and skills that appear together."""
import pandas as pd
import plotly.express as px
import streamlit as st

import helpers as h


def render(df, df_all, meta):
    st.header("Skills")
    st.caption("Specific skills are matched from job descriptions with a keyword dictionary of about 60 skills, so only "
               "skills in that dictionary can appear. Percentages are shares of the selected postings.")
    soft = set(meta["soft_skills"])
    cols = h.skill_columns(df)
    flags = df[cols].rename(columns=h.skill_name)
    tech = [c for c in flags.columns if c not in soft]
    n = len(df)

    tabs = st.tabs(["Most requested skills", "Skills by job family", "Skills that appear together"])

    with tabs[0]:
        top_n = st.slider("How many skills to show", 5, 40, 20, key="skills_top_n")
        counts = flags.sum().sort_values(ascending=False).head(top_n)
        plot = pd.DataFrame({"skill": counts.index, "postings": counts.to_numpy(),
                             "Type": ["Soft skill" if s in soft else "Technical / tool" for s in counts.index]})
        plot = plot.sort_values("postings")
        fig = px.bar(plot, x="postings", y="skill", orientation="h", color="Type", text="postings",
                     color_discrete_map={"Technical / tool": h.BLUE, "Soft skill": h.ORANGE},
                     title=f"Top {top_n} skills mentioned in job descriptions", labels={"postings": "Number of postings", "skill": ""})
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
        h.show(h.style(fig, height=max(380, 28 * len(plot) + 140)))
        any_skill = (flags.sum(axis=1) > 0).mean()
        any_tech = (flags[tech].sum(axis=1) > 0).mean() if tech else 0
        st.caption(f"{any_skill:.1%} of the selected postings mention at least one skill from the dictionary and "
                   f"{any_tech:.1%} mention a technical skill or tool. 'Technical / tool' includes business tools such as "
                   "Microsoft Office and Project Management.")

    with tabs[1]:
        families = df["job_family"].value_counts()
        families = families[(families >= 30) & (families.index != "Other")].index.tolist()
        top_tech = flags[tech].sum().sort_values(ascending=False).head(15).index.tolist()
        if not families or not top_tech:
            st.info("Not enough postings in the current selection for this view.")
        else:
            kind = st.radio("Skills to show", ["Technical / tool", "Soft skills"], horizontal=True, key="skills_kind")
            chosen = top_tech if kind == "Technical / tool" else [s for s in flags.columns if s in soft]
            matrix = (flags[chosen].groupby(df["job_family"]).mean() * 100).loc[families, chosen]
            h.show(h.heatmap(matrix, f"{kind}: % of each job family's postings mentioning the skill",
                             scale="Blues" if kind == "Technical / tool" else "Oranges"))
            st.caption("Each cell is the share of postings in that family that mention the skill. Families with fewer than "
                       "30 postings in the selection and 'Other' are left out.")

    with tabs[2]:
        co_cols = flags[tech].sum().sort_values(ascending=False).head(12).index.tolist()
        if len(co_cols) < 3:
            st.info("Not enough skills in the current selection for this view.")
        else:
            jac, inter = h.jaccard_matrix(flags[co_cols])
            show = jac.copy()
            for i in range(len(show)):
                show.iloc[i, i:] = float("nan")
            h.show(h.heatmap(show.iloc[1:, :-1], "Co-occurrence of the most requested technical skills (Jaccard index)",
                             scale="Purples", fmt=".2f", height=520))
            pairs = []
            for i, a in enumerate(co_cols):
                for j, b in enumerate(co_cols):
                    if j < i:
                        pairs.append({"Skill A": a, "Skill B": b, "Jaccard": round(jac.iloc[i, j], 3),
                                      "Postings with both": int(inter[i, j])})
            st.markdown("**Strongest pairs**")
            st.dataframe(pd.DataFrame(pairs).sort_values("Jaccard", ascending=False).head(10), hide_index=True)
            st.caption("Jaccard index = postings mentioning both skills divided by postings mentioning at least one "
                       "(0 = never together, 1 = always together).")
