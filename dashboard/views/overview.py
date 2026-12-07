"""Page 1: overview with key numbers and key findings."""
import streamlit as st

import helpers as h


def render(df, df_all, meta):
    st.header("Overview")
    st.caption(f"LinkedIn job postings listed {meta['date_min']} to {meta['date_max']}. "
               "Numbers on this page follow the filters in the sidebar.")

    n = len(df)
    sal = df["salary_usd"].dropna()
    known = df.loc[df["company_name"] != "Unknown", "company_name"]
    cols = st.columns(5)
    cols[0].metric("Job postings", f"{n:,}")
    cols[1].metric("Distinct titles", f"{df['title'].nunique():,}")
    cols[2].metric("Companies", f"{known.nunique():,}")
    cols[3].metric("Marked remote", f"{(df['remote'] == 1).mean():.1%}")
    cols[4].metric("Median salary (USD)", h.money(sal.median()) if len(sal) else "n/a",
                   help=f"{len(sal):,} postings ({len(sal) / n:.1%} of the selection) report a USD salary.")

    left, right = st.columns(2)
    with left:
        fam = df["job_family"].value_counts()
        h.show(h.hbar(fam, "Postings by job family", color=h.TEAL))
    with right:
        exp = df["experience"].value_counts()
        exp = exp.reindex(h.ordered_experience(exp.index))
        h.show(h.hbar(exp, "Postings by experience level", color=h.ORANGE))

    st.divider()
    st.subheader("Key findings (full dataset)")
    st.markdown(
        """
1. **Demand is very spread out.** 68,176 distinct titles and 24,417 companies. The 10 most common titles make up only 2.3% of postings.
2. **Healthcare is the largest occupational group (12.9%)**, followed by Sales & Marketing and Customer Service & Admin.
3. **Soft skills are mentioned far more than technical tools.** Communication appears in 30.8% of postings, while only 39.2% mention any technical skill or tool.
4. **Salary rises clearly with experience and differs a lot by occupation.** The median is $48k for internships and $196k for executives, and $131k in Software & IT versus $42k in Hospitality & Retail.
5. **Remote postings show a higher median salary** ($112.5k vs $78k), but this mostly reflects the kinds of jobs that are marked remote.
6. **No country comparison is possible, and the time dimension is weak.** 99.99% of postings with an identifiable country are in the US, and 52% of postings fall on two days.
        """
    )
    st.warning(
        "**Read before interpreting:** this is a sample of mostly US LinkedIn postings from about two weeks. "
        "It does not describe the job market of Egypt or any other country, shows no long-term trend, and "
        "all relationships are associations, not causes. Only 30.3% of postings report a USD salary."
    )
