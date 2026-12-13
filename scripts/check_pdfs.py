import os
import fitz  # pymupdf

lit_dir = "literature"
indexed_db = ".lit_index/books.db"

print("Checking PDF files in literature/ for text layer...")
print("="*60)

pdf_files = [f for f in os.listdir(lit_dir) if f.endswith('.pdf')]
print(f"Total PDF files: {len(pdf_files)}")
print()

for fname in sorted(pdf_files):
    fpath = os.path.join(lit_dir, fname)
    try:
        doc = fitz.open(fpath)
        pages_with_text = 0
        total_pages = len(doc)
        for page in doc:
            text = page.get_text("text").strip()
            if text:
                pages_with_text += 1
        doc.close()
        
        if pages_with_text > 0:
            print(f"✓ {fname}: {pages_with_text}/{total_pages} pages have text")
        else:
            print(f"○ {fname}: {total_pages} pages - scanned/no text layer")
    except Exception as e:
        print(f"✗ {fname}: Error - {e}")

print()
print("If any PDF has text, run index_literature.py to add them.")
