"""The Imperial Workings kit's own round things."""
import sys
from pathlib import Path

import pytest

pytest.importorskip('mapbox_earcut')


def test_the_roots_logs_pipes_and_toadstools_of_the_imperial_workings_look_out():
    pytest.importorskip('scipy')
    pytest.importorskip('embreex')
    root = Path(__file__).resolve().parents[1]; code = "import sys; sys.path[:0]=['kits/imperial-workings','kits/core']\nimport dress, drift\nfrom lite import winding\nfor m in (dress.roots(), dress.wallroots(), dress.boughroot(), dress.greatroot(), dress.log(), dress.pipe('run'), dress.pipe('riser'), drift.toadstool()): print(winding.inward(m))"
    import subprocess
    r = subprocess.run([sys.executable, '-c', code], cwd=root, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-600:]; assert set(r.stdout.split('\n')) == {'[]', ''}, r.stdout
