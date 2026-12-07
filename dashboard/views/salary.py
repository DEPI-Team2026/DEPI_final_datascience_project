"""Page 5: salary analysis (USD only)."""
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import helpers as h


def render(df, df_all, meta):
    st.header("Salary")
    sal = df[df["salary_usd"].notna()]
    n_all, n = len(df), len(sal)
    st.caption("USD salaries only, converted to annual amounts by the data source. Hourly and monthly postings are "
               "included, but converted amounts are less reliable than posted yearly salaries. Medians are used because "
               "salary is skewed.")
    cols = st.columns(3)
    cols[0].metric("Postings with a USD salary", f"{n:,}", help=f"{n / n_all:.1%} of the selected postings report a USD salary.")
    cols[1].metric("Median annual salary", h.money(sal["salary_usd"].median()) if n else "n/a")
    cols[2].metric("Middle 50% of salaries", f"{h.money_k(sal['salary_usd'].quantile(.25))} to {h.money_k(sal['salary_usd'].quantile(.75))}" if n else "n/a")
    if h.small_sample_note(n):
        return

    tabs = st.tabs(["Distribution", "By experience", "By job family", "By work type and state", "Skills and salary"])

    with tabs[0]:
        values = sal["salary_usd"].to_numpy(dtype="float64")
        edges = np.linspace(np.log10(values.min()), np.log10(values.max()), 51)   # equal-width bins on a log scale
        counts, _ = np.histogram(np.log10(values), bins=edges)
        centers = (edges[:-1] + edges[1:]) / 2
        bounds = np.column_stack([10 ** edges[:-1], 10 ** edges[1:]])
        fig = go.Figure(go.Bar(x=centers, y=counts, width=np.diff(edges) * 0.95, marker_color=h.ROSE,
                               customdata=bounds,
                               hovertemplate="$%{customdata[0]:,.0f} to $%{customdata[1]:,.0f}<br>%{y:,} postings<extra></extra>"))
        ticks = [v for v in (10e3, 20e3, 30e3, 50e3, 75e3, 100e3, 150e3, 200e3, 300e3, 500e3, 1e6)
                 if values.min() * 0.9 <= v <= values.max() * 1.1]
        fig.update_xaxes(tickvals=np.log10(ticks), ticktext=[f"${v / 1000:,.0f}k" for v in ticks],
                         title="Annual salary (USD, log scale)")
        fig.update_layout(title="Annual salary distribution (USD)", yaxis_title="Number of postings", bargap=0)
        h.show(h.style(fig, height=430))
        st.caption("Salaries are skewed, so the horizontal axis uses a log scale: each bar covers the same percentage range.")

    with tabs[1]:
        stats = sal.groupby("experience")["salary_usd"].agg(postings="count", median="median",
                                                           q25=lambda s: s.quantile(.25), q75=lambda s: s.quantile(.75))
        candidates = [e for e in h.ordered_experience(stats.index) if e != "Not specified"]
        levels = [e for e in candidates if stats.loc[e, "postings"] >= 30]
        if len(levels) < len(candidates):
            st.caption(f"{len(candidates) - len(levels)} experience level(s) are hidden because they have fewer than 30 salary records.")
        if not levels:
            st.info("No experience level has enough salary records under the current filters.")
        else:
            fig = px.box(sal[sal["experience"].isin(levels)], x="experience", y="salary_usd", points=False,
                         category_orders={"experience": levels}, color_discrete_sequence=[h.BLUE],
                         title="Annual salary by experience level (USD)", labels={"experience": "", "salary_usd": "Annual salary (USD)"})
            h.show(h.style(fig, height=470))
            table = stats.loc[levels].round(0).astype(int).reset_index().rename(columns={"experience": "Experience level"})
            st.dataframe(table, hide_index=True)
            st.caption("Statistical test on the full dataset: salary differs strongly across experience levels "
                       "(Kruskal-Wallis effect size 0.31, large; Spearman correlation 0.55).")

    with tabs[2]:
        minimum = st.slider("Minimum salary records per job family", 10, 1000, 100, step=10, key="salary_min_family",
                            help="Families with fewer salary records than this are hidden, because a median based on very few postings is unreliable.")
        stats = sal[sal["job_family"] != "Other"].groupby("job_family")["salary_usd"].agg(postings="count", median="median")
        total_groups = len(stats)
        stats = stats[stats["postings"] >= minimum]
        st.caption(f"Showing {len(stats)} of {total_groups} job families with at least {minimum} salary records.")
        if stats.empty:
            st.info("No job family has enough salary records under the current filters.")
        else:
            labelled = stats["median"].copy()
            labelled.index = [f"{i} (n={int(stats.loc[i, 'postings']):,})" for i in stats.index]
            h.show(h.hbar(labelled.round(0), "Median annual salary by job family (USD)", xlabel="Median salary (USD)",
                          color=h.GREEN, fmt="$%{text:,.0f}"))
            all_fam = df.assign(has_salary=df["salary_usd"].notna()).groupby("job_family")["has_salary"].mean() * 100
            st.markdown("**Share of postings that report a USD salary**")
            st.dataframe(all_fam.round(1).sort_values(ascending=False).rename("% with salary").reset_index()
                         .rename(columns={"job_family": "Job family"}), hide_index=True)
            st.caption("Coverage differs by family, so comparisons rest on different shares of postings. "
                       "Statistical test on the full dataset: salary differs strongly across job families (effect size 0.24, large).")

    with tabs[3]:
        minimum = st.slider("Minimum salary records per group", 10, 1000, 100, step=10, key="salary_min_state",
                            help="Employment types and states with fewer salary records than this are hidden.")
        left, right = st.columns(2)
        with left:
            wt = sal.groupby("work_type")["salary_usd"].agg(postings="count", median="median")
            wt_total = len(wt)
            wt = wt[wt["postings"] >= minimum]
            st.caption(f"Showing {len(wt)} of {wt_total} employment types.")
            if wt.empty:
                st.info("No work type has enough salary records.")
            else:
                lab = wt["median"].copy()
                lab.index = [f"{i} (n={int(wt.loc[i, 'postings']):,})" for i in wt.index]
                h.show(h.hbar(lab.round(0), "Median salary by employment type (USD)", xlabel="Median salary (USD)",
                              color=h.PURPLE, fmt="$%{text:,.0f}"))
        with right:
            st_ = sal.dropna(subset=["state"]).groupby("state")["salary_usd"].agg(postings="count", median="median")
            st_total = len(st_)
            st_ = st_[st_["postings"] >= minimum].sort_values("median", ascending=False)
            st.caption(f"{len(st_)} of {st_total} states have at least {minimum} salary records; the chart shows the 15 with the highest median.")
            st_ = st_.head(15)
            if st_.empty:
                st.info("No state has enough salary records.")
            else:
                lab = st_["median"].copy()
                lab.index = [f"{i} (n={int(st_.loc[i, 'postings']):,})" for i in st_.index]
                h.show(h.hbar(lab.round(0), "Median salary by state, top 15 (USD)", xlabel="Median salary (USD)",
                              color=h.BLUE, fmt="$%{text:,.0f}"))
        st.caption("State differences also reflect the mix of occupations posted in each state, not just local pay levels.")

    with tabs[4]:
        gap = h.read_table("skill_salary_gap")
        if gap is None:
            st.info("The skill salary table was not found. Run notebook 02 to create reports/tables/skill_salary_gap.csv.")
        else:
            gap = gap.sort_values("median_gap")
            fig = px.bar(gap, x="median_gap", y="skill", orientation="h", color="type",
                         color_discrete_map={"technical": h.BLUE, "soft": h.ORANGE},
                         title="Median salary gap: postings mentioning a skill vs not (USD)",
                         labels={"median_gap": "Median salary with skill minus without", "skill": "", "type": ""})
            h.show(h.style(fig, height=max(420, 22 * len(gap) + 140)))
            st.warning("These gaps are associations. Skills such as NLP or Kubernetes appear mostly in well-paid job families "
                       "and senior roles, so the gap is not what the skill alone is worth. This chart uses the full dataset "
                       "and does not follow the sidebar filters.")
