"""Page 3: geography (states, cities) and posting dates."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import helpers as h


def render(df, df_all, meta):
    st.header("Geography and time")
    st.info("99.99% of postings with an identifiable country are in the United States, so a country comparison "
            "would not be informative. Geography is shown at state and city level instead.")
    tabs = st.tabs(["States and cities", "Posting dates"])

    with tabs[0]:
        top_n = st.slider("How many to show", 5, 30, 15, key="geo_top_n")
        left, right = st.columns(2)
        with left:
            states = df["state"].dropna().value_counts().head(top_n)
            h.show(h.hbar(states, f"Top {top_n} states", color=h.GREEN))
        with right:
            cities = df["city"].dropna().value_counts().head(top_n)
            h.show(h.hbar(cities, f"Top {top_n} cities", color=h.BLUE))
        parsed = df["state"].notna().mean()
        st.caption(f"{parsed:.1%} of the selected postings have a parseable 'City, ST' location and are included here. "
                   "Counts show where LinkedIn lists postings, not openings per resident.")

    with tabs[1]:
        days = pd.date_range(meta["date_min"], meta["date_max"], freq="D")
        daily = df.groupby("listed_date").size().reindex(days, fill_value=0)
        fig = go.Figure(go.Scatter(x=daily.index, y=daily.to_numpy(), mode="lines+markers",
                                   fill="tozeroy", line=dict(color=h.BLUE, width=2.5)))
        fig.update_layout(title="Postings per listing date", xaxis_title="", yaxis_title="Number of postings")
        h.show(h.style(fig, height=430))
        total = len(df)
        if total:
            top2 = daily.nlargest(2)
            st.caption(f"The two busiest days hold {top2.sum() / total:.1%} of the selected postings and "
                       f"{int((daily == 0).sum())} days have none. These dates reflect when listings were collected or "
                       "refreshed, not a steady flow of hiring, so no trend can be read from them.")
