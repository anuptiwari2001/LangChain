# Healthcare Database Chatbot

A Streamlit demo that lets users sign in and ask questions about sample medical reports. The chatbot uses Groq (`openai/gpt-oss-120b`) to generate responses.

> **Important:** This is a demo, not a medical device or source of medical advice. It uses insecure sample credentials and is not suitable for real patient data. Do not enter personal, sensitive, or health information.

## Features

- Login against a local SQLite `users` table
- Chat responses grounded in the signed-in demo user's reports and recent conversation
- Sample data for five demo users

## Demo accounts

| Username | Password |
| --- | --- |
| john123 | password1 |
| mary456 | password2 |
| peter789 | password3 |
| susan012 | password4 |
| bob345 | password5 |

These credentials are for local demonstration only. Do not reuse them or use them in a deployed application.

## Requirements

- Python 3.9 or newer
- A Groq API key

## Setup

Run these commands from this project directory.

### 1. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies and initialize the demo database

```bash
python -m pip install -r requirements.txt
python init_db.py
```

The database is created locally as `my_database.db` and is intentionally excluded from Git. Running `init_db.py` clears and recreates its demo tables.

### 3. Configure the Groq API key

Copy `.env.example` to `.env` and replace the placeholder with your key:

```dotenv
GROQ_API_KEY=your_groq_api_key_here
```

Get an API key from [Groq Console](https://console.groq.com/). Keep `.env` private; it is excluded from Git.

### 4. Run the app

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, usually <http://localhost:8501>.

## Project files

```text
app.py              Streamlit application
init_db.py          Creates the local SQLite database and demo data
requirements.txt    Python dependencies
.env.example        Environment variable template (safe to commit)
.gitignore          Excludes local secrets, environments, and generated files
```
