# Document Translation Chatbot

A Streamlit app that translates PDF documents into any of the world's top 30 most spoken languages using Groq's `openai/gpt-oss-20b` model.

## Features

- Upload any PDF and extract its text
- Translate into one of 30 major world languages
- Progress bar during multi-chunk translation
- View the full translated text in the browser
- Download the result as **PDF** or **plain text**

## Top 30 Languages Supported

English · Mandarin Chinese · Hindi · Spanish · Arabic · French · Bengali · Portuguese · Indonesian · Urdu · Russian · German · Japanese · Nigerian Pidgin · Egyptian Arabic · Marathi · Telugu · Turkish · Tamil · Cantonese · Vietnamese · Wu Chinese · Tagalog · Korean · Persian (Farsi) · Italian · Thai · Gujarati · Javanese · Polish

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API key

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get a free key at [console.groq.com](https://console.groq.com).

### 3. Run the app

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

## How to use

1. Upload a PDF file
2. Select the target language from the dropdown
3. Click **Process PDF**
4. Wait for the translation to finish
5. Download the translated document as PDF or TXT

## Tech stack

- **Streamlit** – UI
- **pdfminer.six** – PDF text extraction
- **LangChain** – prompt + chain orchestration
- **Groq** (`openai/gpt-oss-20b`) – translation model
- **fpdf2** – generate downloadable PDF
- **python-dotenv** – load API key from `.env`

## Notes

- Scanned / image-only PDFs have no extractable text. Run OCR first if needed.
- Long documents are automatically split into chunks for reliable translation.
- The generated PDF uses an installed Unicode TrueType font (DejaVu Sans on Linux or Arial on Windows/macOS). Install DejaVu Sans or make Arial available if PDF generation reports that no Unicode font was found.
