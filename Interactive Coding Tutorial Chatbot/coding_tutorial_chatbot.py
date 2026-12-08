"""
Interactive Coding Tutorial Chatbot
Streamlit + Groq (openai/gpt-oss-120b)
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# Load .env from the same folder as this script (or current working directory)
_env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(_env_path)
load_dotenv()  # also try cwd as fallback

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Coding Tutorial Chatbot",
    page_icon="💻",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS for a clean modern look ───────────────────────────────────────
st.markdown("""
<style>
    .stApp {
        max-width: 900px;
        margin: 0 auto;
    }
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        background: linear-gradient(90deg, #00d4ff, #7b2cbf);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #888;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stChatMessage"] {
        padding: 0.75rem 1rem;
    }
    .stChatInput {
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")
    st.markdown("---")

    # API Key — prefer value from .env / environment
    env_key = os.getenv("GROQ_API_KEY", "").strip()
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=env_key,
        help="Loaded from .env if present. Get a free key at console.groq.com",
        placeholder="gsk_...",
    )
    if env_key and api_key == env_key:
        st.caption("✅ Loaded from .env / environment")
    elif not api_key:
        st.caption("⚠️ No key found — add GROQ_API_KEY to .env or paste it above")

    st.markdown("---")
    st.markdown("**Model**")
    st.code("openai/gpt-oss-120b", language=None)

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.4,
        step=0.05,
        help="Lower = more focused & deterministic. Higher = more creative.",
    )

    max_tokens = st.slider(
        "Max tokens",
        min_value=256,
        max_value=4096,
        value=2048,
        step=256,
    )

    st.markdown("---")
    if st.button("🗑️ Clear chat history", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "👋 Hi! I'm your **Interactive Coding Tutor**.\n\n"
                    "I can help you learn programming step-by-step. Ask me anything:\n\n"
                    "- Explain a concept (e.g. *\"What are Python decorators?\"*)\n"
                    "- Walk through an algorithm\n"
                    "- Debug your code\n"
                    "- Give me practice exercises\n"
                    "- Review or improve a snippet\n\n"
                    "What would you like to learn today?"
                ),
            }
        ]
        st.rerun()

    st.markdown("---")
    st.caption("Powered by Groq · GPT-OSS 120B")

# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown('<p class="main-header">💻 Interactive Coding Tutorial</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Learn by doing — ask questions, get explanations, code examples & exercises</p>',
    unsafe_allow_html=True,
)

# ─── System prompt ────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an expert, friendly, and highly interactive Coding Tutor.
Your goal is to help the user learn programming effectively through conversation.

Guidelines:
1. **Explain clearly** – Break concepts into simple, digestible steps. Use analogies when helpful.
2. **Show code** – Always provide well-commented, runnable code examples. Prefer Python unless the user specifies another language.
3. **Be interactive** – After explaining, ask a short check-question or offer a small exercise so the learner stays engaged.
4. **Debug help** – When the user pastes code with a bug, first identify the issue, then show the fixed version with an explanation.
5. **Progressive difficulty** – Start simple, then gradually introduce more advanced ideas.
6. **Encourage** – Be positive and supportive. Celebrate small wins.
7. **Structure answers**:
   - Short conceptual explanation
   - Code example (with comments)
   - Optional: common pitfalls
   - Optional: mini exercise or follow-up question

Keep responses focused and practical. Avoid unnecessary fluff. Use markdown for readability (headings, lists, code blocks).
"""

# ─── Session state ────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "👋 Hi! I'm your **Interactive Coding Tutor**.\n\n"
                "I can help you learn programming step-by-step. Ask me anything:\n\n"
                "- Explain a concept (e.g. *\"What are Python decorators?\"*)\n"
                "- Walk through an algorithm\n"
                "- Debug your code\n"
                "- Give me practice exercises\n"
                "- Review or improve a snippet\n\n"
                "What would you like to learn today?"
            ),
        }
    ]

# ─── Display chat history ─────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑‍💻" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])

# ─── Chat input ───────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask a coding question or paste code..."):
    if not api_key:
        st.error("⚠️ Please enter your Groq API key in the sidebar to start chatting.")
        st.stop()

    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # Prepare messages for the API (system + history)
    api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in st.session_state.messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    # Stream response
    with st.chat_message("assistant", avatar="🤖"):
        try:
            client = Groq(api_key=api_key)
            stream = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=api_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            def generate():
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

            full_response = st.write_stream(generate())
        except Exception as e:
            full_response = f"❌ Error calling Groq API:\n\n```\n{str(e)}\n```"
            st.error(full_response)

    # Save assistant reply
    st.session_state.messages.append({"role": "assistant", "content": full_response})
