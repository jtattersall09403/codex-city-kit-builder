"""Our own pictures are gone over square by square, and nothing wrong in them is handed over (tools/ownlook.py)."""
import json, sys
from pathlib import Path
import pytest
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import ownlook


def test_a_look_is_whole_honest_and_of_this_picture(tmp_path):
    a = tmp_path/'a.jpg'; Image.new('RGB', (1600, 900), (90, 80, 60)).save(a); t = tmp_path/'studies'; t.mkdir(); d = tmp_path/'look'
    assert len(ownlook.cut(d, [a])) == 4
    with pytest.raises(SystemExit): ownlook.keep(d, t/'studies.json', 'Loft')                     # nothing was written in it
    f = json.loads((d/'own.json').read_text())
    for r in f['squares']: r.update(shows='a boarded wall', wrong=[])
    f['squares'][3]['wrong'] = ['the sack is a plain block']; (d/'own.json').write_text(json.dumps(f))
    assert ownlook.keep(d, t/'studies.json', 'Loft') == ['1 A4: the sack is a plain block']
    row = dict(of=['Loft'], close='close/Loft.json'); assert ownlook.faults('Loft', t, row) == ['wrong in our own picture, 1 A4: the sack is a plain block']
    f['squares'][3]['wrong'] = []; (d/'own.json').write_text(json.dumps(f)); assert ownlook.keep(d, t/'studies.json', 'Loft') == [] == ownlook.faults('Loft', t, row)
    assert 'views' in ownlook.faults('Loft', t, row, 3)[0] and 'never' in ownlook.faults('Hall', t, row)[0]
    (t/'close').mkdir(); (t/'close/Loft.json').write_text(json.dumps(dict(renders_sha=['another']))); assert 'not among' in ownlook.faults('Loft', t, row)[0]
    Image.new('RGB', (1600, 900), (9, 8, 6)).save(a)
    with pytest.raises(SystemExit): ownlook.keep(d, t/'studies.json', 'Loft')                     # the picture has changed since


def test_a_small_picture_is_refused(tmp_path):
    Image.new('RGB', (800, 450)).save(tmp_path/'a.jpg')
    with pytest.raises(SystemExit): ownlook.cut(tmp_path/'look', [tmp_path/'a.jpg'])
