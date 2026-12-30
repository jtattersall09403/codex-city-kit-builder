"""Likenesses of the game's own furniture and small things for our working pictures alone, built on each piece's measured outline. Nothing here is exported or handed on."""
import math, re
import numpy as np
from looks import B, F, I, W
from lite import craft
from lite.mesh import Mesh
CLOTH = dict(rug=(.55, .42, .30), bed=(.62, .55, .40), sack=(.66, .56, .38), hung=(.60, .50, .36))


def prism(m, mat, o, a, b, col, w=None):
    o = np.asarray(o, float)[:, :2]; o = o[:-1] if len(o) > 3 and np.allclose(o[0], o[-1]) else o
    if np.sum(o[:, 0]*np.roll(o[:, 1], -1)-np.roll(o[:, 0], -1)*o[:, 1]) < 0: o = o[::-1]
    n = len(o); lo, hi = np.column_stack((o, np.full(n, a))), np.column_stack((o, np.full(n, b))); m.poly(mat, hi, None if mat != 'iwwood' else [(p[0]/2, W.v('board0', (p[1]*3) % 1*.9)) for p in hi], col)
    for k in range(n): j = (k+1) % n; L = math.dist(lo[k], lo[j]); m.quad(mat, lo[k], lo[j], hi[j], hi[k], [(a/2+k*.3, W.v('board1', .1)), (a/2+k*.3, W.v('board1', .1+min(.8, L/.45))), (b/2+k*.3, W.v('board1', .1+min(.8, L/.45))), (b/2+k*.3, W.v('board1', .1))] if mat == 'iwwood' else None, np.asarray(col)*.92)


def look(word, kind):
    if re.search('iron|anvil|brazier|cooking|strongbox|grind|lantern|forge', word): return 'iwmetal', (1., 1., 1.)
    if re.search('jar|urn|clay', word): return 'iwchalk', (.72, .42, .30)
    if kind in ('rug',): return 'iwearth', (2.6, 1.7, 1.1)
    if re.search('sack|pallet|cloth|washing', word): return 'iwchalk', (.66, .56, .40)
    if re.search('rope|basket|firewood', word): return 'iwearth', (2.6, 2.1, 1.5)
    return 'iwwood', (1., .92, .84)


def thing(m, word, kind, layers, w, d, h, at, turn):
    """One piece from its layers; a table, a bench and a chest get the parts that make them what they are."""
    mat, col = look(word, kind); c, s = math.cos(turn), math.sin(turn); P = lambda x, y, z: (at[0]+x*c-y*s, at[1]+x*s+y*c, at[2]+z)
    if kind in ('table', 'seat') and not re.search('chair|settle', word) and h < 1.1:
        t = .055; r = .09 if kind == 'table' else .06; n = max(1, round(d/.22))
        for i in range(n): y = -d/2+(i+.5)*d/n; craft.member(m, P(-w/2, y, h-t/2), P(w/2, y, h-t/2), d/n-.006, t, W, f'board{i % 4}', seed=i, col=.95)
        for i in (-1, 1):
            for j in (-1, 1): craft.member(m, P(i*(w/2-.12), j*(d/2-.09), 0), P(i*(w/2-.14), j*(d/2-.10), h-t), r, r, W, 'beam0', seed=i+j+3, col=.85)
            craft.member(m, P(i*(w/2-.13), -d/2+.08, h-t-.07), P(i*(w/2-.13), d/2-.08, h-t-.07), .04, .10, W, 'board1', col=.8)
        craft.member(m, P(-w/2+.12, 0, .16), P(w/2-.12, 0, .16), .06, .05, W, 'beam1', col=.8); return
    if 'chair' in word:
        q = min(d, w); z = .44; [craft.member(m, P(-w*.42, -d*.38+i*d*.26, z), P(w*.42, -d*.38+i*d*.26, z), d*.25, .035, W, f'board{i}', seed=i) for i in range(4)]
        for i in (-1, 1): craft.member(m, P(i*w*.40, -d*.42, 0), P(i*w*.40, -d*.42, z), .055, .055, W, 'beam0', col=.85); craft.member(m, P(i*w*.40, d*.40, 0), P(i*w*.40, d*.46, h), .055, .055, W, 'beam0', col=.85)
        for i in range(3): craft.member(m, P(-w*.40, d*.44, z+.18+i*(h-z-.2)/2.6), P(w*.40, d*.44, z+.18+i*(h-z-.2)/2.6), .03, .11, W, 'board1', seed=i)
        return
    if re.search('chest|strongbox', word):
        q = (1., .9, .8) if 'chest' in word else (.6, .55, .5)
        for i in range(3): z = h*.62*(i+.5)/3; [craft.member(m, P(-w/2, j*(d/2-.02), z), P(w/2, j*(d/2-.02), z), .04, h*.2, W, f'board{i}', seed=i+j, col=np.array(q)) for j in (-1, 1)]; [craft.member(m, P(j*(w/2-.02), -d/2, z), P(j*(w/2-.02), d/2, z), .04, h*.2, W, f'board{i}', seed=i, col=np.array(q)) for j in (-1, 1)]
        A = np.linspace(0, math.pi, 7); G = np.array([[P(x, -math.cos(a)*d/2, h*.62+math.sin(a)*h*.38) for a in A] for x in (-w/2, w/2)]); m.grid('iwwood', G, np.stack(np.broadcast_arrays(np.array([0, w/2])[:, None], W.v('board1', np.linspace(.05, .9, 7))[None]), -1), np.array(q), True, back=False)
        for x in (-1, 1): m.poly('iwwood', [P(x*w/2, -math.cos(a)*d/2, h*.62+math.sin(a)*h*.38) for a in (A if x > 0 else A[::-1])], None, .7)
        for x in (-w*.33, w*.33, 0): m.grid('iwmetal', np.array([[P(x+q_, -math.cos(a)*(d/2+.008), h*.62+math.sin(a)*(h*.38+.008)) for a in A] for q_ in (-.03, .03)]), np.stack(np.broadcast_arrays(np.linspace(0, 1, 7)[None], I.v('strap', np.array([.1, .9]))[:, None]), -1), 1., True); m.beam('iwmetal', P(x, -d/2-.006, 0), P(x, -d/2-.006, h*.62), .06, .012, uvrow=(I.v('strap', 0), I.v('strap', 1)))
        return
    if 'barrel' in word and 'stand' not in word or 'cask' == word:
        r = min(w, d)/2; prof = [(.0, r*.82), (h*.12, r*.90), (h*.5, r), (h*.88, r*.90), (h, r*.82), (h, r*.74), (h*.965, r*.74), (h*.965, .01)]; n = 14
        G = np.array([[P(q*math.cos(a), q*math.sin(a), z) for a in np.linspace(0, math.tau, n+1)] for z, q in prof]); m.grid('iwwood', G, np.stack(np.broadcast_arrays(np.array([z for z, _ in prof])[:, None]/2, W.v('board1', np.abs((np.arange(n+1)*.5) % 1-.5)*1.6+.1)[None]), -1), .9, True)
        for z in (.10, .30, .70, .90): q = float(np.interp(z*h, [p[0] for p in prof[:5]], [p[1] for p in prof[:5]]))+.006; m.grid('iwmetal', np.array([[P(q*math.cos(a), q*math.sin(a), z*h+e) for a in np.linspace(0, math.tau, n+1)] for e in (-.025, .025)]), np.stack(np.broadcast_arrays(np.linspace(0, 4, n+1)[None], I.v('strap', np.array([.05, .95]))[:, None]), -1), 1., True)
        return
    if kind == 'bed' and 'pallet' in word or word == 'cot':
        L = max(w, d); X = w > d; q = lambda u, v, z: P(u, v, z) if X else P(v, u, z); B_ = min(w, d); z0 = .0 if 'pallet' in word else .36; g = np.random.default_rng(int(abs(at[0]*31+at[1]*17))+1)
        if z0: [craft.member(m, q(i*(L/2-.06), j*(B_/2-.06), 0), q(i*(L/2-.06), j*(B_/2-.06), z0+.12), .08, .08, W, 'beam0', col=.8) for i in (-1, 1) for j in (-1, 1)]; [craft.member(m, q(-L/2, j*(B_/2-.05), z0-.06), q(L/2, j*(B_/2-.05), z0-.06), .05, .14, W, 'board1', col=.85) for j in (-1, 1)]
        for a, b, zz, c_ in ((-L/2+.04, L/2-.04, .13, (.60, .52, .36)), (-L/2+.10, L/2-.62, .165, (.42, .36, .30)), (L/2-.50, L/2-.10, .23, (.72, .68, .56))):
            U, V = np.linspace(a, b, 9), np.linspace(-1, 1, 9); Z = lambda u, v: z0+zz*(1-abs(v)**6)*(1-abs((u-(a+b)/2)/((b-a)/2))**8)+.012*math.sin(9*u+5*v)+.01*g.normal(); G = np.array([[q(u, v*(B_/2-.05), Z(u, v)) for v in V] for u in U]); m.grid('iwchalk', G if not X else G[:, ::-1], G[..., :2]/2.2, np.array(c_), True)
        return
    for a, b, outs in layers:
        for o in outs: prism(m, mat, o, a, b, col)


SMALL = dict(food=(.75, .55, .30), clutter=(.70, .60, .48), ingredient=(.45, .55, .32), hide=(.42, .30, .20), gem=(.6, .3, .7), weapon=(.6, .6, .6), tool=(.55, .5, .45))


def small(m, t, at, turn, g):
    """A small thing by its size and its kind: a vessel is turned, a blade is long and grey, the rest a rounded lump."""
    w, d, h = [max(v, .02) for v in t['size']]; n = t['name']; k = t['kind']; c, s = math.cos(turn), math.sin(turn); P = lambda x, y, z: (at[0]+x*c-y*s, at[1]+x*s+y*c, at[2]+z); col = np.array(SMALL.get(k, (.6, .52, .42)))*g.uniform(.8, 1.15)
    if re.search('bowl|dish|plate|cup|mug|tankard|pot|kettle|bucket|jug|bottle|beaker|flagon|goblet|wine|ale|mead|potion|lantern|candle', n):
        r = min(w, d)/2; neck = .45 if re.search('bottle|wine|jug|potion|mead', n) else 1.; prof = [(0, r*.7), (h*.35, r), (h*.7, r*(.95 if neck == 1 else .6)), (h, r*neck), (h*.96, r*neck*.85), (h*.3, r*.6)]; mat = 'iwmetal' if re.search('kettle|pot|lantern|silver', n) else 'iwwood' if re.search('bucket|tankard|mug', n) else 'iwchalk'; A = np.linspace(0, math.tau, 10)
        m.grid(mat, np.array([[P(q*math.cos(a), q*math.sin(a), z) for a in A] for z, q in prof]), np.stack(np.broadcast_arrays(np.linspace(0, .3, 10)[None], np.array([z for z, _ in prof])[:, None]), -1), (1., 1., 1.) if mat != 'iwchalk' else col*np.array([1., .8, .66]), True); return
    if k in ('weapon', 'armour') or re.search('pick|hammer|tong|chisel|saw|shovel|sword|axe', n):
        a = max(w, d); X = w >= d; q = lambda u, v, z: P(u, v, z) if X else P(v, u, z); m.beam('iwwood', q(-a/2, 0, .02), q(a*.35, 0, .02), .03, .03, 1., (W.v('beam0', 0), W.v('beam0', .3)), True); m.beam('iwmetal', q(a*.05 if 'sword' in n or 'dagger' in n else a*.32, 0, .02), q(a/2, 0, .02), min(.16, min(w, d)*.7), .015, 1., (I.v('plate', 0), I.v('plate', .4)), True); return
    if re.search('book|ledger|letter|note|paper|chart|certificate|map', n): m.box('iwwood' if h > .02 else 'iwchalk', P(0, 0, 0), (w, d, h), turn, col*np.array([.9, .7, .6]) if h > .02 else (.9, .85, .7)); return
    A = np.linspace(0, math.tau, 8); m.grid('iwmetal' if k == 'ingot-or-ore' else 'iwchalk', np.array([[P(w/2*q*math.cos(a), d/2*q*math.sin(a), h*z) for a in A] for z, q in ((0, .7), (.3, 1.), (.75, .8), (1., .02))]), np.zeros((4, 8, 2))+.3, col, True)


def goods(d): return [m for m in getattr(d, 'held', []) if m.count]
