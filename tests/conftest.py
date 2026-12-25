"""`register` and `export` are each two modules, one in tools/ and one in targets/. A test file gets the one its own path says, whatever ran before it."""
import sys
from pathlib import Path
TOOLS = str(Path(__file__).resolve().parents[1]/'tools')


def pytest_pycollect_makemodule(module_path, parent):
    for name in ('register', 'export'): sys.modules.pop(name, None)
    sys.path[:] = [p for p in sys.path if p != TOOLS]


def pytest_runtest_setup(item):
    """The same for what a test imports while it runs."""
    own = item.path.name in ('test_register.py', 'test_export.py'); keep = [p for p in sys.path if p != TOOLS]
    sys.path[:] = [TOOLS, *keep] if own else [*keep, TOOLS]
    for name in ('register', 'export'):
        if own != str(getattr(sys.modules.get(name), '__file__', '')).startswith(TOOLS): sys.modules.pop(name, None)
