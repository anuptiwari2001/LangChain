import os
import re

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

import sources as src

load_dotenv()  # reads GROQ_API_KEY from a .env file next to main.py

st.set_page_config(page_title="PDFChat", page_icon="📚", layout="wide")

MODEL = "openai/gpt-oss-120b"   # Groq model id
# answer length -> (excerpts sent to the model, style instruction)
STYLES = {
    "Brief": (4, "Answer concisely in 2-4 sentences."),
    "Balanced": (6, "Give a clear, well-organized answer."),
    "Detailed": (14, "Give a thorough, descriptive answer: explain background and reasoning, "
                     "use headings and bullet points where helpful, and include specific "
                     "details, examples and figures from the source."),
}
HISTORY = 8                      # recent messages kept in the prompt

# ── Header ──────────────────────────────────────────────
key = os.getenv("GROQ_API_KEY")  # from .env, never sent to the browser
client = Groq(api_key=key) if key else None
if not client:
    st.error("GROQ_API_KEY not found. Add it to a .env file next to main.py and restart.")
    st.stop()

st.title("📚 PDFChat")
st.session_state.setdefault("messages", [])
left, mid, right = st.columns([4, 3, 1], vertical_alignment="bottom")
mode = left.selectbox("Chat with", ["PDF", "Blog", "Database"])
style = mid.radio("Answer length", list(STYLES), index=1, horizontal=True)
if right.button("🗑 Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()


def load(sid, build):
    """Build a source once; reset the chat whenever the source changes."""
    if st.session_state.get("sid") != sid:
        with st.spinner("Reading source..."):
            st.session_state.update(sid=sid, source=build(), messages=[])
    return st.session_state.source


# ── Source setup ────────────────────────────────────────
source = None
try:
    if mode == "PDF":
        f = st.file_uploader("Upload a PDF (books are fine)", type="pdf")
        if f:
            source = load(f"pdf:{f.name}:{f.size}", lambda: src.load_pdf(f))
            st.success(f"✅ {f.name}: {len(source.chunks)} chunks indexed")

    elif mode == "Blog":
        url = st.text_input("Blog URL")
        if url:
            source = load(f"blog:{url}", lambda: src.load_blog(url))
            st.success(f"✅ {source[0]}: {len(source[1].chunks)} chunks indexed")
            source = source[1]

    else:
        f = st.file_uploader("Upload a SQLite DB", type=["db", "sqlite", "sqlite3"])
        if f:
            def build_db():
                path = src.save_db(f.getvalue())
                return {"path": path, "schema": src.db_schema(path)}
            source = load(f"db:{f.name}:{f.size}", build_db)
            with st.expander("Database schema"):
                st.code(source["schema"], language="sql")
except Exception as e:
    st.error(f"Could not load source: {e}")
    st.stop()

if source is None:
    st.info("Add a source above to start chatting.")
    st.stop()


# ── LLM helpers ─────────────────────────────────────────
def stream(msgs):
    for ch in client.chat.completions.create(model=MODEL, messages=msgs, stream=True):
        if ch.choices and ch.choices[0].delta.content:
            yield ch.choices[0].delta.content


def complete(msgs):
    r = client.chat.completions.create(model=MODEL, messages=msgs, temperature=0)
    return r.choices[0].message.content or ""


def answer_docs(index, question, history):
    k, how = STYLES[style]
    excerpts = "\n\n".join(f"[{label}] {text}" for label, text in index.search(question, k))
    system = ("Answer using only the excerpts below and cite their labels, e.g. [p.12]. "
              f"If the answer is not in the excerpts, say so. {how}\n\n" + excerpts)
    return None, stream([{"role": "system", "content": system}] + history)


def answer_db(db, question, history):
    ask = [{"role": "system", "content": "Write ONE read-only SQLite SELECT query that answers "
            f"the user's question. Return only the SQL.\n\nSchema:\n{db['schema']}"}] + history
    for _ in range(2):  # one retry with the error message fed back
        sql = re.sub(r"```(?:sql)?", "", complete(ask)).strip()
        try:
            cols, rows = src.run_sql(db["path"], sql)
            break
        except Exception as e:
            ask += [{"role": "assistant", "content": sql},
                    {"role": "user", "content": f"That failed: {e}. Fix the query."}]
    else:
        return None, (t for t in ["I couldn't build a working query for that. Try rephrasing."])
    system = ("Answer the user's question from this SQL result. "
              f"{STYLES[style][1]} Say if the rows were truncated at 50.\n\nSQL: {sql}\nColumns: {cols}\nRows: {str(rows)[:8000]}")
    return sql, stream([{"role": "system", "content": system}] + history)


# ── Chat UI ─────────────────────────────────────────────
def show(role, content, sql=None):
    with st.chat_message(role):
        if sql:
            with st.expander("SQL used"):
                st.code(sql, language="sql")
        st.markdown(content)


for m in st.session_state.messages:
    show(m["role"], m["content"], m.get("sql"))

if prompt := st.chat_input("Ask a question..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    show("user", prompt)
    history = [{"role": m["role"], "content": m["content"]}
               for m in st.session_state.messages[-HISTORY:]]
    with st.chat_message("assistant"):
        try:
            sql, gen = (answer_db if mode == "Database" else answer_docs)(source, prompt, history)
            if sql:
                with st.expander("SQL used"):
                    st.code(sql, language="sql")
            reply = st.write_stream(gen)
        except Exception as e:
            st.session_state.messages.pop()
            st.error(f"Groq request failed: {e}")
            st.stop()
    st.session_state.messages.append({"role": "assistant", "content": reply, "sql": sql})
