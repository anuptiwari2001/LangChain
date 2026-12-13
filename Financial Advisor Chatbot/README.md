# Financial Advisor Chatbot

A Streamlit-based financial advisor chatbot powered by **Groq** (`openai/gpt-oss-20b`) and **SerpAPI** for live market context.

The bot answers questions about savings, investments, crypto, stocks, and general financial topics. When the user asks about current market conditions, it automatically fetches recent search results and uses them in the reply.

> **Disclaimer:** This is general information only — not personalized financial advice. Always do your own research or consult a licensed professional before making investment decisions.

---

## Features

- Conversational financial advisor (system prompt tailored for savings & investments)
- Live market / news context via SerpAPI (triggered on relevant keywords)
- Chat history preserved in the session
- Sidebar input matching a clean chat UI
- Clear conversation button

---

## Requirements

- Python 3.9+
- A [Groq](https://console.groq.com/) API key
- A [SerpAPI](https://serpapi.com/) API key

---

## Setup

### 1. Create a virtual environment (recommended)

```bash
py -m venv .venv
.\.venv\Scripts\Activate.ps1          # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your API keys

Copy the example env file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
SERPAPI_API_KEY=your_serpapi_key_here
```

`SERPAPI_KEY` is also accepted as an alias for the SerpAPI key.

### 4. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501` by default.

---

## Project structure

```
.
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env.example        # Template for API keys
├── .env                # Your real keys (do not commit)
└── README.md           # This file
```

---

## How live data works

When a user message contains market-related keywords (e.g. *market, crypto, bitcoin, price, stock, today, news…*), the app:

1. Calls SerpAPI with the user’s question
2. Extracts answer-box / knowledge-graph / organic snippets
3. Injects that context into the system messages sent to Groq
4. The model answers using the fresh information

Questions that are purely conceptual (e.g. “What is dollar-cost averaging?”) skip the search step.

---

## Customization

| Item | Location |
|------|----------|
| Model | `MODEL = "openai/gpt-oss-20b"` in `app.py` |
| System prompt | `SYSTEM_PROMPT` in `app.py` |
| Temperature | `get_response(..., temperature=0.3)` |
| Market keywords | `MARKET_KEYWORDS` regex |

---

## Notes

- Keep your `.env` file private and never commit it.
- Rate limits apply to both Groq and SerpAPI — monitor usage on their dashboards.
- The UI uses Streamlit’s session state; refreshing the browser clears the chat history unless you add persistence.
