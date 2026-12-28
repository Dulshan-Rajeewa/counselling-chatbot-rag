"""Student-facing chat interface.  Run:  streamlit run app.py"""
import requests
import streamlit as st
from bot import CounsellingBot

st.set_page_config(page_title="Student Support", page_icon="🌿", layout="centered")
st.markdown(
    """
    <style>
    .stApp {
        background: transparent;
        color: var(--text-color);
    }
    [data-testid="stAppViewContainer"] {
        background-color: var(--background-color);
        background-image:
            radial-gradient(ellipse at 8% 8%, rgba(69, 208, 164, 0.20), transparent 34%),
            radial-gradient(ellipse at 92% 14%, rgba(133, 112, 245, 0.18), transparent 32%),
            radial-gradient(ellipse at 55% 92%, rgba(72, 157, 225, 0.14), transparent 38%);
        background-attachment: fixed;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 980px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }
    [data-testid="stSidebar"] {
        background: color-mix(in srgb, var(--secondary-background-color) 78%, transparent);
        border-right: 1px solid color-mix(in srgb, var(--text-color) 12%, transparent);
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
    }
    [data-testid="stSidebar"] > div:first-child {
        background: transparent;
    }
    [data-testid="stChatMessage"] {
        border: 1px solid color-mix(in srgb, var(--text-color) 12%, transparent);
        border-radius: 20px;
        padding: 1rem 1.2rem;
        background: color-mix(in srgb, var(--secondary-background-color) 76%, transparent);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        box-shadow: 0 12px 32px rgba(27, 39, 57, 0.07);
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: color-mix(in srgb, var(--primary-color) 13%, var(--secondary-background-color));
    }
    [data-testid="stChatInput"] {
        border: 1px solid color-mix(in srgb, var(--text-color) 18%, transparent);
        border-radius: 20px;
        background: color-mix(in srgb, var(--secondary-background-color) 82%, transparent);
        box-shadow: 0 14px 34px rgba(27, 39, 57, 0.10);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary-color) 18%, transparent);
    }
    .welcome-card {
        border: 1px solid color-mix(in srgb, var(--text-color) 12%, transparent);
        border-radius: 26px;
        padding: 1.8rem 2rem;
        margin: 1.25rem 0 1.5rem;
        position: relative;
        overflow: hidden;
        isolation: isolate;
        background: color-mix(in srgb, var(--secondary-background-color) 72%, transparent);
        box-shadow:
            0 24px 65px rgba(27, 39, 57, 0.10),
            inset 0 1px 0 rgba(255, 255, 255, 0.24);
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
    }
    .welcome-card::after {
        content: "";
        position: absolute;
        z-index: -1;
        width: 19rem;
        height: 19rem;
        top: -11rem;
        right: -3rem;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(106, 218, 180, 0.30), transparent 68%);
        filter: blur(10px);
        pointer-events: none;
    }
    .welcome-card .eyebrow {
        color: var(--primary-color);
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.13em;
        margin: 0 0 0.8rem;
        text-transform: uppercase;
    }
    .welcome-card h2 {
        color: var(--text-color);
        font-size: 1.8rem;
        letter-spacing: -0.035em;
        margin: 0 0 0.65rem;
    }
    .welcome-card p {
        color: var(--text-color);
        font-size: 1rem;
        line-height: 1.65;
        margin: 0;
    }
    .topic-label {
        opacity: 0.78;
        font-size: 0.9rem;
        line-height: 1.7;
        margin-top: 0.9rem !important;
    }
    [data-testid="stAlert"],
    [data-testid="stExpander"] {
        border-radius: 18px;
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
    }
    [data-testid="stExpander"] {
        border-color: color-mix(in srgb, var(--text-color) 13%, transparent);
        background: color-mix(in srgb, var(--secondary-background-color) 72%, transparent);
    }
    [data-testid="stSidebar"] button {
        border-radius: 14px;
    }
    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1.25rem 1rem 2rem;
        }
        .welcome-card {
            border-radius: 22px;
            padding: 1.35rem;
        }
        .welcome-card h2 {
            font-size: 1.5rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="welcome-card">
        <p class="eyebrow">Student wellbeing · AI support</p>
        <h2>A little support for the student journey 🌿</h2>
        <p>
            Uni life can feel like a lot sometimes. Use this space to explore
            study pressure, exams, money worries, settling in, or where to find
            support. You can start wherever you are.
        </p>
        <p class="topic-label">
            Try asking about: exam stress · balancing study and life · feeling
            overwhelmed · finding campus support
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.info(
    "This tool offers general information, not counselling or a diagnosis. "
    "Please don’t share names or student ID numbers. If you’re in immediate "
    "danger, call **1990**; for mental health support, call **1926**."
)


@st.cache_resource
def get_bot():
    return CounsellingBot()


try:
    bot = get_bot()
except requests.RequestException:
    st.error("Cannot reach Ollama. Start Ollama and pull the two models, then refresh.")
    st.stop()

st.sidebar.markdown("### Your chat")
use_onto = st.sidebar.toggle("Use knowledge map", value=True, key="use_ontology")
details = st.sidebar.toggle("Show answer details", value=True, key="show_answer_details")
if use_onto:
    st.sidebar.caption(
        "On — uses mapped concerns and linked guidance for new messages. "
        "Previous replies stay as they were; safety checks remain on."
    )
else:
    st.sidebar.caption(
        "Off — uses general document retrieval for new messages. "
        "Previous replies stay as they were; safety checks remain on."
    )
if st.sidebar.button("Clear chat"):
    st.session_state["chat"] = []
    st.session_state["pending"] = ""
st.session_state.setdefault("chat", [])
st.session_state.setdefault("pending", "")


def show(r):
    if "knowledge_map_enabled" in r:
        state = "on" if r["knowledge_map_enabled"] else "off"
        st.caption(f"Knowledge map {state} for this reply")
    st.markdown(r["answer"])
    if r["referrals"]:
        st.info("**Who can help**\n\n" + "\n\n".join(
            f"**{x['title']}**: {x['contact']}. {x['description']} ({x['eligibility']})"
            for x in r["referrals"]))
    if r["sources"] or r["facts"]:
        with st.expander("Sources used"):
            for i, s in enumerate(r["sources"], 1):
                st.markdown(f"**[{i}] {s['title']}** · {s['type']} · similarity {s['similarity']} · "
                            f"score {s['score']}  \n{s['source']}")
                st.caption(s["text"])
            if r["facts"]:
                reference = len(r["sources"]) + 1
                st.markdown(
                    f"**[{reference}] Counselling ontology** · `ontology/counselling.ttl`"
                )
                st.caption("; ".join(r["facts"]))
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
        if role == "user":
            st.markdown(item)
        else:
            show(item)

if not st.session_state.chat:
    st.caption("No need to phrase it perfectly. A few words about what’s on your mind is enough.")

if q := st.chat_input("What would you like support with today?"):
    st.session_state.chat.append(("user", q))
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"), st.spinner("Thinking..."):
        try:
            r = bot.ask(q, use_onto, st.session_state.pending)
        except requests.RequestException as e:
            st.error(f"Ollama error: {e}")
            st.stop()
        r["knowledge_map_enabled"] = use_onto
        st.session_state.pending = q if r["mode"] == "clarify" else ""
        st.session_state.chat.append(("assistant", r))
        show(r)
