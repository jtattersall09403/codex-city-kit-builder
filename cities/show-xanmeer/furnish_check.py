"""The shared furnishing check under a name that does not meet this folder's own furnishing.py."""
import importlib.util
import sys
from place import ROOT

d = ROOT/'kits/core/furnish'; S = importlib.util.spec_from_file_location('core_furnish', d/'__init__.py', submodule_search_locations=[str(d)]); M = importlib.util.module_from_spec(S); sys.modules['core_furnish'] = M; S.loader.exec_module(M)
from core_furnish import check as C          # noqa: E402,F401
