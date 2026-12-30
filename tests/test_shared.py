"""What a branch made for everyone is found and sent to main (tools/shared.py)."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import shared  # noqa: E402


def test_levels():
    assert shared.shared('kits/core/lite/hull.py') and shared.shared('docs/water.md') and shared.shared('docs/images/solved/net.jpg') and shared.shared('tests/test_hull.py', 'import hull')
    assert not shared.shared('kits/wreck-timber/w.py') and not shared.shared('docs/identities/water/brief.md') and not shared.shared('docs/kits.md')
    assert not shared.shared('tests/test_w.py', "city = 'show-wreck'") and not shared.shared('kits/core/furnish/made/x.json')


def test_owed_then_sent(tmp_path):
    def g(*a, at): subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=at, check=True, capture_output=True)
    o, w = tmp_path/'o.git', tmp_path/'w'; g('init', '-q', '--bare', '-b', 'main', str(o), at=tmp_path); g('clone', '-q', str(o), str(w), at=tmp_path)
    for k in ('user.name', 'user.email'): g('config', k, 't@t', at=w)
    (w/'kits/core').mkdir(parents=True); (w/'kits/core/a.py').write_text('1\n'); g('add', '.', at=w); g('commit', '-qm', 'a', at=w); g('push', '-q', 'origin', 'HEAD:main', at=w); g('checkout', '-qb', 'lane', at=w)
    (w/'kits/core/b.py').write_text('2\n'); (w/'kits/own').mkdir(); (w/'kits/own/c.py').write_text('3\n'); g('add', '.', at=w); g('commit', '-qm', 'b', at=w)
    assert shared.owed(at=w) == ['kits/core/b.py'] and shared.send('b for all', at=w) == ['kits/core/b.py']
    g('fetch', '-q', at=w); assert shared.owed(at=w) == []
