import streamlit as st
from src.dashboard.api_client import api_post

st.set_page_config(page_title="Research Chat — Ouralink PIP", page_icon="💬")
st.title("Research Copilot")
st.caption("Ask a question — answers are grounded only in retrieved customer feedback.")

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

for msg in st.session_state["chat_history"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

question = st.chat_input("e.g. What are parents saying about bedtime routines?")
if question:
    st.session_state["chat_history"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving evidence and synthesizing an answer..."):
            resp = api_post("/chat", json={"question": question, "top_k": 8})
        if resp.status_code == 200:
            data = resp.json()
            st.write(data["answer"])
            if data["citations"]:
                with st.expander(f"{len(data['citations'])} source citation(s)"):
                    for i, c in enumerate(data["citations"], start=1):
                        st.markdown(
                            f"**[{i}]** ({c['source_type']}, score {c['score']:.3f}) — {c['snippet']}"
                        )
            st.session_state["chat_history"].append(
                {"role": "assistant", "content": data["answer"]}
            )
        else:
            st.error(f"Chat failed: {resp.status_code} {resp.text}")
