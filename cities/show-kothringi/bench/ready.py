# ready.py   before a reading: each study's form beside its new renders, the squares' places kept and every score emptied
import json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[3]; K = R/'docs/identities/kothringi/studies/close'
for l in (R/'cities/show-kothringi/bench/close.txt').read_text().splitlines():
    d, study, renders, names = (q.split(' ', 1)[1].strip() for q in l.split(' | ')); D = R/d; D.mkdir(parents=True, exist_ok=True); n = names.split()[0]; old = K/f'{n}.json'
    if not (D/'form.json').exists() and old.exists(): (D/'form.json').write_text(old.read_text())
    subprocess.run(['python', 'tools/closeup.py', 'cut', d, study, *renders.split()], cwd=R, check=True, capture_output=True)
    f = json.loads((D/'form.json').read_text())
    def empty(q):
        if isinstance(q, dict):
            for k, v in q.items():
                if k in ('score', 'says', 'there'): q[k] = '' if k != 'score' else None
                else: empty(v)
        elif isinstance(q, list): [empty(v) for v in q]
    empty(f); (D/'form.json').write_text(json.dumps(f, indent=1)); print(n, 'ready')
