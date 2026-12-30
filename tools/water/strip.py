"""One view of moving water at a run of moments, side by side: a still proves nothing about water that moves.

    python tools/water/strip.py <city> <scene> [view ...] [--loop SECONDS] [--wide 640] [--out FOLDER]

The scene is packed first (tools/explore.py). The moments follow the loop T of the main sheet the view looks at (or --loop): 0, a tenth and two tenths of a second, a quarter,
a half and three quarters of T, then the end of the loop and just before and after it, with every sheet at the end of its own. 0 and T must be the same picture; between them the pattern must have run on, downstream. The report says
how far the pictures at 0 and T differ, and how far 0 and 0.1 s do. The movement check reads the same sheets by arithmetic (tools/water/moves.py). A reader judges the strip."""
import argparse, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[2]
NAMES = ('0', '+0.1 s', '+0.2 s', 'T/4', 'T/2', '3T/4', 'T-0.05', 'T', 'T+0.05')


def moments(T): return [0., .1, .2, T/4, T/2, 3*T/4, -.05, 0., .05]


def loop_of(S, v):
    """The loop of the sheet nearest to what a view looks at."""
    M = (S['rooms'][v['room']] if v.get('room') else S['world']).get('moving') or {'sheets': []}; best = (1e9, 2.633, '')
    for s in M['sheets']:
        P = np.array(s['p']).reshape(-1, 3); d = np.linalg.norm(P-np.array(v['look']), axis=1).min()+.2*s['order']
        if d < best[0]: best = (d, s['v'][1], s['name'])
    return best[1:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('city'); ap.add_argument('scene'); ap.add_argument('views', nargs='*'); ap.add_argument('--loop', type=float); ap.add_argument('--wide', type=int, default=480); ap.add_argument('--out', type=Path); a = ap.parse_args()
    at = ROOT/'work/explore'/a.city; S = json.loads((at/a.scene/'scene.json').read_text()); out = a.out or at/'strips'; out.mkdir(parents=True, exist_ok=True); extra = ROOT/'cities'/a.city/'strips.json'; V = [*S['views'], *(json.loads(extra.read_text()) if extra.is_file() else [])]; V = [v for v in V if not a.views or v['name'] in a.views]; jobs = []
    for v in V: T, what = (a.loop, 'given') if a.loop else (v['loop'], v.get('what', '')) if v.get('loop') else loop_of(S, v); jobs.append(dict(v, times=moments(T), T=T, what=what, wide=a.wide, file=str(out/('_'+v['name'].replace(' ', '-')))))
    def run(i): f = out/f'_jobs{i}.json'; f.write_text(json.dumps(jobs[i::4])); return subprocess.run(['node', str(ROOT/'tools/water/strip.js'), str(at), a.scene, str(f)]).returncode if jobs[i::4] else 0
    with ThreadPoolExecutor(4) as ex: bad = any(ex.map(run, range(4)))
    for j in jobs:
        I = [Image.open(f"{j['file']}-{i}.jpg").convert('RGB') for i in range(9)]; w, h = I[0].size; W = Image.new('RGB', (w*3, (h+18)*3), (20, 20, 20)); d = ImageDraw.Draw(W); G = [np.asarray(x.convert('L'), float) for x in I]
        for i, x in enumerate(I): W.paste(x, (i % 3*w, i//3*(h+18)+18)); d.text((i % 3*w+4, i//3*(h+18)+3), NAMES[i]+(f'   {j["times"][i]:.2f} s' if i < 6 else ''), fill=(230, 230, 230))
        W.save(out/f"{j['name'].replace(' ', '-')}.jpg", quality=84); [Path(f"{j['file']}-{i}.jpg").unlink() for i in range(9)]; print(f"{j['name']}: loop {j['T']:.2f} s of {j['what'] or 'the given'}; 0 and T differ by {np.abs(G[0]-G[7]).mean():.2f} of 255, 0 and 0.1 s by {np.abs(G[0]-G[1]).mean():.2f}")
    return bad


if __name__ == '__main__': sys.exit(main())
