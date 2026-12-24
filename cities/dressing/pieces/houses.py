"""Herbalist, tavern, temple and home."""
import math
import numpy as np
from lite import craft
from make import chance, Z
from shapes import shape
from pieces.common import case, legs
from pieces.sets import pegrail
from pieces.shelves import apron, run, shells

LEAF = [(.46, .50, .30), (.56, .54, .32), (.62, .54, .34), (.50, .42, .30), (.40, .44, .32)]


# ---- dried stock ----
def leaf(k, p, d, side, L, w, col, curl=.3, twist=.5, n=4):
    """One dried leaf from p along d: a raised midrib, a crumpled edge, its tip curled and twisted. Both faces drawn."""
    p, d, side = np.asarray(p, float), craft.unit(d), craft.unit(side); up = np.cross(side, d); S = k.S; W = [.25, .85, 1., .70, .06][:n+1] if n == 4 else np.interp(np.linspace(0, 1, n+1), [0, .25, .55, .8, 1], [.3, .95, 1., .62, .05]); G = []; q = k.n
    for i in range(n+1):
        t = i/n; c = p+d*L*(t-.22*curl*t*t)+up*L*curl*t*t*.8; a = twist*t*1.6; x = side*math.cos(a)+up*math.sin(a); y = up*math.cos(a)-side*math.sin(a); G.append([c-x*w/2*W[i]*(.62+.62*chance(q, i))+y*w*(.10+.42*chance(q, i, 5))*W[i], c-y*w*.10*W[i], c+x*w/2*W[i]*(.62+.62*chance(q, i, 2))+y*w*(.10+.46*chance(q, i, 6))*W[i]])
    U = np.array([[(.17*q+i*L/n/S.metres, S.v('bark', v)) for v in (.08, .5, .92)] for i in range(n+1)]); c = k.tone(np.clip(col, 0, 1), .25); T = np.array([[(.92, .68, 1.06)[g]*(1-.25*(i == n)) for g in range(3)] for i in range(n+1)])[..., None]*c; k.m.grid(S.mat, np.array(G), U, T, True); k.back(.82, .0024)


def bunch(k, p, L, kind, seed, full=1., few=False):
    """A tied bunch hung heads down from p, its loop. kind: stem (long, thin, small flowers), leaf (broad), seed (poppy heads). few: a lighter one, for a frame that carries many."""
    p = np.asarray(p, float); neck = p-Z*.050; k.rope([p+Z*.004, p+(.002, .011, -.006), p+(.003, .010, -.020), neck+Z*.010, p+(-.003, -.010, -.020), p+(-.002, -.011, -.006), p+Z*.004], .0030, .85, 3, False); k.tie(neck-Z*.010, Z, .026*full, .026*full, 2 if few else 4, .0036); dye = np.array(LEAF[seed % 5])*1.45
    for i in range(4 if few else 8):                     # the cut ends of the stems, each its own length
        a = i*2.4+seed; o = np.array((math.cos(a), math.sin(a), 0)); k.round([neck-Z*.012+o*.007, neck+Z*(.022+.030*chance(i, seed, 8))+o*(.010+.012*chance(i, 9))], [.0036, .0034], 'bark', 4, (.80, .74, .50), (False, True))
    n = dict(stem=(18, 6), leaf=(17, 8), seed=(9, 4))[kind][few]
    for i in range(n):
        a = i*2.4+seed; s = (.30+.70*chance(i, seed))*full; l = L*(.62+.38*chance(i, seed, 2)); o = np.array((math.cos(a), math.sin(a), 0)); t = np.array((-math.sin(a), math.cos(a), 0)); col = dye*(.80+.35*chance(i, seed, 4))*np.array((1., .97+.08*chance(i, 5), .9)); wide = dict(stem=.060, leaf=.050, seed=.062)[kind]*s
        path = [neck-Z*.018+o*.006, neck-Z*l*.40+o*wide*.62+t*.010*(chance(i, 6)-.5), neck-Z*l*.75+o*wide*1.05+t*.02*(chance(i, 7)-.5), neck-Z*l+o*wide*(1.1+.5*chance(i, 3))]
        if kind == 'leaf':                               # each on its own stalk, starting high or low, crumpled as it dried
            g = .12+.42*(i % 4)/3; b = path[0]*(1-g)+path[2]*g+o*.012; k.round([path[0], b], [.0028, .0022], 'bark', 3, (.78, .66, .42), (False, False)) if g > .2 else None
            leaf(k, b, craft.unit(path[3]-path[0])+o*(.12+.30*chance(i, 15)), t+o*.5*(chance(i, 8)-.5), L*(.32+.20*chance(i, 16, seed)), (.034+.030*chance(i, 9, seed))*full, col*(.70+.6*chance(i, 17)), 1.1*(chance(i, 10, seed)-.35), 2.8*(chance(i, 11, seed)-.5), 3 if few else 5); continue
        r = .0026 if kind == 'stem' else .0030; k.round(path[:3] if kind == 'stem' else path, [r*1.2, r, r*.8, r*.7][:3 if kind == 'stem' else 4], 'bark', 3, col*.9 if kind == 'stem' else (.80, .74, .50), (False, False))
        if kind == 'stem':                               # a spike of dry flowers, a few narrow leaves left on the stem
            q = path[2]; e = craft.unit(path[3]-q); bloom = np.array(((.62, .50, .66), (.74, .60, .36), (.66, .42, .36))[seed % 3]); k.turned(q, e, [(0, .0016), (l*.10, .0040 if not few else .0062), (l*.25, .001)], 'reed', 3 if not few else 4, bloom*(.62+.3*chance(i, 12)), (False, False), grain=True)
            for g in range(3 if few else 7):             # husks that stand off the spike, some already fallen
                if chance(i, g, 14) > .16: b_ = g*2.4+i; v_ = craft.unit(np.cross(e, t)); w_ = t*math.cos(b_)+v_*math.sin(b_); at_ = q+e*l*(.010+.225*g/(3 if few else 7)); gg = .75+.5*chance(i, g, 15)-.05*g; k.turned(at_+w_*.002, craft.unit(e*.75+w_*.8), [(0, .0010), (.0065*gg, .0044*gg), (.017*gg, .0006)], 'reed', 3, bloom*(.70+.75*chance(i, g, 16)), (False, False), grain=True)
            if i % (3 if few else 2) == 0: leaf(k, path[1], craft.unit(o*.7-Z+t*.5), t, .055, .016, col, .5, .8, 2)
            if i % 3 == 0 and not few: leaf(k, path[1]*.45+path[2]*.55, craft.unit(o-Z*.8-t*.4), t, .045, .014, col, .6, -.7, 2)
        else:                                            # a head: a collar, a ribbed pod, a flat crown
            q = path[3]; e = craft.unit(craft.unit(path[3]-path[2])+o*.25); g = .78+.45*chance(i, 13); c = np.array((.80, .66, .46) if i % 3 else (.62, .56, .40))*(.85+.25*chance(i, 14)); k.turned(q-e*.002, e, [(0, .003), (.005*g, .0048*g), (.017*g, .0138*g), (.030*g, .0125*g), (.036*g, .0065*g), (.039*g, .0125*g, .7)], 'reed', 5 if few else 8, c, (False, True), grain=True, capcol=.5)
            if i % 3 == 1: leaf(k, path[1], craft.unit(o*.8-Z*.7), t, .070, .024, dye, .6, .9, 2)


for w_, key_, kind_, L_, sd_ in (('long-stemmed herb bunch', 'HerbStem', 'stem', .42, 1), ('broad-leaved herb bunch', 'HerbLeaf', 'leaf', .34, 4), ('seed-head bunch', 'HerbSeed', 'seed', .38, 3)):
    def h_(k, kind=kind_, L=L_, sd=sd_): bunch(k, (0, 0, L+.052+(.036 if kind == 'seed' else 0)), L, kind, sd+k.no*2, (1.15, 1.02, .92, .84)[k.no] if kind != 'seed' else 1.15)
    shape(w_, key_, 'hung', (.34, .34, L_+.09+(.036 if kind_ == 'seed' else 0)), tried='held garlic, elves ear and frost mirriam hang as things to take, and no dried stock does that is out of reach', rooms='a herbalist, a kitchen, a healer: over 1.95 m, on a hook of a ceiling rail or a drying frame', wall=False, hang=1.98, stand=False, note='zero is under its own loop: hang it on a hook')(h_)


for n_, W_ in (('narrow', .60), ('wide', 1.20)):
    def d_(k, W=W_):
        H, D = 1.92, .34; x = W/2-.026
        for s in (-1, 1):
            k.upright(s*x, -.030, 0, H, .042); k.upright(s*x, -D+.030, 0, H-.10, .042, (0, -1))
            for z in (.18, H-.16): k.rail((s*x, -D+.03, z), (s*x, -.03, z), .030, ends=(False, False)); k.joint((s*x, -D+.03, z), (0, -1, 0), Z, .042)
            if k.arg or k.poo: k.round([(s*x, -D+.03, .30), (s*x, -.03, 1.0)], .010, 'beam1', 5, caps=(False, False))
        k.rail((-x, -.030, H-.045), (x, -.030, H-.045), .032, ends=(False, False)); k.rail((-x, -D+.03, H-.13), (x, -D+.03, H-.13), .032, ends=(False, False))
        k.rail((-x, -.125, H-.126), (x, -.125, H-.126), .030, ends=(True, True))      # laid across the two side rails, clear of the wall
        for i, z in enumerate((.20, .52, .84)):           # trays of open reed for roots and flowers
            k.deck(-x+.02, x-.02, -D+.02, -.02, z, .018, ('kitchen', 'for sale', 'stores'), 'roots, flowers and bark laid loose', bear=False) if not k.arg else (k.slab(-x+.01, x-.01, -D+.03, -.02, z-.008, z, 'cane', 'bark'), k.round([(-x, -D+.03, z+.008), (x, -D+.03, z+.008)], .010, 'beam0', 6, caps=(False, False)), k.round([(-x, -.024, z+.008), (x, -.024, z+.008)], .010, 'beam1', 6, caps=(False, False)), k.top(-x+.02, x-.02, -D+.05, -.04, z, ('kitchen', 'for sale', 'stores'), 'roots, flowers and bark laid loose', True))
        n = round(W/.22); X = np.linspace(-x+.10, x-.10, n)
        for j, (y, z) in enumerate(((-.125, H-.148), (-D+.030, H-.152))):
            for i, a in enumerate(X):
                if (i+j) % 4 != 3 and (W < .7 or (i, j) != (n-1, 1)): bunch(k, (a+.02*(chance(i, j)-.5), y, z+.0), (.46, .38, .50)[(i+j*2) % 3], ('stem', 'leaf', 'seed')[(i+j) % 3], i+3*j+ord(k.make[0]) % 7, 1.0, True)
    shape(f'{n_} herb drying frame', f'HerbFrame{n_.title()}', 'shelf', (W_+.11, .53, 1.95), tried='held drying racks are 2 m wide and hold hides or fish', rooms='a herbalist, a healer, a kitchen, a dyer')(d_)
    def r_(k, W=W_):
        z = .085; k.rail((-W/2, 0, z), (W/2, 0, z), .034, .036); n = round((W-.10)/.25)+1
        for s in (-1, 1):
            x = s*(W/2-.085); eye = k.arg or k.poo      # each hanger ends in a plate or a cleat that lies against the beam
            if eye:
                k.wind((x, 0, z), .019, 2.5, .0062, 1., (1, 0, 0), seg=8, tail=False); a = np.array((x, -.004, z+.024))
                for q in (-1, 1): k.rope([a, a+(q*.006, 0, .040), a+(q*.0075, .002, .085), a+(q*.012, .002, .118), (x+q*.020, 0, z+.150)], .0058, 1., 5, False)
                k.tie((x, 0, z+.060), Z, .020, .016, 3, .0046); k.round([(x-.040, 0, z+.150), (x+.040, 0, z+.151)], .0100, 'beam1' if k.poo else 'bone', 7)
            elif k.imp: k.board(x-.020, x+.020, -.012, .012, z-.02, z+.150); k.pin((x, -.012, z), (0, -1, 0), .007); k.pin((x, -.012, z+.118), (0, -1, 0), .006); k.board(x-.045, x+.045, -.030, .030, z+.146, z+.160)
            else: craft.chain(k.m, [(x, 0, z+.024), (x, 0, z+.146)], k.S, 'strap', .075, .010); craft.hoop(k.m, (x, 0, z), (1, 0, 0), .027, .036, .022, k.S, 'strap', gauge=.004); k.turned((x, 0, z+.142), Z, [(0, .006), (.004, .020), (.010, .030), (.018, .031)], 'strap', 9, cap=(False, True), grain=False)
        for i in range(n):                               # bent round, tapered to its point, hung on its own eye or thong
            x = (i-(n-1)/2)*.25; r = .0150; top = z-.030; c = np.array((x, 0, top-.032)); J = [(x, 0, z-.012), (x, 0, top-.020)]+[c+(r-r*math.cos(a), 0, -r*math.sin(a)) for a in np.linspace(.25, math.pi*1.12, 6)]
            k.round(J, np.array([.0052, .0052, .0050, .0048, .0046, .0042, .0034, .0018])*k.pick(1.35, 1., 1., 1.), k.pick('bone', 'strap', 'strap', 'strap'), 6, k.pick((1., .92, .76), 1., 1., 1.), cap='strap', caps=(False, False))
            (k.tie((x, 0, z), (1, 0, 0), .038, .038, 2, .004) if k.arg or k.poo else k.turned((x, 0, z-.022), Z, [(0, .006), (.002, .011), (.006, .012)], 'strap', 7, cap=(True, False), grain=False)); k.spot('herb bunch', (x+r, 0, c[2]-r+.004), 'hangs: a made bunch, or a held one')
    shape(f'{n_} ceiling rail of hooks', f'HookRail{n_.title()}', 'hung', (W_+.02, .06, .26), tried='held ceiling hooks are iron meat hooks', rooms='a herbalist, a kitchen, a smokehouse, a shop', wall=False, hang=2.40, stand=False, note='its hangers end 0.245 above its lowest point: set them against a beam or a ceiling')(r_)


# ---- tavern ----
def cask(k, c, L, R, sides=12, tap=True, hoops=(.07, .27, .73, .93), along=(0, -1, 0), turn=0.):
    """A cask on its side or its end: bellied staves each a board of its own, riveted or bound hoops, a boarded head set in its chime."""
    c, f = np.asarray(c, float), np.asarray(along, float); r = lambda t: R*(.80+.20*math.sin(math.pi*(.12+.76*t))); e = R*.10
    big = R > .2; k.staves(c, f, [(-L/2, r(0)*.90, .35), (-L/2, r(0), .9), *([(-L*.22, r(.28))] if big else []), (0, r(.5)), *([(L*.22, r(.72))] if big else []), (L/2, r(1), .95), (L/2, r(1)*.92, .85), (L/2-e, r(1)*.90, .35)], sides, 'board0', k.pick((.95, .92, .86), 1., 1., 1.))
    k.head(c+f*(L/2-e), f, r(1)*.905, 5 if big else 4, 'board1', .92, turn, 20 if big else 14); k.cap(np.array([c-f*(L/2-.004)+(craft.frame(c, c+f)[1]*math.cos(a)+craft.frame(c, c+f)[2]*math.sin(a))*r(0)*.9 for a in np.linspace(0, math.tau, 13)[:-1]]), -f, 'board1', .5)
    m = round(sides*(1.2 if big else 1.45))
    for h, t in enumerate(hoops if big else (.10, .32, .68, .90)):
        q = L*(t-.5); w = .017 if R > .2 else .012; g = r(t); slope = (r(min(1, t+.05))-r(max(0, t-.05)))/(.1*L)*w
        if k.arg or k.poo:
            k.turned(c, f, [(q-w, g-slope-.001, .5), (q, g+.0110), (q+w, g+slope-.001, .5)], 'bark' if k.arg else 'rope', m, (.80, .72, .58) if k.arg else .95, (False, False), grain=False)
        else: k.turned(c, f, [(q-w, g+.0055-slope), (q+w, g+.0055+slope), (q+w, g+slope, .5)], 'strap', m, 1., (False, False), grain=False)
        a = -math.pi/2+.5+h*.35; _, x, y = craft.frame(c, c+f); o = x*math.cos(a)+y*math.sin(a)      # where its two ends lap
        if not big: continue
        if k.imp or k.dun: [k.pin(c+f*(q+u)+o*(g+.0055), o, .0050, 'strap', sides=4) for u in (-w*.45, w*.45)]
        else: k.round([c+f*(q-w)+o*(g+.008), c+f*(q+w)+o*(g+.008)], .0065, 'rope' if k.arg else 'beam1', 5)
    if tap:
        p = c+f*(L/2-e)-Z*r(1)*.60; wood = k.arg or k.poo; m, tone = ('bone', (1., .88, .66)) if k.arg else ('beam0', (1., .92, .78)) if k.poo else ('strap', 1.); k.turned(p, f, [(0, .026, .6), (.006, .026), (.010, .018), (.046, .016), (.050, .023), (.076, .023), (.080, .013), (.118, .012), (.126, .017), (.134, .013)], m, 9, tone, cap=(False, True), grain=None if k.poo else False)
        k.round([p+f*.063+Z*.018, p+f*.063+Z*.046], [.008, .007], m, 6, tone); k.round([p+f*.063+Z*.050-X_*.026, p+f*.063+Z*.052+X_*.026], [.0075, .0075], m, 6, tone); k.round([p+f*.120, p+f*.126-Z*.018, p+f*.126-Z*.040], [.011, .011, .012], m, 7, tone, cap='strap', capcol=.35)
    if abs(f[2]) < .5: k.turned(c+Z*(R-.004), Z, [(0, .020), (.014, .017)], 'beam0', 8, .8, (False, True))
    _, x, y = craft.frame(c, c+f); k.m.hull([c+f*(L*q)+(x*math.cos(t)+y*math.sin(t))*R*(1 if q == 0 else .86) for q in (-.5, 0, .5) for t in np.linspace(0, math.tau, 9)[:-1]])


X_ = np.array([1., 0, 0])


def saddle(k, x, y, z, c, R, W=.36, t=.044, lift=.030):
    """A bearer sawn to a cask: its foot at z, its hollow of radius R about height c."""
    a = math.asin(min(.95, (W/2-.030)/R)); arc = [(x+R*math.sin(q), c-R*math.cos(q)) for q in np.linspace(a, -a, 9)]; top = arc[0][1]+.004
    k.face([(x-W/2, z), (x+W/2, z), (x+W/2-.006, top), *arc, (x-W/2+.006, top)], y-t/2, y+t/2, None, .95)


for n_, W_, m_ in (('narrow', .62, 1), ('wide', 1.22, 2)):
    def b_(k, W=W_, m=m_):
        D, H = .62, .46; x = W/2-.032
        X = [-x, x] if m == 1 else [-x, 0, x]
        for a in X:
            for y, f in ((-D+.05, (0, -1)), (-.05, None)): k.upright(a, y, 0, H, .055, f, head=False); k.joint((a, y, H-.035), (0, -1, 0), Z, .055) if y < -.2 else None
            k.rail((a, -D+.05, .12), (a, -.05, .12), .034, ends=(False, False))
        for y in (-D+.048, -.052): k.rail((-W/2, y, H-.024), (W/2, y, H-.024), .062, .058)
        k.rail((-x, -.05, .12), (x, -.05, .12), .034, ends=(False, False)); k.deck(-x+.0, x-.0, -D+.05, -.06, .145, .020, ('stores', 'household'), 'jugs, a bowl under each tap', bear=False)
        for i in range(m):
            c = (0 if m == 1 else (-1+2*i)*.295, -.33, H+.006+.232); cask(k, c, .52, .235, 14, turn=.3*i+.1)
            for y in (-D+.075, -.090): saddle(k, c[0], y, H+.003, c[2], .235*(.80+.20*math.sin(math.pi*(.12+.76*(-(y-c[1])/.52+.5))))+.0008)
        if k.arg: shells(k, -x+.03, -D+.05-.035, H-.04, 3)
    shape(f'{n_} barrel stand', f'BarrelStand{n_.title()}', 'store', (W_+.02, .70, .98), tried='held barrels stand on end and none has a tap; Gideon\'s casks are chocked for sea', rooms='an inn, a cellar, a wine shop, a feast hall', stand=[0., -1.12])(b_)


@shape('cup rack', 'CupRack', 'hung', (.80, .20, .46), tried='no rack for cups is held; Gideon\'s crockery rack is 1.18 wide', rooms='an inn, a kitchen, an eating house', hang=1.25, stand=[0., -.65])
def _(k):
    W = .78; k.deck(-W/2, W/2, -.17, 0, .44, .020, ('household', 'kitchen'), 'cups and small jugs'); z = (.30, .12)
    for s in (-1, 1):
        x = s*(W/2-.035)
        if k.arg or k.poo: k.round([(x, -.018, 0), (x, -.019, .42)], .016, 'beam1', 6); k.round([(x, -.02, .33), (x, -.15, .425)], .009, 'beam0', 5); k.tie((x, -.02, .33), Z, .036, .036, 2, .004)
        else: k.plate([(0, 0), (-.022, 0), (-.030, .20), (-.060, .32), (-.150, .40), (-.155, .42), (0, .42)], x-.011, x+.011, 'paint' if k.dun else None)
    for j, h in enumerate(z):
        if k.arg: k.round([(-W/2+.01, -.040, h), (W/2-.01, -.040, h)], .015, 'beam0', 7); [k.tie((s*(W/2-.035), -.030, h), Z, .036, .050, 3, .004) for s in (-1, 1)]; y = -.053
        else: k.board(-W/2+.046, W/2-.046, -.022, -.002, h-.032, h+.032, 'paint' if k.imp else None, ends=(False, False)); y = -.022
        n = 5-j
        for i in range(n): x = (i-(n-1)/2)*.135; p = k.hook((x, y, h), (0, -1, 0), .075, .0065); k.spot('cup or mug', p)
    apron(k, -W/2+.046, W/2-.046, -.160, -.146, .420, .040, 2) if k.imp or k.dun else None


@shape('plate rail', 'PlateRail', 'hung', (1.00, .16, .52), tried='Gideon\'s crockery rack is 1.18 wide and 0.84 high; nothing narrower is held', rooms='an inn, a kitchen, a home with plates to show', hang=1.30, stand=[0., -.65])
def _(k):
    W = .98
    for s in (-1, 1):
        x = s*(W/2-.016)
        if k.arg or k.poo: k.round([(x, -.020, 0), (x, -.020, .51)], .015, 'beam1', 6); [k.round([(x, -.02, z-.018), (x, -.125, z-.018)], .010, 'beam0', 6) for z in (.03, .28)]; [k.tie((x, -.022, z-.016), Z, .034, .034, 2, .004) for z in (.03, .28)]; k.rope([(x, -.118, .27), (x, -.03, .44)], .004)
        else: k.plate([(0, 0), (-.105, 0), (-.125, .03), (-.125, .10), (-.075, .15), (-.075, .22), (-.120, .27), (-.120, .35), (-.050, .46), (-.045, .50), (0, .50)], x-.010, x+.010, 'paint' if k.dun else None)
    for z in (.03, .28):
        k.deck(-W/2+.022, W/2-.022, -.118, -.004, z, .016, ('household', 'kitchen'), 'plates stood on edge behind the rail, to 0.22 high', ends=(False, False), bear=False); y = -.108
        if k.arg: k.round([(-W/2+.02, y, z+.055), (W/2-.02, y, z+.055)], .0075, 'reed', 6, caps=(False, False)); [k.round([(x, y, z-.004), (x, y, z+.055)], .005, 'bone', 5, caps=(False, False)) for x in (-.24, 0, .24)]
        else: k.board(-W/2+.022, W/2-.022, y-.006, y+.004, z+.045, z+.066, ends=(False, False)); [k.board(x-.006, x+.006, y-.004, y+.004, z, z+.047, ends=(False, False)) for x in (-.24, 0, .24)]
        k.board(-W/2+.022, W/2-.022, -.030, -.022, z, z+.010, ends=(False, False))
    k.sheet((-W/2+.02, -.006, .02), (W/2-.02, -.006, .02), (W/2-.02, -.006, .49), (-W/2+.02, -.006, .49), k.pick('mat', 'board0', 'board0', 'board1'), .85); k.rail((-W/2+.01, -.018, .495), (W/2-.01, -.018, .495), .028, ends=(True, True))


@shape('corner settle', 'CornerSettle', 'seat', (1.16, 1.16, 1.10), tried='the panelled settle of Gideon is straight and 1.75 long; nothing turns a corner', rooms='a tavern, a kitchen, a common room: its two backs go to the two walls of a corner', stand=False, note='its corner stands at the left end of its back: walls at y = 0 and at x = -0.58',
       sit=dict(z=.44, at=[[.30, -.30], [-.28, -.88]], faces=['-y', '+x']))
def _(k):
    x0 = -.57; L, D, S, H = 1.14, .44, .44, 1.06
    def wing(k, flip):
        """One arm along the wall: written along x, turned for the other."""
        a, b = (x0+.03, x0+L-.03) if not flip else (x0+D-.02, x0+L-.03); k.deck(a if not flip else a, b+.02, -D, -.02, S, .030, ('household',), 'nothing: it is sat on', keep=False, ends=(False, True))
        for x in ([b-.01] if flip else [a+.0, b-.01]): k.upright(x, -.030, 0, H, .045); 
        k.upright(b-.01, -D+.035, 0, S-.03, .045, (0, -1), head=False); k.rail((b-.01, -D+.035, .16), (b-.01, -.03, .16), .030, ends=(False, False)); k.joint((b-.01, -D+.035, S-.06), (0, -1, 0), Z, .045)
        k.rail((a, -D+.035, S-.055), (b, -D+.035, S-.055), .030, .050, ends=(False, False)); k.rail((a-(.0 if not flip else D-.05), -.030, H-.06), (b, -.030, H-.06), .034, ends=(False, False))
        n = 3 if not flip else 2; lo, hi = S+.05, H-.09; A = a if not flip else a-.02; k.rail((A, -.03, lo), (b, -.03, lo), .030, ends=(False, False))
        for i in range(n): p, q = A+(b-A)*i/n+.020, A+(b-A)*(i+1)/n-.020; k.sheet((p-.02, -.034, lo), (q+.02, -.034, lo), (q+.02, -.034, hi), (p-.02, -.034, hi), k.pick('mat', 'board0', 'board0', 'board1'), .92) if not (k.imp or k.dun) else k.panel(p-.021, q+.021, lo, hi, -.040, .012, w=.045)
        if k.arg or k.poo: [k.round([(A+(b-A)*i/n, -.040, lo), (A+(b-A)*i/n, -.040, hi)], .012, 'beam1', 6, caps=(False, False)) for i in range(1, n)]
        # its arm at the open end
        z = S+.21; k.rail((b-.01, -D+.05, z), (b-.01, -.03, z), .036, .030); k.upright(b-.01, -D+.075, S-.01, z, .034, head=False)
    wing(k, False)
    o = k.m; k.m = type(o)(); wing(k, True); m = k.m; k.m = o         # the other arm: turned a quarter about the corner and mirrored, so its front looks to +x
    for mat, rows in m.parts.items():
        for P, U, C, N in rows:
            f = lambda V, w: np.stack((-(V[..., 1])+(x0 if w else 0), -(V[..., 0]-(x0 if w else 0)), V[..., 2]), -1)
            Q, M = f(P, 1), f(N, 0); o._put(mat, Q[:, ::-1], U[:, ::-1], np.broadcast_to(C, P.shape)[:, ::-1], M[:, ::-1])
    for b in m.boxes: o.solid((-b[1]+x0, -(b[0]-x0), b[2]), (b[4], b[3], b[5]))
    k.board(x0+.012, x0+.06, -.06, -.012, S, H+.03) if k.imp or k.dun else None


@shape('serving hatch shelf', 'HatchShelf', 'hung', (1.24, .39, .34), tried='no hatch or serving shelf is held', rooms='under the opening between a kitchen and a common room', hang=.74, stand=[0., -.95], note='its top stands at 1.06 when it hangs at 0.74')
def _(k):
    z = .32; k.deck(-.61, .61, -.34, 0, z, .032, ('household', 'kitchen'), 'plates, bowls, jugs waiting to be carried')
    for x in (-.44, 0, .44): k.bracket(x, z-(.032 if not k.arg else .020), .30, .28, .032)
    if k.arg: k.swag((-.60, -.340, z-.02), (.60, -.340, z-.02), 4, .055, .005); shells(k, .24, -.338, z-.04, 2)
    elif k.imp or k.dun: apron(k, -.59, .59, -.322, -.308, z-.032, .060, 3)
    else: k.rope([(.30, -.345, z-.018), (.31, -.349, z-.09), (.30, -.346, z-.17)], .006); k.hang((-.52, -.345, z-.010), (-.24, -.345, z-.010), .20, 'cloth', k.dye[0], 3, .008, rows=3)


# ---- temple ----
@shape('offering stand', 'OfferingStand', 'shelf', (.80, .44, 1.10), tried='the offering table of Gideon is 1.32 wide', rooms='a temple, a wayside shrine, a home\'s shrine corner')
def _(k):
    W, D = .78, .40; x = W/2-.03; Zs = ((.34, -.40, -.02), (.72, -.30, -.02), (1.02, -.20, -.02))
    for s in (-1, 1):
        k.upright(s*x, -.032, 0, 1.0, .046, head=False); k.upright(s*x, -.368, 0, .32, .046, (0, -1), head=False)
        if k.imp or k.dun: k.plate([(-.395, .32), (-.395, .42), (-.300, .47), (-.292, .70), (-.292, .78), (-.200, .83), (-.192, 1.0), (-.05, 1.0), (-.05, .32)], s*x-.010, s*x+.010, 'paint' if k.dun else None)
        else: k.round([(s*x, -.368, .24), (s*x, -.366, .36), (s*x, -.275, .70), (s*x, -.180, 1.0)], [.017, .017, .015, .013], 'beam1', 6); [k.tie((s*x, y_-.002, z_), Z, .040, .040, 3, .005) for y_, z_ in ((-.368, .30), (-.268, .715), (-.180, .985))]
        for z in (.12, .30): k.rail((s*x, -.368, z), (s*x, -.032, z), .030, ends=(False, False)); k.joint((s*x, -.368, z), (0, -1, 0), Z, .046)
    for i, (z, a, b) in enumerate(Zs):
        k.deck(-W/2+(.0 if i == 2 else .055), W/2-(.0 if i == 2 else .055), a, b, z, .024, ('offerings',), ('bowls, flowers, bread', 'candles, small bowls', 'one thing of worth')[i], ends=(i == 2, i == 2), bear=False)
        if i < 2: k.sheet((-x, b-.004, z), (x, b-.004, z), (x, b-.004, Zs[i+1][0]-.03), (-x, b-.004, Zs[i+1][0]-.03), k.pick('mat', 'paint', 'paint', 'board1'), .85); n = 4-i; [k.board(-x+.03+(2*x-.06)*j/n-.005, -x+.03+(2*x-.06)*j/n+.005, a+.02, b, z, z+.035, ends=(True, False)) for j in range(1, n)]
    c_ = k.dye[0 if not k.poo else 4]; k.hang((-.18, -.204-.012*k.dun, 1.027), (.18, -.204-.012*k.dun, 1.027), .21, 'cloth', c_, 4, .018, rows=4, narrow=.96, sag=0.); k.slab(-.18, .18, -.206-.012*k.dun, -.03, 1.021, 1.0275, 'cloth', 'cloth', c_, 'nbs')
    if k.arg: [shells(k, q, -.41, .325, 3+j % 2) for j, q in enumerate((-.30, -.10, .10, .30))]
    k.swag((-.31, -.310, .695), (.31, -.310, .695), 3, .045, .0045, k.dye[1]); [k.tie((x_, -.310, .690), Z, .010, .010, 2, .004, col=k.dye[1]) for x_ in (-.31, -.103, .103, .31)]


@shape('lamp stand', 'LampStand', 'store', (.40, .40, 1.40), tried='held candle stands are Nordic iron, or Imperial ones of 1.9 m', rooms='a temple, a shrine, a dark corner of any good room', wall=False, stand=False,
       fires=[dict(kind='candle', at=[0., -.20, 1.385], width=.05, light=True)])
def _(k):
    c = np.array((0, -.20, 0)); top = 1.27
    for i in range(3):
        a = i*math.tau/3+math.pi/6; d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-d[1], d[0], 0))
        if k.arg: k.round([c+d*.175, c+d*.080+e*.02+Z*.16, c+d*.026-e*.018+Z*.45, c-d*.020-e*.026+Z*.85, c+d*.055+e*.0+Z*1.16, c+d*.080+Z*top], [.021, .019, .017, .015, .012, .010], 'beam1', 7)
        elif k.poo: k.round([c+d*.185, c+d*.012+Z*.72, c-d*.075+Z*top], [.018, .017, .013], 'beam1', 6)
        else: craft.bent(k.m, [c+d*.185+Z*.012, c+d*.150+Z*.030, c+d*.085+Z*.085, c+d*.020+Z*.190], .030, .032, k.S, 'beam0', e, .004, .9, k.tone(), k.n); k.n += 1
    if k.arg: k.tie(c+Z*.47, Z, .070, .070, 5, .007); k.tie(c+Z*.90, Z, .062, .062, 4, .006); shells(k, .03, c[1]-.055, .86, 3)
    elif k.poo: k.tie(c+Z*.72, Z, .066, .066, 5, .008)
    elif k.imp: k.turned(c+Z*.13, Z, [(0, .030), (.05, .036), (.07, .024), (.13, .030), (.30, .022), (.52, .019), (.56, .030), (.60, .020), (.85, .017), (1.06, .024), (1.10, .040), (top-.13, .046)], 'beam0', 9)
    else: k.turned(c+Z*.13, Z, [(0, .030), (.08, .030), (.10, .020), (.95, .016), (1.02, .030), (1.08, .040), (top-.13, .044)], 'beam0', 8); [k.turned(c+Z*z, Z, [(0, .020), (.006, .036), (.022, .036), (.028, .020)], 'strap', 9, 1., (False, False), grain=False) for z in (.24, .66, 1.06)]
    m, col = ('strap', 1.) if k.dun or k.imp else ('clay', 1.)
    k.turned(c+Z*(top-.012), Z, [(0, .030), (.010, .080), (.028, .118), (.044, .130), (.042, .120, .8), (.024, .075, .6), (.022, .002, .55)], m, 14, col, (True, False), grain=False)
    for i, (dx, dy, h) in enumerate(((0, 0, .098), (.058, .022, .050), (-.040, .046, .066), (-.028, -.056, .036))): p = c+(dx, dy, top+.008); k.turned(p, Z, [(0, .021, .85), (.010, .017, .95), (h, .016), (h+.006, .012), (h+.003, .003, .8)], 'cloth', 8, (.98, .92, .76), (False, True), grain=False); k.round([p+Z*(h+.001), p+Z*(h+.016)], .0016, 'rope', 3, .35)
    k.solid(-.13, .13, c[1]-.13, c[1]+.13, 0, top)


for n_, W_ in (('narrow', .60), ('wide', 1.20)):
    def t_(k, W=W_):
        n = round(W/.15); P = pegrail(k, W, .455, .075, n, .055, inset=.055, board='paint' if k.dun else None); A = k.dye
        for i, p in enumerate(P):
            x, y, z = p; col = A[(i*2+ord(k.make[0])) % 5]; h = .14+.22*chance(i, 4, ord(k.make[0])); kind = i % 4
            if kind == 1:                                  # a strip of cloth tied on
                k.tie((x, y+.006, z-.012), Z, .016, .016, 2, .004, col=col)
                for s in (-1, 1): Q = [(x+s*.004, y+.004, z-.010), (x+s*.016, y-.004, z-h*.4), (x+s*.013, y+.006, z-h*.75), (x+s*.022, y, z-h*(1. if s > 0 else .86))]; k.ribbon(Q, [.012, .022, .021, .024], (0, -1, 0), 'cloth', col); k.ribbon([(a, b+.001, c) for a, b, c in Q[::-1]], [.024, .021, .022, .012], (0, 1, 0), 'cloth', np.array(col)*.8)
            else:
                k.rope([(x-.004, y+.004, z+.004), (x-.006, y, z-h*.5), (x, y, z-h)], .0024, col if kind == 2 else .95, 3, False); q = (x, y, z-h)
                if kind == 0: k.turned((x, y, z-h-.030), Z, [(0, .003), (.010, .015), (.024, .013), (.034, .003)], k.pick('shell', 'strap', 'strap', 'clay'), 7, cap=(False, False), grain=False); k.turned((x, y, z-h*.62), Z, [(0, .004), (.008, .010), (.016, .004)], 'bone', 6, cap=(False, False), grain=False)
                elif kind == 2: [k.rope([(x, y, z-h), (x+s*.010, y-.003*s, z-h-.035), (x+s*.014, y, z-h-.075)], .0020, col, 3, False) for s in (-1, 0, 1)]; k.tie((x, y, z-h-.006), Z, .012, .012, 2, .003, col=col)
                else: k.turned((x, y-.004, z-h-.014), (0, 1, 0), [(0, .020), (.007, .020)], k.pick('beam0', 'beam0', 'strap', 'end' if 0 else 'beam0'), 9, k.pick(1., 1., 1., 1.), grain=None if not k.dun else False); k.round([(x, y, z-h-.03), (x+.003, y, z-h-.085)], [.0035, .002], 'bark', 3, col)
    shape(f'{n_} rail for tokens and cords', f'TokenRail{n_.title()}', 'hung', (W_+.02, .12, .52), tried='no rail of left tokens is held', rooms='a temple, a wayside shrine, a household\'s shrine, beside a Hist', hang=1.10, stand=[0., -.75])(t_)


# ---- home ----
@shape('broom, bucket and basket on a board', 'CornerSet', 'hung', (.72, .28, 1.42), tried='the held broom and bucket each stand loose and roll about; here they are the household\'s fixed corner', rooms='a kitchen, a hall, a stair foot, a stable', hang=.10, stand=False)
def _(k):
    P = pegrail(k, .70, 1.34, pegs=3, L=.12, inset=.12); P = P[::-1] if k.no > 1 else P; x, y, z = P[0]
    k.round([(x, y-.004, .36), (x+.004, y-.004, .9), (x, y-.002, z-.03)], [.0125, .0115, .0105], 'beam0', 7); k.rope([(x, y-.018, z-.062), (x-.020, y-.012, z-.030), (x-.012, y, z+.004), (x, y+.002, z+.010), (x+.012, y, z+.004), (x+.020, y-.012, z-.030), (x, y-.018, z-.062)], .0036, .95, 4, False); k.wind((x, y-.003, z-.060), .0120, 2, .0034, .95, seg=8, tail=False)
    k.turned((x, y-.004, .03), Z, [(.07, .040, .25), (.17, .036, .3), (.33, .022, .7), (.37, .018)], k.pick('reed', 'reed', 'reed', 'bark'), 8, 1., (True, True), .55, grain=True); [k.tie((x, y-.004, h), Z, w, w*.60, 3, .0045) for h, w in ((.250, .088), (.355, .050))]
    for i in range(84):                                  # a besom: every twig from the binding to its own ragged end
        a = i*2.4; q = math.sqrt((i+.5)/84); o = np.array((math.cos(a)*q, math.sin(a)*q*.52, 0)); b = np.array((x, y-.004, 0)); lo = .002+.035*chance(i, 2)*(1 if i % 5 else 2.2); u = 1+.25*(chance(i, 3)-.5)
        if q > .30: bend = np.array((.010*(chance(i, 7)-.5), .008*(chance(i, 8)-.5), 0)); k.round([b+o*.027+Z*.375, b+o*.052+Z*.235, b+o*.080*u+bend+Z*lo], [.0042, .0040, .0018], 'reed' if i % 3 else 'bark', 3, np.array((.95, .85, .62))*(.72+.34*chance(i, 4)), (False, False))
    x, y, z = P[1]; c = np.array((x+.01, y-.035, z-.52)); st = dict(row='board0', grain=True); k.turned(c, Z, [(0, .088), (.09, .099), (.20, .112)], 'board0', 11, 1., (True, False), grain=True); k.turned(c, Z, [(.20, .112, .9), (.20, .101, .9), (.05, .088, .42), (.05, .002, .36)], 'board1', 11, 1., (False, False), grain=True)
    for q, r in ((.035, .0925), (.160, .108)): k.turned(c+Z*q, Z, [(0, r), (0, r+.004), (.018, r+.006), (.018, r+.002)], 'bark' if k.arg else 'rope' if k.poo else 'strap', 11, 1., (False, False), grain=False)
    B = [c+(s*.109, 0, .185) for s in (-1, 1)]; (k.rope if not (k.imp or k.dun) else lambda p, r: k.round(p, r*.7, 'strap', 6, cap='strap'))([B[0], c+(-.085, .012, .33), c+(-.022, .030, .485), (x, y+.008, z+.004), c+(.018, .030, .485), c+(.085, .012, .33), B[1]], .0065)
    x, y, z = P[2]; c = np.array((x+.0, y-.050, z-.30)); k.basket(c, .066, .098, .13, 1., 12, .82, 'cane'); k.rope([c+(-.095, 0, .13), c+(-.066, .02, .24), (x, y+.006, z+.004), c+(.066, .02, .24), c+(.095, 0, .13)], .0055, 1., 5); k.top(c[0]-.06, c[0]+.06, c[1]-.05, c[1]+.05, c[2]+.018, ('kitchen',), 'onions, wool or cord')


@shape('clothes line with washing', 'ClothesLine', 'hung', (1.60, .16, .82), tried='no washing is held', rooms='across a yard, a loft or before a hearth, tied to what stands at either side', wall=False, hang=1.25, stand=False, note='its line ends at 0.80 to either side and 0.78 above its lowest point: tie it to posts, beams or walls there')
def _(k):
    z = .78; dip = lambda x: z-.055*(1-(x/.80)**2); y = -.08; line = [(x, y, dip(x)) for x in np.linspace(-.80, .80, 11)]; k.rope(line, .0055, 1., 5)
    for s in (-1, 1): R_ = [(s*(.780+.020*math.cos(t)), y+.004*math.sin(t), z+.020*math.sin(t)) for t in np.linspace(0, math.tau, 8)]; k.rope(R_, .0050, 1., 5, False); k.tie((s*.752, y, z-.006), (1, 0, 0), .013, .013, 3, .0045); k.rope([(s*.745, y-.006, z-.010), (s*.752, y-.010, z-.05), (s*.748, y-.008, z-.085)], .0045, 1., 4)      # each end tied back on itself in an eye
   
    q = ord(k.make[0]) % 4; it = [('sheet', .36, .58), ('towel', .20, .34), ('tunic', .30, .52), ('scarf', .13, .36)]; it = [it[(g*(1 if q % 2 else 3)+q) % 4] for g in range(4)]; gap = (1.46-sum(w for _, w, _ in it))/3; x = -.73
    for i, (what, w, d) in enumerate(it): washing(k, what, x, x+w, y, dip, d, k.dye[(i*2+q) % 5], i+q+1); x += w+gap


def washing(k, what, a, b, y, dip, d, col, seed):
    """One thing on a line, pegged at its two ends: it sags between them and falls in folds."""
    col = np.array(col); P, Q = (a, y, dip(a)+.002), (b, y, dip(b)+.002); w = b-a
    if what == 'tunic':                                  # it hangs by its shoulders: a body with an open neck, the back seen through it, two sleeves that fall
        S = k.S; T = np.linspace(0, 1, 11); V = [0, .06, .14, .30, .52, .76, .97, 1.]; ply = lambda t, v: math.sin(9*t+seed+1.5*v)+.6*math.sin(17*t+2*seed); neck = lambda t: max(0, 1-((t-.5)/.19)**2)
        for back in (0, 1):
            f = 1 if back else -1; G = np.array([[(a+w*(.5+(t-.5)*(1.+.14*v-.10*math.sin(math.pi*v))+.008*math.sin(5*v+seed)), y+f*(.007+(.016*v+.010*math.sin(math.pi*min(1, v*2)))*(1+.55*ply(t, v))), dip(a+w*t)+.010*(1-abs(2*t-1))-(.075 if not back else .018)*neck(t)*(1-v)**3-d*v*(1+.025*ply(t, v))) for t in T] for v in V]); U = np.stack(np.broadcast_arrays((.2+T*w/S.metres)[None], S.v('cloth', np.abs((np.array(V)*d/S.tall('cloth')+1) % 2-1))[:, None]), -1)
            tint = np.array([[(.86+.10*ply(t, v))*(1 if v < .95 else .66 if v < .99 else 1.)*(.62 if v == 0 and .30 < t < .70 else 1.) for t in T] for v in V])[..., None]*col*(.86 if back else 1.); k.m.grid(S.mat, G, U, tint, True, flip=not back); k.back(.45, .002)
            rim = {-1: G[:4, 0], 1: G[:4, -1]}                  # the armhole: the side of the body from the shoulder down
            for e, A in rim.items():
                hole = A if back else A; F = np.linspace(0, 1, 5); drop = d*.30; cuff = [A[0]+np.array((e*w*(.34+.05*chance(seed, e)), 0, -drop*.62)), A[0]+np.array((e*w*.17, 0, -drop*1.28))]; Q_ = []
                for v in range(4):
                    s_ = v/3; end = cuff[0]*(1-s_)+cuff[1]*s_; Q_.append([hole[v]*(1-t)+end*t+np.array((0, f*(.004+.016*math.sin(math.pi*s_))*min(1, t*3+.0)*(1+.5*math.sin(7*t+3*s_+seed)) if v not in (0, 3) else 0, -.018*math.sin(math.pi*t)*(1-s_)+.004*math.sin(9*t+seed)*t)) for t in F])
                Q_ = np.array(Q_); U = np.array([[(.4+t*.10, S.v('cloth', .1+.75*v/3)) for t in F] for v in range(4)]); T_ = np.array([[(.70 if t == 0 else .70 if t == 1 else .86+.12*math.sin(11*t+2*v+seed)) for t in F] for v in range(4)])[..., None]*col*(.80 if back else 1.); k.m.grid(S.mat, Q_, U, T_, True, flip=(not back) if e > 0 else back); k.back(.45, .002)
    else: k.hang(P, Q, d, 'cloth', col, dict(sheet=5, towel=4, scarf=3)[what], dict(sheet=.020, towel=.013, scarf=.012)[what], seed=seed, rows=4, over=.007, narrow=dict(sheet=.90, towel=.92, scarf=.80)[what], sag=dict(sheet=.030, towel=.014, scarf=.005)[what])
    if what in ('towel', 'scarf'):                       # a woven stripe across its foot
        pass
    for q in (a+.022, b-.022): z = dip(q); (k.board(q-.006, q+.006, y-.019, y+.014, z-.045, z+.022) if not k.arg else k.round([(q, y-.016, z-.042), (q, y-.012, z+.020)], .0058, 'bone', 5))


@shape('low crockery shelf', 'CrockeryShelf', 'shelf', (.90, .35, 1.02), tried='held shelves of this height are 1.97 wide; Gideon\'s crockery rack hangs', rooms='a kitchen, a home of one room, an inn\'s scullery')
def _(k):
    run(k, .88, .98, .30, (.12, .42, .72), goods=('kitchen', 'household'), fits='bowls and jugs to 0.26 high, plates on edge at the back', crest=False, lip=.026); k.top(-.42, .42, -.28, -.02, .98+(.018 if k.imp else .02 if k.dun else 0), ('kitchen', 'household'), 'a jug, a loaf in a cloth') if k.imp or k.dun else k.deck(-.43, .43, -.285, -.01, .998, .022, ('kitchen', 'household'), 'a jug, a loaf in a cloth', ends=(True, True))
    if k.arg or k.poo: k.hang((-.41, -.300, 1.000), (-.12, -.300, 1.000), .22, 'cloth', k.dye[1], 4, .014, rows=4, sag=0.); k.slab(-.41, -.12, -.302, -.10, .998, 1.0035, 'cloth', 'cloth', k.dye[1], 'bs')
    else: k.hang((.12, -.312, 1.0), (.40, -.312, 1.0), .20, 'cloth', k.dye[1], 4, .013, rows=4, sag=0.); k.slab(.12, .40, -.312, -.12, .998, 1.004, 'cloth', 'cloth', k.dye[1], 'b')


@shape('cradle', 'Cradle', 'bed', (.92, .52, .72), tried='the held cradle is Nordic', rooms='beside a bed or a hearth, in a home with a small child', wall=False, stand=[0., -1.0])
def _(k):
    L, W0, W1, z0, z1 = .80, .26, .40, .13, .46; cy = -.26; x = L/2
    for s in (-1, 1):                                    # its rockers
        P = [(s*(x-.07), cy+t*.245, .010+.060*abs(t)**2.) for t in np.linspace(-1, 1, 7)]; craft.bent(k.m, P, .032, .040, k.S, 'beam0' if not k.poo else 'beam1', (1, 0, 0), .004, 1., k.tone(), k.n) if not k.arg else k.round(P, .018, 'beam1', 7); k.n += 1
        for t in (-1, 1): k.rail((s*(x-.07), cy+t*.10, .025), (s*(x-.07), cy+t*(W0/2+.006), z0+.06), .030, ends=(False, False))
    if k.arg:                                            # a long basket, hooded
        for sx, sy in ((1, 1),):
            A = np.linspace(0, math.tau, 721); sq = lambda a, w, l: (abs(math.cos(a))**.5*np.sign(math.cos(a))*l, abs(math.sin(a))**.6*np.sign(math.sin(a))*w); R = [(z0-.02, W0/2, x-.05, .7), (.30, (W0+W1)/4+.02, x-.015, 1.), (z1, W1/2, x, 1.)]; S = k.S
            q_ = np.array([sq(a, W1/2, x) for a in A]); q_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q_, axis=0).T))]; A = np.interp(np.linspace(0, q_[-1], 25), q_, A); A = np.array([a for a in A])
            G = np.array([[(sq(a, w, l)[0], cy+sq(a, w, l)[1], z) for a in A] for z, w, l, _ in R]); run_ = np.linspace(0, 1.05, 25); U = np.stack(np.broadcast_arrays(run_[None], S.v('mat', np.array([0, .55, 1]))[:, None]), -1); C = np.repeat(np.array([q[3] for q in R])[:, None, None], 25, 1)*np.ones(3)
            k.m.grid(S.mat, G, U, C, True); k.back(.6, .012); rim = [G[-1][i] for i in range(25)]; k.round(rim, .013, 'braid', 6, 1., (False, False)); k.cap(G[0][:-1], -Z, 'cane', .5)
        for q in (.02, .16, .30): k.round([(-x+q, cy+math.cos(a)*(W1/2-.004), z1+math.sin(a)*(.235-.12*q)) for a in np.linspace(0, math.pi, 8)], .008, 'bark', 5, caps=(False, False))
        G = np.array([[(-x+q, cy+math.cos(a)*(W1/2-.004), z1+math.sin(a)*(.238-.12*q)) for a in np.linspace(0, math.pi, 8)] for q in (.02, .16, .30)]); U = np.array([[(j*.08, S.v('cane', i/2)) for j in range(8)] for i in range(3)]); k.m.grid(S.mat, G, U, 1., True); k.back(.6, .004); shells(k, -x+.31, cy, z1+.200, 2)
    else:
        for s in (-1, 1): k.sheet(*(lambda q: q if s < 0 else [q[1], q[0], q[3], q[2]])([(-x, cy+s*W0/2, z0), (x, cy+s*W0/2, z0), (x, cy+s*W1/2, z1), (-x, cy+s*W1/2, z1)]), k.pick(0, 'paint', 'board0', 'board1')); k.sheet(*(lambda q: q if s > 0 else [q[1], q[0], q[3], q[2]])([(-x, cy+s*(W0/2-.012), z0), (x, cy+s*(W0/2-.012), z0), (x, cy+s*(W1/2-.012), z1), (-x, cy+s*(W1/2-.012), z1)]), 'board1', .75); k.bar((-x-.01, cy+s*(W1/2-.004), z1+.008), (x+.01, cy+s*(W1/2-.004), z1+.008), .026, .022)
        for s in (-1, 1):
            h = .70 if s < 0 else .54; w = lambda z: (W0+(W1-W0)*(min(z, z1)-z0)/(z1-z0))/2+.004
            ring = [(cy-w(z0), z0-.02), (cy+w(z0), z0-.02), (cy+w(z1), z1+.02), (cy+w(z1)*.80, h-.07), (cy+w(z1)*.35, h-.012), (cy, h), (cy-w(z1)*.35, h-.012), (cy-w(z1)*.80, h-.07), (cy-w(z1), z1+.02)]; k.plate(ring, *sorted((s*x, s*(x+.018))), 'paint' if k.dun else None)
        if k.dun: [k.pin((s*(x+.018), cy, .50 if s > 0 else .62), (s, 0, 0), .010, 'strap', sides=6) for s in (-1, 1)]
        k.sheet((-x, cy-W0/2, z0), (-x, cy+W0/2, z0), (x, cy+W0/2, z0), (x, cy-W0/2, z0), 'board0', .5)
    T = np.linspace(-1, 1, 7); X = np.linspace(-x+.03+.05*k.arg, x-.03-.05*k.arg, 9); f = lambda a, t: .385+.035*(1-t*t)+.010*math.sin(7*a+2*t)+(.02 if a < -x+.22 else 0); S = k.S; w = .160 if not k.arg else .128
    G = np.array([[(a, cy+t*w, f(a, t)-.03*(abs(t) > .9)) for t in T] for a in X]); U = np.array([[(a/2+.4, S.v('cloth', .05+.9*(t+1)/2)) for t in T] for a in X]); cl = np.array([[k.dye[0] if a > -.12 else (.92, .88, .78) for t in T] for a in X]); k.m.grid(S.mat, G, U, cl, True, flip=True)
    k.round([(-x+.12, cy-.09, .420), (-x+.12, cy, .428), (-x+.12, cy+.09, .420)], [.040, .048, .040], 'cloth', 9, (.95, .91, .82), squash=.6, cap='cloth'); k.solid(-x, x, cy-W1/2, cy+W1/2, 0, .42)
    k.ribbon([(-.10, cy+t*(w+.001), f(-.10, t)+.004-.03*(abs(t) > .9)) for t in T], .018, Z, 'cloth', k.dye[1])


@shape('mending seat', 'MendingSeat', 'seat', (.62, .50, .82), tried='held stools have nowhere to lay the work', rooms='a home, a net maker, a weaver, a cobbler: by a window or a lamp', wall=False, front='-y', stand=False, sit=dict(z=.43, at=[[-.08, -.24]], faces='-y'))
def _(k):
    S = .43
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = -.08+sx*.155, -.24+sy*.150; (k.round([(x+sx*.03, y+sy*.03, 0), (x, y, S-.015)], [.018, .017], 'beam1' if k.poo or k.arg else 'beam0', 7) if not k.dun else k.upright(x, y, 0, S-.015, .036, (0, sy) if sy < 0 else None, head=False))
    for sy in (-1, 1): k.rail((-.08-.165, -.24+sy*.160, .15), (-.08+.165, -.24+sy*.160, .15), .024)
    for sx in (-1, 1): k.rail((-.08+sx*.162, -.40, .22), (-.08+sx*.162, -.08, .22), .024)
    k.solid(-.27, .11, -.43, -.05, 0, S)
    if k.arg: k.slab(-.255, .095, -.41, -.07, S-.022, S-.006, 'mat', 'braid', 1.); [k.round([a, b], .014, 'beam0', 6) for a, b in (((-.27, -.41, S-.012), (.11, -.41, S-.012)), ((-.27, -.07, S-.012), (.11, -.07, S-.012)))]
    else: k.deck(-.27, .11, -.43, -.05, S, .024, keep=False, bear=False); k.pad(-.08, -.24, S+.0005, .345, .345, .052, k.dye[1], k.dye[3])
    # a work basket on its own post at the right hand, with the mending in it
    w_ = 'beam1' if k.arg or k.poo else 'beam0'; k.round([(.165, -.245, .0), (.178, -.235, .30), (.185, -.225, .515)], [.019, .017, .016], w_, 8); k.turned((.185, -.222, .488), Z, [(0, .017), (.012, .052), (.022, .056)], w_, 9, grain=False)
    for z in (.22, .395): k.rail((.08, -.235, z), (.185, -.235, z), .024, ends=(False, False)); k.tie((.178, -.235, z), Z, .040, .040, 2, .004) if k.arg or k.poo else k.joint((.176, -.250, z), (0, -1, 0), Z, .036)
    c = np.array((.185, -.220, .510)); k.basket(c, .070, .105, .085, 1., 12, 1., 'cane'); k.loose(c+(0, 0, .050), .165, .165, .050, 'cloth', k.dye[0], 12, 4, .05); k.over_rim(c+(0, 0, .090), .105, -.95, .35, .13, k.dye[2])
    k.turned(c+(.035, .03, .078), Z+np.array((.5, .1, 0)), [(0, .012), (.004, .012), (.005, .009), (.028, .009), (.029, .012), (.033, .012)], 'bark', 7, k.dye[1], grain=False)
