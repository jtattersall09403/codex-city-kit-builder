"""Fort Thornmoth's own ground rules: where the code is, its sheets, its measures. Metres are Thorn's own (east, north, up from the water).

Thorn's modules are imported as they are; whatever had to change for the fort is copied into this folder."""
import math, sys
from pathlib import Path
import numpy as np
SITE = Path(__file__).resolve().parents[1]; ROOT = SITE.parents[1]; THORN = ROOT/'cities/thorn'; WORK = ROOT/'work/Thornmoth'
for p in (ROOT/'kits/core', THORN, THORN/'build', SITE/'build'):
    if str(p) in sys.path: sys.path.remove(str(p))
    sys.path.insert(0, str(p))
import skins                                                              # Thorn's sheets and atlas cells
from lite import mesh

OWN = dict(bond=skins.SKINS['bond'],
           court=(4., (.30, .27, .23), 40, .4),                           # the yard: Legion setts, holes filled with river cobble and mud brick
           reed=(2., (.26, .21, .12), 14, .1),                            # all the keepers tie and weave, by sheets/fibre.py: rows thatch, reed, mat, mud (its 'cane'), rope, braid, bark
           spar=(2., (.15, .11, .07), 22, .2))                            # their timber, by sheets/wood.py: boards, beams, cut ends
ROCK = dict(rock=skins.SKINS['rock'])                                     # the bluff's stone: registered with the rocks, for every kit of this river
SHARED = ('ashlar', 'rubble', 'tile', 'metal', 'wares', 'leaf', 'openings')
SKINS = {**{k: skins.SKINS[k] for k in SHARED}, **ROCK, **OWN, **{k: skins.SKINS[k] for k in ('land', 'water', 'mud')}}
mesh.TILE.update({k: v[0] for k, v in SKINS.items()})
CUTOUT = {'leaf', 'reed'}                                                # the reed's cut-outs are the loose ends at the lip of a thatch
TWO = {'leaf'}
NOTSHEETS = {'land', 'water', 'mud'}                                      # the world's own ground, only in our pictures

BOX = (-292., -92., -176., 24.)                                           # ours, ground included
Z = 10.29; X0, Y0, X1, Y1 = -265., -55., -225., -15.                      # the yard and the wall's outer foot
FOOT, T, LEAN = Z-3.5, 1.8, .055
C = np.array([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]); QUAY = 1.45; WALK = Z+5.2           # the wall walk, one level all round
SIDES = []                                                                # south, east, north, west: (corner, along, out, yaw)
for i in range(4): a, b = C[i], C[(i+1) % 4]; u = (b-a)/40.; SIDES.append((a, u, np.array([u[1], -u[0]]), math.atan2(u[1], u[0])))


def turn2(a, b): return float(a[0]*b[1]-a[1]*b[0])                        # which way b lies from a, seen from above


def oursheet(m):
    """Thorn's plain planks, on the few things borrowed from it, go over to the boards of the fort's own timber: one sheet the fewer to load."""
    if 'wood' in m.parts:
        for P, UV, *rest in m.parts.pop('wood'):
            UV = np.array(UV, float); S = UV.reshape(-1, 3, 2); v = S[..., 1]; lo = v.min(1, keepdims=True); k = np.maximum(v.max(1, keepdims=True)-np.floor(lo+1e-6), 1.); S[..., 1] = (v-np.floor(lo+1e-6))/k*.5; m.parts.setdefault('spar', []).append((P, S.reshape(UV.shape), *rest))
    return m


class Place:
    """{piece: Mesh} and placements (piece, position, yaw, scale, owner)."""
    def __init__(self): self.pieces = {}; self.refs = []; self.lamps = []; self.plants = []; self.people = []
    def piece(self, name, m): self.pieces[name] = oursheet(m)
    def put(self, name, at=(0, 0, 0), yaw=0., scale=1., owner=''): self.refs.append((name, tuple(map(float, at)), float(yaw), scale, owner))
    def world(self, name, m, owner=''):
        """A one-off mass drawn in place: its file is local to the middle of its foot."""
        if not any(m.parts.values()): return          # a far cut with nothing left of it
        lo, hi = m.bounds(); c = np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]).round(2); self.piece(name, mesh.Mesh().add(m, -c)); self.put(name, c, 0., 1., owner)
