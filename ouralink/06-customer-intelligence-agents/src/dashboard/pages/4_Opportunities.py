import pandas as pd
import streamlit as st
from src.dashboard.api_client import api_get, api_post

st.set_page_config(page_title="Opportunities — Ouralink PIP", page_icon="🎯", layout="wide")
st.title("Opportunity Backlog")

col1, col2 = st.columns([3, 1])
with col2:
    window_days = st.number_input("Rescore window (days)", min_value=7, max_value=180, value=30)
    if st.button("Rescore opportunities", use_container_width=True):
        with st.spinner("Clustering evidence and scoring opportunities..."):
            resp = api_post("/opportunities/rescore", params={"window_days": window_days})
        if resp.status_code == 200:
            st.success(f"Scored {resp.json()['opportunities_scored']} opportunities.")
        else:
            st.error(f"Rescore failed: {resp.status_code} {resp.text}")

resp = api_get("/opportunities", params={"limit": 50})
if resp.status_code != 200:
    st.error(f"Failed to load opportunities: {resp.status_code} {resp.text}")
else:
    opportunities = resp.json()
    if not opportunities:
        st.info(
            "No opportunities scored yet — click 'Rescore opportunities' after ingesting some feedback."
        )
    else:
        for opp in opportunities:
            with st.container(border=True):
                st.subheader(f"{opp['title']} — {opp['total_score']:.1f}")
                st.write(opp["summary"])
                scores_df = pd.DataFrame([opp["scores"]]).T.reset_index()
                scores_df.columns = ["Dimension", "Score (0-10)"]
                st.dataframe(scores_df, hide_index=True, use_container_width=True)
                st.caption(
                    f"Evidence: {len(opp['evidence_item_ids'])} item(s) · confidence {opp['confidence']:.2f}"
                )
