import pandas as pd
import streamlit as st
from src.dashboard.api_client import api_get

st.set_page_config(page_title="Feature Requests — Ouralink PIP", page_icon="💡")
st.title("Feature Requests")

window_days = st.selectbox("Window", [7, 14, 30, 90], index=0)

resp = api_get("/trends", params={"window_days": window_days, "category": "feature_request"})
if resp.status_code != 200:
    st.error(f"Failed to load trends: {resp.status_code} {resp.text}")
else:
    rows = resp.json()
    if not rows:
        st.info("No feature requests detected yet for this window.")
    else:
        df = pd.DataFrame(rows)[
            ["label", "current_count", "previous_count", "delta_pct", "direction"]
        ]
        df.columns = ["Feature Request", "This Period", "Prior Period", "Δ%", "Direction"]
        st.dataframe(df, use_container_width=True, hide_index=True)
