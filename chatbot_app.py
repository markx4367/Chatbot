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

    /* ---- Custom chat bubbles ----
       We no longer rely on Streamlit's internal st.chat_message DOM/testids
       (those change across versions and silently break color overrides).
       Instead we render our own bubble HTML below, so colors are 100%
       guaranteed regardless of Streamlit version or light/dark theme. */
    .chat-row {
        display: flex;
        align-items: flex-start;
        gap: 0.5rem;
        margin-bottom: 0.6rem;
    }
    .chat-row.user { flex-direction: row-reverse; }

    .chat-avatar {
        width: 34px;
        height: 34px;
        min-width: 34px;
        border-radius: 50%;
        background-color: #111827;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
    }

    .chat-bubble {
        border-radius: 16px;
        padding: 0.6rem 0.9rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        max-width: 78%;
    }
    .chat-bubble.assistant {
        background-color: #ffffff !important;
        border: 1px solid #e5e7eb;
    }
    .chat-bubble.assistant .chat-text {
        color: #111827 !important;
    }
    .chat-bubble.assistant .chat-time {
        color: #6b7280 !important;
    }
    .chat-bubble.user {
        background-color: #6366f1 !important;
        border: 1px solid #6366f1;
    }
    .chat-bubble.user .chat-text {
        color: #ffffff !important;
    }
    .chat-bubble.user .chat-time {
        color: #e0e7ff !important;
    }
    .chat-text {
        font-size: 1rem;
        line-height: 1.5;
        white-space: pre-wrap;
        margin: 0;
    }
    .chat-time {
        font-size: 0.75rem;
        opacity: 0.85;
        margin-top: 0.25rem;
        display: block;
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

    /* ---- Chat input box ----
       Fixed: Streamlit's chat input is a separate native widget (built on
       BaseWeb) that keeps using dark-theme background/text even when the
       rest of the page is overridden. So we force the container background,
       border AND the textarea text/placeholder color all explicitly. */
    div[data-testid="stChatInputContainer"],
    div[data-testid="stChatInput"],
    div[data-testid="stChatInput"] > div {
        background-color: #ffffff !important;
        border-radius: 14px !important;
        border: 1px solid #d1d5db !important;
    }
    div[data-testid="stChatInput"] textarea {
        color: #111827 !important;
        background-color: transparent !important;
        caret-color: #111827 !important;
    }
    div[data-testid="stChatInput"] textarea::placeholder {
        color: #9ca3af !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatInput"] button {
        background-color: #6366f1 !important;
    }
    div[data-testid="stChatInput"] button svg {
        fill: #ffffff !important;
        color: #ffffff !important;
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
        "Aap mujhse 'joke', 'time', 'date', 'weather', 'motivation', 'study tips' jaisi cheezein pooch sakte hain, ya bas casually baat kar sakte hain!",
    ]),
    (["good morning", "gm", "suprabhat"], [
        "Good Morning! ☀️ Aaj ka din shानdar rahe!",
        "Suprabhat! Naye din ki shubhkaamnayein 🌞",
    ]),
    (["good night", "gn", "shubhratri"], [
        "Good Night! 🌙 Sweet dreams!",
        "Shubhratri! Aaram se so jaiye 😴",
    ]),
    (["kaun ho", "who are you", "tum kaun ho"], [
        "Main ChatBuddy hoon — ek friendly rule-based chatbot, jo bina kisi AI API ke chalta hai!",
    ]),
    (["banaya", "who made you", "creator", "developer"], [
        "Mujhe ek Streamlit developer ne banaya hai — pure Python logic se, koi external AI nahi!",
    ]),
    (["age", "umar", "how old"], [
        "Main ek chatbot hoon, meri koi age nahi hoti 😄 lekin main hamesha fresh rehta hoon!",
    ]),
    (["kaha rehte", "where do you live", "location"], [
        "Main toh cloud mein rehta hoon ☁️ — jahan bhi ye app chale, wahi mera ghar hai!",
    ]),
    (["i love you", "pyaar", "love you"], [
        "Aww, thank you! Main bhi apne users ko pasand karta hoon 💙",
    ]),
    (["sad", "udaas", "dukhi", "upset"], [
        "Arey, kya hua? Udaas mat ho. Kabhi kabhi ek chhota break madad karta hai. Main yahin hoon baat karne ke liye 💙",
    ]),
    (["motivation", "motivate", "himmat", "prerna"], [
        "Yaad rakhiye — har mushkil waqt guzar jaata hai. Aap jitna sochte hain usse zyada strong hain! 💪",
        "Success ek journey hai, destination nahi. Chalte rahiye, ruko mat! 🚀",
    ]),
    (["study tips", "padhai", "exam tips", "kaise padhun"], [
        "Padhai ke liye Pomodoro technique try karein — 25 min padho, 5 min break lo. Aur distractions door rakhein! 📚",
    ]),
    (["exam", "pariksha", "test"], [
        "All the best for your exam! Confidence ke saath jaana, sab acha hoga 🎯",
    ]),
    (["weather", "mausam", "barish"], [
        "Mujhe live weather ka pata nahi chal sakta (mujhe internet access nahi hai), lekin aap Google Weather ya kisi weather app se check kar sakte hain ☁️",
    ]),
    (["python", "coding", "programming", "code sikhao"], [
        "Python seekhna hai? Basics se shuru karein — variables, loops, functions — phir chhote projects banayein. Practice hi key hai! 💻",
    ]),
    (["chatgpt", "gemini", "ai model"], [
        "Main un jaise advanced AI model nahi hoon — main simple keyword-rules par kaam karta hoon, bina kisi API key ke!",
    ]),
    (["song", "gaana", "music"], [
        "Mujhe music suggest karna nahi aata, lekin Spotify ya YouTube Music try karein — bahut acha collection milega 🎵",
    ]),
    (["movie", "film", "dekhne"], [
        "Movie suggestion ke liye IMDb top-rated list check kar sakte hain — kabhi fail nahi hoti! 🎬",
    ]),
    (["khana", "food", "bhookh", "hungry"], [
        "Bhookh lagi hai? Kuch healthy khaiye 🍎 ya apna favorite comfort food try karein!",
    ]),
    (["sleep", "neend", "so raha"], [
        "Achi neend zaroori hai! Kam se kam 7-8 ghante sone ki koshish karein 😴",
    ]),
    (["water", "paani pi"], [
        "Haan, paani peete rahiye! Hydrated rehna health ke liye bahut zaroori hai 💧",
    ]),
    (["birthday", "janamdin"], [
        "Happy Birthday! 🎉🎂 Umeed hai aapka din shानdar rahe!",
    ]),
    (["monday", "somvar"], [
        "Monday blues? Ek coffee lijiye aur naye hafte ki shuruaat karein ☕",
    ]),
    (["weekend", "chhutti"], [
        "Weekend ka poora fayda uthaiye — relax kariye ya kuch naya try kariye! 🎉",
    ]),
    (["compliment", "acha ho", "you are good", "smart ho"], [
        "Thank you so much! Aap bhi bahut acche hain 😊",
    ]),
    (["boring", "bore ho raha"], [
        "Bore ho rahe hain? Ek joke sunte hain? Bas 'joke' type kariye 😄",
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
# Helper: render one custom chat bubble (bypasses st.chat_message
# internals entirely, so colors always apply correctly)
# ------------------------------------------------------------------
def render_bubble(role: str, content: str, time_str: str | None, placeholder=None):
    avatar = "🤖" if role == "assistant" else "🧑"
    time_html = f'<span class="chat-time">{time_str}</span>' if (show_timestamps and time_str) else ""
    html = f"""
    <div class="chat-row {role}">
        <div class="chat-avatar">{avatar}</div>
        <div class="chat-bubble {role}">
            <p class="chat-text">{content}</p>
            {time_html}
        </div>
    </div>
    """
    target = placeholder if placeholder else st
    target.markdown(html, unsafe_allow_html=True)

# ------------------------------------------------------------------
# Render chat history
# ------------------------------------------------------------------
for msg in st.session_state.messages:
    render_bubble(msg["role"], msg["content"], msg.get("time"))

# ------------------------------------------------------------------
# Handle input (typed or quick-reply)
# ------------------------------------------------------------------
user_input = st.chat_input("Apna message type karein...")
final_input = user_input or quick_clicked

if final_input:
    now = datetime.now().strftime("%I:%M %p")
    st.session_state.messages.append({"role": "user", "content": final_input, "time": now})
    render_bubble("user", final_input, now)

    reply = get_bot_reply(final_input)
    now2 = datetime.now().strftime("%I:%M %p")

    if typing_effect:
        placeholder = st.empty()
        shown = ""
        for ch in reply:
            shown += ch
            render_bubble("assistant", shown + "▌", None, placeholder=placeholder)
            time.sleep(0.012)
        render_bubble("assistant", reply, now2, placeholder=placeholder)
    else:
        render_bubble("assistant", reply, now2)

    st.session_state.messages.append({"role": "assistant", "content": reply, "time": now2})
    st.rerun()
