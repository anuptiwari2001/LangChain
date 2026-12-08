import os
import json
import streamlit as st
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

STYLES = ["Casual", "Informative", "Witty", "Sarcastic",
          "Professional", "Friendly", "Academic", "Conversational", "Persuasive"]

SYSTEM_PROMPT = """You are an expert SEO content writer.
Return ONLY valid JSON in this exact structure:
{
  "seo_title": "150 chars max, includes primary keyword",
  "meta_description": "300 chars max, includes keyword and a CTA",
  "primary_keyword": "main keyword",
  "secondary_keywords": ["kw1", "kw2", "kw3", "kw4", "kw5"],
  "h1": "Main heading",
  "h2_sections": ["Section 1", "Section 2", "Section 3"],
  "content_outline": "2-20 sentence summary of the article",
  "slug": "url-friendly-slug"
}"""


def generate(keyword, style, words):
    if not API_KEY:
        st.error("Add GROQ_API_KEY to your .env file.")
        st.stop()
    client = Groq(api_key=API_KEY)
    res = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": (
                f"Write an SEO content brief for: '{keyword}'. "
                f"Writing style: {style}. Target length: {words} words."
            )},
        ],
        temperature=0.7,
        max_tokens=4000,  # extra room: gpt-oss "thinks" before answering
        response_format={"type": "json_object"},
    )
    text = (res.choices[0].message.content or "").strip()
    if not text:
        raise ValueError("Empty response from Groq.")
    return json.loads(text)


# ============ UI ============
st.set_page_config(page_title="SEO Article Writer", layout="centered")
st.title("SEO Article Writer")

keyword = st.text_input("Enter a keyword:", placeholder="e.g., Computer vision tools")
style = st.selectbox("Select writing style:", STYLES, index=2)
words = st.slider("Select word count:", 300, 1000, 300, step=100)

if st.button("Generate Article"):
    if not keyword.strip():
        st.warning("Please enter a keyword.")
    else:
        with st.spinner("Generating..."):
            try:
                a = generate(keyword, style, words)
            except json.JSONDecodeError:
                st.error("AI returned invalid JSON. Try again.")
                st.stop()
            except Exception as e:
                st.error(f"Error: {e}")
                st.stop()

        st.subheader("SEO Brief")
        st.markdown(f"**Title:** {a.get('seo_title', 'N/A')}")
        st.markdown(f"**Slug:** `/{a.get('slug', 'N/A')}`")
        st.markdown(f"**Meta description:** {a.get('meta_description', 'N/A')}")
        st.markdown(f"**Primary keyword:** `{a.get('primary_keyword', 'N/A')}`")
        st.markdown(f"**Secondary keywords:** {', '.join(a.get('secondary_keywords', []))}")
        st.markdown(f"**H1:** {a.get('h1', 'N/A')}")
        for i, h2 in enumerate(a.get("h2_sections", []), 1):
            st.markdown(f"- **H2.{i}:** {h2}")
        st.markdown(f"**Outline:** {a.get('content_outline', 'N/A')}")

        st.download_button("Download as JSON",
                           json.dumps(a, indent=2, ensure_ascii=False),
                           "seo_brief.json", "application/json")