# Career Advisor Chatbot

A Streamlit chatbot that gives practical career advice, powered by **Groq** (`openai/gpt-oss-20b`) and optional RAG over documents.

## Quick start

```bash
pip install -r requirements.txt

# Set your key (or enter it in the sidebar)
export GROQ_API_KEY=gsk_...

streamlit run app.py
```

Get a free Groq API key: https://console.groq.com

## Features

- Fast responses via Groq LPU inference (`openai/gpt-oss-20b`)
- Chat history preserved in the session
- RAG over PDFs / text files placed in the `career_bot/` folder
- Built-in career decision framework + AI career paths
- Local embeddings (sentence-transformers) – no OpenAI key required

## Adding knowledge

Drop any `.pdf`, `.txt` or `.md` files into the `career_bot/` directory. The vector store is rebuilt automatically on the next run (or clear the Streamlit cache).
