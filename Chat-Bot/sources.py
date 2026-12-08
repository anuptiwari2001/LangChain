"""Loaders + retrieval for PDFChat (PDF book, blog, SQLite database)."""
import re
import sqlite3
import tempfile

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from rank_bm25 import BM25Okapi

CHUNK, OVERLAP = 1200, 200


def _tokens(text):
    return re.findall(r"\w+", text.lower())


def split(text, size=CHUNK, overlap=OVERLAP):
    text = re.sub(r"\s+", " ", text).strip()
    return [text[i:i + size] for i in range(0, len(text), size - overlap)] if text else []


# ── Retrieval index (works for books of any length) ─────
class Index:
    def __init__(self, chunks):
        """chunks: list of (label, text), e.g. ("p.12", "...")"""
        if not chunks:
            raise ValueError("No readable text found (scanned PDF or empty page?).")
        self.chunks = chunks
        self.bm25 = BM25Okapi([_tokens(t) for _, t in chunks])

    def search(self, query, k=6):
        scores = self.bm25.get_scores(_tokens(query))
        top = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)[:k]
        return [self.chunks[i] for i in sorted(top)]  # keep reading order


# ── PDF ─────────────────────────────────────────────────
def load_pdf(file):
    pages = PdfReader(file).pages
    return Index([(f"p.{n}", c) for n, p in enumerate(pages, 1)
                  for c in split(p.extract_text() or "")])


# ── Blog ────────────────────────────────────────────────
def load_blog(url):
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else url
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        tag.decompose()
    root = soup.find("article") or soup.find("main") or soup.body or soup
    chunks = [(f"part {i}", c) for i, c in enumerate(split(root.get_text(" ", strip=True)), 1)]
    return title, Index(chunks)


# ── SQLite (always opened read-only) ────────────────────
def _connect(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def save_db(data: bytes):
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        f.write(data)
    return f.name


def db_schema(path):
    con = _connect(path)
    try:
        objs = con.execute("SELECT name, sql FROM sqlite_master "
                           "WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'").fetchall()
        out = []
        for name, sql in objs:
            rows = con.execute(f'SELECT * FROM "{name}" LIMIT 3').fetchall()
            out.append(f"{sql}\n-- sample rows: {str(rows)[:500]}")
        return "\n\n".join(out)
    finally:
        con.close()


def run_sql(path, sql, limit=50):
    sql = sql.strip().rstrip(";")
    if ";" in sql or not re.match(r"(?is)^(select|with)\b", sql):
        raise ValueError("Only a single read-only SELECT query is allowed.")
    con = _connect(path)
    try:
        cur = con.execute(sql)
        return [d[0] for d in cur.description], cur.fetchmany(limit)
    finally:
        con.close()
