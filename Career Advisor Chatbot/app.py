"""
Career Advisor Chatbot
- Streamlit UI with chat history
- RAG over PDFs in career_bot/ folder (optional)
- Powered by Groq (openai/gpt-oss-20b)
- API key loaded from .env in the same folder
"""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
import emoji

# Load .env from the same folder as this script
load_dotenv(Path(__file__).resolve().parent / ".env")

# LangChain / Groq
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader, TextLoader

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Career Advisor Chatbot",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 Career Advisor Chatbot")
st.caption("Powered by Groq · openai/gpt-oss-20b")

# ---------------------------------------------------------------------------
# Sidebar – question input only (no API key UI)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("Ask a question")
    user_input = st.text_input(
        "You",
        key="input",
        placeholder="e.g. How can I excel as an AI developer?",
    )
    send_clicked = st.button("Send", type="primary", use_container_width=True)

    st.divider()
    if st.button("Clear chat history", use_container_width=True):
        st.session_state.past = []
        st.session_state.generated = []
        st.rerun()

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "past" not in st.session_state:
    st.session_state.past = []
if "generated" not in st.session_state:
    st.session_state.generated = []
if "vectors" not in st.session_state:
    st.session_state.vectors = None

# ---------------------------------------------------------------------------
# Knowledge base (RAG) – PDFs + built-in career advice
# ---------------------------------------------------------------------------
PDF_DIR = "career_bot"
BUILT_IN_KNOWLEDGE = """
Career Decision Framework
When deciding on a career, consider these core factors:

1. Interests and Passions
   What activities or subjects do you enjoy most? A career aligned with genuine interests leads to higher job satisfaction and fulfillment.

2. Skills and Strengths
   Identify what you are naturally good at. Matching strengths to a role increases the chance of excellence and meaningful impact.

3. Values and Priorities
   What matters most to you – purpose, autonomy, income, work-life balance, helping others? Alignment with personal values provides a sense of purpose.

4. Job Market & Future Prospects
   Research demand, growth trajectory, and long-term viability of the field. Look at emerging technologies and industry trends.

5. Lifestyle & Work Environment
   Prefer structured 9-5, flexible remote work, high-intensity startups, or research labs? The work style must fit your life.

AI / Computer Science Career Paths
- AI Engineer / Developer: Design, develop and implement AI systems, NLP, computer vision, ML pipelines.
- Data Scientist: Use ML and statistics on large datasets to extract insights and drive business decisions.
- AI Researcher: Push the boundaries of algorithms, publish papers, explore novel techniques.
- MLOps / ML Engineer: Productionize models, build reliable training & serving infrastructure.
- AI Consultant: Help organizations assess needs, recommend solutions and guide implementation.
- Prompt Engineer / AI Product Manager: Bridge technical capability and product strategy.

How to Excel as an AI Developer
- Master fundamentals: linear algebra, probability, optimization, deep learning theory.
- Build projects end-to-end (data → model → deployment).
- Contribute to open source and write clear technical blogs.
- Stay current with papers (arXiv, conferences) and frameworks (PyTorch, JAX, Hugging Face).
- Develop strong software engineering practices (testing, CI/CD, monitoring).
- Soft skills: communication, collaboration, product thinking.
"""

@st.cache_resource(show_spinner="Building knowledge base…")
def build_vectorstore():
    docs = []

    # Built-in knowledge
    from langchain_core.documents import Document
    docs.append(Document(page_content=BUILT_IN_KNOWLEDGE, metadata={"source": "built-in"}))

    # Optional PDFs / text files in career_bot/
    if os.path.isdir(PDF_DIR):
        for fname in os.listdir(PDF_DIR):
            path = os.path.join(PDF_DIR, fname)
            try:
                if fname.lower().endswith(".pdf"):
                    loader = PyPDFLoader(path)
                    docs.extend(loader.load())
                elif fname.lower().endswith((".txt", ".md")):
                    loader = TextLoader(path, encoding="utf-8")
                    docs.extend(loader.load())
            except Exception as e:
                st.warning(f"Could not load {fname}: {e}")

    if not docs:
        return None

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    chunks = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore


# Build or load vectors once
if st.session_state.vectors is None:
    with st.spinner("Creating knowledge database…"):
        st.session_state.vectors = build_vectorstore()
    if st.session_state.vectors:
        st.success("Knowledge base ready ✓")

# ---------------------------------------------------------------------------
# LLM
# ---------------------------------------------------------------------------
def get_llm():
    if not os.getenv("GROQ_API_KEY"):
        return None
    return ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0.4,
        max_tokens=1024,
        api_key=os.getenv("GROQ_API_KEY"),
    )

# ---------------------------------------------------------------------------
# Prompt + RAG chain
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are an expert Career Advisor. You give practical, encouraging, and realistic advice.
Use the retrieved context when it is relevant. If the context does not contain the answer, rely on your general knowledge.
Be concise but thorough. Structure longer answers with bullet points or numbered lists when helpful.
Always consider the user's background if they mention it."""

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", SYSTEM_PROMPT + "\n\nRelevant context:\n{context}"),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{question}"),
    ]
)

def format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)

def get_response(question: str, chat_history: list):
    llm = get_llm()
    if llm is None:
        return "⚠️ GROQ_API_KEY not found. Add it to the .env file in this folder."

    # Retrieve relevant chunks
    context = ""
    if st.session_state.vectors is not None:
        retriever = st.session_state.vectors.as_retriever(search_kwargs={"k": 4})
        docs = retriever.invoke(question)
        context = format_docs(docs)

    chain = prompt | llm
    response = chain.invoke(
        {
            "context": context or "No additional context available.",
            "chat_history": chat_history,
            "question": question,
        }
    )
    return response.content

# ---------------------------------------------------------------------------
# Handle new message
# ---------------------------------------------------------------------------
if send_clicked and user_input and user_input.strip():
    # Build history for the model
    history_msgs = []
    for u, a in zip(st.session_state.past, st.session_state.generated):
        history_msgs.append(HumanMessage(content=u))
        history_msgs.append(AIMessage(content=a))

    with st.spinner("Thinking…"):
        answer = get_response(user_input.strip(), history_msgs)

    st.session_state.past.append(user_input.strip())
    st.session_state.generated.append(answer)
    st.rerun()

# ---------------------------------------------------------------------------
# Display chat history
# ---------------------------------------------------------------------------
with st.expander("Chat History", expanded=True):
    if not st.session_state.generated:
        st.info("Ask a career question in the sidebar to get started.")
    else:
        for i in range(len(st.session_state.generated)):
            st.markdown(
                emoji.emojize(f":speech_balloon: **User**: {st.session_state.past[i]}")
            )
            st.markdown(
                emoji.emojize(f":robot: **Advisor**: {st.session_state.generated[i]}")
            )
            st.divider()

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption(
    "Add PDF or .txt files into the `career_bot/` folder to enrich the knowledge base. "
    "Model: openai/gpt-oss-20b via Groq."
)
