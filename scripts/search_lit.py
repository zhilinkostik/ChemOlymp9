#!/usr/bin/env python3
"""Search the literature FTS5 index for olympiad-related queries.

Returns at most 6 short fragments (trimmed to ~800 chars around matches)
with book name and page number.

Usage: python3 scripts/search_lit.py "запрос" --limit 6
"""

from pathlib import Path
import sys
import sqlite3
import argparse

DB_PATH = Path(".lit_index/books.db")


def search(query: str, limit: int = 6) -> list[dict]:
    """Search the FTS5 index and return results."""
    if not DB_PATH.exists():
        print(f"Database {DB_PATH} not found. Run index_literature.py first.")
        return []

    conn = sqlite3.connect(str(DB_PATH))
    # Use FTS5 search
    cursor = conn.execute(
        "SELECT book, page, content FROM pages WHERE pages MATCH ? LIMIT ?",
        (query, limit)
    )
    results = []
    for row in cursor:
        book, page, content = row
        # Trim content to ~800 chars around matched words
        # FTS5 returns ranked results; we'll just trim the content
        words = content.split()
        if len(words) > 400:
            # Show 400 words before and after the match context
            # Since we don't have exact match positions, show first 400 words
            trimmed = " ".join(words[:400]) + " ..."
        else:
            trimmed = content
        results.append({
            "book": book,
            "page": page,
            "content": trimmed[:800]
        })
    conn.close()
    return results


def main():
    parser = argparse.ArgumentParser(description="Search literature index")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--limit", type=int, default=6, help="Max results")
    args = parser.parse_args()

    results = search(args.query, args.limit)

    if not results:
        print("No results found.")
        return

    for i, r in enumerate(results, 1):
        print(f"--- Result {i} ---")
        print(f"Book: {r['book']}")
        print(f"Page: {r['page']}")
        print(f"Content: {r['content']}")
        print()


if __name__ == "__main__":
    main()