import streamlit as st
import random
import time
from datetime import datetime

# ------------------------------------------------------------------
# Page setup
# ------------------------------------------------------------------
st.set_page_config(
    page_title="ChatBuddy",
    page_icon="🤖",
    layout="centered",
)

# ------------------------------------------------------------------
# Custom CSS for a nicer, more interactive look
# ------------------------------------------------------------------
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #f7f9fc 0%, #eef2f9 100%);
    }
    .main-header {
        text-align: center;
        padding: 1.2rem 0 0.5rem 0;
    }
    .main-header h1 {
        font-size: 2.1rem;
        margin-bottom: 0.1rem;
    }
    .main-header p {
        color: #6b7280;
        font-size: 0.95rem;
        margin-top: 0;
    }
    .stChatMessage {
        border-radius: 14px;
        padding: 0.3rem 0.2rem;
    }
    div[data-testid="stChatMessageContent"] {
        font-size: 1rem;
    }
    .stButton>button {
        border-radius: 20px;
        border: 1px solid #d1d5db;
        background-color: white;
        padding: 0.25rem 0.9rem;
        font-size: 0.85rem;
    }
    .stButton>button:hover {
        border-color: #6366f1;
        color: #6366f1;
    }
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🤖 ChatBuddy</h1>
    <p>Aapka simple rule-based dost — no API key needed</p>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# Rule-based reply logic
# ------------------------------------------------------------------
RULES = [
    (["hi", "hello", "hey", "namaste"], [
        "Namaste! Aap kaise hain? 😊",
        "Hello! Kya haal hai?",
        "Hey! Main aapki kaise madad kar sakta hoon?",
    ]),
    (["kaise ho", "how are you"], [
        "Main bilkul theek hoon, aap batayein!",
        "Sab badhiya! Aap sunayein.",
    ]),
    (["naam", "name"], [
        "Main ChatBuddy hoon — ek simple chatbot, bina API key ke bana hua!",
    ]),
    (["joke", "chutkula", "hasao"], [
        "Teacher: Tumne homework kyun nahi kiya?\nStudent: Ma'am, mera dimaag 404 error de raha tha! 😄",
        "Programmer apni wife se: I love you infinitely!\nWife: Kitna?\nProgrammer: while(true) { i_love_you++; } 😂",
    ]),
    (["time", "samay"], [
        f"Abhi ka time hai: {datetime.now().strftime('%I:%M %p')}",
    ]),
    (["date", "tareekh"], [
        f"Aaj ki date hai: {datetime.now().strftime('%d %B %Y')}",
    ]),
    (["bye", "alvida", "goodbye"], [
        "Alvida! Phir milte hain 👋",
        "Bye bye! Take care.",
    ]),
    (["thanks", "thank you", "shukriya", "dhanyawad"], [
        "Koi baat nahi! Khushi hui madad karke 😊",
    ]),
    (["help", "madad"], [
        "Aap mujhse 'joke', 'time', 'date' jaisi cheezein pooch sakte hain, ya bas casually baat kar sakte hain!",
    ]),
]

FALLBACKS = [
    "Interesting! Aur bataiye. 🤔",
    "Hmm, samajh gaya. Kuch aur?",
    "Achha, ye toh maine pehle nahi socha tha!",
    "Mujhe iske baare mein zyada nahi pata, lekin aap bataiye.",
]

def get_bot_reply(user_text: str) -> str:
    text = user_text.lower().strip()
    for keywords, replies in RULES:
        if any(keyword in text for keyword in keywords):
            return random.choice(replies)
    return random.choice(FALLBACKS)

# ------------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Settings")

    typing_effect = st.toggle("Typing animation", value=True)
    show_timestamps = st.toggle("Show timestamps", value=True)

    st.divider()
    msg_count = len(st.session_state.get("messages", []))
    st.metric("Total messages", msg_count)

    st.divider()
    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Ye chatbot simple keyword rules par chalta hai — koi API key ya internet ki zaroorat nahi.")

# ------------------------------------------------------------------
# Chat history state
# ------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! Main ChatBuddy hoon 🤖 Kuch bhi poochiye — ya neeche diye quick options try karein!", "time": datetime.now().strftime("%I:%M %p")}
    ]

# ------------------------------------------------------------------
# Quick reply buttons
# ------------------------------------------------------------------
st.markdown("**Quick options:**")
cols = st.columns(4)
quick_options = ["👋 Hi", "😂 Joke sunao", "⏰ Time batao", "❓ Help"]
quick_clicked = None
for col, option in zip(cols, quick_options):
    if col.button(option, use_container_width=True):
        quick_clicked = option.split(" ", 1)[1]

# ------------------------------------------------------------------
# Render chat history
# ------------------------------------------------------------------
for msg in st.session_state.messages:
    avatar = "🤖" if msg["role"] == "assistant" else "🧑"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])
        if show_timestamps and "time" in msg:
            st.caption(msg["time"])

# ------------------------------------------------------------------
# Handle input (typed or quick-reply)
# ------------------------------------------------------------------
user_input = st.chat_input("Apna message type karein...")
final_input = user_input or quick_clicked

if final_input:
    now = datetime.now().strftime("%I:%M %p")
    st.session_state.messages.append({"role": "user", "content": final_input, "time": now})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(final_input)
        if show_timestamps:
            st.caption(now)

    reply = get_bot_reply(final_input)

    with st.chat_message("assistant", avatar="🤖"):
        if typing_effect:
            placeholder = st.empty()
            shown = ""
            for ch in reply:
                shown += ch
                placeholder.markdown(shown + "▌")
                time.sleep(0.012)
            placeholder.markdown(shown)
        else:
            st.markdown(reply)
        now2 = datetime.now().strftime("%I:%M %p")
        if show_timestamps:
            st.caption(now2)

    st.session_state.messages.append({"role": "assistant", "content": reply, "time": now2})
    st.rerun()
