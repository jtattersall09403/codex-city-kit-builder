"""Regression tests for show-woven-floating's local scene cache."""
from pathlib import Path
import subprocess
import sys


def test_scene_cache(tmp_path):
    # place imports the show's stock module by its short name. Isolate those imports.
    folder = Path(__file__).resolve().parents[1] / 'cities/show-woven-floating'
    subprocess.run([sys.executable, '-c', """
from pathlib import Path
import sys
import numpy as np
from place import cached_scene, save_scene
path = Path(sys.argv[1])/'example.scene.pkl'
sig = b'a'*40
data = np.tile(np.arange(256, dtype=float), 32)
assert cached_scene(path, sig) is None
path.write_bytes(b'old format')
assert cached_scene(path, sig) is None
save_scene(path, sig, data)
assert path.stat().st_size < data.nbytes
assert cached_scene(path, b'b'*40) is None
np.testing.assert_array_equal(cached_scene(path, sig), data)
path.write_bytes(path.read_bytes()[:-7])
assert cached_scene(path, sig) is None
save_scene(path, sig, data[:2])
np.testing.assert_array_equal(cached_scene(path, sig), data[:2])
assert list(path.parent.iterdir()) == [path]
""", str(tmp_path)], cwd=folder, check=True)
