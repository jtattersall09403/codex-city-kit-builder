"""Hand a country's kit over: its clean pictures, each written into draft/seen.json with where it was taken from.

    python cities/rocks/hand.py COUNTRY [stretch ...]      after build.py. About half a minute a picture, two stretches at a time
    python cities/rocks/hand.py COUNTRY note               nothing drawn: the same pictures, written down again after build.py
    python cities/rocks/hand.py COUNTRY row                the pieces in a row with a person
"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
import kit, stretch
from scene import ROOT, WORK

OUT = Path(__file__).resolve().parent / 'pictures'
SAY = dict(front='the great cliff', near='at the foot of the great cliff', far='the same cliff from 200 metres', stair='a low cliff and the way up it', hollow='a shelter under the low cliff', right='the low cliff, its right end, and rock that stands alone', left='the low cliff, its left end', landmark='a great rock that stands alone, with a way up',
           study='a stretch of this country', slopes='the long side of a ridge, that a walker goes up', bank04='the lowest bank', bank04b='the lowest bank, its far end', bank08='a low bank', bank08b='a low bank, its far end', bank15='a bank the height of a chest, held up and climbed', bank15b='the same bank, its far end', bank30='a high bank', bank30b='the same high bank, its far end')


SEEN = OUT.parent / 'draft/seen.json'
rows = lambda: json.loads(SEEN.read_text(encoding='utf-8')) if SEEN.exists() else []


def shrink(name):
    OUT.mkdir(exist_ok=True); f = OUT / f'{name}.jpg'; Image.open(WORK / f'shots/{name}.jpg').convert('RGB').resize((1500, 900), Image.LANCZOS).save(f, quality=84); return f


def main(c, which):
    if which == ['row']:
        n = kit.names(c); pick = [k for k in ('Boulder05A', 'Boulder12A', 'Boulder25A', 'Boulder50A', 'Ledge', 'OutcropLow', 'OutcropMid', 'Bank4x08', 'Bank8x15', 'Wattle15', 'Logs15', 'Laid15', 'StepsBank15', 'Scree06', 'Talus', 'Run06', 'Hollow', 'StairCliff', 'Cap10', 'OutcropTall', 'Run10High', 'EndRHigh') if k in n]
        kit.row(c, pick, wide=50, name=f'{c}-row'); print(shrink(f'{c}-row')); return
    S = stretch.chosen(c); at = list(S); do = [k for k in at if not which or k in which]; row = list(kit.countries.KINDS).index(c)
    note = which == ['note']; do = at if note else do
    def one(k): return subprocess.CompletedProcess((), 0) if note else subprocess.run([sys.executable, '-W', 'ignore', str(Path(__file__).with_name('stretch.py')), c, *[v['name'][len(c) + 1:] for v in S[k].view], '--big'], capture_output=True, text=True)
    if not which or note: want = {f"{v['name']}.jpg" for k in at for v in S[k].view}; keep = [r for r in rows() if f'/{c}-' not in r['picture'] or r['picture'].split('/')[-1] in want]; SEEN.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in keep) + '\n]\n', encoding='utf-8')      # a view that is no longer drawn has no line
    with ThreadPoolExecutor(2) as ex:
        for k, r in zip(do, ex.map(one, do)):
            if r.returncode: print(r.stderr[-1500:]); continue
            for v in S[k].view:
                f = OUT / f"{v['name']}.jpg" if note else shrink(v['name']); s = v['name'][len(c) + 1:]; org = (at.index(k) * 20000, row * 30000); j = lambda p: ','.join(f'{q:.2f}' for q in p)
                aim = v['aim']; past = {r['picture']: r['was'] for r in rows() if r.get('was')}; subprocess.run([sys.executable, str(ROOT / 'tools/handover.py'), 'add', 'rocks', '--picture', str(f.relative_to(ROOT)), f"--eye={j(v['eye'])}", f'--look={j(aim)}', '--origin', f'{org[0]},{org[1]}', '--what', f'{c}: {stretch.kit.countries.SAY.get((c, s), SAY.get(s, 'the same place, wider' if s[-2:-1] == 'w' else s))}', '--kind', 'open country: rock, water and earth'])
                new = rows(); [r.update(was=past[r['picture']]) for r in new if r['picture'] in past]; SEEN.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in new) + '\n]\n', encoding='utf-8')      # drawn again: what was found in it before, and how it was cured, stays written


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
