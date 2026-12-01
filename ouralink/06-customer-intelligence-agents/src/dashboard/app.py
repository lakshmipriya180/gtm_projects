import streamlit as st

from src.dashboard.api_client import api_get

st.set_page_config(
    page_title="Ouralink Parent Intelligence Platform", page_icon="🧭", layout="wide"
)

st.title("Ouralink Parent Intelligence Platform")
st.caption("Internal product/customer intelligence — private, not for external distribution.")

try:
    health = api_get("/health")
    if health.status_code == 200:
        st.success("Connected to the API.")
    else:
        st.warning(f"API reachable but returned {health.status_code}.")
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not reach the API at the configured API_BASE_URL: {exc}")

st.markdown("""
Use the sidebar to navigate:

- **Search** — semantic search over all ingested feedback
- **Pain Points** / **Feature Requests** — trending signals, current vs. prior period
- **Opportunities** — the scored, ranked backlog
- **Weekly Report** — the latest generated report, or generate a new one
- **Chat** — ask the Research Copilot a question, grounded in retrieved evidence

MVP data sources: Reddit, CSV upload, manual transcript/paste import. See `docs/roadmap.md`
for what's planned next.
""")
