"""Streamlit frontend for the Gemini + Tavily research assistant."""

import streamlit as st

from agent import run_research

st.set_page_config(page_title="Research assistant", page_icon="✳️", layout="centered")
st.title("Research assistant", icon=":material/travel_explore:")
st.caption("Ask a question. Tavily finds current sources, and Gemini writes a grounded answer.")


def render_sources(sources):
    with st.expander(f"Sources ({len(sources)})"):
        for idx, source in enumerate(sources, start=1):
            title = source.get("title") or source.get("url") or f"Source {idx}"
            url = source.get("url")
            snippet = source.get("content") or source.get("snippet") or ""
            if url:
                st.link_button(f"{idx}. {title}", url, width="stretch")
            if snippet:
                st.caption(snippet)


with st.sidebar:
    st.subheader("About this agent", divider=True)
    st.write("One research flow: web search with Tavily, then a sourced response from Gemini.")
    st.caption("Keys are read from research/.env or the process environment.")
    if st.button("Clear conversation", width="stretch"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("sources"):
            render_sources(message["sources"])

if question := st.chat_input("Ask a question to research..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.status("Searching the web and preparing an answer…", expanded=True) as status:
            try:
                result = run_research(question, verbose=True)
                status.update(label=f"Done · {result['model']}", state="complete", expanded=False)
            except Exception as exc:
                status.update(label="Could not complete the research", state="error", expanded=True)
                st.error(str(exc))
                result = None
        if result:
            st.markdown(result["answer"])
            render_sources(result["sources"])
            st.session_state.messages.append(
                {"role": "assistant", "content": result["answer"], "sources": result["sources"]}
            )
