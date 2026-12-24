"""Stretches of country made of the pieces alone: the proof that they join, the pictures in each kit's `use.md`, and its draft.

    python cities/rocks/stretch.py rocks-mesa [view ...]

`Land` sets pieces end to end from their `ends`, a level on a level, and lays the ground to them: the ground is only what a place gives.
"""
import sys
from math import atan2, cos, pi, radians, sin
import numpy as np
import kit, scene


class Land:
    def __init__(self, country, names):
        self.country = country; self.P = dict(kit.pieces(country, names)); self.refs = []; self.edges = []

    def put(self, k, x, y, z, yaw=0., scale=1.): self.refs.append((k, (float(x), float(y), float(z)), float(yaw), float(scale))); return self

    def chain(self, names, x=0., y=0., z=0., yaw=0.):
        """names: piece keys, or numbers (degrees turned at that joint). Gives [(key, x, y, z, yaw)] and keeps the line of the face."""
        out, line = [], [(x, y)]
        for k in names:
            if not isinstance(k, str): yaw += radians(k); continue
            a, b = self.P[k].ends; c, s = cos(yaw), sin(yaw); out.append((k, x, y, z, yaw))
            if abs(b[2]) > .01:                     # round a corner: the line follows it
                r = np.hypot(b[0], b[1]) / (2 * abs(sin(b[2] / 2)))
                for t in np.linspace(0, b[2], 6)[1:-1]: u, v = r * np.sign(b[2]) * sin(t), r * np.sign(b[2]) * (1 - cos(t)); line.append((x + u * c - v * s, y + u * s + v * c))
            x, y = x + b[0] * c - b[1] * s, y + b[0] * s + b[1] * c; yaw += b[2]; line.append((x, y))
        self.edges.append(np.array(line)); self.refs += [(k, (a, b, h), t, 1.) for k, a, b, h, t in out]; return out

    def on(self, chain, swap, high=10., extra=0.):
        """The next level on a chain: swap gives the piece that stands on each. It steps back as the face below it leans."""
        for k, x, y, z, yaw in chain:
            n = swap(k) if callable(swap) else swap.get(k)
            if n is None: continue
            m = self.P[k]; h = m.ends[1][2] / 2; d = (m.up + extra) / cos(h); a = yaw + h; self.refs.append((n, (x - d * sin(a), y + d * cos(a), z + high), yaw, 1.))
            yield n, x - d * sin(a), y + d * cos(a), z + high, yaw

    def away(self, X, Y, line=None):
        """Metres from the face's line: positive on the hill's side."""
        L = self.edges[0] if line is None else line; a, b = L[:-1], L[1:]; best = np.full(np.shape(X), 1e9); out = np.zeros(np.shape(X)); n = len(a)
        for i, (p, q) in enumerate(zip(a, b)):
            f = q - p; l = np.linalg.norm(f); f = f / l; t = (X - p[0]) * f[0] + (Y - p[1]) * f[1]; t = np.clip(t, -1e9 if i == 0 else 0, 1e9 if i == n - 1 else l); u, v = X - p[0] - t * f[0], Y - p[1] - t * f[1]; d = np.hypot(u, v); side = np.where(v * f[0] - u * f[1] >= 0, 1, -1); k = d < best - 1e-9; best = np.where(k, d, best); out = np.where(k, side, out)
        return best * out

    def draw(self, name, views, height, box, step=.5, col=None, extra=None, refs=(), **more):
        P = {**self.P, 'g': scene.ground(height, *box, step, col=col), 'man': scene.person(), **(extra or {})}; scene.draw(name, P, [*self.refs, ('g', (0, 0, 0), 0, 1), *refs], views, skins=kit.skins(), **more)


def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def mesa():
    names = 'Run06High Run10High Run16High OutHigh InHigh Stack06 Stack10 Stack16 StackOut StackIn Cap06 Cap10 CapOut CapIn Scree06 Scree10 Talus Fallen Boulder05A Boulder05B Boulder12A Boulder12B Boulder25A Boulder25B Boulder50A Boulder50B OutcropMid OutcropLow Ledge'.split()
    L = Land('rocks-mesa', names); low = L.chain(['Run10High', 12, 'Run06High', 'OutHigh', 'Run16High', 'InHigh', 'Run06High', -14, 'Run10High']); up = list(L.on(low, {'Run10High': 'Stack10', 'Run16High': 'Stack16', 'Run06High': 'Stack06', 'OutHigh': 'StackOut', 'InHigh': 'StackIn'})); top = []
    for k, x, y, z, yaw in up:
        m = L.P[k]; h = m.ends[1][2] / 2; d = m.up / cos(h); a = yaw + h; X, Y = x - d * sin(a), y + d * cos(a)
        for n, at in dict(Stack10=[('Cap10', 0)], Stack06=[('Cap06', 0)], Stack16=[('Cap10', 0), ('Cap06', 10)], StackOut=[('CapOut', 0)], StackIn=[('CapIn', 0)])[k]: L.put(n, X + at * cos(yaw), Y + at * sin(yaw), z + 10, yaw)
    E = L.edges[0]; height = lambda X, Y: (lambda d: np.where(d > 2.4, 20.9 + .5 * scene._noise(np.stack((X, Y, 0 * X), -1), 5, 14, 3), -.05 + .5 * soft((d + 12) / 11.) + .25 * scene._noise(np.stack((X, Y, 0 * X), -1), 6, 9, 3) * soft(-d / 6)))(L.away(X, Y))
    g = np.random.default_rng(4); f = lambda x, y: float(height(np.array([[x]]), np.array([[y]]))[0, 0])
    def foot(k, chain, along, out, turn=0, sink=0.):
        _, x, y, z, yaw = chain; X, Y = x + along * cos(yaw) + out * sin(yaw), y + along * sin(yaw) - out * cos(yaw); L.put(k, X, Y, f(X, Y) - sink, yaw + turn)
    foot('Scree10', low[0], 0, .2); foot('Talus', low[3], 1.5, .3); foot('Scree06', low[3], 9, .2); foot('Fallen', low[5], -1, .5); foot('Scree10', low[6], .5, .2)
    for k, c, a, o in (('Boulder50A', 3, 5, 8), ('Boulder25A', 3, 1, 6), ('Boulder25B', 3, 11, 5.5), ('Boulder12A', 0, 4, 6), ('Boulder12B', 3, 8, 10), ('Boulder05A', 3, 4, 11), ('Boulder05B', 3, 7, 6), ('Boulder12A', 6, 5, 7), ('Boulder50B', 6, 2, 9), ('Boulder05A', 6, 6, 6), ('OutcropLow', 0, 3, 13), ('Boulder05B', 0, 6, 5)): foot(k, low[c], a, o, g.uniform(0, 6))
    chalk = lambda X, Y, Z: (lambda d, n: np.clip(np.stack([(.55 + .3 * n) * (1 + a * soft((d + 9 + 4 * n) / 9) * (d < 2)) for a in (3.2, 2.2, 3.6)], -1), 0, 4))(L.away(X, Y), scene._noise(np.stack((X, Y, 0 * X), -1), 8, 5, 3))
    man = low[3]; mx, my = man[1] + 6 * cos(man[4]) + 7 * sin(man[4]), man[2] + 6 * sin(man[4]) - 7 * cos(man[4]); c = E.mean(0); n = np.array((sin(radians(38)), -cos(radians(38))))
    views = [dict(name='mesa-edge', eye=(*(c + n * 52 + (4, 0)), 9), aim=(*c, 9.5), lens=30, size=(1500, 900)), dict(name='mesa-near', eye=(*(np.array((mx, my)) + n * 11 + (3, 0)), 2.0), aim=(*(np.array((mx, my)) - n * 8), 5.5), lens=26, size=(1500, 900)), dict(name='mesa-far', eye=(*(c + n * 200), 22), aim=(*c, 10), lens=45, size=(1500, 900))]
    return L, height, (-70, 110, -90, 60), views, dict(col=chalk, refs=[('man', (mx, my, f(mx, my)), .6, 1)])


SCENES = {'rocks-mesa': mesa}

if __name__ == '__main__':
    L, height, box, views, more = SCENES[sys.argv[1]](); pick = sys.argv[2:]; more['step'] = more.get('step', .8)
    for v in views:                                 # each on its own, so that they can be made side by side
        if not pick or v['name'] in pick: L.draw(v['name'], [v], height, box, **more)
