"""python kits/xanmeer-ruin/sculpts.py [sheet ...]     Carves what the ruins are known by into kits/xanmeer-ruin/made, once: gods, heads, snakes, a sun. Each is a solid written here; kits/core/lite/carving.py brings it to a light mesh and a sheet.

All are of the same grey stone, so they stand beside XanSlab and XanCarve. Metres; each looks to -y with its foot at 0."""
import functools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[0]/'core'), str(HERE.parents[0]/'xanmeer-stone')]
from lite import carving as cv                                    # noqa: E402
from lite.carving import Noise, box, cut, ease, egg, join, length, line, rod, turn      # noqa: E402

MADE = HERE/'made'
STONE = np.array([.325, .292, .222], 'f4'); MOSS = np.array([.115, .150, .045], 'f4')
BIG, MID, FINE, HAIR = Noise(1, .9, 2), Noise(2, .28, 3), Noise(3, .05, 3), Noise(4, .55, 3)
fold = lambda P: np.concatenate([np.abs(P[..., :1]), P[..., 1:]], -1)


@functools.lru_cache(None)
def drawn():
    from sheets import trim
    B = {k: trim.trim()[1][y+6:y+h-6] for k, (y, h) in trim.BANDS.items()}; R = trim.relief()[1]; L = {k: R[y:y+h, x:x+w] for k, (x, y, w, h) in trim.PANELS.items()}; low = lambda H: H-np.percentile(H, 12); return {k: low(v) for k, v in B.items()}, {k: low(v) for k, v in L.items()}


def band(name, o, x, z, w, h, depth=2.2): H = drawn()[0][name]; return cv.Relief(H, o, x, z, w, h, depth, every=h*H.shape[1]/H.shape[0])


def panel(name, o, x, z, w, h, depth=2.2): return cv.Relief(drawn()[1][name], o, x, z, w, h, depth)


def cracks(P, wide=.030, deep=.018, scale=1.): v = HAIR(P*scale); return -deep*(1-ease(np.abs(v), 0, wide))*ease(MID(P*.6+3.), -.05, .45)


def old(P, k, base=STONE, moss=.5, dark=.0, wet=0.):
    """The colour of stone that has stood in the damp for three thousand years: pale where it is rubbed, black in the folds, moss where water stays."""
    s = ease(k['shade'], .10, .95); f = k['fine']; t = (.34+.80*s)*(1+.17*MID(P)+.13*FINE(P)+.10*BIG(P)); t = t*(1+np.clip(f*16, -.55, .32)); run = ease(Noise(9, .16, 2)(P*np.array([1, 1, .10], 'f4')), .15, .75)*ease(1-np.abs(k['up']), .3, .9)
    c = base*t[:, None]*(1-.30*run[:, None])*(1+np.stack([BIG(P*1.3+5)*.07, 0*t, -BIG(P*1.3+5)*.10], 1)); m = ease(MID(P*.8+9)*.55+BIG(P+4)*.45+.55*k['up']+.45*(1-s)+np.clip(-f*14, 0, .3), 1.30-1.05*moss, 1.75-1.05*moss); g = MOSS*(.55+.75*s*(1+.45*FINE(P*1.7)))[:, None]; return c*(1-m[:, None])+g*m[:, None]


def scaled(c, deep=.012): return deep*(1-(1-np.clip(c*1.25, 0, 1))**2.6)-deep*.62


# ---- a seated god, four metres high
class God:
    """pose: 'bowl' (hands under a bowl) or 'knees' (hands on its knees)."""
    def __init__(self, pose):
        self.pose = pose; w, d = 2.06, 1.02
        X, Z = (1, 0, 0), (0, 0, 1); back = (-1, 0, 0); self.R = [panel('serpent', (.52, 1.0, .62), back, Z, 1.04, 1.86, 3.0), band('glyph', (1.03, 1.0, 2.56), back, Z, 2.06, .22, 3.), band('glyph', (1.03, 1.0, .30), back, Z, 2.06, .24, 3.), band('glyph', (.98, 1.0, .56), Z, X, 1.98, .34, 3.), band('glyph', (-.98+.34, 1.0, .56), Z, X, 1.98, .34, 3.),
            band('glyph', (-1.03, -1.29, .03), X, Z, 2.06, .20, 3.), band('fret', (-.46, -.36, 3.42), X, Z, .92, .15, 2.4), band('glyph', (-.37, -.30, 3.585), X, Z, .74, .15, 2.4)]
        for w_, d_, z_, h_ in ((.94, .98, 3.42, .15), (.76, .86, 3.585, .15), (.54, .66, 3.765, .21)):          # signs round the other faces of the crown, and on its top, which a thrown god shows
            self.R += [band('glyph', (w_/2, .14+d_/2, z_), back, Z, w_, h_, 2.4), band('glyph', (w_/2, .14-d_/2, z_), (0, 1, 0), Z, d_, h_, 2.4), band('glyph', (-w_/2, .14+d_/2, z_), (0, -1, 0), Z, d_, h_, 2.4)]
        self.R += [panel('maze', (-.24, -.17, 4.0), X, (0, 1, 0), .48, .62, 2.6)]
        for g in (-1, 1): self.R += [band('glyph', (g*1.03, .94 if g < 0 else -1.26, .03), (0, 1, 0) if g > 0 else (0, -1, 0), Z, 2.2, .20, 3.), band('glyph', (g*1.03, .98 if g < 0 else .64, .62), (0, -1, 0) if g < 0 else (0, 1, 0), Z, .34, 1.98, 2.4)]

    def parts(self, P):
        X = fold(P); D = {}
        D['seat'] = join(box(P, (0, -.16, .13), (2.06, 2.26, .26), .03), box(P, (0, .82, 1.44), (2.06, .36, 2.76), .035), box(P, (0, .35, .52), (1.5, .8, .5), .04), k=.02)
        body = join(egg(X, (0, .34, 1.20), (.66, .44, .72)), egg(X, (.18, .20, 2.02), (.58, .40, .46)), egg(X, (.76, .24, 2.22), (.30, .30, .27)), egg(X, (0, .18, 2.62), (.40, .36, .40)), k=.16)
        thigh = join(rod(X, (.40, .30, .92), (.50, -.62, .98), .32, .27), egg(X, (.50, -.70, 1.00), (.27, .24, .25)), rod(X, (.50, -.72, .90), (.50, -.66, .40), .235, .175), k=.10); foot = join(box(X, (.50, -.80, .35), (.40, .62, .24), .08), *[rod(X, (.50+i*.125, -.98, .37), (.50+i*.145, -1.17, .30), .078, .05) for i in (-1, 0, 1)], k=.04)
        if self.pose == 'bowl':
            arm = join(rod(X, (.88, .20, 2.18), (1.00, -.10, 1.58), .215, .20), rod(X, (1.00, -.10, 1.56), (.50, -.72, 1.60), .19, .13), k=.08); hand = join(egg(X, (.40, -.80, 1.62), (.17, .15, .10)), *[line(X, np.array([(.46-.02*i, -.70-.085*i, 1.64), (.31-.02*i, -.74-.085*i, 1.585), (.17, -.76-.075*i, 1.60)], 'f4'), (.048, .046, .036)) for i in range(4)], rod(X, (.44, -.72, 1.70), (.47, -.92, 1.86), .055, .04), k=.022)
            r = np.hypot(P[..., 0], P[..., 1]+.90); z = P[..., 2]; out = np.interp(z, [1.60, 1.63, 1.74, 1.90, 2.06, 2.13], [.17, .24, .42, .545, .60, .61]); inn = np.interp(z, [1.70, 1.78, 1.92, 2.13], [.02, .28, .45, .54]); bowl = np.maximum(np.maximum((r-out)*.75, np.abs(z-1.865)-.265), -np.maximum((inn-r)*-1.*-.75, 1.72-z)*0-9); bowl = np.maximum(np.maximum((r-out)*.75, np.abs(z-1.865)-.265), np.minimum((inn-r)*.75, z-1.72)*1.); bowl = np.minimum(bowl, np.maximum(np.abs(r-.585)-.050, np.abs(z-2.09)-.045)); D['bowl'] = bowl
        else:
            arm = join(rod(X, (.88, .20, 2.18), (.98, .02, 1.52), .215, .19), rod(X, (.98, .02, 1.50), (.60, -.60, 1.32), .185, .13), k=.08); hand = join(egg(X, (.54, -.70, 1.285), (.17, .17, .075)), *[line(X, np.array([(.40+.095*i, -.76, 1.31), (.40+.10*i, -.92, 1.25), (.40+.10*i, -.985, 1.10)], 'f4'), (.050, .046, .034)) for i in range(4)], k=.022)
        D['skin'] = join(body, thigh, arm, k=.05); D['skin'] = join(D['skin'], foot, hand, k=.03)
        D['kilt'] = join(box(P, (0, -.70, .74), (.40, .10, 1.0), .02), box(P, (0, .02, 1.22), (1.30, .86, .20), .05), k=.02); r = np.hypot(P[..., 0], P[..., 1]*1.35-.20); D['collar'] = np.maximum(np.abs(length(np.stack([P[..., 0]*.88, (P[..., 1]-.22)*1.25, (P[..., 2]-2.62)*1.05], -1))-.60)-.045, P[..., 2]-2.52)
        # its head: a crocodile's, broad in the snout, eyes high and to the side
        T = turn(.06); skull = egg(X, (0, .02, 3.02), (.45, .48, .33)); q = -P[..., 1]; w = np.interp(q, [.05, .45, .85, 1.05, 1.15], [.40, .325, .27, .255, .20]); top = np.interp(q, [.1, .45, .8, 1.02, 1.12], [3.24, 3.13, 3.075, 3.12, 3.06]); foot_ = 2.90; S = np.stack([np.abs(P[..., 0])-w+.09, np.abs(q-.60)-.56+.09, np.abs(P[..., 2]-(top+foot_)/2)-(top-foot_)/2+.09], -1); snout = (length(np.maximum(S, 0))+np.minimum(S.max(-1), 0)-.09)*.85
        jaw = join(box(X, (0, -.52, 2.665), (.54, 1.02, .15), .055, turn(-.13)), egg(X, (.20, -.02, 2.72), (.22, .32, .18)), k=.08); brow = join(egg(X, (.27, -.20, 3.24), (.135, .22, .115)), rod(X, (.24, -.36, 3.20), (.16, -.80, 3.11), .055, .03), k=.06)
        head = join(join(skull, snout, k=.10), jaw, brow, egg(X, (.115, -1.02, 3.10), (.085, .085, .075)), k=.045); head = cut(head, box(X, (0, -.62, 2.845), (.50, .98, .065), .02, turn(-.06)), egg(X, (.12, -1.075, 3.135), (.030, .045, .026)), k=.015)
        for u, l in ((.98, .16), (.86, .10), (.76, .13), (.65, .10), (.55, .13), (.45, .09), (.35, .11)): x = np.interp(u, [.05, .45, .85, 1.05], [.36, .285, .232, .205]); head = np.minimum(head, rod(X, (x, -u, 2.925), (x+.008, -u, 2.925-l), .036, .007)); head = np.minimum(head, rod(X, (x-.014, -u+.05, 2.70+.12*(u-.5)*0+.02), (x-.006, -u+.05, 2.80+.02), .028, .006))
        for x in (.045, .135): head = np.minimum(head, rod(X, (x, -1.095, 2.93), (x, -1.10, 2.84), .028, .006))
        D['head'] = head; D['eye'] = egg(X, (.335, -.235, 3.245), (.075, .105, .080))
        cap = join(box(X, (0, .20, 3.20), (1.02, .60, .48), .10), box(X, (.485, .10, 2.80), (.24, .42, .98), .05, turn(0, .10)), k=.05); D['cloth'] = cut(cap, egg(X, (0, -.20, 3.02), (.40, .36, .28)), k=.02); D['crown'] = join(box(P, (0, .14, 3.495), (.94, .98, .17), .02), box(P, (0, .14, 3.66), (.76, .86, .17), .02), box(P, (0, .14, 3.87), (.54, .66, .26), .025), k=.008)
        return D

    def solid(self, P):
        D = self.parts(P); f = join(D['skin'], D['collar'], k=.015); f = join(f, D['head'], k=.05); f = np.minimum(f, D['eye']); f = join(f, D['cloth'], D['crown'], D['kilt'], D['seat'], k=.018)
        if 'bowl' in D: f = join(f, D['bowl'], k=.012)
        return f+.010*BIG(P*2.2)+.0075*MID(P*1.6)

    def fine(self, P, k):
        D = self.parts(P); N = list(D); near = np.stack([D[n] for n in N]).argmin(0); on = {n: near == i for i, n in enumerate(N)}; k['on'] = on; n = k['n']; out = np.zeros(len(P), 'f4'); X = fold(P); z = P[..., 2]
        s = on['skin']; belly = ease(-n[:, 1], .35, .7)*(np.abs(P[..., 0]) < .52)*(z > 1.32)*(z < 2.45)*s; c, _ = k['hide']; out += np.where(s, scaled(c, .013)*(1-belly), 0)+belly*(.014*np.abs(np.sin(z*np.pi/.135))**.6-.006)
        c2, _ = k['snout']; h = on['head']; eye = length(X-np.array([.335, -.235, 3.245], 'f4')); lid = ease(.17-eye, 0, .03)*ease(eye-.09, 0, .02); lip = np.abs(z-(2.905 if True else 0)); out += np.where(h, scaled(c2, .010)*(1-lid)+.012*lid*np.sin((eye-.09)*np.pi/.028)-.014*(1-ease(lip, .0, .014))*(P[..., 1] < -.05)*(np.abs(n[:, 2]) < .8), 0)
        e = on['eye']; ex = X-np.array([.41, -.255, 3.25], 'f4'); r = np.hypot(ex[..., 1], ex[..., 2]); out += np.where(e, -.022*(1-ease(r, .030, .040))+.006*(1-ease(np.abs(r-.055), 0, .010)), 0)
        cl = on['cloth']; w = np.where(z > 3.05, np.abs(X[..., 0])*1.+z*.6, z); out += np.where(cl, .013*np.sign(np.sin(w*np.pi*2/.115))*ease(np.abs(np.sin(w*np.pi*2/.115)), .0, .35), 0)
        co = on['collar']; rr = length(np.stack([P[..., 0], (P[..., 1]-.22)*1.3, P[..., 2]-2.75], -1)); out += np.where(co, .012*np.sign(np.sin(rr*np.pi*2/.12)), 0)
        cr = on['crown']; a = np.where(np.abs(n[:, 0]) > .7, P[..., 1], P[..., 0]); out += np.where(cr & (np.abs(n[:, 2]) < .6) & (z > 9.), .010*np.sign(np.sin(a*np.pi*2/.10)), 0)
        if 'bowl' in on: b = on['bowl']; a = np.arctan2(P[..., 0], -(P[..., 1]+.9)); out += np.where(b & (z > 1.80) & (z < 2.03), .020*np.abs(np.sin(a*11))**.7-.010, 0)+np.where(b, -.012*((np.abs(z-1.79) < .010) | (np.abs(z-2.035) < .009)), 0)
        kl = on['kilt']; out += np.where(kl & (n[:, 1] < -.6) & (np.abs(P[..., 0]) < .19), .016*np.abs(np.sin(P[..., 0]*np.pi/.076))**.6-.010-.010*(np.abs(np.abs(z-.74)-.40) < .012), 0)+np.where(kl & (z > 1.13), .010*np.sign(np.sin(np.arctan2(P[..., 0], P[..., 1])*22)), 0)
        r = np.zeros(len(P), 'f4')
        for q in self.R: r = np.maximum(r, q(P, n))
        out += r*(on['seat'] | on['crown']); seam = np.minimum(np.abs(z-1.335-.02*np.sign(P[..., 0])), np.minimum(np.abs(z-2.44), np.where(z < 1.335, np.abs(P[..., 0]-.30), np.where(z < 2.44, np.abs(P[..., 0]+.36), 1.)))); out -= .016*(1-ease(seam, .002, .013))*(s | cl)
        return out+cracks(P)+.0030*FINE(P)+.0014*FINE(P*3.1)


def god(pose):
    g = God(pose); return cv.Piece(f'god_{pose}', g.solid, (-1.35, -1.50, 0), (1.35, 1.03, 4.02), tris=7600, fine=g.fine, colour=lambda P, k: old(P, k, moss=.42), cells=dict(hide=lambda P: .085+.05*np.clip((2.4-P[:, 2])/2.4, 0, 1), snout=.062), grid=.0165, cell=(0, 0, .5, 1.) if pose == 'bowl' else (.5, 0, .5, 1.))


# ---- a feathered snake's head with its jaws open, a metre from neck to snout
class Head:
    """raw: half of it is still in the block it is cut from."""
    def __init__(self, raw=False): self.raw = raw

    def parts(self, P):
        X = fold(P); q = -P[..., 1]; D = {}; w = np.interp(q, [.25, .50, .80, .98, 1.04], [.235, .20, .150, .150, .115]); top = np.interp(q, [.25, .48, .70, .88, 1.02], [.74, .70, .625, .640, .60]); low = np.interp(q, [.25, .6, .95, 1.03], [.40, .425, .405, .44]); S = np.stack([X[..., 0]-w+.06, np.abs(q-.60)-.43+.06, np.abs(P[..., 2]-(top+low)/2)-(top-low)/2+.06], -1)
        upper = (length(np.maximum(S, 0))+np.minimum(S.max(-1), 0)-.06)*.8; w2 = np.interp(q, [.2, .6, .95], [.21, .165, .105]); mid = np.interp(q, [.2, .55, .95], [.20, .135, .185]); S = np.stack([X[..., 0]-w2+.045, np.abs(q-.56)-.40+.045, np.abs(P[..., 2]-mid)-.065+.045], -1); jaw = (length(np.maximum(S, 0))+np.minimum(S.max(-1), 0)-.045)*.8
        head = join(upper, egg(P, (0, -.30, .56), (.25, .28, .235)), egg(X, (.055, -.955, .640), (.075, .085, .060)), k=.07); head = join(head, join(jaw, egg(X, (.165, -.24, .33), (.085, .17, .20)), k=.06), k=.05); head = join(head, box(P, (0, -.10, .43), (.46, .26, .66), .09), k=.08)
        brow = line(X, np.array([(.120, -.72, .635), (.175, -.58, .705), (.215, -.42, .755), (.210, -.26, .750), (.245, -.13, .815), (.300, -.09, .930)], 'f4'), (.020, .036, .044, .042, .034, .012)); curl = line(X, np.array([(.105, -.90, .66), (.135, -.95, .72), (.120, -1.02, .735), (.095, -1.02, .690)], 'f4'), (.020, .024, .022, .014)); head = join(head, brow, curl, k=.028); head = cut(head, egg(X, (.062, -1.035, .640), (.022, .035, .020)), k=.01)
        lip = line(X, np.array([(.225, -.30, .415), (.198, -.52, .440), (.158, -.78, .425), (.140, -.95, .420)], 'f4'), (.026, .024, .022, .022)); lip2 = line(X, np.array([(.205, -.30, .235), (.172, -.55, .195), (.128, -.80, .215), (.095, -.94, .240)], 'f4'), (.024, .022, .020, .020)); head = join(head, lip, lip2, k=.02)
        for u, l, r in ((.93, .175, .034), (.84, .085, .024), (.75, .10, .025), (.66, .08, .023), (.57, .095, .024), (.48, .07, .022), (.40, .075, .021)): x = float(np.interp(u, [.3, .5, .8, .95], [.21, .188, .146, .128])); head = np.minimum(head, line(X, np.array([(x, -u, .42), (x+.006, -u-.006, .42-l*.55), (x, -u+.022, .42-l)], 'f4'), (r, r*.72, .004)))
        for u, l in ((.90, .115), (.80, .07), (.70, .08), (.61, .06), (.52, .07), (.43, .05)): x = float(np.interp(u, [.3, .55, .8, .94], [.19, .160, .118, .085])); head = np.minimum(head, rod(X, (x, -u, .22), (x-.004, -u+.012, .22+l), .022, .004))
        D['head'] = join(head, line(P, np.array([(0, -.30, .30), (0, -.55, .265), (0, -.80, .290), (0, -.98, .245)], 'f4')*1., (.060, .055, .048, .018)), k=.02); D['eye'] = egg(X, (.205, -.475, .648), (.048, .062, .050)); f = None; Y = P*np.array([1, 1.7, 1], 'f4')
        for i in range(7):
            a = np.pi*(-.14+.092*i); c, s = np.cos(a), np.sin(a); Z = fold(Y); d = join(rod(Z, (.20*c, -.10, .46+.20*s), (.46*c, -.045, .46+.44*s), .050, .066), rod(Z, (.46*c, -.045, .46+.44*s), (.53*c, .02, .46+.53*s), .060, .020), k=.02)*.75; f = d if f is None else np.minimum(f, d)
        for i in range(6): a = np.pi*(-.10+.10*i); c, s = np.cos(a), np.sin(a); Z = fold(Y); f = np.minimum(f, rod(Z, (.18*c, -.30, .46+.18*s), (.355*c, -.22, .46+.345*s), .040, .050)*.75)
        D['ruff'] = f; return D

    def solid(self, P):
        D = self.parts(P); f = join(np.minimum(D['head'], D['eye']), D['ruff'], k=.015)
        if self.raw: g = .045*np.sign(np.sin(P[..., 1]*9))*0+.02*MID(P*2.2); f = np.minimum(f, np.maximum(box(P, (.20, -.50, .40), (.62, 1.10, .92), .02)+g, -(P[..., 0]-.03+.05*BIG(P*3)))); f = np.minimum(f, box(P, (0, -.50, -.035), (.92, 1.20, .15), .02)+.4*g)
        return f+.0035*BIG(P*5)+.0028*MID(P*4)

    def fine(self, P, k):
        D = self.parts(P); near = np.stack([D[n] for n in ('head', 'eye', 'ruff')]).argmin(0); raw = np.zeros(len(P), bool)
        if self.raw: raw = np.minimum(np.minimum(D['head'], D['eye']), D['ruff']) > .012
        k['raw'] = raw; k['on'] = near; X = fold(P); n = k['n']; c, _ = k['hide']; eye = length(X-np.array([.205, -.475, .648], 'f4')); lid = ease(.115-eye, 0, .02)*ease(eye-.050, 0, .012); mouth = (P[..., 2] > .20) & (P[..., 2] < .425) & (X[..., 0] < .20) & (P[..., 1] < -.30)
        out = np.where(near == 0, scaled(c, .0062)*(1-lid)*(~mouth)+.0065*lid*np.sin((eye-.05)*np.pi/.0165), 0); q = X[..., 1:]-np.array([-.482, .650], 'f4'); r = np.abs(q[..., 0]*1.5)*.6+np.abs(q[..., 1])*.35; out += np.where(near == 1, -.016*(1-ease(r, .010, .015)), 0)
        a = np.arctan2(P[..., 2]-.46, X[..., 0]); v = (a/np.pi+.14)/.092; t = np.abs(v-np.rint(v)); rr = np.hypot(X[..., 0], P[..., 2]-.46); outer = rr > .37; barb = np.sin((rr+t*.35)*np.pi*2/.036); out += np.where(near == 2, -.008*(1-ease(t, .03, .075))+np.where(outer | True, .0032*np.sign(barb)*ease(np.abs(barb), 0, .4)*(t > .09), 0), 0)
        out = np.where(near == 0, out+.0045*np.abs(np.sin((P[..., 1]+.1)*np.pi/.045))*(P[..., 2] < .20)*(~lid.astype(bool)), out)
        if self.raw:                                                 # the point's rows on what is not yet cut
            g = np.where(np.abs(n[:, 0]) > .6, P[..., 1]+P[..., 2]*.7, np.where(np.abs(n[:, 1]) > .6, P[..., 0]+P[..., 2]*.8, P[..., 0]*.8+P[..., 1])); g = g+.012*MID(P*2); h = np.sin(g*np.pi*2/.034); out = np.where(raw, .0050*h*ease(FINE(P*.35)+.5, 0, .5)+.004*FINE(P*.6), out)
        return out+cracks(P*2.6, .03, .008)*(~raw)+.0011*FINE(P*2)+.0006*FINE(P*5)


def head(name='head', raw=False, **k):
    g = Head(raw)
    def colour(P, q):
        c = old(P*2.2, q, moss=.05 if raw else .46)
        if raw: fresh = np.array([.50, .455, .36], 'f4')*(.30+.80*ease(q['shade'], .1, .95))[:, None]*(1+.10*FINE(P*2)+.12*MID(P*3))[:, None]*(1+np.clip(q['fine']*40, -.4, .25))[:, None]; c = np.where(q['raw'][:, None], fresh, c*.35+fresh*.75)
        return c
    return cv.Piece(name, g.solid, (-.62, -1.14, -.12), (.62, .10, 1.06), tris=4600, fine=g.fine, colour=colour, cells=dict(hide=(lambda P: .030+.030*np.clip(1+P[:, 1], 0, 1), (1.15, .8, 1.15))), grid=.0066, **k)


# ---- a cobra that rears off a pier: it leaves the stone at the origin
class Cobra:
    def __init__(self):
        from scipy.interpolate import CubicSpline
        from scipy.spatial import cKDTree
        K = np.array([(0, .10, -.10), (0, -.10, .04), (0, -.30, .26), (0, -.37, .52), (0, -.31, .78), (0, -.36, 1.00), (0, -.52, 1.09)]); self.u = np.linspace(0, 6, 400); self.C = CubicSpline(np.arange(7), K)(self.u); self.T = cKDTree(self.C); self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.C, axis=0), axis=1))]; self.H = np.array((0, -.50, 1.10), 'f4'); self.A = turn(.30).astype('f4')

    def parts(self, P):
        d, i = self.T.query(P); v = self.u[i]/6; body = d-(.165-.060*v); hood = egg(P, (0, -.335, .74), (.355, .095, .38)); hood = cut(hood, egg(P, (0, -.47, .74), (.20, .075, .30)), k=.05); X = (P-self.H) @ self.A; X = np.concatenate([np.abs(X[..., :1]), X[..., 1:]], -1); q = -X[..., 1]
        w = np.interp(q, [-.15, 0, .15, .30, .44, .48], [.10, .165, .150, .110, .085, .055]); top = np.interp(q, [-.15, 0, .15, .32, .46], [.07, .115, .100, .060, .030]); S = np.stack([X[..., 0]-w+.035, np.abs(q-.16)-.32+.035, np.abs(X[..., 2]-(top-.02)/2)-(top+.02)/2+.035], -1); skull = (length(np.maximum(S, 0))+np.minimum(S.max(-1), 0)-.035)*.8
        J = turn(-.46).astype('f4'); Y = (X-np.array([0, .0, -.045], 'f4')) @ J.T; w = np.interp(-Y[..., 1], [0, .2, .40], [.140, .100, .060]); S = np.stack([Y[..., 0]-w+.02, np.abs(-Y[..., 1]-.19)-.22+.02, np.abs(Y[..., 2])-.026+.02], -1); jaw = (length(np.maximum(S, 0))+np.minimum(S.max(-1), 0)-.02)*.8
        brow = line(X, np.array([(.120, .06, .100), (.128, -.06, .118), (.112, -.18, .100), (.080, -.28, .066)], 'f4'), (.012, .026, .022, .010)); f = join(join(body, hood, k=.07), skull, egg(X, (.115, .02, .02), (.065, .11, .070)), k=.05); f = join(f, jaw, brow, k=.022); f = cut(f, egg(X, (.045, -.470, .022), (.012, .018, .010)), k=.006)
        for x, y, r, l in ((.058, -.405, .019, .135), (.070, -.31, .010, .045), (.082, -.24, .010, .040), (.095, -.17, .009, .035)): f = np.minimum(f, line(X, np.array([(x, y, -.01), (x, y-.012, -.01-l*.5), (x-.003, y+.02, -.01-l)], 'f4'), (r, r*.7, .003)))
        f = join(f, line(X, np.array([(0, .0, -.075), (0, -.22, -.105), (0, -.38, -.085), (0, -.46, -.13)], 'f4'), (.030, .024, .015, .006)), k=.012); return f, X, i, body, hood

    def solid(self, P): return self.parts(P)[0]+.0025*BIG(P*5)+.002*MID(P*4)

    def fine(self, P, k):
        f, X, i, body, hood = self.parts(P); c, _ = k['hide']; n = k['n']; front = ease(-n[:, 1], .25, .55)*(np.abs(P[..., 0]) < .115)*(P[..., 2] < .98)*(X[..., 1] > -.02); s = self.s[i]; out = scaled(c, .0058)*(1-front)+front*(.012*np.abs(np.sin(s*np.pi/.052))**.55-.007); eye = length(X-np.array([.138, -.115, .055], 'f4')); lid = ease(.062-eye, 0, .012)*ease(eye-.030, 0, .008); out = np.where(eye < .034, 0, out)*(1-lid)+.004*lid*np.sin((eye-.03)*np.pi/.010)
        mark = np.abs(np.hypot(np.abs(P[..., 0])-.135, (P[..., 2]-.80)*.8)-.055); out += np.where((n[:, 1] > .1) | (np.abs(P[..., 0]) > .12), -.007*(1-ease(mark, .010, .016)), 0)*(np.abs(P[..., 2]-.80) < .11); lip = np.abs(X[..., 2]+.002)*(np.abs(n @ self.A[:, 2]) < .7)+(np.abs(n @ self.A[:, 2]) >= .7); out -= .006*(1-ease(lip, .003, .009))*(X[..., 1] < .02)
        return out+cracks(P*2.6, .03, .007)+.0010*FINE(P*2)+.0005*FINE(P*5)


def cobra(**k): g = Cobra(); return cv.Piece('cobra', g.solid, (-.36, -1.06, -.16), (.36, .24, 1.30), tris=3400, fine=g.fine, colour=lambda P, q: old(P*2.2, q, moss=.36), cells=dict(hide=(lambda P: .034+.012*(P[:, 2] < .9), (1, 1, .72))), grid=.0062, **k)


# ---- the sun in beaten bronze, a metre in radius: its back at y 0, its middle at the origin
def sun(**k):
    G = drawn()[0]['glyph']
    def polar(P): return np.hypot(P[..., 0], P[..., 2]), np.arctan2(P[..., 2], P[..., 0])
    def high(P):
        r, a = polar(P); H = .045+.050*ease(.048-np.abs(r-.945), 0, .02)+.022*ease(.014-np.abs(r-.735), 0, .010)+.026*ease(.020-np.abs(r-.33), 0, .012); v = (a/(2*np.pi)*16) % 1-.5; i = np.floor(a/(2*np.pi)*16).astype(int) % 2; long = np.where(i == 0, .70, .585); t = np.clip((r-.31)/(long-.31), 0, 1); bend = np.where(i == 0, 0, .10*np.sin(t*7)); half = np.where(i == 0, .082, .062)*(1-t)**.8*(r > .30); off = np.abs((v+bend)*2*np.pi/16*r); H = H+.055*np.clip(1-off/np.maximum(half, 1e-3), 0, 1)*(r > .33)*(t < 1)*(.45+.55*(1-t)); H = H+.115*np.sqrt(np.clip(1-(r/.29)**2, 0, 1)); return H
    def solid(P): r, a = polar(P); return np.maximum(np.maximum(r-.995, P[..., 1]), (-P[..., 1]-high(P)*(1+.05*MID(P)))*.6)
    def fine(P, q):
        r, a = polar(P); out = np.zeros(len(P), 'f4'); from scipy.ndimage import map_coordinates; f = q['n'][:, 1] < -.2; m = (r > .755) & (r < .885) & f; h = G.shape[1]*(.13/(2*np.pi*.82))*4; out[m] = 2.0*map_coordinates(G, [(.885-r[m])/.13*(G.shape[0]-1), (a[m]/(2*np.pi) % 1)*round(2*np.pi*.82/(.13*G.shape[1]/G.shape[0]))*G.shape[1] % G.shape[1]], order=1, mode='grid-wrap')
        for rad, n, s in ((.945, 60, .020), (.705, 48, .011), (.33, 28, .013)): v = (a/(2*np.pi)*n) % 1-.5; d = np.hypot(v*2*np.pi/n*rad, r-rad); out += np.where(f, .55*np.sqrt(np.clip(s*s-d*d, 0, 1)), 0)
        x, z = np.abs(P[..., 0]), P[..., 2]; b = r < .28; eye = np.hypot((x-.095)*.8, (z-.045)*1.4); face = np.where(eye < .045, .010*np.sin(eye*np.pi/.045*2.), 0)-.014*((np.abs(z+.105+.6*x*x*4) < .012) & (x < .11))+.018*np.clip(1-np.hypot(x*2.2, (z+.02)*.8)/.055, 0, 1)-.008*(np.abs(np.hypot(x-.09, z-.02)-.095) < .007)*(z > .07); out += np.where(b & f, face, 0); hammer = Noise(12, .05, 1)(P); return out+.0022*hammer+.0009*FINE(P)-.004*(MID(P*2) > .75)
    def colour(P, q):
        s = ease(q['shade'], .1, .95); f = np.clip(q['fine']*40, -1, 1); g = ease(.50+.55*MID(P*1.2)+.35*BIG(P*2)+.75*(.62-s)-.35*f-.30*ease(-P[..., 1]-.075, 0, .05)+.3*Noise(13, .12, 2)(P*np.array([1, 1, .12], 'f4')), .35, .80)[:, None]; b = np.array([.40, .235, .085], 'f4')*(.35+.85*s*(1+.22*FINE(P))+.25*np.clip(f, 0, 1))[:, None]; v = np.array([.120, .235, .175], 'f4')*(.42+.75*s)[:, None]*(1+.18*FINE(P*1.5))[:, None]; return b*(1-g)+v*g
    return cv.Piece('sun', solid, (-1., -.30, -1.), (1., 0, 1.), tris=3000, fine=fine, colour=colour, open_='back', grid=.0085, **k)


# ---- what broke the stone, and what the stone was full of
class Tubes:
    """Roots: paths with a thickness at each point, flowing into one another where they touch."""
    def __init__(self, paths, step=.045):
        from scipy.spatial import cKDTree
        from lite.craft import smooth_path
        Q, R, A, S = [], [], [], []
        for K, r0, r1, pw in paths:
            q = np.asarray(smooth_path([tuple(map(float, v)) for v in K], step)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.gradient(q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; Q.append(q); R.append(r0+(r1-r0)*(s/s[-1])**pw); A.append(t); S.append(s)
        self.Q, self.R, self.A, self.S = map(np.concatenate, (Q, R, A, S)); self.t = cKDTree(self.Q)

    def __call__(self, P, k=.035):
        d, i = self.t.query(P, k=14); e = d-self.R[i]; e = e.astype('f4'); lo = e.min(-1); w = np.exp(-(e-lo[..., None])/k); return lo-k*.35*np.log(np.maximum(w.sum(-1), 1)/2.6).clip(0), i[np.arange(len(P)), e.argmin(-1)]

    def bark(self, P, n):
        _, i = self(P); a = self.A[i]; x = np.cross(a, np.where(np.abs(a[:, 2:]) > .8, [[1., 0, 0]], [[0, 0, 1.]])); x /= np.maximum(np.linalg.norm(x, axis=1), 1e-6)[:, None]; y = np.cross(a, x); q = P-self.Q[i]; th = np.arctan2((q*y).sum(1), (q*x).sum(1)); r = self.R[i]; s = self.S[i]; v = th*np.maximum(np.rint(r/.022), 3)+2.2*MID(P*1.5)+s*3; g = 1-np.abs(np.sin(v*.5)); ring = np.sin(s*np.pi*2/.16+3*MID(P)); return -.17*np.minimum(r, .10)*g**2.2+.02*r*ring+.0045*FINE(P*1.2), r


def bark(P, q, base=(.215, .165, .110)):
    s = ease(q['shade'], .08, .95); t = (.30+.85*s)*(1+.20*MID(P)+.16*FINE(P*1.4))*(1+np.clip(q['fine']*26, -.5, .3)); c = np.asarray(base, 'f4')*t[:, None]*(1+np.stack([.10*BIG(P), 0*t, -.12*BIG(P)], 1)); m = ease(MID(P*.9+4)+.6*q['up']-.1, .55, .95)[:, None]; return c*(1-m)+MOSS*(.5+.8*s[:, None])*m


def grip(h=2.44, wide=3.6, n=12, seed=2):
    """A fig's roots over the edge of a step: the edge is y 0, the tree stands at (0, .7, h)."""
    import random
    R = random.Random(f'grip{seed}'); b = .13*h; K = []; T = sorted((i+R.uniform(.15, .85))/n*2-1 for i in range(n))
    for i, t in enumerate(T):
        big = R.uniform(.55, 1.)*(1.2-.5*abs(t)); x0, x1 = t*.50, t*wide/2; f0, f1, a0 = R.uniform(0, 6), R.uniform(0, 6), R.uniform(.05, .20); far = R.uniform(.5, 1.5); S = np.linspace(0, 1, 7); face = [(x0+(x1-x0)*s**.7+a0*np.sin(3*s*np.pi+f0)*s, -.33-b*s*.9-.06*np.sin(5*s+f1)*(s > .1), (h-.12)*(1-s)+.04) for s in S]; e = np.array(face[-1]); g = np.sign(t+.01)
        P = [(x0*.55, .66, h+.85*big), (x0*.8, .36, h+.34), (x0, .0, h+.13), (x0, -.27, h+.02), *face[1:], e+(g*R.uniform(-.1, .3), -far*.45, -.02), e+(g*R.uniform(-.1, .6), -far*.8, -.0), e+(g*R.uniform(0, .8), -far, -.16)]; K.append((P, .20*big, .045, .75))
        for q in range(3):
            k = R.randrange(4, 9); p = np.array(P[k], float); g = R.choice((-1, 1)); l = R.uniform(.35, .9)*min(1, p[2]/.8+.2); K.append(([p, p+(g*.16*l, -.03, -.22*l), p+(g*.40*l, -.02, -.55*l), p+(g*.52*l, -.03-b*.2, max(-.05-p[2], -1.1*l))], .075*big, .016, .8))
    for a in np.linspace(0, 6.283, 9)[:-1]: K.append(([(.62*np.cos(a), .72+.55*np.sin(a), h-.12), (.36*np.cos(a), .72+.34*np.sin(a), h+.38), (.21*np.cos(a+.3), .72+.21*np.sin(a+.3), h+1.2), (.15*np.cos(a+.6), .72+.15*np.sin(a+.6), h+2.3), (.13*np.cos(a+.8), .72+.13*np.sin(a+.8), h+3.0)], .17, .13, 1.))
    U = Tubes(K); solid = lambda P: U(P)[0]
    return cv.Piece('grip', solid, (-wide/2-1.0, -2.3, -.12), (wide/2+1.0, 1.45, h+2.9), tris=5200, fine=lambda P, q: U.bark(P, q['n'])[0], colour=bark, grid=.026)


def hanging(h=4.6, seed=3):
    """A great root that came through the roof and runs down a wall: the wall is y 0, the room is towards -y, its foot is spread over the floor and over an edge 1.3 m out."""
    import random
    R = random.Random(f'hang{seed}'); K = []
    for i in range(9):
        a = R.uniform(0, 6.28); o = R.uniform(.05, .22); x0 = R.uniform(-.42, .42); tw = R.uniform(-4.2, 4.2); L = [((x0+o*np.cos(a+tw*s))*(1.15-.55*np.sin(s*2.6))+.16*np.sin(3.1*s+.5), -.09-o*(1+np.sin(a+tw*s))*.45, h*(1-s)+.25*s) for s in np.linspace(0, .93, 8)]; d = (i-4)/4*1.05+R.uniform(-.1, .1); r = R.uniform(.45, 1.); L[-1] = (L[-1][0]*.8+d*.10, L[-1][1]-.03, .55); l = 1.15*r; L += [(d*.28, -.26-.08*r, .20), (d*.62, -.30-.42*l, .07), (d*.95+.1*np.sin(i*2.), -.32-.80*l, .045), (d*1.15, -.34-1.02*l, .02)]
        if i % 2: L += [(d*1.2, -1.42, -.10), (d*1.24+.06, -1.50, -.65), (d*1.18, -1.47, -1.1-.35*r)]
        K.append((L, R.uniform(.075, .135), .030, 1.1))
        for q in range(3): k = R.randrange(1, 7); p = np.array(L[k], float); g = R.choice((-1, 1)); l = R.uniform(.8, 2.0)*min(1., p[2]/2.); w = -.045-p[1]; f = R.uniform(0, 6.); K.append(([p]+[p+(g*(.34*l*t**.6)+.07*np.sin(5*t+f), w*min(1., t*3), -l*t) for t in (.12, .28, .46, .64, .82, 1.)], .040, .009, .8))
    U = Tubes(K); return cv.Piece('hanging', lambda P: U(P)[0], (-1.65, -1.62, -1.5), (1.65, .04, h), tris=4600, fine=lambda P, q: U.bark(P, q['n'])[0], colour=bark, grid=.024)


def torn(L=7.3152, h=2.44, seed=1):
    """What a tier is filled with, where its face has come away: stones of all sizes in earth, bitten back to a hollow. x from 0 to L, the face's foot at y 0."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); def_ = np.array([1, 1, 1.45]); Q, S = [], []
    for sz, n in ((.80, 130), (.42, 420), (.20, 2600), (.11, 9000)): Q.append(r.uniform((-.3, -.6, -.3), (L+.3, 3.3, h+.3), (n, 3))); S.append(np.full(n, sz))
    Q, S = np.concatenate(Q), np.concatenate(S); t = cKDTree(Q*def_); keep = np.ones(len(Q), bool)
    for i in range(len(Q)):
        if keep[i]: j = np.array(t.query_ball_point(Q[i]*def_, S[i]*.62)); keep[j[j > i]] = False
    Q, S = Q[keep], S[keep]; t = cKDTree(Q*def_); own = r.uniform(-1, 1, len(Q))**3*1.5; tone = r.uniform(.62, 1.18, len(Q)); kind = r.uniform(size=len(Q))
    def base(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = np.clip(1-((x-L/2)/(L*.47))**2, 0, 1); lip = np.clip(z/h, 0, 1); back = .02+2.05*w**.6*(.16+.90*lip**.7)+.16*BIG(P*1.1); wall = (back-y)*.75; top = z-(h-.04-.55*w*(1+.5*BIG(P*.8+3))*ease(-(y-2.2), 0, 1.2)); heap = egg(P, (L*.5, .75, -.10), (L*.34, 1.30, .80)); return join(np.maximum(wall, top), heap+.10*MID(P*.5), k=.3)
    def cells(P): d, i = t.query(P*def_+.05*np.stack([MID(P*.9), MID(P*.9+5), MID(P*.9+9)], -1), k=2); return np.clip((d[..., 1]-d[..., 0])/S[i[..., 0]]*1.6, 0, 1), i[..., 0]
    def solid(P): c, i = cells(P); return base(P)-(.13*(1-(1-c)**2.2)*(S[i]*1.7+.12)+.17*own[i]*np.minimum(S[i]*2.5, 1)*ease(c, 0, .35))+.03
    def fine(P, q): c, i = cells(P); q['i'], q['c'] = i, c; return -.030*(1-ease(c, 0, .16))+.010*MID(P*1.6)+.006*FINE(P*.7)+.0035*FINE(P*1.6)+cracks(P*.8, .03, .014)
    def colour(P, q): c, i = cells(P); s = ease(q['shade'], .05, .95); e = 1-ease(c+.25*MID(P*1.3), .05, .30); st = np.where(((kind[i] < .5) | (S[i] > .3))[:, None], STONE*.86, np.array([.150, .122, .084], 'f4'))*(tone[i]*(.22+.88*s)*(1+.16*MID(P)+.16*FINE(P)))[:, None]; ea = np.array([.105, .078, .046], 'f4')*(.4+.8*s*(1+.3*FINE(P)))[:, None]; c_ = st*(1-e[:, None])+ea*e[:, None]; m = ease(MID(P*.8+2)*.6+.8*q['up']-.35+.3*BIG(P), .35, .75)[:, None]; return c_*(1-m)+MOSS*(.45+.9*s[:, None])*m
    return cv.Piece('torn', solid, (0, -1.35, 0), (L, 2.6, h), tris=6000, fine=fine, colour=colour, open_='foot', grid=.036)


# ---- small things: what a carver sells, what an elder keeps, the masks set in a wall
GREEN, SHELL, BLACK_, RED_ = (np.array(c, 'f4') for c in ((.068, .150, .098), (.50, .45, .34), (.018, .020, .022), (.34, .085, .045)))


def polished(P, k, base, tone=1.):
    """A hand's work in hard stone: dark in the cuts, bright where thumbs have rubbed."""
    s = ease(k['shade'], .05, .9)*ease(k['fine']*260, -1.6, .8); return (base*(.20+1.05*s*(1+.16*MID(P*9)+.14*FINE(P*3)))[:, None]+.10*ease(k['edge'], .75, 1.3)[:, None]*tone)


def figure():
    """The seated god a hand high, in green stone: fewer and deeper cuts than the great one."""
    g = God('bowl'); return cv.Piece('figure', g.solid, (-1.35, -1.50, 0), (1.35, 1.03, 4.02), tris=900, fine=lambda P, k: 1.7*g.fine(P, k), colour=lambda P, k: polished(P, dict(k, fine=k['fine']*.05), np.array([.16, .27, .18], 'f4')), cells=dict(hide=.17, snout=.13), grid=.03, open_='foot')


def turtle():
    def parts(P): X = fold(P); return dict(shell=np.maximum(egg(P, (0, .01, .055), (.118, .150, .088)), .030-P[..., 2]), skin=join(egg(P, (0, 0, .035), (.105, .14, .030)), egg(P, (0, -.185, .070), (.036, .050, .034)), rod(P, (0, -.11, .045), (0, -.17, .062), .030, .026), rod(X, (.07, -.085, .030), (.135, -.135, .018), .030, .024), rod(X, (.07, .095, .028), (.12, .145, .016), .027, .020), k=.02))
    def solid(P): D = parts(P); return np.minimum(D['shell'], D['skin'])
    def fine(P, k):
        D = parts(P); sh = D['shell'] < D['skin']; k['sh'] = sh; c, i = k['plates']; d, _ = k['hide']; X = fold(P); e = length(X-np.array([.026, -.205, .082], 'f4')); ring = np.hypot(P[..., 0]/.118, (P[..., 1]-.01)/.150)
        return np.where(sh, .0045*ease(c, 0, .22)+.0016*np.sin(c*26)*(c > .2)-.004*(1-ease(np.abs(ring-.86), 0, .03)), scaled(d, .003)*(e > .012)-.004*(1-ease(np.abs(e-.008), 0, .003)))
    return cv.Piece('turtle', solid, (-.17, -.24, 0), (.17, .18, .15), tris=520, fine=fine, colour=lambda P, k: polished(P, k, np.array([.30, .25, .17], 'f4')), cells=dict(plates=(.062, (1, 1, .4)), hide=.014), grid=.0032, open_='foot')


def lizard():
    """A crocodile at rest, as long as a forearm, in pale stone."""
    K = np.array([(.02, .30, .030), (-.03, .22, .034), (-.02, .12, .040), (.01, .02, .046), (.015, -.07, .046), (0, -.14, .042)], 'f4'); R = (.008, .018, .030, .046, .047, .034)
    def body(P): X = P-np.array([.005, 0, 0], 'f4'); legs = [line(P, np.array([(g*.035+.005, y, .035), (g*.085, y+.02*q, .040), (g*.080, y-.035, .012)], 'f4'), (.020, .015, .013)) for g in (-1, 1) for y, q in ((-.075, -1), (.055, 1))]; return join(line(P*np.array([1, 1, 1.15], 'f4'), K, R), *legs, box(P, (0, -.215, .036), (.062, .17, .034), .016), egg(fold(P), (.020, -.165, .062), (.014, .020, .013)), egg(P, (0, -.292, .048), (.022, .014, .010)), k=.014)
    def fine(P, k): c, _ = k['hide']; X = fold(P); m = np.abs(P[..., 2]-.036); ridge = np.abs(np.abs(P[..., 0]-.005)-.014); return scaled(c, .0032)-.004*(1-ease(m, .001, .003))*(P[..., 1] < -.14)+.0035*np.abs(np.sin(P[..., 1]*np.pi/.020))*(1-ease(ridge, .004, .007))*(P[..., 1] > -.12)*(k['n'][:, 2] > .3)-.004*(1-ease(length(X-np.array([.027, -.172, .070], 'f4')), .004, .006))
    return cv.Piece('lizard', body, (-.13, -.33, 0), (.13, .33, .11), tris=760, fine=fine, colour=lambda P, k: polished(P, k, np.array([.36, .33, .26], 'f4')), cells=dict(hide=.017), grid=.0032, open_='foot')


def headlet(): h = Head(); return cv.Piece('headlet', h.solid, (-.60, -1.10, -.05), (.60, .10, 1.10), tris=900, fine=lambda P, k: 1.8*h.fine(P, k), colour=lambda P, k: polished(P, dict(k, fine=k['fine']*.25), np.array([.30, .27, .21], 'f4')), cells=dict(hide=.07), grid=.014)


class Mask:
    """A face of green stone pieces bedded in a wall, with eyes of shell and black glass. kind: 'scale' a saxhleel with a crest, 'snake' round-eyed with fangs, 'old' a broad face with a stepped brow and ear spools. Its back is y 0, its middle the origin."""
    def __init__(self, kind): self.kind = kind

    def parts(self, P):
        X = fold(P); D = {}; x = P[..., 0]
        face = egg(P, (0, .02, 0), (.125, .085, .165)); flat = P[..., 1]
        if self.kind == 'scale':
            f = join(face, egg(P, (0, -.055, -.055), (.062, .070, .055)), egg(X, (.022, -.118, -.040), (.016, .014, .012)), line(X, np.array([(.018, -.075, .035), (.060, -.072, .058), (.105, -.030, .075)], 'f4'), (.013, .016, .010)), k=.022); D['more'] = np.min([line(X, np.array([(.030*i, -.030, .135-.012*i), (.046*i, -.010, .215-.022*i*i)], 'f4'), (.019, .006)) for i in range(4)], 0); eye = (.062, -.062, .022); D['eye'] = egg(X, eye, (.027, .016, .018)); mouth = (.0, -.118, -.082, .070, .006)
        elif self.kind == 'snake':
            f = join(face, egg(P, (0, -.045, -.030), (.080, .065, .070)), egg(X, (.020, -.100, .000), (.014, .014, .012)), k=.022); D['more'] = np.minimum(np.min([rod(X, (.036, -.095, -.085), (.034, -.090, -.160), .012, .003), rod(X, (.062, -.070, -.082), (.060, -.066, -.120), .009, .003)], 0), np.maximum(np.abs(np.hypot(X[..., 0]-.060, P[..., 2]-.050)-.040)-.008, np.abs(flat+.045)-.030)); eye = (.060, -.062, .050); D['eye'] = egg(X, eye, (.032, .018, .032)); mouth = (0, -.10, -.080, .085, .010)
        else:
            f = join(face, rod(P, (0, -.060, .060), (0, -.098, -.018), .012, .021), egg(X, (.017, -.088, -.020), (.014, .012, .010)), egg(P, (0, -.075, -.086), (.052, .018, .010)), egg(P, (0, -.073, -.108), (.044, .018, .011)), egg(X, (.072, -.045, -.030), (.030, .022, .030)), k=.016); D['more'] = np.min([box(P, (0, -.030, .125), (.20, .060, .030), .005), box(P, (0, -.024, .155), (.145, .050, .030), .005), box(P, (0, -.018, .185), (.085, .040, .030), .005), np.maximum(np.hypot(X[..., 0]-.158, P[..., 2]+.005)-.034, np.abs(flat+.012)-.022), np.maximum(np.hypot(X[..., 0]-.158, P[..., 2]+.095)-.016, np.abs(flat+.010)-.018), rod(X, (.158, -.016, -.03), (.158, -.014, -.09), .010)], 0); eye = (.052, -.070, .022); D['eye'] = egg(X, eye, (.030, .014, .014)); mouth = (0, -.085, -.097, .046, .004)
        self.eye, self.mouth = np.array(eye, 'f4'), mouth; D['face'] = cut(f, egg(P, mouth[:3], (mouth[3], .030, mouth[4]+.006)), k=.006); return D

    def solid(self, P): D = self.parts(P); return np.maximum(np.minimum(join(D['face'], D['more'], k=.006), D['eye']), P[..., 1]-.004)

    def fine(self, P, k):
        D = self.parts(P); w = np.stack([D[n] for n in ('face', 'more', 'eye')]).argmin(0); c, i = k['stone']; k['w'], k['c'], k['i'] = w, c, i; X = fold(P); r = length((X-self.eye)*np.array([1, .2, 1], 'f4')); k['r'] = r; k['mouth'] = egg(P, self.mouth[:3], (self.mouth[3], .035, self.mouth[4]+.007)) < .002
        return np.where(w == 2, .001*(r < .010), .0024*ease(c, 0, .16)-.0012)

    def colour(self, P, k):
        g = np.random.default_rng(8).uniform(-1, 1, (4000, 2)).astype('f4')[k['i'] % 4000]; s = ease(k['shade'], .05, .9); c = GREEN*(1+.50*g[:, :1])*(1+np.array([.5, .05, -.25], 'f4')*g[:, 1:]*.8)*(.28+.95*s*(1+.18*FINE(P*4)))[:, None]; c = np.where((g[:, :1] > .78), c*.3+.45*np.array([.30, .42, .32], 'f4')*s[:, None], c); c = c*ease(k['c'], .0, .12)[:, None]+np.array([.060, .045, .032], 'f4')*(1-ease(k['c'], .0, .12))[:, None]
        r = k['r']; e = np.where((r < (.016 if self.kind == 'snake' else .0105))[:, None], BLACK_, SHELL*(.35+.75*s)[:, None]); c = np.where((k['w'] == 2)[:, None], e, c); m = (k['w'] == 1)[:, None]; c = np.where(m & (self.kind == 'snake') & (P[..., 2:] < -.06), SHELL*(.4+.7*s)[:, None], c); return np.where(k['mouth'][:, None], RED_*(.25+.7*s)[:, None], c)


def mask(kind): m = Mask(kind); return cv.Piece(f'mask_{kind}', m.solid, (-.20, -.17, -.19), (.20, .004, .23), tris=620, fine=m.fine, colour=m.colour, cells=dict(stone=.017), grid=.0036, open_='back')


def quarter(p, x, y, w=.5, h=.5): p.cell = (x, y, w, h); return p


SHEETS = dict(earth=lambda: [quarter(torn(), 0, 0, 1., .5), quarter(grip(), 0, .5), quarter(hanging(), .5, .5)], gods=lambda: [god('bowl'), god('knees')], small=lambda: [quarter(q, .25*(i % 4), .5*(i//4), .25, .5) for i, q in enumerate((figure(), turtle(), lizard(), headlet(), mask('scale'), mask('snake'), mask('old')))], beasts=lambda: [head(), cobra(), head('half', True), sun()])


def main(want):
    for s in want or SHEETS: cv.bake(MADE/s, SHEETS[s]())


if __name__ == '__main__': main(sys.argv[1:])
