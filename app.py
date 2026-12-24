"""Student-facing chat interface.  Run:  streamlit run app.py"""
import requests
import streamlit as st
from bot import CounsellingBot

st.set_page_config(page_title="Student Support Chatbot", page_icon="🎓")
st.title("🎓 Student Support Chatbot")
st.caption("Preliminary information only. Not a counsellor and not a diagnosis. "
           "In danger? Call 1990, or 1926 for mental health support. Do not type names or ID numbers.")


@st.cache_resource
def get_bot():
    return CounsellingBot()


try:
    bot = get_bot()
except requests.RequestException:
    st.error("Cannot reach Ollama. Start Ollama and pull the two models, then refresh.")
    st.stop()

use_onto = st.sidebar.toggle("Use ontology", value=True)
details = st.sidebar.toggle("Show how the answer was made", value=True)
if st.sidebar.button("Clear chat"):
    st.session_state.clear()
st.session_state.setdefault("chat", [])
st.session_state.setdefault("pending", "")


def show(r):
    st.markdown(r["answer"])
    if r["referrals"]:
        st.info("**Who can help**\n\n" + "\n\n".join(
            f"**{x['title']}**: {x['contact']}. {x['description']} ({x['eligibility']})"
            for x in r["referrals"]))
    if r["sources"]:
        with st.expander("Sources used"):
            for i, s in enumerate(r["sources"], 1):
                st.markdown(f"**[{i}] {s['title']}** · {s['type']} · similarity {s['similarity']} · "
                            f"score {s['score']}  \n{s['source']}")
                st.caption(s["text"])
    if details:
        with st.expander("How this answer was made"):
            st.write({"mode": r["mode"], "ontology concepts": r["concerns"],
                      "expanded query": r["expanded"], "best similarity": r["best_similarity"]})
            st.code("\n".join(r["facts"]) or "no ontology facts")
            if r["prompt"]:
                st.text_area("Prompt sent to the model", r["prompt"], height=200,
                             key=f"p{id(r)}")


for role, item in st.session_state.chat:
    with st.chat_message(role):
        st.markdown(item) if role == "user" else show(item)

if q := st.chat_input("Ask about study, exams, university life or support services"):
    st.session_state.chat.append(("user", q))
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"), st.spinner("Thinking..."):
        try:
            r = bot.ask(q, use_onto, st.session_state.pending)
        except requests.RequestException as e:
            st.error(f"Ollama error: {e}")
            st.stop()
        st.session_state.pending = q if r["mode"] == "clarify" else ""
        st.session_state.chat.append(("assistant", r))
        show(r)
