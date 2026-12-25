""".venv/bin/python cities/dressing/progress/pictures.py     Enter every picture of the hand-over that is not entered yet (tools/handover.py add)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]; P = ROOT/'cities/dressing/draft/pictures'; sys.path.insert(0, str(ROOT/'cities/dressing'))
import shapes as register
KINDS = {'shop': 'general store', 'bookshop': 'books and learning', 'boatshop': 'store or works', 'herbalist': 'apothecary', 'tavern': 'inn', 'shrine': 'temple', 'home': 'home'}
have = {r['picture'] for r in json.loads((P.parent/'seen.json').read_text())} if (P.parent/'seen.json').is_file() else set(); T = register.load(); n = 0
for w, t in T.items():
    f = P/'pieces'/f"{t['key']}.jpg"; at = f.relative_to(ROOT).as_posix()
    if f.is_file() and at not in have and not any(t['key']+'.' in h or t['key']+'-' in h for h in have):
        subprocess.run([sys.executable, 'tools/handover.py', 'add', 'dressing', '--picture', at, '--eye', '0,-5,1.2', '--look', '0,0,1', '--kind', 'one piece of furniture or dressing in four makes, beside a grey figure 1.83 m tall that is only a measure; shelves are shown empty because their goods come later, and a repeating piece is open on the side where the next one joins', '--what', w], cwd=ROOT, check=True, stdout=subprocess.DEVNULL); n += 1
for r in sorted((P.parent/'rooms').glob('*/room.json')):
    f = P/f'{r.parent.name}.jpg'; at = f.relative_to(ROOT).as_posix()
    if f.is_file() and at not in have and not any(r.parent.name in h for h in have): subprocess.run([sys.executable, 'tools/handover.py', 'add', 'dressing', '--picture', at, '--room', r.parent.name, '--kind', KINDS.get(r.parent.name, 'outdoors, a street corner')], cwd=ROOT, check=True, stdout=subprocess.DEVNULL); n += 1
print(n, 'entered')
