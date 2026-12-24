"""python cities/dressing/progress/worklog.py [set WORD MAKE|all PER_CENT 'what is missing']     Writes WORKLOG.md from state.json and rules.md."""
import json
import subprocess
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import shapes as register                                                   # noqa: E402
from make import WORDS                                            # noqa: E402

S = HERE/'state.json'; state = json.loads(S.read_text()) if S.exists() else {}; a = sys.argv[1:]; head = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
while a[:1] == ['set']:
    _, words, makes, pct, miss = a[:5]; a = a[5:]
    for w in [w for w in register.load() if words == w or words.startswith('*') and words[1:] in w or words == '@'+register.load()[w]['file']]:
        for k in (WORDS if makes == 'all' else makes.split(',')): state.setdefault(w, {})[k] = [int(pct), miss, head]
S.write_text(json.dumps(state, indent=0, sort_keys=True).replace('[\n', '[').replace('\n]', ']').replace(',\n"', ', "').replace('}, "', '},\n"')+'\n')
plan = json.loads((HERE/'plan.json').read_text()); have = register.load(); n = sum(1 for w in have for k in WORDS if state.get(w, {}).get(k, [0])[0] >= 90); left = [w for r in plan.values() for w in r if w not in have]
out = [f'# Work log of the dressing kit\n\n**{n} of {4*(len(have)+len(left))} pieces stand at 90 or better** ({len(have)} shapes drawn of {len(have)+len(left)}, each in four makes).\n', (HERE/'rules.md').read_text()]
for part, words in plan.items():
    out.append(f'\n## {part}\n\n| Piece | '+' | '.join(w[0].upper()+w[1:] for w in WORDS.values())+' | Missing | After commit |\n|---|---|---|---|---|---|---|')
    for w in words:
        q = state.get(w, {}); miss = '; '.join(dict.fromkeys(v[1] for v in q.values() if v[1])) if q else 'not drawn yet'; out.append(f'| {w} | '+' | '.join(str(q.get(k, [0])[0]) for k in WORDS)+f' | {miss} | {max((v[2] for v in q.values()), default="")} |')
extra = [w for w in have if not any(w in r for r in plan.values())]
if extra: print('not in the plan:', extra)
(HERE/'WORKLOG.md').write_text('\n'.join(out)+'\n'); print(n, 'at 90;', len(left), 'shapes to draw')
