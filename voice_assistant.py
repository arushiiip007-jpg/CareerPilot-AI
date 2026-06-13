import pyttsx3
import streamlit as st
import threading
import requests
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_KEY}",
    "Content-Type": "application/json"
}
MODEL = "google/gemma-4-31b-it:free"

def speak_text(text):
    def run():
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 0.9)
            voices = engine.getProperty('voices')
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            print(f"TTS Error: {e}")
    thread = threading.Thread(target=run)
    thread.daemon = True
    thread.start()

def get_voice_response(context, user_message):
    try:
        payload = {
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": f"""You are CareerPilot AI, a friendly career guidance assistant for students.
Context about the user: {context}

User asks: {user_message}

Give a helpful, concise response in 2-3 sentences max.
Focus on career, placement, skills, and interview advice.
Be encouraging and friendly."""
                }
            ]
        }
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=HEADERS,
            json=payload
        )
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return "I'm having trouble connecting right now. Please try again!"

def show_voice_assistant(user_name, ats_score=None, skills=None):
    st.header("🔊 Voice Assistant")
    st.write("Ask CareerPilot AI anything about your career!")

    context = f"Student name: {user_name}"
    if ats_score:
        context += f", ATS Score: {ats_score}"
    if skills:
        context += f", Skills: {', '.join(skills[:5])}"

    if "voice_messages" not in st.session_state:
        st.session_state.voice_messages = [
            {"role": "assistant", "content": f"Hi {user_name}! 👋 I'm CareerPilot AI. Ask me anything about your career, resume, or interview preparation!"}
        ]

    for msg in st.session_state.voice_messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    st.subheader("💡 Quick Questions")
    col1, col2, col3 = st.columns(3)
    quick_questions = [
        "How can I improve my resume?",
        "How to prepare for interviews?",
        "What skills should I learn?"
    ]
    for i, (col, question) in enumerate(zip([col1, col2, col3], quick_questions)):
        with col:
            if st.button(question, key=f"quick_{i}"):
                st.session_state.voice_messages.append({"role": "user", "content": question})
                with st.spinner("Thinking..."):
                    response = get_voice_response(context, question)
                st.session_state.voice_messages.append({"role": "assistant", "content": response})
                speak_text(response)
                st.rerun()

    user_input = st.chat_input("Type your question here...")
    if user_input:
        st.session_state.voice_messages.append({"role": "user", "content": user_input})
        with st.spinner("CareerPilot is thinking..."):
            response = get_voice_response(context, user_input)
        st.session_state.voice_messages.append({"role": "assistant", "content": response})
        speak_text(response)
        st.rerun()

    if len(st.session_state.voice_messages) > 1:
        last_assistant_msg = None
        for msg in reversed(st.session_state.voice_messages):
            if msg["role"] == "assistant":
                last_assistant_msg = msg["content"]
                break
        if last_assistant_msg:
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔊 Speak Last Response"):
                    speak_text(last_assistant_msg)
                    st.success("Speaking...")
            with col2:
                if st.button("🗑️ Clear Chat"):
                    st.session_state.voice_messages = [
                        {"role": "assistant", "content": f"Hi {user_name}! How can I help you today?"}
                    ]
                    st.rerun()