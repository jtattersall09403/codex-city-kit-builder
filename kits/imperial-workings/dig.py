"""One space, inside or outside: pieces by key, where each stands, what burns in it, and what the furnishing needs to know of it.

    d = Dig('PrisonWard'); d.put(vault.pier, (0, 0, 0), seed=1); d.vaults(PLAN, z=0., sides={(2, 1, 'n'): 'grille'})

A plan is drawn in letters, north at the top, one letter a bay of 4.2 m: `V` a vaulted bay, `O` a vaulted bay with no floor (it looks down),
`W` a bay with neither (a well or a cistern, under an `O`), anything else is ground. (column, row) from the lower left; the middle of (0, 0) is the origin.
"""
import json, math
from pathlib import Path
import numpy as np
import looks, vault                                                                  # noqa: F401
from looks import BAY, B, F, I, W
from lite import craft, fire, wares
from lite.mesh import Mesh
SIDE = dict(n=(0, 1, 0.), w=(-1, 0, math.pi/2), s=(0, -1, math.pi), e=(1, 0, -math.pi/2)); BACK = dict(n='s', s='n', e='w', w='e')
KEEP = {}                                                                             # every piece made so far, by key, shared by all spaces


class Dig:
    def __init__(self, name): self.name = name; self.refs = []; self.fires = []; self.lights = []; self.doors = []; self.reserves = []; self.plants = []; self.water = []; self.n = 0; self.standins = []; self.trees = []
    @property
    def pieces(self): return {r['key']: KEEP[r['key']] for r in self.refs}

    def put(self, maker, at=(0, 0, 0), yaw=0., name=None, section='shell', id=None, scale=1., **k):
        """One piece, made once for each different call and stood here."""
        key = 'ARGWrk'+(name or maker.__name__.title().replace('_', ''))+''.join(f"{a[:2].title()}{str(v).title()}" for a, v in sorted(k.items())); key = ''.join(c if c.isalnum() else {'.': 'p', '-': 'm'}.get(c, '') for c in key)
        if len(key) > 96: import hashlib; key = key[:60]+hashlib.sha1(key.encode()).hexdigest()[:8]          # a file's name has an end
        if key not in KEEP: KEEP[key] = maker(**k)
        self.n += 1; self.refs.append(dict(id=id or f'{self.name}/{self.n}', key=key, at=tuple(float(v) for v in at), yaw=float(yaw), scale=scale, section=section)); return KEEP[key]

    def own(self, key, mesh, at=(0, 0, 0), yaw=0., section='shell'):
        
        if not mesh.count: return mesh                                                    # a creeper that found no wall to hold
        KEEP['ARGWrk'+key] = mesh; self.n += 1; self.refs.append(dict(id=f'{self.name}/{self.n}', key='ARGWrk'+key, at=tuple(map(float, at)), yaw=float(yaw), scale=1., section=section)); return mesh

    def lamp(self, id, at, yaw=0., hang='bracket', body='cage', **k):
        """A caged lamp of the kit: `at` is the wall behind it, or the beam over it. The room is before it, to its own south."""
        key = f'ARGWrkLantern{body.title()}{hang.title()}'+''.join(str(v).replace('.', 'p') for v in k.values())
        if key not in KEEP: KEEP[key], KEEP[key+'#'] = wares.lantern(body, hang, I, looks.GLASS, F, W if hang == 'post' else None, **k)
        self.n += 1; self.refs.append(dict(id=f'{self.name}/{id}', key=key, at=tuple(map(float, at)), yaw=float(yaw), scale=1., section='lamp')); self.fires += wares.burn(KEEP[key+'#'], id, at, yaw, fixture=key)

    def fire(self, id, kind, at, width=None, **k): self.fires.append({k_: v for k_, v in {**dict(id=id, kind=kind, at=[round(float(v), 3) for v in at], width=width, light=True, fixture='built in'), **k}.items() if v is not None})
    def glow(self, at, colour=(.62, .74, 1.), radius=6., kind='daylight', watts=60.): self.lights.append(dict(kind=kind, at=[round(float(v), 3) for v in at], radius=radius, colour=list(colour), watts=watts))
    def pool(self, outline, z, deep=1.): self.water.append(dict(outline=[[float(a), float(b)] for a, b in outline], z=float(z), deep=deep))

    def vaults(self, plan, z=0., sides={}, at=(0, 0), wear=.4, seed=1, caps={}, floors={}, ribs=True, deep=0.):
        """Lay a whole plan of bays: piers at the corners, arches between, vaults over, floors under, and a wall wherever a bay meets the ground.
        sides[(column, row, 'n')] names another face for a side (vault.face's kinds, or open, edge, grille, grille-open, grille-torn, bricked).
        caps[(column, row)] = radius of the hole in that vault. deep: how far the floor of a `W` lies under the plan's own floor: its sides are lined and its piers go down to it."""
        rows = plan.strip('\n').split('\n')[::-1]; g = np.random.default_rng(seed); C = {(i, j): c for j, r in enumerate(rows) for i, c in enumerate(r) if c in 'VOW'}; X = lambda i, j: (at[0]+i*BAY, at[1]+j*BAY)
        corner = {}; line = {}
        for (i, j), c in C.items():
            for a in (0, 1):
                for b in (0, 1): corner.setdefault((i+a, j+b), []).append(c)
            for s, (dx, dy, yaw) in SIDE.items(): line.setdefault((i, j, s), 1)
        for (i, j), cs in corner.items():
            x, y = X(i, j); w = cs.count('W'); open_ = all(c in 'OW' for c in cs); self.put(vault.pier, (x-BAY/2, y-BAY/2, z), seed=int(g.integers(3)), foot=not (open_ and 'O' in cs))
            if w: self.put(vault.shaft, (x-BAY/2, y-BAY/2, z+vault.SPRING), name='PierUpper')
            if w and deep: self.put(vault.shaft, (x-BAY/2, y-BAY/2, z-deep), name='PierFoot', high=deep)
        done, barred = set(), set()          # an arch and a grille share a side, and each is laid once
        for (i, j), c in C.items():
            x, y = X(i, j)
            if c != 'W': self.put(vault.cap, (x, y, z), int(g.integers(4))*math.pi/2, seed=int(g.integers(2)) if (i, j) not in caps else 7+(i+j) % 3, broken=caps.get((i, j), 0.))
            if c == 'W' and deep: self.put(vault.bed, (x, y, z), deep=deep)
            if c == 'V': k = floors.get((i, j), 0.); self.put(vault.floor, (x, y, z), 0., seed=int(g.integers(2)), sunk=k)
            for s, (dx, dy, yaw) in SIDE.items():
                q = C.get((i+dx, j+dy)); kind = sides.get((i, j, s)); mx, my = x+dx*BAY/2, y+dy*BAY/2; mate = (i+dx, j+dy, BACK[s])
                if ribs and (min((i, j, s), mate) not in done) and not (c == 'W' and q in ('W', None)): done.add(min((i, j, s), mate)); self.put(vault.rib, (mx, my, z), yaw, seed=int(g.integers(3)))
                if c == 'V' and q in ('O', 'W') and kind != 'open': self.put(vault.edge, (mx, my, z), yaw+math.pi, seed=int(g.integers(3)), rail=kind != 'edge')
                if deep and c == 'V' and q == 'W': self.put(vault.basin, (mx, my, z), yaw+math.pi, deep=deep)
                if deep and c == 'W' and q is None: self.put(vault.basin, (mx, my, z), yaw, deep=deep, flush=True)
                if kind is None: kind = ('plain' if c == 'W' else 'wall') if q is None else 'open'
                if kind in ('open', 'edge'): continue
                if kind.startswith('grille'):
                    if mate not in barred: barred.add((i, j, s)); self.put(vault.grille, (mx, my, z), yaw, seed=int(g.integers(2)), state=kind[7:] or 'shut')
                    continue
                if kind.startswith('bricked'): self.put(vault.face, (mx, my, z), yaw, kind='bricked', seed=0); self.put(vault.bricked, (mx-dx*.17, my-dy*.17, z), yaw, broken=kind != 'bricked-whole'); continue
                self.put(vault.face, (mx, my, z), yaw, kind=kind, seed=int(g.integers(3)) if kind == 'wall' else int(g.integers(2)))
        return self

    def lit(self):
        """Every light of the space, fires counted: (where, reach, colour, watts)."""
        out = [(l['at'], l['radius'], l['colour'], 26. if l['radius'] < 5 else 85.) for l in fire.lights(self.fires)]
        return out+[(l['at'], l['radius'], l['colour'], l['watts']) for l in self.lights]
