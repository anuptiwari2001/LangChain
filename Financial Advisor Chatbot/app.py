"""
Financial Advisor Chatbot
Uses Groq (openai/gpt-oss-20b) + SerpAPI for live market context.
Requires a .env file in the same folder with:
  GROQ_API_KEY=...
  SERPAPI_API_KEY=...
"""

import os
import re
from itertools import zip_longest

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
import serpapi

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY") or os.getenv("SERPAPI_KEY")

MODEL = "openai/gpt-oss-20b"

SYSTEM_PROMPT = """The following is a friendly conversation between a human and a financial advisor.
The advisor guides the user regarding savings, investments, and other financial decisions.
It follows the previous conversation to do so.

You are a knowledgeable, cautious financial advisor. Give clear, practical guidance.
Always remind users that this is general information, not personalized financial advice,
and they should do their own research or consult a licensed professional before investing.
When live market data is provided in the context, use it accurately.
Be concise but helpful. Prefer facts and balanced views over hype.
"""

# Keywords that suggest we should fetch fresh search results
MARKET_KEYWORDS = re.compile(
    r"\b(market|price|prices|crypto|bitcoin|btc|ethereum|eth|"
    r"stock|stocks|nasdaq|s&p|dow|gold|silver|oil|forex|"
    r"today|current|now|live|performance|trending|news|"
    r"inflation|interest rate|fed|yield)\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def needs_live_data(text: str) -> bool:
    return bool(MARKET_KEYWORDS.search(text or ""))


def search_market(query: str, num_results: int = 5) -> str:
    """Fetch recent Google results via SerpAPI and return a short context string."""
    if not SERPAPI_API_KEY:
        return "Live search unavailable (SERPAPI_API_KEY missing)."

    try:
        client = serpapi.Client(api_key=SERPAPI_API_KEY)
        results = client.search(
            engine="google",
            q=query,
            num=num_results,
            hl="en",
            gl="us",
        )

        snippets = []
        # Prefer answer box / knowledge graph if present
        if "answer_box" in results:
            ab = results["answer_box"]
            title = ab.get("title") or ab.get("type") or ""
            answer = ab.get("answer") or ab.get("snippet") or ab.get("result") or ""
            if answer:
                snippets.append(f"Answer box: {title} – {answer}".strip())

        if "knowledge_graph" in results:
            kg = results["knowledge_graph"]
            title = kg.get("title", "")
            desc = kg.get("description", "")
            if title or desc:
                snippets.append(f"Knowledge: {title}. {desc}".strip())

        for item in results.get("organic_results", [])[:num_results]:
            title = item.get("title", "")
            snippet = item.get("snippet", "")
            source = item.get("source") or item.get("displayed_link", "")
            if snippet:
                snippets.append(f"{title} ({source}): {snippet}")

        if not snippets:
            return "No relevant live results found."

        return "\n".join(f"- {s}" for s in snippets)
    except Exception as e:
        return f"Live search error: {e}"


def get_response(history: list, user_message: str, temperature: float = 0.3) -> str:
    """Call Groq chat completion with optional live context."""
    if not GROQ_API_KEY:
        return "Error: GROQ_API_KEY is not set in the .env file."

    client = Groq(api_key=GROQ_API_KEY)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Inject live data when the question looks market-related
    if needs_live_data(user_message):
        live = search_market(user_message)
        messages.append(
            {
                "role": "system",
                "content": (
                    "Current live market / news context (use only if relevant):\n"
                    f"{live}\n"
                    "Cite the information naturally; do not invent numbers."
                ),
            }
        )

    # Reconstruct conversation history
    for turn in history:
        messages.append({"role": "user", "content": turn["user"]})
        messages.append({"role": "assistant", "content": turn["assistant"]})

    messages.append({"role": "user", "content": user_message})

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=temperature,
            max_tokens=1024,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"Sorry, I couldn't generate a response right now. ({e})"


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Financial Advisor Chatbot",
    page_icon="💰",
    layout="wide",
)

st.title("💰 Financial Advisor Chatbot")
st.caption(
    "Powered by Groq (openai/gpt-oss-20b) + SerpAPI for live market context. "
    "Not personalized financial advice."
)

# Sidebar – input + history view (matches the style of the provided screenshots)
with st.sidebar:
    st.header("Chat")
    user_text = st.text_input("You:", placeholder="Ask about savings, investments, crypto…", key="input")
    send = st.button("Send", type="primary", use_container_width=True)

    st.divider()
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.past = []
        st.session_state.generated = []
        st.rerun()

    st.markdown("**Tips**")
    st.markdown(
        "- Ask about current market conditions  \n"
        "- Compare investment options  \n"
        "- Request simple explanations of concepts"
    )

# Session state
if "past" not in st.session_state:
    st.session_state.past = []
if "generated" not in st.session_state:
    st.session_state.generated = []

# Process new message
if send and user_text and user_text.strip():
    # Build history for the model (list of {user, assistant} pairs)
    history = [
        {"user": u, "assistant": a}
        for u, a in zip(st.session_state.past, st.session_state.generated)
    ]

    with st.spinner("Thinking…"):
        bot_reply = get_response(history, user_text.strip())

    st.session_state.past.append(user_text.strip())
    st.session_state.generated.append(bot_reply)
    st.rerun()

# Main area – Chat History (styled like the screenshot)
st.subheader("Chat History")

if not st.session_state.past:
    st.info("Start a conversation from the sidebar. Example: “How’s the crypto market today?”")
else:
    for i, (user_msg, bot_msg) in enumerate(
        zip_longest(st.session_state.past, st.session_state.generated)
    ):
        if user_msg is not None:
            st.markdown(f"**User {i}:** {user_msg}")
        if bot_msg is not None:
            st.markdown(f"**Assistant {i}:** {bot_msg}")
        st.divider()
