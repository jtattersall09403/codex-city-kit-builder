"""A hand-over lacks nothing a stranger should have seen: each big piece and room in a picture, each picture read, each fault cured."""
import json
import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import handover as H

FURNISHED = json.dumps(dict(things=[dict(id='bed', role='bed', piece='dunmer bed')], no_loose='nothing would stay in it'))


def test_a_fort_left_out_of_the_pictures_is_caught(tmp_path, monkeypatch):
    (tmp_path / 'bases.json').write_text(json.dumps({'Hall': {'obnd': [-300, -300, 0, 300, 300, 500]}, 'Jar': {'obnd': [-20, -20, 0, 20, 20, 40]}}))
    (tmp_path / 'refs.jsonl').write_text('\n'.join(json.dumps(r) for r in (
        dict(id='town', key='Hall', section='town', pos=[1000, 0, 0]), dict(id='jar', key='Jar', section='town', pos=[9000, 0, 0]),
        dict(id='fort', key='Hall', section='fort', pos=[90000, 0, 0]))))
    (tmp_path / 'rooms/Cellar').mkdir(parents=True); (tmp_path / 'rooms/Cellar/room.json').write_text('{}')
    (tmp_path / 'rooms/Cellar/furnish.json').write_text(FURNISHED)
    run = lambda *a: H.main([a[0], str(tmp_path), *a[1:]])
    assert run('check') and H.faults(tmp_path)[0].startswith('no pictures')
    run('add', '--picture', 'g/a.jpg', '--eye=-500,0,100', '--look', '1000,0,100')
    assert [f.split(':')[0] for f in H.faults(tmp_path)] == ['in no picture', 'room in no picture', 'g/a.jpg']
    run('add', '--picture', 'g/b.jpg', '--eye', '1270,0,2', '--look', '1285,0,2', '--origin', '0,0'); run('add', '--picture', 'g/c.jpg', '--room', 'Cellar')
    run('read', 'a.jpg', 'good'); run('read', 'c.jpg', 'good'); run('read', 'b.jpg', 'basic', 'the fort wall is one flat colour')
    assert H.faults(tmp_path) == ['g/b.jpg: basic: the fort wall is one flat colour']
    run('cured', 'b.jpg', 'its stone has joints', '--picture', 'g/b2.jpg'); assert H.faults(tmp_path) == ['g/b2.jpg: no stranger has read it']
    run('read', 'b2.jpg', 'basic', 'the joints are drawn on'); assert run('check')                 # its cost was never counted
    monkeypatch.setattr(H, 'costs', lambda *a: []); assert not run('check')                        # it was cured once: what is left is taste
    run('read', 'c.jpg', 'broken', 'a chair floats'); assert len(H.faults(tmp_path)) == 1
    run('cured', 'c.jpg', 'set down', '--picture', 'g/c2.jpg'); run('read', 'c2.jpg', 'basic', 'bare walls')
    assert H.faults(tmp_path) == []                                     # one in three reads as good: no gate
    run('read', 'c2.jpg', 'broken', 'a hole'); run('meant', 'c2.jpg', 'brief, 4: a hole'); assert len(H.faults(tmp_path)) == 1     # broken is cured, never answered
    with pytest.raises(SystemExit): run('left', 'c2.jpg', 'it is small')                                  # only the lead's ruling, with its date
    with pytest.raises(SystemExit): run('left', 'c2.jpg', 'lead, 2026-12-24: a small hole at the back')   # and never for a hole
    run('left', 'c2.jpg', 'lead, 2026-12-24: slivers behind the beams, seen from one spot'); assert H.faults(tmp_path) == []
    run('read', 'c2.jpg', 'good'); (tmp_path / 'refs.jsonl').open('a').write('\n' + json.dumps(dict(id='gate', key='Hall', section='gate', pos=[-90000, 0, 0])))
    assert run('check') and not run('check', '--rooms')                 # the outside is another branch's to hand over


def test_the_session_reads_its_own_pictures(tmp_path, capsys):
    (tmp_path / 'bases.json').write_text('{}'); (tmp_path / 'rooms/Inn').mkdir(parents=True); (tmp_path / 'rooms/Inn/room.json').write_text('{}')
    (tmp_path / 'rooms/Inn/furnish.json').write_text(FURNISHED)
    run = lambda *a: H.main([a[0], str(tmp_path), *a[1:]])
    run('add', '--picture', 'g/inn.jpg', '--room', 'Inn', '--kind', 'inn', '--what', 'hard to light'); capsys.readouterr()
    run('reader'); said = capsys.readouterr().out
    assert 'inn.jpg: inn' in said and '25% (14%)' in said and 'hard to light' not in said
    (tmp_path / 'r.txt').write_text('Here:\n{"picture": "inn.jpg", "read": "basic", "says": "An inn. The bar is a plain box."}\n')
    run('rows', str(tmp_path / 'r.txt'))
    assert H.faults(tmp_path)[0] == 'g/inn.jpg: basic: An inn. The bar is a plain box.'
    run('meant', 'inn.jpg', 'the bar is a stand-in for the held one'); assert not run('check')


def test_rooms_beside_the_draft_folder_are_asked_for_too(tmp_path):
    d = tmp_path / 'draft'; d.mkdir(); (d / 'bases.json').write_text('{}'); (tmp_path / 'rooms').mkdir(); (tmp_path / 'rooms/Cellar.json').write_text('{}')
    assert 'room in no picture: Cellar' in H.faults(d)
    assert H.main(['add', str(d), '--picture', 'g/c.jpg', '--room', 'Cellar']) == 1          # it stands bare
    (tmp_path / 'rooms/furnish').mkdir(); (tmp_path / 'rooms/furnish/Cellar.json').write_text(json.dumps(dict(things=[dict(id='cask', piece='store barrel', role='store')])))
    (tmp_path / 'rooms/loose').mkdir(); (tmp_path / 'rooms/loose/Cellar.json').write_text(json.dumps(dict(loose=[dict(edid='GlazedCup01', on='cask')])))
    assert H.main(['add', str(d), '--picture', 'g/c.jpg', '--room', 'Cellar']) == 0; H.main(['read', str(d), 'c.jpg', 'good'])
    assert H.faults(d) == []


def test_the_walk_is_told_and_fails_nothing(tmp_path, capsys, monkeypatch):
    from lite import walked
    H.walk(tmp_path); assert 'not made' in capsys.readouterr().out
    (tmp_path / 'refs.jsonl').write_text(''); (tmp_path / 'Data').mkdir()
    monkeypatch.setattr(walked, 'main', lambda a: print('a solid hangs in the way') or 27)
    H.walk(tmp_path); assert 'a solid hangs' in capsys.readouterr().out
    monkeypatch.setattr(walked, 'main', lambda a: 1 / 0)
    H.walk(tmp_path); assert 'ZeroDivisionError' in capsys.readouterr().out
