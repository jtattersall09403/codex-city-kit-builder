"""Models from outside this repository, in place of our stand-ins: `python tools/explore.py <city> --library DIR`.

DIR holds index.json, written by whoever holds the models (docs/explorer.md, "A library of models"). Nothing of it is ever put in this
repository, which is public: work/ is not committed, and a scene packed with a library goes on a private page alone.
"""
import json, os
from pathlib import Path
import numpy as np


class Library:
    def __init__(self, folder):
        self.at = Path(folder); Q = json.loads((self.at/'index.json').read_text()); self.pieces, self.items, self.models, self.sheets, self.missing = (Q.get(k) or {} for k in ('pieces', 'items', 'models', 'sheets', 'missing')); self._read = {}

    def key(self, kind, name):
        """The library's model for a word of the table or a loose thing's id, or None."""
        k = (self.pieces if kind == 'piece' else self.items).get(name); return k and f'held:{k}'

    def shapes(self, key):
        """The model as lite.readback.dressed gives one: metres, in the frame its pose is given in, its lowest point at 0."""
        if key not in self._read:
            q = self.models[key[5:]]; Z = np.load(self.at/q['file']); take = lambda n, i: Z[f'{n}{i}'].astype('i4' if n == 'I' else float)
            self._read[key] = [dict(P=take('P', i), UV=take('UV', i), N=take('N', i), C=take('C', i), I=take('I', i), sheet=s['sheet'], cut=s.get('cut'), two=bool(s.get('two')), glow=1. if s.get('glowing') else 0., glowing=bool(s.get('glowing')), gloss=float(s.get('gloss', 50.)), spec=float(s.get('spec', .5)), clear=bool(s.get('clear')), tint=(1, 1, 1)) for i, s in enumerate(q['shapes'])]
        return self._read[key]

    def candle(self, key):
        """Whether a model is a single candle, which burns at its top."""
        q = self.models[key[5:]]; return 'candle' in str(q.get('edid')).lower() and max(b-a for a, b in zip(q['lo'][:2], q['hi'][:2])) < .2

    def picture(self, name, which, size=4096):
        """A sheet as RGBA bytes: 'c' its colour, 'n' its normal with the shine in the alpha, 'g' what glows; None where it has none."""
        from PIL import Image
        q = self.sheets.get(name) or {}; p = q.get(which)
        if not p: return None
        im = Image.open(self.at/p).convert('RGBA')
        while max(im.size) > min(size, int(q.get('size', 4096))): im = im.resize((im.width//2, im.height//2), Image.BOX)
        return np.asarray(im)


def given():
    """The library explore.py was told of, which its own packing processes find in the environment."""
    d = os.environ.get('EXPLORER_LIBRARY'); return Library(d) if d else None


def block(size):
    """A plain block of a thing's measured size, for what the library does not hold: nobody takes it for the thing."""
    a, b = np.array([-size[0]/2, -size[1]/2, 0.]), np.array([size[0]/2, size[1]/2, max(size[2], .01)]); P, N, I = [], [], []
    for d in range(3):
        for s in (0, 1):
            u, v = [k for k in range(3) if k != d]; q = np.zeros((4, 3)); q[:, d] = (a, b)[s][d]; q[:, u] = [a[u], b[u], b[u], a[u]]; q[:, v] = [a[v], a[v], b[v], b[v]]; n = np.zeros(3); n[d] = s*2-1; f = len(P)*4; P.append(q); N.append(np.tile(n, (4, 1))); flip = np.dot(np.cross(q[1]-q[0], q[2]-q[0]), n) < 0; I += [(f, f+2, f+1), (f, f+3, f+2)] if flip else [(f, f+1, f+2), (f, f+2, f+3)]
    return [dict(P=np.concatenate(P), UV=np.zeros((24, 2)), N=np.concatenate(N), C=np.full((24, 3), .9), I=np.array(I, 'i4'), sheet='explorer\\plain', cut=None, two=False, glow=0., gloss=20., spec=.1, tint=(1, 1, 1))]
