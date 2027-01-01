"""The furnishing set of the Empire above ground: this kit's groups (furnish.json beside this file) joined to those of the workings, laid by the same call: lay(space, zone, group, seed)."""
import importlib.util, json
from pathlib import Path
_p = Path(__file__).resolve().parents[1]/'imperial-workings/sets.py'; _s = importlib.util.spec_from_file_location('workings_sets', _p); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
_o = json.loads(Path(__file__).with_name('furnish.json').read_text()); _m.SET['groups'].update(_o['groups']); _m.SET['walls'].update(_o['walls'])
SET, TABLE, lay, settle, camp = _m.SET, _m.TABLE, _m.lay, _m.settle, _m.camp
