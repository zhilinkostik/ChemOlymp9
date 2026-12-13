import sys
from pathlib import Path

p = Path(sys.argv[1])
new_block = sys.stdin.read().strip()
text = p.read_text(encoding="utf-8")

marker = "## Олимпиадные нюансы (РЭ 9 класс)"
if marker in text:
    idx = text.index(marker)
    end_idx = text.find("\n## См. также:", idx)
    if end_idx != -1:
        text = text[:idx].rstrip() + "\n\n" + text[end_idx:].lstrip()
    else:
        text = text[:idx].rstrip()

if "## См. также:" in text:
    text = text.replace("## См. также:", new_block + "\n\n## См. также:", 1)
else:
    text = text.rstrip() + "\n\n" + new_block + "\n"

p.write_text(text, encoding="utf-8")
print("OK:", p, "строк:", len(text.splitlines()))
