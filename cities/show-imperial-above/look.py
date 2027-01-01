"""QUICK=1 .venv-bpy/bin/python cities/show-imperial-above/look.py MODULE [view number ...] [-w 1600]     The scene's own views in seconds, built afresh, bare of held things: work/imperial-above/<module>.jpg. For the maker; the reader's pictures come from tools/explore.py."""
import importlib, os, sys
os.environ.setdefault('QUICK', '1')
from scenekit import ROOT, view
from PIL import Image
a = sys.argv[1:]; w = int(a.pop(a.index('-w')+1)) if '-w' in a else 1100; a = [q for q in a if q != '-w']; S = importlib.import_module(a[0]).SCENE; want = [int(q)-1 for q in a[1:]] or range(len(S['views'])); V = [S['views'][i] for i in want]; out = ROOT/'work/imperial-above/look'; pics = []
spaces = {None: S['outside']} if any(v[1] is None for v in V) else {}
if any(v[1] for v in V): R = {f().name: f for f in S['rooms'] if True}; spaces.update({n: R[n] for n in {v[1] for v in V if v[1]}})
for n, f in spaces.items():
    d = f(); print(d.name, sum(d.pieces_(r['key']).count for r in d.refs), 'triangles', len(d.refs), 'placed'); vs = [(f'{a[0]}-{i+1}', v[2], v[3], v[4]) for i, v in zip(want, V) if v[1] == n]; view.draw(d, vs, out, outside=n is None, hour=S['hour'] if n is None else 'noon', size=(w, round(w*.5625)), spp=8)
for i in want: pics.append(Image.open(out/f'{a[0]}-{i+1}.jpg'))
k = 2 if len(pics) > 1 else 1; W = Image.new('RGB', (w*k, round(w*.5625)*((len(pics)+k-1)//k))); [W.paste(p, (i % k*w, i//k*round(w*.5625))) for i, p in enumerate(pics)]; W.save(ROOT/f'work/imperial-above/{a[0]}.jpg', quality=88)
