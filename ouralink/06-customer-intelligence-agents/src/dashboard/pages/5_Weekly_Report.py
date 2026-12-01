import streamlit as st
from src.dashboard.api_client import api_get, api_post

st.set_page_config(page_title="Reports — Ouralink PIP", page_icon="📋", layout="wide")
st.title("Reports")

report_type = st.radio("Report type", ["weekly", "monthly"], horizontal=True)

col1, col2 = st.columns([1, 4])
with col1:
    if st.button(f"Generate new {report_type} report"):
        with st.spinner("Running the analytics + reporting graph..."):
            resp = api_post("/reports/generate", params={"report_type": report_type})
        if resp.status_code == 200:
            st.session_state["report_content"] = resp.json()["content_md"]
            st.success("Report generated.")
        else:
            st.error(f"Report generation failed: {resp.status_code} {resp.text}")

if "report_content" not in st.session_state:
    resp = api_get(f"/reports/{report_type}/latest")
    if resp.status_code == 200:
        st.session_state["report_content"] = resp.json()["content_md"]

content = st.session_state.get("report_content")
if content:
    st.markdown(content)
    dl1, dl2 = st.columns(2)
    with dl1:
        html_resp = api_get(f"/reports/{report_type}/latest", params={"format": "html"})
        if html_resp.status_code == 200:
            st.download_button(
                "Download HTML", html_resp.text, file_name=f"{report_type}_report.html"
            )
    with dl2:
        pdf_resp = api_get(f"/reports/{report_type}/latest", params={"format": "pdf"})
        if pdf_resp.status_code == 200:
            st.download_button(
                "Download PDF", pdf_resp.content, file_name=f"{report_type}_report.pdf"
            )
else:
    st.info(f"No {report_type} report yet — click 'Generate new {report_type} report' above.")
