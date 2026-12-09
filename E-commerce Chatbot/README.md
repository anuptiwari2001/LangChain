# E-commerce Chatbot

A Streamlit-based product recommendation chatbot that answers questions using the product catalog in `products.csv`.

## Features

- Chat UI matching the reference design (dark theme, status banner, avatars)
- Product knowledge loaded from `products.csv`
- **Groq API** with model `openai/gpt-oss-20b`
- **API key kept in `.env` only** – never exposed in the Streamlit sidebar or UI

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Create your secret file:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and put your real Groq API key:
   ```
   GROQ_API_KEY=gsk_...
   ```
   (Get a free key at https://console.groq.com)

3. Run the app:
   ```bash
   streamlit run app.py
   ```

The chatbot will open at `http://localhost:8501`.

## Model

- Provider: **Groq**
- Model: `openai/gpt-oss-20b` (GPT OSS 20B)

## Product Catalog

| Product        | Model     | Type       | Color  | Price  |
|----------------|-----------|------------|--------|--------|
| CHARGER USA    | PLB130 R  | V9         | BLACK  | 2,200  |
| CHARGER EUROPE | PLE236 D  | /          | BLACK  | 3,400  |
| HEADPHONES     | HPB202 Z  | Over-Ear   | BLUE   | 4,500  |
| SMARTWATCH     | SWT345 Y  | Digital    | BLACK  | 12,000 |
| POWERBANK      | PWB678 X  | 10,000mAh  | SILVER | 2,800  |
| EARBUDS        | EBD123 W  | In-Ear     | RED    | 3,500  |

## Notes

- Secrets are loaded with `python-dotenv` → they never appear in the Streamlit sidebar.
- Session state keeps the full conversation history.
- The system prompt restricts the model to only the products present in the CSV.
