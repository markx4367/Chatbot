import streamlit as st
import streamlit.components.v1 as components

# ------------------------------------------------------------------
# ChatBuddy — single-file version
# The entire chatbot (HTML + CSS + JS) is embedded below as a string
# and rendered inside Streamlit using components.html(). This means
# no separate index.html file is needed — everything runs from this
# one Python file, and the colors/behavior are 100% identical to the
# standalone HTML version since it's the exact same code.
#
# Includes a basic calculator: typing a plain math expression like
# "25 * 4" or "(10 + 5) / 3" is detected and evaluated automatically.
#
# scrolling=False below turns off the outer iframe scrollbar; the
# chat panel itself still scrolls internally (its own .messages div).
# ------------------------------------------------------------------

st.set_page_config(
    page_title="ChatBuddy",
    page_icon="\U0001F916",
    layout="centered",
)

CHATBOT_HTML = r"""<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ChatBuddy — Aapka Rule-Based Dost</title>
<style>
  :root {
    --bg-1: #0f1b1a;
    --bg-2: #16302c;
    --panel: #fdfbf6;
    --panel-edge: #e7e2d4;
    --ink: #16302c;
    --ink-soft: #4a5a56;
    --accent: #ff7a59;
    --accent-ink: #2b120a;
    --bot-bubble: #ffffff;
    --bot-text: #16302c;
    --user-bubble: #16302c;
    --user-text: #f4f1e8;
    --time-on-bot: #7c8b87;
    --time-on-user: #b9c7c3;
    --font-display: 'Fraunces', Georgia, 'Times New Roman', serif;
    --font-body: 'Inter', 'Segoe UI', system-ui, sans-serif;
  }

  * { box-sizing: border-box; }

  html, body {
    margin: 0;
    overflow: hidden;
  }
  body {
    min-height: 100vh;
    background:
      radial-gradient(circle at 15% 0%, #1c3a35 0%, transparent 45%),
      linear-gradient(160deg, var(--bg-1) 0%, var(--bg-2) 100%);
    font-family: var(--font-body);
    color: var(--ink);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 2rem 1rem;
  }

  .app-shell {
    width: 100%;
    max-width: 560px;
  }

  .brand {
    text-align: left;
    margin-bottom: 1.1rem;
    padding: 0 0.3rem;
  }
  .brand .mark {
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
  }
  .brand .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 0 4px rgba(255,122,89,0.18);
  }
  .brand h1 {
    font-family: var(--font-display);
    font-weight: 600;
    font-size: 1.9rem;
    color: #f4f1e8;
    margin: 0;
    letter-spacing: -0.01em;
  }
  .brand p {
    color: #a9bcb7;
    font-size: 0.92rem;
    margin: 0.25rem 0 0 1.6rem;
  }

  .card {
    background: var(--panel);
    border: 1px solid var(--panel-edge);
    border-radius: 22px;
    box-shadow: 0 24px 60px -20px rgba(0,0,0,0.55);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    height: 640px;
  }

  .toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.85rem 1.1rem;
    border-bottom: 1px solid var(--panel-edge);
    background: #fbf8f1;
  }
  .toolbar .status {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.85rem;
    color: var(--ink-soft);
  }
  .toolbar .status .pulse {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #34a870;
    position: relative;
  }
  .toolbar .status .pulse::after {
    content: "";
    position: absolute;
    inset: -4px;
    border-radius: 50%;
    background: #34a870;
    opacity: 0.35;
    animation: ping 1.8s ease-out infinite;
  }
  @keyframes ping {
    0% { transform: scale(0.6); opacity: 0.5; }
    100% { transform: scale(2.1); opacity: 0; }
  }
  .toolbar-actions { display: flex; gap: 0.4rem; }
  .icon-btn {
    border: 1px solid var(--panel-edge);
    background: #fff;
    color: var(--ink-soft);
    border-radius: 10px;
    padding: 0.35rem 0.6rem;
    font-size: 0.78rem;
    cursor: pointer;
    font-family: var(--font-body);
    transition: border-color 0.15s ease, color 0.15s ease;
  }
  .icon-btn:hover { border-color: var(--accent); color: var(--accent-ink); }

  .quick-strip {
    display: flex;
    gap: 0.5rem;
    padding: 0.8rem 1.1rem 0.2rem;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .quick-strip::-webkit-scrollbar { display: none; }
  .chip {
    flex: none;
    border: 1px solid var(--panel-edge);
    background: #fff;
    color: var(--ink);
    border-radius: 999px;
    padding: 0.4rem 0.85rem;
    font-size: 0.82rem;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.15s ease;
  }
  .chip:hover {
    border-color: var(--accent);
    background: #fff3ee;
    color: var(--accent-ink);
  }

  .messages {
    flex: 1;
    overflow-y: auto;
    padding: 1rem 1.1rem;
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
  }
  .messages::-webkit-scrollbar { width: 6px; }
  .messages::-webkit-scrollbar-thumb { background: #d8d2c2; border-radius: 4px; }

  .row {
    display: flex;
    align-items: flex-end;
    gap: 0.5rem;
    max-width: 100%;
  }
  .row.user { flex-direction: row-reverse; margin-left: auto; }
  .row.bot { margin-right: auto; }

  .avatar {
    width: 30px;
    height: 30px;
    min-width: 30px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.95rem;
  }
  .row.bot .avatar { background: #16302c; }
  .row.user .avatar { background: var(--accent); }

  .bubble {
    max-width: 76%;
    padding: 0.55rem 0.85rem;
    border-radius: 16px;
    font-size: 0.95rem;
    line-height: 1.45;
  }
  .row.bot .bubble {
    background: var(--bot-bubble);
    color: var(--bot-text) !important;
    border: 1px solid var(--panel-edge);
    border-bottom-left-radius: 5px;
  }
  .row.user .bubble {
    background: var(--user-bubble);
    color: var(--user-text) !important;
    border-bottom-right-radius: 5px;
  }
  .bubble p {
    margin: 0;
    color: inherit !important;
    white-space: pre-wrap;
  }
  .bubble .stamp {
    display: block;
    margin-top: 0.3rem;
    font-size: 0.68rem;
  }
  .row.bot .bubble .stamp { color: var(--time-on-bot) !important; }
  .row.user .bubble .stamp { color: var(--time-on-user) !important; }

  .typing-dots {
    display: inline-flex;
    gap: 3px;
    padding: 0.2rem 0;
  }
  .typing-dots span {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #9aa7a3;
    animation: bounce 1.1s infinite ease-in-out;
  }
  .typing-dots span:nth-child(2) { animation-delay: 0.15s; }
  .typing-dots span:nth-child(3) { animation-delay: 0.3s; }
  @keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.5; }
    30% { transform: translateY(-4px); opacity: 1; }
  }

  .composer {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.85rem 1.1rem;
    border-top: 1px solid var(--panel-edge);
    background: #fbf8f1;
  }
  .composer input {
    flex: 1;
    border: 1px solid var(--panel-edge);
    background: #ffffff;
    color: var(--ink) !important;
    border-radius: 12px;
    padding: 0.65rem 0.9rem;
    font-size: 0.95rem;
    font-family: var(--font-body);
    outline: none;
  }
  .composer input::placeholder { color: #9aa7a3; }
  .composer input:focus { border-color: var(--accent); }
  .composer button {
    background: var(--accent);
    color: #2b120a;
    border: none;
    border-radius: 12px;
    width: 42px;
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    font-size: 1.05rem;
    transition: transform 0.12s ease;
  }
  .composer button:hover { transform: translateY(-1px); }
  .composer button:active { transform: translateY(0); }

  .footnote {
    text-align: center;
    color: #7f9490;
    font-size: 0.76rem;
    margin-top: 0.7rem;
  }

  @media (max-width: 420px) {
    .card { height: 88vh; border-radius: 16px; }
    .brand h1 { font-size: 1.5rem; }
  }
</style>
</head>
<body>

<div class="app-shell">
  <div class="brand">
    <div class="mark">
      <span class="dot"></span>
      <h1>ChatBuddy</h1>
    </div>
    <p>Bina API key ke, rule-based dost — ab pure HTML/JS mein</p>
  </div>

  <div class="card">
    <div class="toolbar">
      <div class="status"><span class="pulse"></span> Online</div>
      <div class="toolbar-actions">
        <button class="icon-btn" id="toggleTime">Time: On</button>
        <button class="icon-btn" id="clearChat">Clear</button>
      </div>
    </div>

    <div class="quick-strip" id="quickStrip"></div>

    <div class="messages" id="messages"></div>

    <div class="composer">
      <input type="text" id="userInput" placeholder="Apna message type karein..." autocomplete="off">
      <button id="sendBtn" aria-label="Send">➤</button>
    </div>
  </div>

  <div class="footnote">Simple keyword rules par chalta hai — koi server, koi API key nahi.</div>
</div>

<script>
  // ---------------------------------------------------------------
  // Rule set (mirrors the Streamlit version's logic)
  // ---------------------------------------------------------------
  const RULES = [
    [["hi","hello","hey","namaste"], ["Namaste! Aap kaise hain? 😊","Hello! Kya haal hai?","Hey! Main aapki kaise madad kar sakta hoon?"]],
    [["kaise ho","how are you"], ["Main bilkul theek hoon, aap batayein!","Sab badhiya! Aap sunayein."]],
    [["naam","name"], ["Main ChatBuddy hoon — ek simple chatbot, bina API key ke bana hua!"]],
    [["joke","chutkula","hasao"], ["Teacher: Tumne homework kyun nahi kiya?\nStudent: Ma'am, mera dimaag 404 error de raha tha! 😄","Programmer apni wife se: I love you infinitely!\nWife: Kitna?\nProgrammer: while(true) { i_love_you++; } 😂"]],
    [["time","samay"], ["__TIME__"]],
    [["date","tareekh"], ["__DATE__"]],
    [["bye","alvida","goodbye"], ["Alvida! Phir milte hain 👋","Bye bye! Take care."]],
    [["thanks","thank you","shukriya","dhanyawad"], ["Koi baat nahi! Khushi hui madad karke 😊"]],
    [["good morning","gm","suprabhat"], ["Good Morning! ☀️ Aaj ka din shानdar rahe!","Suprabhat! Naye din ki shubhkaamnayein 🌞"]],
    [["good night","gn","shubhratri"], ["Good Night! 🌙 Sweet dreams!","Shubhratri! Aaram se so jaiye 😴"]],
    [["kaun ho","who are you","tum kaun ho"], ["Main ChatBuddy hoon — ek friendly rule-based chatbot, jo bina kisi AI API ke chalta hai!"]],
    [["banaya","who made you","creator","developer"], ["Mujhe ek developer ne banaya hai — pure HTML, CSS aur JavaScript se, koi external AI nahi!"]],
    [["i love you","pyaar","love you"], ["Aww, thank you! Main bhi apne users ko pasand karta hoon 💙"]],
    [["sad","udaas","dukhi","upset"], ["Arey, kya hua? Udaas mat ho. Kabhi kabhi ek chhota break madad karta hai. Main yahin hoon baat karne ke liye 💙"]],
    [["motivation","motivate","himmat","prerna"], ["Yaad rakhiye — har mushkil waqt guzar jaata hai. Aap jitna sochte hain usse zyada strong hain! 💪","Success ek journey hai, destination nahi. Chalte rahiye, ruko mat! 🚀"]],
    [["study tips","padhai","exam tips","kaise padhun"], ["Padhai ke liye Pomodoro technique try karein — 25 min padho, 5 min break lo. Aur distractions door rakhein! 📚"]],
    [["exam","pariksha","test"], ["All the best for your exam! Confidence ke saath jaana, sab acha hoga 🎯"]],
    [["weather","mausam","barish"], ["Mujhe live weather ka pata nahi chal sakta, lekin aap Google Weather ya kisi weather app se check kar sakte hain ☁️"]],
    [["python","coding","programming","code sikhao"], ["Python seekhna hai? Basics se shuru karein — variables, loops, functions — phir chhote projects banayein. Practice hi key hai! 💻"]],
    [["chatgpt","gemini","ai model"], ["Main un jaise advanced AI model nahi hoon — main simple keyword-rules par kaam karta hoon, bina kisi API key ke!"]],
    [["song","gaana","music"], ["Mujhe music suggest karna nahi aata, lekin Spotify ya YouTube Music try karein — bahut acha collection milega 🎵"]],
    [["movie","film","dekhne"], ["Movie suggestion ke liye IMDb top-rated list check kar sakte hain — kabhi fail nahi hoti! 🎬"]],
    [["khana","food","bhookh","hungry"], ["Bhookh lagi hai? Kuch healthy khaiye 🍎 ya apna favorite comfort food try karein!"]],
    [["sleep","neend","so raha"], ["Achi neend zaroori hai! Kam se kam 7-8 ghante sone ki koshish karein 😴"]],
    [["water","paani pi"], ["Haan, paani peete rahiye! Hydrated rehna health ke liye bahut zaroori hai 💧"]],
    [["birthday","janamdin"], ["Happy Birthday! 🎉🎂 Umeed hai aapka din shानdar rahe!"]],
    [["monday","somvar"], ["Monday blues? Ek coffee lijiye aur naye hafte ki shuruaat karein ☕"]],
    [["weekend","chhutti"], ["Weekend ka poora fayda uthaiye — relax kariye ya kuch naya try kariye! 🎉"]],
    [["compliment","acha ho","you are good","smart ho"], ["Thank you so much! Aap bhi bahut acche hain 😊"]],
    [["boring","bore ho raha"], ["Bore ho rahe hain? Ek joke sunte hain? Bas 'joke' type kariye 😄"]],
    [["help","madad"], ["Aap mujhse 'joke', 'time', 'date', 'weather', 'motivation', 'study tips' jaisi cheezein pooch sakte hain, math calculate karwa sakte hain (jaise '25 * 4'), ya bas casually baat kar sakte hain!"]],
  ];

  const FALLBACKS = [
    "Interesting! Aur bataiye. 🤔",
    "Hmm, samajh gaya. Kuch aur?",
    "Achha, ye toh maine pehle nahi socha tha!",
    "Mujhe iske baare mein zyada nahi pata, lekin aap bataiye.",
  ];

  const QUICK_OPTIONS = [
    { label: "👋 Hi", value: "Hi" },
    { label: "😂 Joke sunao", value: "Joke sunao" },
    { label: "⏰ Time batao", value: "Time batao" },
    { label: "🧮 12 * 8", value: "12 * 8" },
    { label: "❓ Help", value: "Help" },
  ];

  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }

  function nowStamp() {
    return new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true });
  }

  // -----------------------------------------------------------------
  // Basic calculator
  // Detects a plain math expression (numbers + + - * / % ( ) .) and
  // evaluates it safely: the input is whitelisted to only those
  // characters before evaluation, so nothing except arithmetic can
  // ever run — no arbitrary code execution.
  // -----------------------------------------------------------------
  function tryCalculate(rawText) {
    const cleaned = rawText.trim().replace(/x/gi, '*').replace(/÷/g, '/');
    const safePattern = /^[\d\s.+\-*/%()]+$/;
    if (!safePattern.test(cleaned)) return null;
    if (!/\d/.test(cleaned)) return null;
    if (!/[+\-*/%]/.test(cleaned)) return null; // must actually be an operation, not a bare number
    try {
      const result = Function('"use strict"; return (' + cleaned + ')')();
      if (typeof result !== 'number' || !isFinite(result)) return null;
      return Math.round(result * 1e6) / 1e6;
    } catch (e) {
      return null;
    }
  }

  function getBotReply(text) {
    const calcResult = tryCalculate(text);
    if (calcResult !== null) {
      return `${text.trim()} = ${calcResult} 🧮`;
    }

    const lower = text.toLowerCase().trim();
    if (["calculate", "hisab", "calculator", "ganit"].some(k => lower.includes(k))) {
      return "Bas seedha expression type kar dijiye, jaise '25 * 4' ya '(10 + 5) / 3' — main turant calculate kar dunga! 🧮";
    }
    for (const [keywords, replies] of RULES) {
      if (keywords.some(k => lower.includes(k))) {
        const reply = pick(replies);
        if (reply === "__TIME__") return "Abhi ka time hai: " + nowStamp();
        if (reply === "__DATE__") return "Aaj ki date hai: " + new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'long', year: 'numeric' });
        return reply;
      }
    }
    return pick(FALLBACKS);
  }

  // ---------------------------------------------------------------
  // Rendering
  // ---------------------------------------------------------------
  const messagesEl = document.getElementById('messages');
  const inputEl = document.getElementById('userInput');
  const sendBtn = document.getElementById('sendBtn');
  const quickStripEl = document.getElementById('quickStrip');
  const toggleTimeBtn = document.getElementById('toggleTime');
  const clearBtn = document.getElementById('clearChat');

  let showTimestamps = true;
  let history = [];

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
  }

  function renderMessage(role, text, time) {
    const row = document.createElement('div');
    row.className = 'row ' + (role === 'user' ? 'user' : 'bot');

    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.textContent = role === 'user' ? '🧑' : '🤖';

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    const p = document.createElement('p');
    p.innerHTML = escapeHtml(text);
    bubble.appendChild(p);

    if (showTimestamps && time) {
      const stamp = document.createElement('span');
      stamp.className = 'stamp';
      stamp.textContent = time;
      bubble.appendChild(stamp);
    }

    row.appendChild(avatar);
    row.appendChild(bubble);
    messagesEl.appendChild(row);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return { row, bubble, p };
  }

  function renderTypingIndicator() {
    const row = document.createElement('div');
    row.className = 'row bot';
    row.innerHTML = `
      <div class="avatar">🤖</div>
      <div class="bubble"><div class="typing-dots"><span></span><span></span><span></span></div></div>
    `;
    messagesEl.appendChild(row);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return row;
  }

  function sendMessage(text) {
    if (!text || !text.trim()) return;
    const time = nowStamp();
    history.push({ role: 'user', content: text, time });
    renderMessage('user', text, time);
    inputEl.value = '';

    const typingRow = renderTypingIndicator();

    setTimeout(() => {
      typingRow.remove();
      const reply = getBotReply(text);
      const replyTime = nowStamp();
      history.push({ role: 'bot', content: reply, time: replyTime });
      renderMessage('bot', reply, replyTime);
    }, 500 + Math.random() * 400);
  }

  sendBtn.addEventListener('click', () => sendMessage(inputEl.value));
  inputEl.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') sendMessage(inputEl.value);
  });

  QUICK_OPTIONS.forEach(opt => {
    const chip = document.createElement('button');
    chip.className = 'chip';
    chip.textContent = opt.label;
    chip.addEventListener('click', () => sendMessage(opt.value));
    quickStripEl.appendChild(chip);
  });

  toggleTimeBtn.addEventListener('click', () => {
    showTimestamps = !showTimestamps;
    toggleTimeBtn.textContent = 'Time: ' + (showTimestamps ? 'On' : 'Off');
    messagesEl.innerHTML = '';
    history.forEach(m => renderMessage(m.role, m.content, m.time));
  });

  clearBtn.addEventListener('click', () => {
    history = [];
    messagesEl.innerHTML = '';
    const welcomeTime = nowStamp();
    const welcome = "Hi! Main ChatBuddy hoon 🤖 Kuch bhi poochiye — ya upar diye quick options try karein!";
    history.push({ role: 'bot', content: welcome, time: welcomeTime });
    renderMessage('bot', welcome, welcomeTime);
  });

  // Initial welcome message
  clearBtn.click();
</script>

</body>
</html>
"""

components.html(CHATBOT_HTML, height=760, scrolling=False)
