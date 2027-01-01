"""Several painters that want one scan at once each read it whole."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from sheets import field  # noqa: E402


def _read(a):
    p, url = a
    with Image.open(field.fetched(p, url)) as im: im.load(); return im.size


def test_many_at_once(tmp_path):
    src = tmp_path/'src.jpg'; Image.effect_noise((1500, 1500), 90).save(src, quality=95); out = tmp_path/'in/scan.jpg'
    with ProcessPoolExecutor(4) as ex: assert set(ex.map(_read, [(out, src.as_uri())]*8)) == {(1500, 1500)}
    assert [p.name for p in out.parent.iterdir()] == ['scan.jpg']


def test_a_broken_file_never_takes_the_place(tmp_path):
    src = tmp_path/'src.jpg'; Image.effect_noise((600, 600), 90).save(src); src.write_bytes(src.read_bytes()[:4000])
    with pytest.raises(OSError): field.fetched(tmp_path/'scan.jpg', src.as_uri())
    assert not (tmp_path/'scan.jpg').exists()
