"""`register` and `export` are each two modules, one in tools/ and one in targets/. A test file gets the one its own path says, whatever was
collected before it: the folder tools/ is on the path only for the files that put it there, and at the end once all are collected."""
import sys
from pathlib import Path
TOOLS = str(Path(__file__).resolve().parents[1]/'tools')


def pytest_pycollect_makemodule(module_path, parent):
    for name in ('register', 'export'): sys.modules.pop(name, None)
    sys.path[:] = [p for p in sys.path if p != TOOLS]


def pytest_collection_finish(session): sys.path.append(TOOLS)
