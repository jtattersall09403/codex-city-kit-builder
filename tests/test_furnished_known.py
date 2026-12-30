"""A goods row may name anything one can carry, not only the chosen list: both ways into tools/furnished.py agree."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import furnished  # noqa: E402


def test_faults_and_bare_know_the_same_things():
    outside = sorted(furnished.takeable()-set(furnished.held()))[0]
    room = dict(things=[dict(id='t', role='table', piece='small table'), dict(id='g', role='goods', items=[outside])])
    order = [dict(space='Room', made_by='x.py:room')]
    assert not [w for w in furnished.bare(room) if outside in w]
    assert not [w for w in furnished.faults({'Room': room}, order, {}) if outside in w]


def test_a_book_chosen_by_its_title_may_be_laid():
    import json
    first = json.loads((furnished.ROOT/'kits/core/furnish/books.jsonl').read_text(encoding='utf-8').splitlines()[0])
    assert first['id'] in furnished.takeable()
