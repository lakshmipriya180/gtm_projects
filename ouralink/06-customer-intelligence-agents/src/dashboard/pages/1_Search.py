import streamlit as st
from src.dashboard.api_client import api_get

st.set_page_config(page_title="Search — Ouralink PIP", page_icon="🔍")
st.title("Search")

query = st.text_input("Semantic search across all ingested feedback")
top_k = st.slider("Results", min_value=3, max_value=25, value=8)

if query:
    resp = api_get("/search", params={"q": query, "top_k": top_k})
    if resp.status_code != 200:
        st.error(f"Search failed: {resp.status_code} {resp.text}")
    else:
        results = resp.json()
        if not results:
            st.info("No results.")
        for r in results:
            with st.container(border=True):
                st.markdown(f"**{r['source_type']}** — score {r['score']:.3f}")
                st.write(r["snippet"])
