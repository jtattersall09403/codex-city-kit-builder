"""A kit is not handed over while a scene or a room has no study, or falls short of it (tools/studied.py)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import studied


def test_a_later_place_owes_its_studies_too(tmp_path):
    (tmp_path/'cities/mill/studies').mkdir(parents=True); assert 'no study' in studied.check('mill', tmp_path)[0]; assert studied.check('thorn', tmp_path) == []
    (tmp_path/'cities/mill/studies/afar.jpg').write_text(''); assert 'afar' in studied.check('mill', tmp_path)[0]


def test_each_scene_and_room_is_held_against_a_study(tmp_path, monkeypatch):
    c = tmp_path/'cities/show-x'; s = tmp_path/'docs/identities/x/studies'; c.mkdir(parents=True); s.mkdir(parents=True)
    (c/'scenes.json').write_text(json.dumps(dict(scenes=[dict(id='mill', rooms=['Loft'])])))
    assert len(studied.check('show-x', tmp_path)) == 2
    (s/'mill.jpg').write_text(''); (c/'pair.jpg').write_text('')
    row = dict(of=['mill', 'Loft'], picture='mill.jpg', against='cities/show-x/pair.jpg', verdict='short', says='bare walls')
    put = lambda **k: (s/'studies.json').write_text(json.dumps([row | k]))
    import ownlook as o; real = o.faults; monkeypatch.setattr(o, 'faults', lambda *a: []); put(); assert studied.check('show-x', tmp_path) == ['mill, Loft: still short of its study: bare walls']
    put(verdict='equal'); assert 'square by square' in studied.check('show-x', tmp_path)[0]; monkeypatch.setattr(o, 'faults', real)
    import closeup, ownlook; monkeypatch.setattr(closeup, 'faults', lambda *a: []); assert 'gone over' in studied.check('show-x', tmp_path)[0]
    put(verdict='equal', passed='2027-01-01'); assert studied.check('show-x', tmp_path) == []        # passed before the look came in: done
    put(verdict='equal', passed='2027-01-02'); assert 'gone over' in studied.check('show-x', tmp_path)[0]
    put(passed='2027-01-01'); assert 'still short' in studied.check('show-x', tmp_path)[0]
    monkeypatch.setattr(ownlook, 'faults', lambda *a: []); put(verdict='equal'); assert studied.check('show-x', tmp_path) == []
    put(verdict='equal', against='gone.jpg'); assert 'side by side' in studied.check('show-x', tmp_path)[0]
    put(verdict='equal', picture=None, dropped='three weak tries'); assert studied.check('show-x', tmp_path) == []
