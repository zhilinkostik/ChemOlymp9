import json
import re
from pathlib import Path

ROOT = Path(".")
course_path = ROOT / "data" / "course.json"
data = json.loads(course_path.read_text(encoding="utf-8"))

def get_nuances(md_name: str) -> str:
    txt = (ROOT / "notes" / md_name).read_text(encoding="utf-8")
    marker = "## Олимпиадные нюансы (РЭ 9 класс)"
    if marker not in txt:
        return ""
    body = txt.split(marker, 1)[1]
    if "## См. также:" in body:
        body = body.split("## См. также:", 1)[0]
    return body.strip()

MAPPING = {
    "20-водород-и-гидриды.md": ["02-водород-и-гидриды.md"],
    "05-химия-щелочных-металлов.md": ["03-щелочные-металлы.md"],
    "06-химия-щелочноземельных-металлов.md": ["04-щелочноземельные-металлы.md"],
    "03-комплексные-соединения.md": ["05-комплексы-лиганды.md"],
    "07-бор-и-алюминий.md": ["06-бор-алюминий.md"],
    "08-углерод.md": ["08-углерод.md"],
    "09-кремний-и-тяжёлые-элементы-14-группы.md": ["09-кремний-14-группа.md"],
    "10-азот.md": ["10-азот.md"],
    "11-фосфор.md": ["11-фосфор.md"],
    "13-сера.md": ["13-сера.md"],
    "14-селен-теллур-и-полоний.md": ["14-селен-теллур-и-полоний.md"],
    "15-галогены-и-благородные-газы.md": ["15-галогены-и-благородные-газы.md"],
    "16-p-элементы-13-16-групп.md": ["07-ga-in-tl.md", "12-as-sb-bi.md"],
    "17-переходные-металлы-и-теория-кристаллического-поля.md": ["17-переходные-металлы-и-теория-кристаллического-поля.md"],
    "18-электролиз.md": ["18-электролиз.md"],
    "19-термодинамика-энтальпия-и-энтропия.md": ["19-термодинамика-энтальпия-и-энтропия.md"],
}

updated = 0
for note in data["notes"]:
    target_file = note["file"]
    if target_file in MAPPING:
        parts = [get_nuances(src) for src in MAPPING[target_file]]
        combined = "\n\n".join(p for p in parts if p)
        if combined:
            note["blocks"] = [b for b in note["blocks"] if not (isinstance(b, list) and b and b[0].startswith("Олимпиадные нюансы"))]
            note["blocks"].append(["Олимпиадные нюансы (РЭ 9 класс)", combined])
            updated += 1

NEW_CHAPTERS = [
    ("21-газовые-законы-и-смеси.md", "Газовые законы и газовые смеси", "Уравнение Менделеева–Клапейрона, средняя молярная масса, парциальные давления и газофазные равновесия."),
    ("22-кинетика-и-равновесие.md", "Химическая кинетика и равновесие", "Закон действующих масс, правило Вант-Гоффа, катализ, константа равновесия и принцип Ле Шателье."),
    ("23-растворы-и-кристаллогидраты.md", "Растворы, растворимость и кристаллогидраты", "Концентрации, коэффициент растворимости, выпадение кристаллогидратов при охлаждении и криоскопия."),
    ("24-ионные-равновесия-и-ph.md", "Ионные равновесия, pH и гидролиз", "Ионное произведение воды, расчёт pH сильных и слабых электролитов, гидролиз солей и буферные системы."),
]

existing_files = {n["file"] for n in data["notes"]}
added = 0
for fname, title, subtitle in NEW_CHAPTERS:
    if fname in existing_files:
        continue
    raw = (ROOT / "notes" / fname).read_text(encoding="utf-8")
    sections = re.split(r"\n## ", raw)
    blocks = []
    for sec in sections[1:]:
        lines = sec.strip().splitlines()
        b_title = lines[0].strip()
        b_body = "\n".join(lines[1:]).strip()
        blocks.append([b_title, b_body])
    data["notes"].append({
        "title": title,
        "subtitle": subtitle,
        "source": "Олимпиадная программа РЭ ВсОШ по физической химии (9 класс)",
        "blocks": blocks,
        "file": fname
    })
    added += 1

course_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Обновлено существующих глав: {updated}, добавлено новых глав по физхимии: {added}")
