"""
Healthcare Database Chatbot
- Login against SQLite users table
- Chat with Medical Expert that has access to the logged-in user's medical reports
- Uses Groq API with model openai/gpt-oss-120b
- API key loaded from .env file in the project folder
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData, Table, select, desc
from sqlalchemy.orm import sessionmaker
from groq import Groq

# Load .env from the same folder as this file
load_dotenv(Path(__file__).resolve().parent / ".env")

# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------
DATABASE_URL = "sqlite:///my_database.db"
engine = create_engine(DATABASE_URL)
metadata = MetaData()
metadata.bind = engine

users_table = Table("users", metadata, autoload_with=engine)
reports_table = Table("medical_reports", metadata, autoload_with=engine)
SessionLocal = sessionmaker(bind=engine)

# ---------------------------------------------------------------------------
# Groq client
# ---------------------------------------------------------------------------
def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error(
            "GROQ_API_KEY not found. Create a `.env` file in this folder with:\n\n"
            "GROQ_API_KEY=your_key_here"
        )
        st.stop()
    return Groq(api_key=api_key)


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def authenticate(username: str, password: str) -> bool:
    session = SessionLocal()
    try:
        stmt = select(users_table).where(
            users_table.c.username == username,
            users_table.c.password == password,
        )
        result = session.execute(stmt).first()
        return result is not None
    finally:
        session.close()


def get_user_reports(username: str) -> list[dict]:
    session = SessionLocal()
    try:
        stmt = (
            select(reports_table)
            .where(reports_table.c.username == username)
            .order_by(desc(reports_table.c.report_date))
        )
        rows = session.execute(stmt).fetchall()
        return [
            {"date": row.report_date, "details": row.details} for row in rows
        ]
    finally:
        session.close()


def format_reports(reports: list[dict]) -> str:
    if not reports:
        return "No medical reports found for this user."
    lines = []
    for r in reports:
        lines.append(f"Date: {r['date']}\n{r['details']}")
    return "\n\n".join(lines)


def get_response(history: list, user_message: str, medical_records: str, temperature: float = 0.0) -> str:
    """
    Build a prompt that gives the medical expert access to the user's records
    and conversation history, then call Groq.
    """
    # Build context from recent chat history
    context_parts = []
    for msg in history[-6:]:  # last 3 turns
        role = "Human" if msg["role"] == "user" else "Medical Expert"
        context_parts.append(f"{role}: {msg['content']}")
    context = "\n".join(context_parts) if context_parts else "None"

    DEFAULT_TEMPLATE = """The following is a friendly conversation between a human and a medical expert that has access to all its medical records.
The user can ask about his past procedures. His previous medical reports from the doctor. He can also ask some clarification about what those symptoms.
Use your own knowledge to answer those questions.

Relevant pieces of previous conversation:
{context}

All the previous medical records of the user:
{text}

Current conversation:
Human: {input}
Medical Expert:"""

    prompt = DEFAULT_TEMPLATE.format(
        context=context,
        text=medical_records,
        input=user_message,
    )

    client = get_groq_client()
    completion = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful, professional medical expert assistant. "
                    "Answer based on the provided medical records. "
                    "Be clear, concise, and empathetic. "
                    "If the question is about the latest report, identify the most recent date. "
                    "Do not invent medical records that are not present."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_tokens=1024,
    )
    return completion.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Medical Reports App", page_icon="🏥", layout="centered")

# Session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None
if "messages" not in st.session_state:
    st.session_state.messages = []


def login_page():
    st.title("Login to Medical Reports App")
    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")
    if st.button("Login"):
        if authenticate(username, password):
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.messages = []  # fresh chat per login
            st.rerun()
        else:
            st.error("Invalid username or password")


def chat_page():
    st.title("Chat with Medical Expert")

    # Sidebar: logout + user info
    with st.sidebar:
        st.write(f"Logged in as: **{st.session_state.username}**")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.messages = []
            st.rerun()
        st.divider()
        st.caption("Demo accounts:")
        st.code("john123 / password1\nmary456 / password2\npeter789 / password3")

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🩺"):
            st.markdown(msg["content"])

    # Chat input
    if prompt := st.chat_input("Your Message"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(prompt)

        # Get medical records for this user
        reports = get_user_reports(st.session_state.username)
        medical_records_text = format_reports(reports)

        # Generate response
        with st.chat_message("assistant", avatar="🩺"):
            with st.spinner("Thinking..."):
                response = get_response(
                    history=st.session_state.messages[:-1],  # history before current msg
                    user_message=prompt,
                    medical_records=medical_records_text,
                )
                st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})


# Main
if not st.session_state.logged_in:
    login_page()
else:
    chat_page()
