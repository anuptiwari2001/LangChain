# News Aggregator Chatbot

Streamlit chatbot that acts as an AI digital journalist. It answers questions about current events using:

- **Groq** (OpenAi GPT OSS 120b) for generation  
- **SerpAPI** for live web / news results  
- Conversation history so follow-up questions work

The UI matches the provided screenshots: sidebar input + “Chat History” panel on the main page.

## Quick start

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API keys** by copying `.env.example` to `.env` and filling in your keys:
   ```bash
   GROQ_API_KEY=your_groq_key
   SERPAPI_API_KEY=your_serpapi_key
   ```
   The app loads these values from `.env` at startup. Keep `.env` private; it is ignored by Git.

3. **Run the app**
   ```bash
   streamlit run app.py
   ```

Open the URL shown in the terminal (usually `http://localhost:8501`).

## How it works

- `get_text()` – sidebar text box + Send button  
- `get_history()` – builds the conversation string for the prompt  
- `get_web_knowledge()` – SerpAPI search for the current question  
- `get_response()` – PromptTemplate + LLMChain with Groq, injecting history + web results  

The system prompt is the same journalist template shown in the screenshots.
