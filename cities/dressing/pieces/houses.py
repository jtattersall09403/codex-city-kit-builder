"""Herbalist, tavern, temple and home."""
import math
import numpy as np
from lite import craft
from make import chance, Z
from register import shape
from pieces.common import case, legs
from pieces.sets import pegrail
from pieces.shelves import apron, run, shells

LEAF = [(.46, .50, .30), (.56, .54, .32), (.62, .54, .34), (.50, .42, .30), (.40, .44, .32)]


# ---- dried stock ----
def bunch(k, p, L, kind, seed, full=1., few=False):
    """A tied bunch hung heads down from p. kind: stem (long, thin leaves), leaf (broad), seed (heads and pods)."""
    p = np.asarray(p, float); neck = p-Z*.035; k.rope([p+Z*.004, p+(.007, 0, -.018), neck, p+(-.007, .002, -.016), p+Z*.004], .0022, .95, 3, False); k.tie(neck-Z*.012, Z, .024*full, .024*full, 3, .0032); S = k.S; n = dict(stem=11, leaf=10, seed=10)[kind]; n = round(n*.64) if few else n
    k.round([neck+Z*.032, neck, neck-Z*.030], [.013*full, .009*full, .012*full], 'reed', 6, (.78, .80, .56))
    for i in range(n):
        a = i*2.4+seed; s = (.35+.65*chance(i, seed))*full; l = L*(.72+.28*chance(i, seed, 2)); o = np.array((math.cos(a), math.sin(a), 0))*s*dict(stem=.055, leaf=.075, seed=.060)[kind]; col = np.array(LEAF[(i+seed) % 5])*1.45
        A, B, C = neck-Z*.02+o*.12, neck-Z*(l*.45)+o*.75, neck-Z*l+o*(1.05+.2*chance(i, 3))
        t = np.array((-math.sin(a), math.cos(a), 0))
        if kind == 'seed':
            k.round([A, B, C], [.0035, .003, .002], 'bark', 3, (.86, .80, .56), (False, False), smooth=True)
            k.turned(C+Z*.012, -Z+o, [(0, .003), (.010, .013), (.024, .015), (.036, .004)], 'clay' if seed % 2 else 'bone', 5 if few else 6, (.74, .62, .46) if seed % 2 else (.92, .84, .62), (False, True), grain=False)
        else:
            w = (.012 if kind == 'stem' else .030)*(.8+.4*chance(i, 7))*(1.45 if few else 1); P = [neck-Z*(.02+(l-.02)*q)+o*(.10+1.05*q**.75) for q in (0, .22, .48, .75, 1.)]; W = [w*.3, w*.8, w, w*.8, w*.12] if kind == 'leaf' else [w*.5, w, w*.9, w*.8, w*.3]
            G = np.array([[q-t*z/2, q+t*z/2] for q, z in zip(P, W)]); U = np.array([[(.3*i+j*L/4/S.metres, S.v('bark', .1)), (.3*i+j*L/4/S.metres, S.v('bark', .9))] for j in range(5)]); c = k.tone(col.clip(0, 1), .3); k.m.grid(S.mat, G, U, c, True); k.m.grid(S.mat, G-np.cross(t, -Z)*.0012, U, c*.9, True, flip=True)
            if kind == 'stem' and i % 2:
                for q in (.55, .75): b = A+(C-A)*q; e = b+o*.35-Z*.03+t*.02*(1 if i % 4 == 1 else -1); k.ribbon([b, (b+e)/2+Z*.004, e], [.004, .012, .002], o+(0, 0, .3), 'bark', col.clip(0, 1)); k.ribbon([e, (b+e)/2+Z*.004, b], [.002, .012, .004], -(o+(0, 0, .3)), 'bark', col.clip(0, 1)*.8)


for w_, key_, kind_, L_, sd_ in (('long-stemmed herb bunch', 'HerbStem', 'stem', .42, 1), ('broad-leaved herb bunch', 'HerbLeaf', 'leaf', .34, 4), ('seed-head bunch', 'HerbSeed', 'seed', .38, 3)):
    def h_(k, kind=kind_, L=L_, sd=sd_): bunch(k, (0, 0, L+.052), L, kind, sd+ord(k.make[0]) % 5, 1.15)
    shape(w_, key_, 'hung', (.24, .24, L_+.09), tried='held garlic, elves ear and frost mirriam hang as things to take, and no dried stock does that is out of reach', rooms='a herbalist, a kitchen, a healer: over 1.95 m, on a hook of a ceiling rail or a drying frame', wall=False, hang=1.98, stand=False, note='zero is under its own loop: hang it on a hook')(h_)


for n_, W_ in (('narrow', .60), ('wide', 1.20)):
    def d_(k, W=W_):
        H, D = 1.92, .34; x = W/2-.026
        for s in (-1, 1):
            k.upright(s*x, -.030, 0, H, .042); k.upright(s*x, -D+.030, 0, H-.10, .042, (0, -1))
            for z in (.18, H-.16): k.rail((s*x, -D+.03, z), (s*x, -.03, z), .030, ends=(False, False)); k.joint((s*x, -D+.03, z), (0, -1, 0), Z, .042)
            if k.arg or k.poo: k.round([(s*x, -D+.03, .30), (s*x, -.03, 1.0)], .010, 'beam1', 5, caps=(False, False))
        k.rail((-x, -.030, H-.045), (x, -.030, H-.045), .032, ends=(False, False)); k.rail((-x, -D+.03, H-.13), (x, -D+.03, H-.13), .032, ends=(False, False))
        for i, z in enumerate((.20, .52, .84)):           # trays of open reed for roots and flowers
            k.deck(-x+.02, x-.02, -D+.02, -.02, z, .018, ('kitchen', 'for sale', 'stores'), 'roots, flowers and bark laid loose', bear=False) if not k.arg else (k.slab(-x+.01, x-.01, -D+.03, -.02, z-.008, z, 'cane', 'bark'), k.round([(-x, -D+.03, z+.008), (x, -D+.03, z+.008)], .010, 'beam0', 6, caps=(False, False)), k.round([(-x, -.024, z+.008), (x, -.024, z+.008)], .010, 'beam1', 6, caps=(False, False)), k.top(-x+.02, x-.02, -D+.05, -.04, z, ('kitchen', 'for sale', 'stores'), 'roots, flowers and bark laid loose', True))
        n = round(W/.22); X = np.linspace(-x+.10, x-.10, n)
        for j, (y, z) in enumerate(((-.034, H-.066), (-D+.030, H-.152))):
            for i, a in enumerate(X):
                if W < .7 or (i+j) % 4 != 3: bunch(k, (a+.02*(chance(i, j)-.5), y, z+.0), (.46, .38, .50)[(i+j*2) % 3], ('stem', 'leaf', 'seed')[(i+j) % 3], i+3*j+ord(k.make[0]) % 7, 1.0, True)
    shape(f'{n_} herb drying frame', f'HerbFrame{n_.title()}', 'shelf', (W_+.02, .40, 1.95), tried='held drying racks are 2 m wide and hold hides or fish', rooms='a herbalist, a healer, a kitchen, a dyer')(d_)
    def r_(k, W=W_):
        z = .085; k.rail((-W/2, 0, z), (W/2, 0, z), .034, .036); n = round((W-.10)/.25)+1
        for s in (-1, 1):
            x = s*(W/2-.085)
            if k.arg or k.poo: k.rope([(x-.02, .0, z+.16), (x-.012, .004, z+.03), (x, .022, z-.004), (x+.004, 0, z-.023), (x+.010, -.022, z), (x+.012, -.004, z+.03), (x+.02, 0, z+.16)], .0065, 1., 5)
            elif k.imp: k.board(x-.020, x+.020, -.012, .012, z-.02, z+.16); k.pin((x, -.012, z), (0, -1, 0), .007)
            else: k.round([(x, 0, z+.0), (x, 0, z+.16)], .006, 'strap', 6, cap='strap'); k.turned((x, 0, z+.150), Z, [(0, .022), (.008, .024)], 'strap', 8, grain=False); k.cuff(x, 0, z, .030, .026) if 0 else craft.hoop(k.m, (x, 0, z), (1, 0, 0), .027, .036, .022, k.S, 'strap', gauge=.004)
        for i in range(n):
            x = (i-(n-1)/2)*.25; k.round([(x, 0, z-.012), (x, -.002, z-.045), (x+.012, -.002, z-.066), (x+.026, 0, z-.050)], [.0045, .0042, .0040, .0025], k.pick('bone', 'strap', 'strap', 'strap'), 5, cap='strap', caps=(False, True)); k.spot('herb bunch', (x+.013, 0, z-.064), 'hangs: a made bunch, or a held one')
    shape(f'{n_} ceiling rail of hooks', f'HookRail{n_.title()}', 'hung', (W_+.02, .06, .26), tried='held ceiling hooks are iron meat hooks', rooms='a herbalist, a kitchen, a smokehouse, a shop', wall=False, hang=2.40, stand=False, note='its hangers end 0.245 above its lowest point: set them against a beam or a ceiling')(r_)


# ---- tavern ----
def cask(k, c, L, R, sides=12, tap=True, hoops=(.09, .30, .70, .91), along=(0, -1, 0)):
    """A cask on its side or its end: bellied staves, hoops, a head set in its chime."""
    c, f = np.asarray(c, float), np.asarray(along, float); r = lambda t: R*(.80+.20*math.sin(math.pi*(.12+.76*t))**1.0)
    prof = [(-L/2, r(0)*.93, .55), (-L/2+.0, r(0), .9)]+[(L*(t-.5), r(t), 1.) for t in (.25, .5, .75)]+[(L/2, r(1), .9), (L/2, r(1)*.93, .8), (L/2-.016, r(1)*.91, .55)]
    k.turned(c, f, prof[1:], 'board0', sides, 1., (False, False), grain=True)
    a = c+f*(L/2-.016); _, x, y = craft.frame(a, a+f); y = y if y[2] >= 0 else -y; x = x if abs(x[2]) < .5 else y; ring = [a+(x*math.cos(t)+np.cross(f, x)*math.sin(t))*r(1)*.915 for t in np.linspace(0, math.tau, sides+1)[:-1]]; k.patch(ring, f, 'board1', .86)
    b = c-f*L/2; k.cap(np.array([b+(x*math.cos(t)+np.cross(f, x)*math.sin(t))*r(0) for t in np.linspace(0, math.tau, sides+1)[:-1]]), -f, 'board1', .6)
    for t in hoops:
        w = .016; q = L*(t-.5)
        if k.arg or k.poo: k.turned(c, f, [(q-w, r(t)+.001, .7), (q-w*.5, r(t)+.008), (q+w*.5, r(t)+.008), (q+w, r(t)+.001, .7)], 'bark' if k.arg else 'rope', sides, 1., (False, False), grain=False)
        else: k.turned(c, f, [(q-w, r(t)+.001, .7), (q-w, r(t)+.004), (q+w, r(t)+.004), (q+w, r(t)+.001, .7)], 'strap', sides, 1., (False, False), grain=False)
    if tap:
        p = c+f*(L/2-.016)-Z*r(1)*.62; k.turned(p, f, [(0, .016), (.030, .013), (.034, .017), (.052, .017), (.056, .010), (.085, .009), (.092, .013), (.098, .010)], 'strap' if not (k.arg or k.poo) else 'beam0', 7, cap=(False, True), grain=None if k.arg or k.poo else False); k.round([p+f*.043, p+f*.043+Z*.040], [.007, .009], 'beam0', 6); k.round([p+f*.090-Z*.004, p+f*.092-Z*.026], .008, 'strap' if not (k.arg or k.poo) else 'beam0', 6, cap='strap')
    k.turned(c+Z*(R*.985) if abs(f[2]) < .5 else c+f*(L/2-.016), Z, [(0, .017), (.012, .015)], 'end' if 0 else 'beam0', 7, .8, (False, True))
    k.m.hull([c+f*(L*q)+(x*math.cos(t)+np.cross(f, x)*math.sin(t))*R*(1 if q == 0 else .86) for q in (-.5, 0, .5) for t in np.linspace(0, math.tau, 9)[:-1]])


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
            c = (0 if m == 1 else (-1+2*i)*.295, -.33, H+.006+.232); cask(k, c, .52, .235, 14)
            for s in (-1, 1):
                for y in (-D+.052, -.055): k.bar((c[0]+s*.135, y, H+.022), (c[0]+s*.205, y, H+.052), .045, .038, None, .9)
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


@shape('serving hatch shelf', 'HatchShelf', 'hung', (1.24, .36, .34), tried='no hatch or serving shelf is held', rooms='under the opening between a kitchen and a common room', hang=.74, stand=[0., -.95], note='its top stands at 1.06 when it hangs at 0.74')
def _(k):
    z = .32; k.deck(-.61, .61, -.34, 0, z, .032, ('household', 'kitchen'), 'plates, bowls, jugs waiting to be carried')
    for x in (-.44, 0, .44): k.bracket(x, z-(.032 if not k.arg else .020), .30, .28, .032)
    if k.arg: k.rope([(-.60, -.33, z-.02), (-.36, -.338, z-.075), (-.12, -.334, z-.02), (.12, -.338, z-.075), (.36, -.334, z-.02), (.60, -.33, z-.03)], .005); shells(k, .24, -.338, z-.04, 2)
    elif k.imp or k.dun: apron(k, -.59, .59, -.322, -.308, z-.032, .060, 3)
    else: k.rope([(.30, -.345, z-.018), (.31, -.349, z-.09), (.30, -.346, z-.17)], .006); k.hang((-.52, -.345, z-.010), (-.24, -.345, z-.010), .20, 'cloth', k.dye[0], 3, .008, rows=3)


# ---- temple ----
@shape('offering stand', 'OfferingStand', 'shelf', (.80, .42, 1.10), tried='the offering table of Gideon is 1.32 wide', rooms='a temple, a wayside shrine, a home\'s shrine corner')
def _(k):
    W, D = .78, .40; x = W/2-.03; Zs = ((.34, -.40, -.02), (.72, -.30, -.02), (1.02, -.20, -.02))
    for s in (-1, 1):
        k.upright(s*x, -.032, 0, 1.0, .046, head=False); k.upright(s*x, -.368, 0, .32, .046, (0, -1), head=False)
        if k.imp or k.dun: k.plate([(-.395, .32), (-.395, .42), (-.300, .47), (-.292, .70), (-.292, .78), (-.200, .83), (-.192, 1.0), (-.05, 1.0), (-.05, .32)], s*x-.010, s*x+.010, 'paint' if k.dun else None)
        else: k.round([(s*x, -.372, .34), (s*x, -.275, .70), (s*x, -.180, 1.0)], .015, 'beam1', 6)
        for z in (.12, .30): k.rail((s*x, -.368, z), (s*x, -.032, z), .030, ends=(False, False)); k.joint((s*x, -.368, z), (0, -1, 0), Z, .046)
    for i, (z, a, b) in enumerate(Zs):
        k.deck(-W/2+(.0 if i == 2 else .055), W/2-(.0 if i == 2 else .055), a, b, z, .024, ('offerings',), ('bowls, flowers, bread', 'candles, small bowls', 'one thing of worth')[i], ends=(i == 2, i == 2), bear=False)
        if i < 2: k.sheet((-x, b-.004, z), (x, b-.004, z), (x, b-.004, Zs[i+1][0]-.03), (-x, b-.004, Zs[i+1][0]-.03), k.pick('mat', 'paint', 'paint', 'board1'), .85); n = 4-i; [k.board(-x+.03+(2*x-.06)*j/n-.005, -x+.03+(2*x-.06)*j/n+.005, a+.02, b, z, z+.035, ends=(True, False)) for j in range(1, n)]
    k.hang((-.17, -.202, 1.024), (.17, -.202, 1.024), .20, 'cloth', k.dye[0 if not k.poo else 4], 2, .006, rows=3, narrow=1.); k.slab(-.17, .17, -.204, -.03, 1.020, 1.0255, 'cloth', 'cloth', k.dye[0 if not k.poo else 4], 'nb'); k.ribbon([(-.168, -.2125, .835), (.168, -.2125, .835)], .012, (0, -1, 0), 'cloth', k.dye[1])
    if k.arg: [shells(k, q, -.41, .325, 3+j % 2) for j, q in enumerate((-.30, -.10, .10, .30))]
    k.rope([(-.30, -.302, .69), (-.15, -.312, .655), (0, -.304, .69), (.15, -.312, .655), (.30, -.302, .69)], .004, k.dye[1])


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
    P = pegrail(k, .70, 1.34, pegs=3, L=.12, inset=.12); x, y, z = P[0]
    k.round([(x, y-.004, .36), (x+.004, y-.004, .9), (x, y-.002, z-.03)], [.0125, .0115, .0105], 'beam0', 7); k.rope([(x, y-.006, z-.045), (x-.013, y+.004, z-.005), (x, y+.006, z+.010), (x+.013, y+.004, z-.005), (x, y-.006, z-.045)], .0028, .9, 3, False)
    k.turned((x, y-.004, 0), Z, [(.0, .098, .9), (.10, .088), (.20, .062), (.30, .036), (.40, .022)], k.pick('reed', 'reed', 'reed', 'bark'), 10, 1., (True, True), .52, grain=True); [k.tie((x, y-.004, h), Z, w, w*.55, 3, .004) for h, w in ((.27, .070), (.355, .046))]
    for i in range(8): a = i*math.tau/8; k.round([(x+math.cos(a)*.084, y-.004+math.sin(a)*.042, .05), (x+math.cos(a+.1)*.108, y-.004+math.sin(a+.1)*.050, -.004+.02*chance(i, 2))], [.004, .002], 'bark', 3, caps=(False, False))
    x, y, z = P[1]; c = np.array((x+.01, y-.035, z-.52)); st = dict(row='board0', grain=True); k.turned(c, Z, [(0, .088), (.09, .099), (.20, .112)], 'board0', 11, 1., (True, False), grain=True); k.turned(c, Z, [(.20, .112, .9), (.20, .101, .9), (.05, .088, .42), (.05, .002, .36)], 'board1', 11, 1., (False, False), grain=True)
    for q, r in ((.035, .0925), (.160, .108)): k.turned(c+Z*q, Z, [(0, r), (0, r+.004), (.018, r+.006), (.018, r+.002)], 'bark' if k.arg else 'rope' if k.poo else 'strap', 11, 1., (False, False), grain=False)
    B = [c+(s*.109, 0, .185) for s in (-1, 1)]; (k.rope if not (k.imp or k.dun) else lambda p, r: k.round(p, r*.7, 'strap', 6, cap='strap'))([B[0], c+(-.085, .012, .33), c+(-.022, .030, .485), (x, y+.008, z+.004), c+(.018, .030, .485), c+(.085, .012, .33), B[1]], .0065)
    x, y, z = P[2]; c = np.array((x+.0, y-.050, z-.30)); k.basket(c, .066, .098, .13, 1., 12, .82, 'cane'); k.rope([c+(-.095, 0, .13), c+(-.066, .02, .24), (x, y+.006, z+.004), c+(.066, .02, .24), c+(.095, 0, .13)], .0055, 1., 5); k.top(c[0]-.06, c[0]+.06, c[1]-.05, c[1]+.05, c[2]+.018, ('kitchen',), 'onions, wool or cord')


@shape('clothes line with washing', 'ClothesLine', 'hung', (1.60, .16, .82), tried='no washing is held', rooms='across a yard, a loft or before a hearth, tied to what stands at either side', wall=False, hang=1.25, stand=False, note='its line ends at 0.80 to either side and 0.78 above its lowest point: tie it to posts, beams or walls there')
def _(k):
    z = .78; dip = lambda x: z-.055*(1-(x/.80)**2); y = -.08; line = [(x, y, dip(x)) for x in np.linspace(-.80, .80, 11)]; k.rope(line, .0055, 1., 5)
    for s in (-1, 1): k.tie((s*.785, y, z-.003), (1, 0, 0), .020, .020, 3, .005)
    it = [(-.70, -.36, .58, 0, 'cloth'), (-.30, -.08, .34, 4, 'cloth'), (.13, .44, .56, 2, 'cloth'), (.60, .74, .32, 1, 'cloth')]
    for i, (a, b, d, c, r) in enumerate(it): k.hang((a, y, dip(a)+.002), (b, y, dip(b)+.002), d, r, k.dye[c], 2+(b-a > .3), .016, seed=i+1, rows=4, over=.007); [k.board(q-.006, q+.006, y-.017, y+.012, dip(q)-.045, dip(q)+.020) for q in (a+.03, b-.03)] if not k.arg else [k.round([(q, y-.013, dip(q)-.04), (q, y-.010, dip(q)+.018)], .0055, 'bone', 5) for q in (a+.03, b-.03)]
    a, b = .13, .44; c = k.dye[2]                                    # the third is a tunic: sleeves, a dark neck, a coloured hem
    for g, e in ((a, -1), (b, 1)):
        R = [(g-e*.02, 0, dip(g)), (g+e*.115, 0, dip(g)-.20), (g+e*.050, 0, dip(g)-.255), (g-e*.02, 0, dip(g)-.13)]
        for f in (-1, 1): k.patch([(q[0], y+f*.012-.004*(m in (1, 2)), q[2]) for m, q in enumerate(R)], (0, f, 0), 'cloth', np.array(c)*(.96 if f < 0 else .75))
    k.patch([(.285+.050*math.cos(t), y-.0135-.008, dip(.285)+.004+.045*math.sin(t)) for t in np.linspace(math.pi, math.tau, 6)], (0, -1, 0), 'cloth', np.array(c)*.42)


@shape('low crockery shelf', 'CrockeryShelf', 'shelf', (.90, .32, 1.02), tried='held shelves of this height are 1.97 wide; Gideon\'s crockery rack hangs', rooms='a kitchen, a home of one room, an inn\'s scullery')
def _(k):
    run(k, .88, .98, .30, (.12, .42, .72), goods=('kitchen', 'household'), fits='bowls and jugs to 0.26 high, plates on edge at the back', crest=False, lip=.026); k.top(-.42, .42, -.28, -.02, .98+(.018 if k.imp else .02 if k.dun else 0), ('kitchen', 'household'), 'a jug, a loaf in a cloth') if k.imp or k.dun else k.deck(-.43, .43, -.285, -.01, .998, .022, ('kitchen', 'household'), 'a jug, a loaf in a cloth', ends=(True, True))
    if k.arg or k.poo: k.hang((-.41, -.300, .985), (-.10, -.300, .985), .21, 'cloth', k.dye[1], 2, .006, rows=3)
    else: k.hang((.12, -.312, 1.0), (.40, -.312, 1.0), .20, 'cloth', k.dye[1], 2, .006, rows=3); k.slab(.12, .40, -.312, -.12, .998, 1.004, 'cloth', 'cloth', k.dye[1], 'b')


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
            k.m.grid(S.mat, G, U, C, True); k.m.grid(S.mat, (G-(0, cy, 0))*(.965, .95, 1)+(0, cy, 0), U, C*.6, True, flip=True); rim = [G[-1][i] for i in range(25)]; k.round(rim, .013, 'braid', 6, 1., (False, False)); k.cap(G[0][:-1], -Z, 'cane', .5)
        for q in (.02, .16, .30): k.round([(-x+q, cy+math.cos(a)*(W1/2-.004), z1+math.sin(a)*(.235-.12*q)) for a in np.linspace(0, math.pi, 8)], .008, 'bark', 5, caps=(False, False))
        G = np.array([[(-x+q, cy+math.cos(a)*(W1/2-.004), z1+math.sin(a)*(.238-.12*q)) for a in np.linspace(0, math.pi, 8)] for q in (.02, .16, .30)]); U = np.array([[(j*.08, S.v('cane', i/2)) for j in range(8)] for i in range(3)]); k.m.grid(S.mat, G, U, 1., True); k.m.grid(S.mat, G*(1, .985, .995), U, .6, True, flip=True); shells(k, -x+.31, cy, z1+.200, 2)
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
    else: k.deck(-.27, .11, -.43, -.05, S, .024, keep=False, bear=False); k.round([(-.255+.0, -.24, S+.012), (-.08, -.24, S+.022), (.095, -.24, S+.012)], [.150, .158, .150], 'cloth', 10, k.dye[1], squash=.14, cap='cloth')
    # a work basket on its own post at the right hand, with the mending in it
    k.round([(.13, -.13, .0), (.15, -.13, .30), (.175, -.17, .52)], [.016, .015, .013], 'beam1' if k.arg or k.poo else 'beam0', 7); k.rail((.08, -.13, .22), (.14, -.13, .22), .022, ends=(False, False)); c = np.array((.185, -.20, .505)); k.basket(c, .070, .105, .085, 1., 12, 1., 'cane'); k.loose(c+(0, 0, .050), .165, .165, .050, 'cloth', k.dye[0], 12, 4, .05); k.hang(c+(-.05, -.095, .092), c+(.06, -.088, .092), .16, 'cloth', k.dye[2], 2, .007, rows=3)
    k.turned(c+(.035, .03, .078), Z+np.array((.5, .1, 0)), [(0, .012), (.004, .012), (.005, .009), (.028, .009), (.029, .012), (.033, .012)], 'bark', 7, k.dye[1], grain=False)
