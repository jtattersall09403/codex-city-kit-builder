"""Every interior's plan side by side, at one scale, coloured by use, so that two rooms alike can be seen at a glance.

    python plans.py <out folder> [prefix]     about 15 s; also prints the pairs of rooms that are most alike
"""
import sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np, shapely as sh
from shapely import affinity
from shapely.geometry import Polygon
from PIL import Image, ImageDraw, ImageFont
import build, programme
COL = {'sleep': '#8fa8d8', 'cook': '#e8853a', 'bake': '#e8853a', 'forge': '#d8502a', 'eat': '#d8b060', 'store': '#b0a088', 'keep': '#8a7a9a', 'write': '#7ab0a0', 'sell': '#c8c040', 'work': '#a0b860', 'weave': '#a0b860', 'pray': '#7070c8', 'wash': '#60b8d8', 'sit': '#d0c8b8', 'guard': '#b05050', 'judge': '#c07090', 'rule': '#c07090', 'hold': '#904040', 'heal': '#70c090', 'enter': '#c8b8a0', 'look': '#e060a0'}
K = 13.                      # pixels a metre
PAGE = 1600, 1900


def rot(r):
    """The turn that lays a shape's long side level, so plans pack."""
    b = r.minimum_rotated_rectangle.exterior.coords; a, c = np.subtract(b[1], b[0]), np.subtract(b[2], b[1]); v = a if np.hypot(*a) > np.hypot(*c) else c
    return -np.degrees(np.arctan2(v[1], v[0]))


def job(k):
    c = build.make(build.layout.cells()[k]); lv = {}
    for r in c.rooms: lv.setdefault(r.level, []).append(r)
    out = []; a = rot(sh.union_all([r.poly for r in c.rooms])); T = lambda g: affinity.rotate(g, a, origin=(0, 0))
    for l, R in sorted(lv.items()):
        G = []
        for r in R:
            G.append(('room', T(r.poly), '#fff')); G += [('step', T(Polygon(t[0])), '#ddd') for s in r.stairs for t in s.treads]
            for q in c.reserves:
                if q['room'] != r.id or q['role'] in ('light', 'wake', 'idle', 'gate'): continue
                x, y, _, t = q['position']; w, d = q['extent'][:2]; b = affinity.translate(affinity.rotate(sh.box(-w/2, -d/2, w/2, d/2), t, origin=(0, 0), use_radians=True), x+c.origin[0], y+c.origin[1])
                G.append(('use', T(b), COL.get(q['use'] or 'look', '#ccc')))
            for i in range(r.n):
                for h in r.holes[i]: p = r.spot(i, h.s-h.w/2), r.spot(i, h.s+h.w/2); G.append((h.kind, T(sh.LineString(p)), None))
        out.append((l, G))
    sig = []
    for r in c.rooms:
        shape = affinity.translate(affinity.rotate(r.poly, rot(r.poly), origin='centroid'), *(-np.array(r.poly.centroid.coords[0]))); mine = [q for q in c.reserves if q['room'] == r.id]
        sig.append((r.id, r.style, r.poly.area, np.asarray(shape.exterior.coords), sorted(q['role'] for q in mine if q['use']), str(sorted((k, str(v)) for k, v in programme.look(c, r).items())), next((q['fitting'].split('_')[1] for q in mine if q['role'] == 'own wall'), '')))
    return k, out, sig


def alike(S):
    """Pairs of rooms by how near they are to copies: outline, uses, colours and own wall. 2.9 is a copy."""
    out = []
    for i, a in enumerate(S):
        A = Polygon(a[3])
        for b in S[i+1:]:
            if a[1] != b[1] or not .8 < a[2]/b[2] < 1.25: continue
            B = Polygon(b[3]); iou = max((A & x).area/(A | x).area for x in (B, affinity.rotate(B, 180, origin=(0, 0)), affinity.scale(B, -1, 1, origin=(0, 0)), affinity.scale(B, 1, -1, origin=(0, 0))))
            same = len(set(a[4]) & set(b[4]))/max(len(set(a[4]) | set(b[4])), 1); out.append((iou+same+.6*(a[5] == b[5])+.3*(a[6] == b[6]), a[0], b[0], round(iou, 2), round(same, 2), a[5] == b[5]))
    return sorted(out, reverse=True)


def main(out, pre='int-plans'):
    with Pool(4) as p: R = p.map(job, list(build.layout.cells()))
    F = ImageFont.load_default(13); tiles = []; order = ('room', 'use', 'step')
    for k, L, _ in R:
        g = [sh.union_all([x[1] for x in G if x[0] == 'room']).bounds for _, G in L]; W = sum(int((b[2]-b[0])*K)+10 for b in g)+6; H = max(int((b[3]-b[1])*K) for b in g)+26
        im = Image.new('RGB', (max(W, 8*len(k)+8), H), '#2c2a28'); d = ImageDraw.Draw(im); d.text((4, 2), k, '#eee', F); x = 6
        for (_, G), b in zip(L, g):
            P = lambda q: [(x+(u-b[0])*K, 20+(b[3]-v)*K) for u, v in q]
            for kind, s, col in sorted(G, key=lambda t: order.index(t[0]) if t[0] in order else 3):
                if kind == 'room': d.polygon(P(s.exterior.coords), '#f4efe6', '#111')
                elif kind in order: d.polygon(P(s.exterior.coords), col, '#555')
                else: d.line(P(s.coords), {'door': '#e02020', 'window': '#40a0ff', 'shop': '#40a0ff'}.get(kind, '#40a040'), 4)
            x += int((b[2]-b[0])*K)+10
        tiles.append(im)
    pages = []; cur = []; x = y = h = 0
    for t in tiles:
        if x+t.width > PAGE[0]: x = 0; y += h+6; h = 0
        if y+t.height > PAGE[1]: pages.append(cur); cur = []; x = y = h = 0
        cur.append((t, x, y)); x += t.width+6; h = max(h, t.height)
    pages.append(cur)
    for n, pg in enumerate(pages, 1):
        im = Image.new('RGB', (PAGE[0], max(y+t.height for t, _, y in pg)), '#1c1a18')
        for t, x, y in pg: im.paste(t, (x, y))
        im.save(Path(out)/f'{pre}-{n}.jpg', quality=86)
    print(len(pages), 'pages')
    for n, *q in alike([s for _, _, S in R for s in S])[:24]: print(f'{n:.2f}', *q)


if __name__ == '__main__': main(*sys.argv[1:])
