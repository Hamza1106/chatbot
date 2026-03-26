import streamlit as st
from google import genai
import os
from dotenv import load_dotenv
import time
import sqlite3

# ================== CONFIG ==================
st.set_page_config(page_title="Advanced AI Chatbot", page_icon="🤖", layout="centered")

# ================== LOAD ENV ==================
load_dotenv("keys.env")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# ================== DATABASE ==================
conn = sqlite3.connect("chat_history.db", check_same_thread=False)
c = conn.cursor()
c.execute("""CREATE TABLE IF NOT EXISTS chat (role TEXT, message TEXT)""")
conn.commit()

# ================== FUNCTIONS ==================
def save_message(role, message):
    c.execute("INSERT INTO chat VALUES (?, ?)", (role, message))
    conn.commit()


def load_messages():
    c.execute("SELECT role, message FROM chat")
    return c.fetchall()


def clear_db():
    c.execute("DELETE FROM chat")
    conn.commit()


def stream_text(text):
    for word in text.split():
        yield word + " "
        time.sleep(0.02)

# ================== SIDEBAR ==================
with st.sidebar:
    st.title("⚙️ Settings")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        clear_db()
        st.success("Chat cleared!")

    st.markdown("---")
    st.markdown("### 🌗 Theme")
    dark_mode = st.toggle("Dark Mode")

# ================== TITLE ==================
st.title("🤖 Advanced Gemini Chatbot")
st.markdown("Chat, upload files, and interact with AI 🚀")

# ================== SESSION ==================
if "messages" not in st.session_state:
    st.session_state.messages = []
    for role, msg in load_messages():
        st.session_state.messages.append({"role": role, "content": msg})

# ================== DISPLAY CHAT ==================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ================== FILE UPLOAD ==================
uploaded_file = st.file_uploader("📂 Upload a file (txt only)")
file_content = ""

if uploaded_file:
    file_content = uploaded_file.read().decode("utf-8")
    st.success("File uploaded successfully!")

# ================== INPUT ==================
user_input = st.chat_input("Type your message...")

if user_input:
    full_input = user_input

    if file_content:
        full_input += f"\n\nFile Content:\n{file_content[:2000]}"

    # Save user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    save_message("user", user_input)

    with st.chat_message("user"):
        st.markdown(user_input)

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=full_input
        )

        bot_reply = response.text

    except Exception as e:
        bot_reply = f"❌ Error: {str(e)}"

    # Save bot response
    st.session_state.messages.append({"role": "assistant", "content": bot_reply})
    save_message("assistant", bot_reply)

    with st.chat_message("assistant"):
        st.write_stream(stream_text(bot_reply))

# ================== FOOTER ==================
st.markdown("---")
st.caption("🚀 Built with Streamlit + Gemini API | Portfolio Ready")