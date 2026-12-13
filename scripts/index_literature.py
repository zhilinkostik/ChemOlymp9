#!/usr/bin/env python3
"""Index literature folder into SQLite FTS5 database.

Scans `literature/` for PDF, TXT, MD, DOCX files, splits text by pages,
and stores in .lit_index/books.db with VIRTUAL TABLE pages USING fts5(book, page, content).

For scanned PDFs (.djvu D) or files without text layer, logs them and skips.
"""

import os
import re
import sqlite3
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(filename="index_lit.log", level=logging.INFO,
                    format="%(asctime)s - %(message)s")

logger = logging.getLogger(__name__)

LIT_DIR = Path("literature")
DB_PATH = Path(".lit_index/books.db")


def ensure_db_dir():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def init_db():
    ensure_db_dir()
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        "CREATE VIRTUAL TABLE pages USING fts5(book, page, content)"
    )
    conn.commit()
    conn.close()


def extract_text_from_pdf(path: Path) -> tuple[str, bool]:
    """Try to extract text from PDF.

    Returns (full_text, has_text_layer).
    Tries fitz (pymupdf), then pypdf, then pdftotext subprocess.
    If no text can be extracted, returns ("", False).
    """
    # Try fitz (pymupdf)
    try:
        import fitz
        text_parts = []
        doc = fitz.open(str(path))
        has_text = False
        for i, page in enumerate(doc, start=1):
            t = page.get_text("text")
            if t.strip():
                has_text = True
                text_parts.append(t)
        if text_parts:
            return "\n".join(text_parts), has_text
    except ImportError:
        pass

    # Try pypdf
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        text_parts = []
        has_text = False
        for i, page in enumerate(reader.pages, start=1):
            t = page.extract_text()
            if t and t.strip():
                has_text = True
                text_parts.append(t)
        if text_parts:
            return "\n".join(text_parts), has_text
    except Exception:
        pass

    # Try pdftotext subprocess
    try:
        import subprocess
        result = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            capture_output=True, text=True, timeout=30
        )
        if result.stdout.strip():
            return result.stdout, True
    except Exception:
        pass

    return "", False


def extract_text_from_txt(path: Path) -> str:
    """Extract text from TXT/MD file."""
    return path.read_text(encoding="utf-8", errors="replace")


def split_into_pages(full_text: str) -> list[str]:
    """Split text into pages based on common page markers."""
    # Split on form pages: "N |" at start of line or "Страница N" etc.
    # Also split on double newlines followed by page-like patterns
    lines = full_text.split("\n")
    pages = []
    current_lines = []

    for line in lines:
        stripped = line.strip()
        # Heuristic: if line looks like a page number marker (just a number or "Стр. N")
        if re.match(r'^\d+$', stripped) or re.match(r'^Стр\.\s+\d+', stripped) or re.match(r'^Page\s+\d+', stripped, re.I):
            if current_lines:
                pages.append("\n".join(current_lines))
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        pages.append("\n".join(current_lines))

    # If no page markers detected, just return the whole text as one page
    if not pages:
        return [full_text] if full_text.strip() else []

    # Clean up empty pages
    pages = [p.strip() for p in pages if p.strip()]
    return pages


def index_file(filepath: Path, book_name: str):
    """Index a single file into the FTS5 database."""
    ext = filepath.suffix.lower()

    if ext == ".pdf":
        full_text, has_text_layer = extract_text_from_pdf(filepath)
        if not has_text_layer:
            logger.info(f"SKIP (no text layer): {filepath.name}")
            return 0
        pages = split_into_pages(full_text)
    elif ext in (".txt", ".md"):
        full_text = extract_text_from_txt(filepath)
        pages = split_into_pages(full_text)
    else:
        logger.info(f"SKIP (unsupported format): {filepath.name}")
        return 0

    if not pages:
        logger.info(f"EMPTY pages: {filepath.name}")
        return 0

    conn = sqlite3.connect(str(DB_PATH))
    # Insert each page
    for page_idx, page_content in enumerate(pages, start=1):
        # Clean content: remove excessive whitespace but keep meaningful text
        clean_content = " ".join(page_content.split())
        if len(clean_content) < 20:
            continue
        conn.execute(
            "INSERT INTO pages (book, page, content) VALUES (?, ?, ?)",
            (book_name, page_idx, clean_content)
        )
    conn.commit()
    conn.close()

    logger.info(f"INDEXED: {filepath.name} -> {len(pages)} pages")
    return len(pages)


def main():
    lit_dir = Path("literature")
    if not lit_dir.exists():
        print(f"Folder {lit_dir} not found. Nothing to index.")
        return

    init_db()

    total_books = 0
    total_pages = 0
    skipped = []

    # Walk literature folder
    for filepath in sorted(lit_dir.iterdir()):
        if not filepath.is_file():
            continue

        book_name = filepath.stem  # filename without extension
        ext = filepath.suffix.lower()

        if ext in (".pdf", ".txt", ".md", ".docx"):
            n_pages = index_file(filepath, book_name)
            total_books += 1
            total_pages += n_pages
        else:
            skipped.append(f"{filepath.name} (unsupported extension)")

    print(f"Indexing complete.")
    print(f"  Books indexed: {total_books}")
    print(f"  Total pages: {total_pages}")
    if skipped:
        print(f"  Skipped: {', '.join(skipped)}")


if __name__ == "__main__":
    main()