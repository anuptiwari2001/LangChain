import streamlit as st
from pdfminer.high_level import extract_text
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import LLMChain
from langchain_openai import ChatOpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fpdf import FPDF
from dotenv import load_dotenv
import os
import tempfile

# Load Groq API key from .env
load_dotenv()

# Top 30 most spoken languages in the world (by total speakers)
languages = {
    "English": "en",
    "Mandarin Chinese": "zh",
    "Hindi": "hi",
    "Spanish": "es",
    "Arabic": "ar",
    "French": "fr",
    "Bengali": "bn",
    "Portuguese": "pt",
    "Indonesian": "id",
    "Urdu": "ur",
    "Russian": "ru",
    "German": "de",
    "Japanese": "ja",
    "Nigerian Pidgin": "pcm",
    "Egyptian Arabic": "arz",
    "Marathi": "mr",
    "Telugu": "te",
    "Turkish": "tr",
    "Tamil": "ta",
    "Cantonese": "yue",
    "Vietnamese": "vi",
    "Wu Chinese": "wuu",
    "Tagalog": "tl",
    "Korean": "ko",
    "Persian (Farsi)": "fa",
    "Italian": "it",
    "Thai": "th",
    "Gujarati": "gu",
    "Javanese": "jv",
    "Polish": "pl",
}

st.set_page_config(
    page_title="Document Translation Chatbot",
    page_icon="📄",
    layout="centered",
)

st.title("📄 Document Translation Chatbot")
st.caption("Upload a PDF and translate it into one of the world's top 30 languages.")

# Check for API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    st.error(
        "GROQ_API_KEY not found. Please create a `.env` file in this folder with:\n\n"
        "```\nGROQ_API_KEY=your_groq_api_key_here\n```"
    )
    st.stop()

upload_file = st.file_uploader(
    "Upload a PDF",
    type=["pdf"],
    help="Limit 200MB per file · PDF",
)

selected_language = st.selectbox("Select a language", list(languages.keys()))

if upload_file is not None:
    col1, col2 = st.columns([4, 1])
    with col1:
        st.write(f"📄 **{upload_file.name}**  ·  {upload_file.size / 1024:.1f} KB")
    with col2:
        if st.button("✕", help="Clear file"):
            st.rerun()

    process_button = st.button("Process PDF", type="primary", use_container_width=False)

    if process_button:
        with st.spinner("Processing..."):
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(upload_file.getvalue())
                tmp_path = tmp.name

            try:
                # Extract text
                text = extract_text(tmp_path)

                if not text or not text.strip():
                    st.warning(
                        "No extractable text found in this PDF. "
                        "It may be image-based / scanned. Try an OCR tool first."
                    )
                    st.stop()

                # Split into chunks
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1600,
                    chunk_overlap=20,
                )
                text_chunks = text_splitter.split_text(text)

                # Setup Groq LLM via OpenAI-compatible endpoint
                llm = ChatOpenAI(
                    model="openai/gpt-oss-20b",
                    temperature=0,
                    api_key=GROQ_API_KEY,
                    base_url="https://api.groq.com/openai/v1",
                )

                prompt = PromptTemplate(
                    input_variables=["text", "language"],
                    template=(
                        "You are a professional translator. Translate the following text into {language}. "
                        "Preserve the original meaning, tone, paragraph structure, and formatting as closely as possible. "
                        "Do not add any explanations, notes, or commentary — output only the pure translated text.\n\n"
                        "Text to translate:\n{text}"
                    ),
                )
                chain = LLMChain(llm=llm, prompt=prompt)

                progress_bar = st.progress(0, text="Starting translation...")
                translated_chunks = []

                for i, chunk in enumerate(text_chunks):
                    result = chain.invoke(
                        {"text": chunk, "language": selected_language}
                    )
                    translated = result["text"] if isinstance(result, dict) else str(result)
                    translated_chunks.append(translated)
                    progress = (i + 1) / len(text_chunks)
                    progress_bar.progress(
                        progress,
                        text=f"Translating chunk {i + 1} of {len(text_chunks)}...",
                    )

                full_translation = "\n\n".join(translated_chunks)

                st.subheader("Translated Text")
                st.text_area(
                    label="Translation",
                    value=full_translation,
                    height=400,
                    label_visibility="collapsed",
                )

                # --- Create downloadable PDF with Unicode support ---
                windows_fonts = os.path.join(
                    os.environ.get("WINDIR", r"C:\Windows"), "Fonts"
                )
                font_candidates = [
                    os.path.join(
                        windows_fonts, "arial.ttf"
                    ),
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
                    "/System/Library/Fonts/Supplemental/Arial.ttf",
                ]
                font_path = next(
                    (path for path in font_candidates if os.path.isfile(path)),
                    None,
                )
                if font_path is None:
                    raise RuntimeError(
                        "No Unicode TrueType font was found. Install DejaVu Sans "
                        "or make Arial available to generate the PDF."
                    )

                class UnicodePDF(FPDF):
                    def footer(self):
                        self.set_y(-15)
                        self.set_font("Unicode", size=8)
                        self.set_text_color(128)
                        self.cell(0, 10, f"Page {self.page_no()}", align="C")

                pdf = UnicodePDF()
                pdf.set_auto_page_break(auto=True, margin=15)
                pdf.add_page()
                pdf.add_font("Unicode", "", font_path)
                pdf.set_font("Unicode", size=11)

                for paragraph in full_translation.split("\n"):
                    if paragraph.strip() == "":
                        pdf.ln(6)
                    else:
                        pdf.multi_cell(0, 7, paragraph)
                    pdf.ln(2)

                pdf_bytes = bytes(pdf.output())

                st.download_button(
                    label="Download processed PDF",
                    data=pdf_bytes,
                    file_name=f"translated_{selected_language.lower().replace(' ', '_').replace('(', '').replace(')', '')}.pdf",
                    mime="application/pdf",
                    type="primary",
                )

                st.download_button(
                    label="Download as Text (.txt)",
                    data=full_translation.encode("utf-8"),
                    file_name=f"translated_{selected_language.lower().replace(' ', '_').replace('(', '').replace(')', '')}.txt",
                    mime="text/plain",
                )

                progress_bar.progress(1.0, text="Translation complete!")
                st.success("Done! You can download the translated document above.")

            except Exception as e:
                st.error(f"An error occurred while processing: {str(e)}")
                st.exception(e)
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
else:
    st.info("👆 Upload a PDF file to get started.")