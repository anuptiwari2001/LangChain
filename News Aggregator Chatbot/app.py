import os
import streamlit as st
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import LLMChain
from langchain_community.utilities import SerpAPIWrapper

# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY environment variable is not set.")
    st.stop()
if not SERPAPI_API_KEY:
    st.error("SERPAPI_API_KEY environment variable is not set.")
    st.stop()

# ---------------------------------------------------------------------------
# Prompt (matches the template in your screenshots)
# ---------------------------------------------------------------------------
DEFAULT_TEMPLATE = """As an AI-powered digital journalist, you have an expertise in comprehending, summarizing, and delivering information sourced from reputable news outlets. You maintain a firm grasp on current trends and hot news topics, providing users with verified and unbiased insights in a conversational style. The user will interact with you to learn about the latest headlines, getting informed about trending topics and stories they are interested in. In every interaction, your focus is to provide information that is accurate, timely, and clear.
It follows the previous conversation to do so

Relevant pieces of previous conversation:
{context},

Useful news information from Web:
{web_knowledge},

Current conversation:
Human: {input}
News Journalist:"""

# ---------------------------------------------------------------------------
# Helpers (same style as the screenshots)
# ---------------------------------------------------------------------------
def get_text():
    input_text = st.sidebar.text_input("Input: ", key="input")
    if st.sidebar.button("Send"):
        return input_text
    return None


def get_history(history_list):
    history = ""
    for message in history_list:
        if message["role"] == "user":
            history = history + "input: " + message["content"]
        elif message["role"] == "assistant":
            history = history + "output: " + message["content"]
    return history


def get_web_knowledge(query: str) -> str:
    """Fetch recent news / search results via SerpAPI."""
    try:
        search = SerpAPIWrapper(serpapi_api_key=SERPAPI_API_KEY)
        results = search.run(query)
        return results if results else "No recent web results found."
    except Exception as e:
        return f"Web search unavailable ({e}). Answering from general knowledge."


def get_response(history: str, user_message: str, temperature: float = 0.0) -> str:
    print("Sending input to Groq")

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=temperature,
        groq_api_key=GROQ_API_KEY,
    )

    prompt = PromptTemplate(
        input_variables=["context", "web_knowledge", "input"],
        template=DEFAULT_TEMPLATE,
    )

    chain = LLMChain(llm=llm, prompt=prompt)

    web_knowledge = get_web_knowledge(user_message)

    response = chain.run(
        context=history,
        web_knowledge=web_knowledge,
        input=user_message,
    )
    return response.strip()


# ---------------------------------------------------------------------------
# Streamlit UI (matches the first screenshot)
# ---------------------------------------------------------------------------
st.set_page_config(page_title="News Aggregator Chatbot", page_icon="📰", layout="wide")

st.sidebar.title("News Aggregator")
st.sidebar.markdown("Ask about the latest headlines and trending topics.")

# Session state for chat history
if "history_list" not in st.session_state:
    st.session_state.history_list = []

# Sidebar input
user_input = get_text()

# Process new message
if user_input:
    # Add user message
    st.session_state.history_list.append({"role": "user", "content": user_input})

    # Build history string and get response
    history_str = get_history(st.session_state.history_list[:-1])  # previous turns only
    with st.spinner("Researching and writing..."):
        assistant_reply = get_response(history_str, user_input)

    # Add assistant message
    st.session_state.history_list.append({"role": "assistant", "content": assistant_reply})

# Main area – Chat History panel
st.markdown("### Chat History")
chat_container = st.container()

with chat_container:
    if not st.session_state.history_list:
        st.info("No messages yet. Type a question in the sidebar and press **Send**.")
    else:
        for i, message in enumerate(st.session_state.history_list):
            if message["role"] == "user":
                st.markdown(f"**User {i // 2}:** {message['content']}")
            else:
                st.markdown(f"**Assistant {i // 2}:** {message['content']}")
                st.divider()

# Optional: clear button
if st.sidebar.button("Clear History"):
    st.session_state.history_list = []
    st.rerun()
