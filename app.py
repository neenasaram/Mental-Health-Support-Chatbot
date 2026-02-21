import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
from datetime import datetime

# =====================================================
# LOAD ENV VARIABLES
# =====================================================

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("❌ GEMINI_API_KEY not found. Check your .env file.")
    st.stop()

# Configure Gemini
genai.configure(api_key=API_KEY)

# ✅ Correct latest model (important fix)
model = genai.GenerativeModel("models/gemini-2.5-flash")# =====================================================
# PAGE SETTINGS
# =====================================================

st.set_page_config(
    page_title="Mental Health Support Chatbot",
    page_icon="🧠",
    layout="centered"
)

st.title("🧠 Mental Health Support Chatbot")
st.caption("Powered by Gemini API | Real-Time Production Chatbot")

# =====================================================
# SYSTEM PROMPT (Advanced Prompt Engineering)
# =====================================================

SYSTEM_PROMPT = """
You are a supportive mental health assistant.

Rules:
- Be empathetic and calm.
- Do NOT give medical diagnosis.
- Do NOT prescribe medicine.
- Encourage professional help if distress is detected.
- Keep responses supportive and concise.
"""

# =====================================================
# SESSION MEMORY (Multi-turn conversation)
# =====================================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

def get_memory_context():
    context = ""
    for chat in st.session_state.chat_history[-6:]:
        context += f"User: {chat['user']}\nAssistant: {chat['bot']}\n"
    return context

# =====================================================
# SAFETY GUARDRAILS
# =====================================================

CRISIS_KEYWORDS = [
    "suicide", "kill myself", "end my life",
    "self harm", "want to die"
]

def safety_check(text):
    text = text.lower()
    return any(word in text for word in CRISIS_KEYWORDS)

# =====================================================
# GEMINI RESPONSE FUNCTION
# =====================================================

def generate_response(user_input):

    # Crisis detection
    if safety_check(user_input):
        return (
            "I'm really sorry you're feeling this way. "
            "You are not alone. Please consider reaching out to a trusted person "
            "or mental health professional.\n\n"
            "🇮🇳 India Mental Health Helpline (Kiran): 9152987821"
        )

    memory_context = get_memory_context()

    prompt = f"""
{SYSTEM_PROMPT}

Conversation History:
{memory_context}

User: {user_input}
Assistant:
"""

    try:
        response = model.generate_content(prompt)

        # ✅ safer text extraction
        if response and response.text:
            return response.text
        else:
            return "I couldn't generate a response. Please try again."

    except Exception as e:
        st.error(f"Gemini API Error: {e}")
        return "⚠️ Error generating response."

# =====================================================
# DISPLAY CHAT HISTORY
# =====================================================

for chat in st.session_state.chat_history:
    with st.chat_message("user"):
        st.write(chat["user"])

    with st.chat_message("assistant"):
        st.write(chat["bot"])

# =====================================================
# CHAT INPUT
# =====================================================

user_input = st.chat_input("How are you feeling today?")

if user_input:
    with st.chat_message("user"):
        st.write(user_input)

    bot_reply = generate_response(user_input)

    with st.chat_message("assistant"):
        st.write(bot_reply)

    st.session_state.chat_history.append({
        "user": user_input,
        "bot": bot_reply,
        "time": datetime.now().strftime("%H:%M")
    })

# =====================================================
# SIDEBAR OPTIONS
# =====================================================

st.sidebar.title("⚙️ Options")

if st.sidebar.button("Clear Conversation"):
    st.session_state.chat_history = []
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info(
"""
Mental Health Support Bot

✔ Gemini API integration  
✔ Multi-turn memory  
✔ Prompt engineering  
✔ Safety guardrails  
✔ Production UI  
✔ AWS deployable
"""
)