# 📚 PDFChat: Chat with a PDF, a Blog or a Database

One Streamlit app, three sources, powered by the Groq API (`openai/gpt-oss-120b`).

| Mode | What it does |
|------|--------------|
| **PDF** | Indexes the *entire* PDF (full books work) and answers with page citations like `[p.42]` |
| **Blog** | Fetches a URL, strips menus/scripts, indexes the article text |
| **Database** | Upload a SQLite file; the model writes a read-only `SELECT`, runs it, and explains the result (the SQL is shown) |

## How it works

- **PDF / Blog**: text is split into overlapping chunks and ranked with BM25. Only the best excerpts (4, 6 or 14 depending on the Answer length setting) go to the model per question, so book length is not limited by the context window.
- **Database**: schema and sample rows go to the model, which returns one SQL query. The DB is opened in read-only mode and only a single `SELECT`/`WITH` is allowed.
- Chat resets automatically when you switch file, URL or mode.

## Project layout

```
main.py           Streamlit UI + Groq calls
sources.py        PDF/blog loaders, BM25 index, SQLite helpers
requirements.txt
```

## Run it

```bash
pip install -r requirements.txt
streamlit run main.py
```

Get a free Groq API key at [console.groq.com](https://console.groq.com) and add it to a local `.env` file:

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

Then edit `.env` and replace the placeholder with your key. `.env` and other local env files are ignored by Git; do not commit your API key.

## Limitations

- Scanned (image-only) PDFs have no text layer and need OCR first.
- Blogs rendered purely by JavaScript or behind a login can't be fetched.
- Retrieval is keyword-based, so very broad asks ("summarise the whole book") see only the top excerpts. Ask about specific chapters or topics for best results.
