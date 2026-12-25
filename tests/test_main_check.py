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
    first = main_check.git("rev-list", "--max-parents=0", "HEAD").stdout.split()[0]
    assert main_check.main(first, "HEAD") == 1
