"""A kit's latest score stands in its row of the register, put there by the tool that kept the reading (tools/scores.py)."""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import closeup  # noqa: E402
import scores  # noqa: E402


def show(t):
    """A kit repository with one show: a scene, a room, and a kit whose folder it is."""
    (t/'cities/show-x').mkdir(parents=True); (t/'kits').mkdir(); d = t/'docs/identities/x/studies'; d.mkdir(parents=True)
    (t/'cities/show-x/scenes.json').write_text(json.dumps(dict(scenes=[dict(id='mill', rooms=['Loft', 'Cellar'])])))
    (t/'kits/register.json').write_text(json.dumps(dict(kits=[dict(id='mills', folders=['cities/show-x']), dict(id='other', folders=['cities/y'])])))
    closeup.write(d/'studies.json', [dict(of=['mill'], picture='mill.jpg'), dict(of=['Loft'], picture='mill.jpg'), dict(of=['Cellar'], picture='mill.jpg')])
    Image.new('RGB', (1344, 756), (90, 90, 90)).save(d/'mill.jpg'); Image.new('RGB', (1600, 900), (60, 60, 60)).save(t/'r.png')
    return d


def read(t, d, name, whole, rest):
    """A reader goes over `name` and the reading is kept, as it always is: by closeup.keep."""
    w = t/name; closeup.cut(w, d/'mill.jpg', [t/'r.png']); f = closeup.form(w)
    for r in f['squares']: r.update(shows='a carved arch', ours=[1, 1, 5, 5], there='our arch', says='ours has as deep a moulding', score=rest)
    f['whole'] = dict(says='ours is as rich as the study', score=whole); closeup.write(w/'form.json', f); closeup.keep(w, d/'studies.json', [name])


def test_keeping_a_reading_puts_the_score_in_the_register(tmp_path, monkeypatch):
    monkeypatch.setattr(closeup, 'ROOT', tmp_path); monkeypatch.setattr(scores.told, '__defaults__', (tmp_path,)); d = show(tmp_path)
    row = lambda: json.loads((tmp_path/'kits/register.json').read_text())['kits'][0].get('score')
    assert scores.of('show-x', tmp_path) is None and scores.faults('show-x', tmp_path) == []          # nothing read: nothing to say
    read(tmp_path, d, 'mill', 96, 97); assert (row()['is'], row()['passed'], row()['of'], row()['unread']) == (96, 1, 3, ['Loft', 'Cellar'])
    read(tmp_path, d, 'Loft', 90, 80); s = row(); assert (s['is'], s['short']) == (88, {'Loft': 80}) and not scores.at_bar(s) and 'UNDER 95' in scores.words(s)
    assert scores.faults('show-x', tmp_path) == [] and 'score' not in json.loads((tmp_path/'kits/register.json').read_text())['kits'][1]
    read(tmp_path, d, 'Loft', 95, 99); read(tmp_path, d, 'Cellar', 97, 96); assert scores.at_bar(row()) and row()['short'] == {}


def test_a_score_that_fell_behind_its_readings_is_found(tmp_path, monkeypatch):
    monkeypatch.setattr(closeup, 'ROOT', tmp_path); monkeypatch.setattr(scores.told, '__defaults__', (tmp_path,)); d = show(tmp_path); read(tmp_path, d, 'mill', 90, 90)
    p = tmp_path/'kits/register.json'; r = json.loads(p.read_text()); r['kits'][0]['score']['is'] = 99; p.write_text(json.dumps(r))
    assert 'latest score' in scores.faults('show-x', tmp_path)[0]
    assert scores.write('show-x', tmp_path) == ['mills'] and scores.faults('show-x', tmp_path) == []
    r['kits'][0]['folders'] = []; p.write_text(json.dumps(r)); assert 'no kit in the register' in scores.faults('show-x', tmp_path)[0]


def test_a_kit_nobody_read_says_so():
    assert 'NEVER SCORED' in scores.words(None) and not scores.at_bar(None)
    assert scores.at_bar({'is': 97, 'at': '2026-12-26', 'from': 'its place'}) and not scores.at_bar({'is': 90, 'at': '2026-12-26', 'from': 'its place'})


def test_every_score_in_the_register_is_its_latest_reading():
    for c in sorted((scores.ROOT/'cities').glob('*/scenes.json')): assert scores.faults(c.parent.name) == []
