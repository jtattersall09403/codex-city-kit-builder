import importlib.util, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
spec = importlib.util.spec_from_file_location('tools_export', Path(__file__).resolve().parents[1]/'tools/export.py'); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)          # by its path: a kit has an export.py too


def test_an_export_comes_back_by_its_hash_and_only_ours_is_sent(tmp_path):
    g = lambda at, *a: subprocess.run(['git', '-C', str(at), *a], check=True, capture_output=True)
    far, here = tmp_path/'far.git', tmp_path/'here'; far.mkdir(); here.mkdir(); g(far, 'init', '-q', '--bare'); g(here, 'init', '-q')
    for a in (('remote', 'add', 'origin', str(far)), ('config', 'user.name', 'a'), ('config', 'user.email', 'a@b'), ('commit', '-q', '--allow-empty', '-m', 'x')): g(here, *a)
    d = tmp_path/'Data'; m = d/'meshes/Argonia/X'; m.mkdir(parents=True); (m/'a.nif').write_bytes(b'one'); (d/'shell.npy').write_bytes(b'work')
    with pytest.raises(SystemExit, match='no cost.json'): E.push('x', d, here)
    cost = lambda n: (tmp_path/'cost.json').write_text('{"a": {"triangles": %d, "sheets": ["s"], "middle": [0, 0, 0], "radius": 9}}' % n)
    cost(6001)
    with pytest.raises(SystemExit, match='a: 6,001 triangles'): E.push('x', d, here)
    cost(9)
    mark = tmp_path/'.build/1-999999999'; mark.parent.mkdir(); mark.write_text('30 Dec 20:00')          # a build that stopped
    with pytest.raises(SystemExit, match='nothing is sent.*stopped'): E.push('x', d, here)
    mark.unlink()
    E.push('x', d, here); (m/'a.nif').write_bytes(b'two'); (m/'b.nif').write_bytes(b'b'); assert '2 models' in E.push('x', d, here)
    at = E.git(here, 'rev-parse', 'HEAD'); out = tmp_path/'out'; assert '2 models' in E.take('x', at[:8], out, here)
    assert (out/'meshes/Argonia/X/a.nif').read_bytes() == b'two'
    g(far, 'config', 'uploadpack.allowFilter', 'true')
    metadata = tmp_path/'metadata'
    metadata.mkdir()
    assert E.branch(str(far), 'x', metadata, replace=True)
    assert not (metadata/'Data').exists()
    assert '?' in E.git(metadata, 'rev-list', '--objects', '--missing=print', 'HEAD')
    (m/'b.nif').unlink()
    E.push('x', d, here)
    assert '1 models' in E.take('x', at, out, here)
    assert not (out/'meshes/Argonia/X/b.nif').exists()
    with pytest.raises(SystemExit): E.take('x', 'deadbeef', out, here)
    (d/'meshes/clutter').mkdir(); (d/'meshes/clutter/cup.nif').write_bytes(b'theirs')
    with pytest.raises(SystemExit): E.push('x', d, here)


def test_a_sheet_whose_glow_was_not_painted_stops_the_push(tmp_path):
    (m := tmp_path/'meshes/Argonia/X').mkdir(parents=True); (t := tmp_path/'Textures/Argonia/X').mkdir(parents=True); (t/'Ember.dds').write_bytes(b'd')
    (m/'fire.nif').write_bytes(b'..textures\\argonia\\X\\Ember.dds..textures\\argonia\\X\\Ember_g.dds..textures\\argonia\\Other\\Wall.dds..')          # another kit's wall is that kit's to send
    assert E.half(tmp_path) == ['textures/argonia/x/ember_g.dds']
    (t/'Ember_g.dds').write_bytes(b'g'); assert E.half(tmp_path) == []
