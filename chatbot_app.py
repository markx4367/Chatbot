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
# Custom CSS — forced colors so it looks the same in light AND dark
# Streamlit themes (fixes the "faded / low-contrast" look)
# ------------------------------------------------------------------
st.markdown("""
<style>
    /* ---- App background ---- */
    .stApp {
        background: linear-gradient(180deg, #f5f7fb 0%, #eef1f8 100%);
    }

    /* ---- Header ---- */
    .main-header {
        text-align: center;
        padding: 1.4rem 0 0.6rem 0;
    }
    .main-header h1 {
        font-size: 2.3rem;
        margin-bottom: 0.2rem;
        color: #1f2937 !important;
        font-weight: 800;
    }
    .main-header p {
        color: #4b5563 !important;
        font-size: 1rem;
        margin-top: 0;
    }

    /* ---- Quick options label ---- */
    .quick-label {
        color: #374151 !important;
        font-weight: 600;
        font-size: 0.95rem;
        margin-bottom: 0.4rem;
    }

    /* ---- Chat message container ---- */
    .stChatMessage {
        border-radius: 16px;
        padding: 0.6rem 0.8rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        border: 1px solid #e5e7eb;
    }

    /* Assistant bubble background */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) {
        background-color: #ffffff !important;
    }

    /* Assistant bubble TEXT — target the actual markdown/paragraph nodes directly.
       This is the critical fix: Streamlit's own theme CSS applies color to
       [data-testid="stMarkdownContainer"] p with higher specificity than a
       generic wildcard "*" selector, so we must match it exactly. */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"],
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] p,
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) [data-testid="stMarkdownContainer"] * {
        color: #111827 !important;
    }

    /* User bubble background */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background-color: #6366f1 !important;
        border: 1px solid #6366f1;
    }

    /* User bubble TEXT — same fix, white text on the purple bubble */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"],
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] p,
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) [data-testid="stMarkdownContainer"] * {
        color: #ffffff !important;
    }

    div[data-testid="stChatMessageContent"] {
        font-size: 1rem;
        line-height: 1.5;
    }

    /* ---- Timestamp caption ----
       Fixed: caption text also needs an explicit color, not just opacity,
       otherwise it inherits invisible-on-white or invisible-on-purple text. */
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) [data-testid="stCaptionContainer"],
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarAssistant"]) [data-testid="stCaptionContainer"] * {
        color: #6b7280 !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) [data-testid="stCaptionContainer"],
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) [data-testid="stCaptionContainer"] * {
        color: #e0e7ff !important;
        opacity: 1 !important;
    }

    /* ---- Quick-reply buttons ---- */
    .stButton>button {
        border-radius: 20px;
        border: 1px solid #d1d5db;
        background-color: #ffffff;
        color: #111827 !important;
        padding: 0.35rem 0.9rem;
        font-size: 0.88rem;
        font-weight: 500;
        transition: all 0.15s ease;
    }
    .stButton>button:hover {
        border-color: #6366f1;
        color: #6366f1 !important;
        background-color: #eef2ff;
    }
    .stButton>button p {
        color: inherit !important;
    }

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e5e7eb;
    }
    section[data-testid="stSidebar"] * {
        color: #1f2937 !important;
    }

    /* ---- Chat input box ---- */
    .stChatInputContainer, [data-testid="stChatInput"] {
        border-radius: 14px !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #111827 !important;
    }

    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}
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
st.markdown('<div class="quick-label">Quick options:</div>', unsafe_allow_html=True)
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
