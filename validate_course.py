#!/usr/bin/env python3
"""Структурная проверка курса и многошагового банка ChemOlymp 9."""
import json
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'data' / 'course.json').read_text(encoding='utf-8'))
assert len(DATA.get('notes', [])) >= 20
assert len(DATA.get('practical_cards', [])) >= 30
assert len(DATA.get('trivial', [])) >= 100
assert len(DATA.get('colors', [])) >= 50
assert len(DATA.get('inorganic_topics', [])) == 9
assert len(DATA.get('physchem_topics', [])) == 7
for note in DATA['notes']:
    assert note.get('title') and note.get('blocks')
    assert (ROOT / 'notes' / note['file']).is_file(), note['file']
tasks = DATA.get('inorganic_tasks', []) + DATA.get('physchem_tasks', [])
ids = [t['id'] for t in tasks]
assert len(ids) == len(set(ids)), 'Повторяются ID задач'
for t in tasks:
    assert t.get('section') and t.get('subtopic') and t.get('legend') and t.get('source'), t.get('id')
    assert 4 <= len(t['steps']) <= 6, t['id']
    for i, st in enumerate(t['steps'], 1):
        assert st['step_number'] == i, t['id']
        assert 'answer' in st and 'solution' in st, (t['id'], i)
        if st.get('type') == 'substances':
            assert st.get('fields') and all(f.get('label') and f.get('answer') for f in st['fields']), (t['id'], i)
for card in DATA['practical_cards']:
    for field in ('id', 'name', 'formula', 'visual_description', 'accepted_answers', 'explanation', 'fallback_color'):
        assert card.get(field), (card.get('id'), field)
counts = Counter((t['section'], t['subtopic']) for t in tasks)
print(f"OK: {len(DATA['notes'])} глав, {sum(len(n['blocks']) for n in DATA['notes'])} теоретических блоков, {len(DATA['practical_cards'])} практических карточек")
print(f"Многошаговые задачи: {len(DATA.get('inorganic_tasks', []))} неорганика + {len(DATA.get('physchem_tasks', []))} физхимия")
for sec, topics in [('Неорганическая химия', DATA['inorganic_topics']), ('Физическая химия 9 класс', DATA['physchem_topics'])]:
    for topic in topics:
        n=counts[(sec,topic)]
        print(f"  {sec} / {topic}: {n}")
print('Структура проверена. Проверка химической корректности уравнений и решений должна выполняться отдельно.')
