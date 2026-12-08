# SEO Writer

A Streamlit app that generates SEO content briefs from a keyword using the Groq API.

## Features

- Generate a brief with an SEO title, meta description, keywords, headings, outline, and URL slug.
- Choose from several writing styles and a target article length of 300–1000 words.
- Download the generated brief as a JSON file.

## Requirements

- Python 3.10 or later
- A Groq API key

## Setup

Create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux, use:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your API key to `.env`:

```text
GROQ_API_KEY=your_groq_api_key_here
```

Get an API key from the [Groq Console](https://console.groq.com/keys). Keep `.env` private; it is excluded from Git.

## Run

```bash
python -m streamlit run main.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

The app uses `openai/gpt-oss-120b` by default. To choose another Groq model, set `GROQ_MODEL` in `.env`.

## Project files

```text
main.py          Streamlit application
.env.example     Environment variable template
.gitignore       Local secrets and generated files to exclude from Git
requirements.txt Python dependencies
```