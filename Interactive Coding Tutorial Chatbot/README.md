# Interactive Coding Tutorial Chatbot

A Streamlit chatbot that teaches programming interactively using Groq's
`openai/gpt-oss-120b` model.

## Features

- Chat UI with streaming responses
- Coding tutor prompt with explanations, code examples, and exercises
- Support for any programming language (Python by default)
- Sidebar controls for the API key, temperature, max tokens, and chat history

## Setup

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, activate it with `source .venv/bin/activate`.

2. Install dependencies:

   ```console
   py -m pip install -r requirements.txt
   ```

3. Create your local environment file from the template:

   ```powershell
   Copy-Item .env.example .env
   ```

   On macOS or Linux, use `cp .env.example .env`.

4. Add your Groq API key to `.env`:

   ```dotenv
   GROQ_API_KEY=gsk_your_key_here
   ```

   Get a key at [console.groq.com](https://console.groq.com). Alternatively,
   enter it in the app's sidebar.

5. Run the app:

   ```console
   streamlit run coding_tutorial_chatbot.py
   ```

## Security

The local `.env` file is excluded from Git. Keep API keys private and never
commit them.

## Model

The app uses `openai/gpt-oss-120b`, an open-weight model hosted on Groq.
