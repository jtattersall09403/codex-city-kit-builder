"""main takes only a commit whose tests and one place build have passed; words and pictures alone go through."""
import subprocess, sys
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT/'tools'), str(ROOT/'kits/core')]
import main_check
from lite import nif


def test_words_alone_need_no_build():
    assert main_check.words_only(['docs/cost.md', 'docs/images/a.jpg']) and not main_check.words_only(['docs/cost.md', 'tools/x.py']) and not main_check.words_only([])


def test_a_push_without_the_writer_is_stopped(tmp_path, monkeypatch):
    monkeypatch.setenv('NIFLY', str(tmp_path))
    assert main_check.main('HEAD') == 1


def test_the_hook_asks_for_main_and_for_no_other_branch():
    hook, sha = ROOT/'tools/hooks/pre-push', '1'*40
    run = lambda ref: subprocess.run(['sh', str(hook)], input=f'refs/heads/x {sha} {ref} {sha}\n', text=True, capture_output=True, env=dict(PATH='/usr/bin:/bin', KIT_PYTHON='false')).returncode
    assert run('refs/heads/build/ysan') == 0 and run('refs/heads/main') == 1


def test_the_writers_own_check_runs_where_nifly_is_not():
    """`allowed` stands before the compiled writer, so its faults show on every machine."""
    with patch('solved.before_export') as a, patch('furnished.before_export') as b: nif.allowed([], {})
    assert a.called and b.called


def test_a_push_behind_main_stops_before_the_build():
    # A commit of its own with no history: in a shallow clone the oldest commit can be HEAD itself, and the check would then run itself without end.
    other = subprocess.run(["git", "-C", str(main_check.ROOT), "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", "HEAD^{tree}", "-m", "t"], capture_output=True, text=True, check=True).stdout.strip()
    assert main_check.main(other, "HEAD") == 1


def test_a_shape_made_once_serves_the_next_checkout(tmp_path):
    a, b = tmp_path/'a', tmp_path/'b'; (a/'work/ts').mkdir(parents=True); (a/'work/ts/rocks-1.pkl').write_bytes(b'x'); b.mkdir()
    main_check.carry(a, b); assert (b/'work/ts/rocks-1.pkl').read_bytes() == b'x'
    (b/'work/ts/rocks-1.pkl').write_bytes(b'y'); main_check.carry(a, b); assert (b/'work/ts/rocks-1.pkl').read_bytes() == b'y'
