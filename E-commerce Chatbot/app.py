import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
import pandas as pd

# Load environment variables from .env (secrets stay out of UI / sidebar)
load_dotenv()

# Page config
st.set_page_config(
    page_title="E-commerce Chatbot",
    page_icon="🛒",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Custom dark theme styling to match the reference UI
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    [data-testid="stChatMessage"] {
        background-color: transparent;
    }
    .stChatFloatingInputContainer {
        background-color: #0e1117;
    }
    div[data-testid="stVerticalBlock"] > div {
        gap: 0.5rem;
    }
    /* Hide Streamlit branding / menu that can expose settings */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Load product catalog once
@st.cache_data
def load_products():
    df = pd.read_csv("products.csv")
    # Build a clean text catalog for the LLM
    catalog_lines = []
    for _, row in df.iterrows():
        specs = str(row["SPECIFICATIONS"]).replace("\n", " | ")
        catalog_lines.append(
            f"- Product: {row['Product Name']} | Model: {row['Model No.']} | "
            f"Type: {row['Type']} | Specs: {specs} | Color: {row['Color']} | Price: {row['Price']}"
        )
    return "\n".join(catalog_lines), df

PRODUCT_CATALOG, products_df = load_products()

SYSTEM_PROMPT = f"""You are a friendly and helpful e-commerce product assistant for an online store.
Your only knowledge source is the product catalog below. Answer questions about products, suggest suitable items based on user requirements, and give accurate details (price, color, battery, connectivity, etc.).

PRODUCT CATALOG:
{PRODUCT_CATALOG}

Rules:
- Be concise and natural, like a helpful sales assistant.
- If the user greets you, reply warmly and invite them to share product requirements.
- When describing a product, include key specs, color and price.
- If no matching product exists, politely say so and suggest the closest alternative from the catalog.
- Never invent products or prices that are not in the catalog.
- Prices are in the same currency units shown in the catalog (no currency symbol needed unless asked).
"""

# Initialize Groq client (API key from .env only — never shown in sidebar)
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error(
        "GROQ_API_KEY not found. Create a `.env` file in the same folder as `app.py` with:\n\n"
        "GROQ_API_KEY=gsk_your-key-here"
    )
    st.stop()

client = Groq(api_key=api_key)

# Session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello, Tell me your product requirements and I will suggest you a product 🛍️",
        }
    ]

# Title / status bar similar to the screenshot
st.markdown(
    """
    <div style="background-color:#1a472a; padding:8px 16px; border-radius:8px; margin-bottom:16px; text-align:center;">
        <span style="color:#a3e635; font-weight:600;">Chatbot Ready</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# Display chat history
for msg in st.session_state.messages:
    avatar = "🤖" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Talk about your product requirements (:", key="query"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    # Generate reply using Groq + openai/gpt-oss-20b
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-20b",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        *[
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.messages
                        ],
                    ],
                    temperature=0.4,
                    max_tokens=400,
                )
                reply = response.choices[0].message.content.strip()
            except Exception as e:
                reply = f"Sorry, I ran into an error: {str(e)}"

            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
