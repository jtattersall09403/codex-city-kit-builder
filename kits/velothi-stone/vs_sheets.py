"""The sheets of Velothi stone: the settings for the shared painters, and the surfaces that only this people has.

Black basalt laid in long low courses; a smooth carved trim whose bands carry the household's marks (scallop, web, ship, names); cast bronze gone green;
grey plank; red silk; funeral ash; old spider silk; strider shell; netch hide with its own light; red lamp glass, wet leaf blades, tide-stained basalt.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

CORE = Path(__file__).resolve().parents[1]/"core"
if str(CORE) not in sys.path:
    sys.path.insert(0, str(CORE))
from sheets import leaf as leaves, wild, soil, cloth, fibre, field, glass, masonry, metal, wood  # noqa: E402

n_ = field.noise
f4 = lambda *c: np.array(c, "f4")
WALL = masonry.Stone(base=(50, 47, 51), pale=(104, 98, 96), joint=(33, 31, 30), others=(((43, 43, 50), .28), ((58, 51, 49), .16)), grain="rock_08", high=(.20, .42), long=(.55, 1.45), gap=.008, deep=.009, rough=.0021, pits=.76, flush=.14,
                     tool="peck", tooled=.24, chips=.75, split=.2, belly=.006, stain=.5, runs=.35, moss=.10, mosscolour=(84, 82, 46), vary=.45, shine=.22, seed=11)
FLOOR = masonry.Stone(base=(60, 56, 58), pale=(112, 104, 98), joint=(57, 53, 49), others=(((50, 49, 55), .25),), grain="dark_rock", high=(.55, .85), long=(.60, 1.35), split=.15, gap=.006, deep=.004, rough=.0018, pits=.75, flush=.61, chips=.67, worn=.61, tool="peck", tooled=0., vary=.6, stain=.5, shine=.22, seed=12)
CLOTHS = cloth.Cloth(cells=dict(red=((122, 26, 24), (176, 132, 70), "tongue:rich"), dark=((58, 30, 34), (134, 92, 54), "dagged:band"), ash=((132, 122, 112), (92, 36, 32), "fringe:step"), hide=((150, 104, 62), (96, 60, 36), "hide")), fade=.4, dirt=.5, folds=.7, seed=5)
FIBRE = fibre.Fibre(straw=(150, 130, 98), cane=(128, 104, 74), rope=(140, 120, 90), dark=(48, 38, 30), dye=(112, 34, 30), age=.4, weave="lozenge", seed=6)
PLANK = wood.Wood(base=(98, 84, 72), grey=.65, wear=.5, checks=.8, tool="hewn", seed=7)
PANEL = wood.Wood(base=(70, 40, 30), grey=.05, smoke=.35, wear=.4, checks=.5, tool="planed", seed=8)
BRONZE = metal.of(metal.BRONZE, base=(74, 58, 40), bright=(170, 138, 90), skin=(40, 33, 26), green=.62, greencolour=(74, 116, 100), pits=.35, seed=4)
IRON = metal.of(metal.IRON, rust=.4, seed=4)
LAMP = glass.Window(pattern="scale", panes=(6, 6), tints=(((150, 28, 20), .7), ((190, 60, 26), .3)), lead=(52, 40, 28), bar=.019, raised=.008, clear=.8, lamp=(158, 53, 24), inside=.89, even=.18, dirt=.42, seed=3)

# the carved sheet: 2 m square, rows from its top. metres each
TRIM = dict(scallop=.36, web=.40, names=.28, ship=.40, rib=.24, plain=.32)      # what stands over them is a border
TRIM_M = 2.


def trim_rows():
    out, y = {}, 0.
    for k, h in TRIM.items():
        out[k] = (y/TRIM_M+.002, (y+h)/TRIM_M-.002)
        y += h
    return out


def carved(N=2048):
    """Raised and sunk work drawn as lines and carved by distance, on rubbed basalt."""
    S = N/TRIM_M
    up = Image.new("L", (N, N), 0)
    dn = Image.new("L", (N, N), 0)
    U, D = ImageDraw.Draw(up), ImageDraw.Draw(dn)
    R = {k: (a*N, b*N) for k, (a, b) in trim_rows().items()}
    r = np.random.default_rng(3)
    def rim(y0, y1, w=.022):
        for y in (y0+w*S*.6, y1-w*S*.6):
            U.line([(0, y), (N, y)], fill=255, width=int(w*S))
    def lines(d, pts, w):
        for o in (-N, 0, N):
            d.line([(x+o, y) for x, y in pts], fill=255, width=max(1, int(w*S)), joint="curve")
    # shells side by side, each with five ribs
    y0, y1 = R["scallop"]
    k = 8
    for i in range(k):
        cx, w = (i+.5)*N/k, N/k
        for o in (-N, 0, N):
            U.pieslice((cx+o-w*.47, y0+.03*S, cx+o+w*.47, y0+.03*S+2*(y1-y0-.05*S)), 180, 360, fill=255)
        for a in np.linspace(math.pi*.14, math.pi*.86, 6):
            lines(D, [(cx+w*.05*math.cos(a), y1-.03*S), (cx+w*.47*math.cos(a), y1-.02*S-(y1-y0-.05*S)*math.sin(a)*.98)], .012)
    U.rectangle((0, y1-.045*S, N, y1-.005*S), fill=255)
    # the web of Mephala: threads from a hub, hung one to the next
    y0, y1 = R["web"]
    rim(y0, y1)
    for i in range(5):
        cx, cy, h = (i+.5)*N/5, (y0+y1)/2, (y1-y0)/2-.03*S
        w = N/10
        A = np.arange(8)*math.tau/8+math.pi/8
        P = lambda a, q: (cx+w*.97*q*math.cos(a)/max(abs(math.cos(a)), abs(math.sin(a)))*.98, cy+h*.95*q*math.sin(a)/max(abs(math.cos(a)), abs(math.sin(a))))
        for a in A:
            lines(U, [(cx, cy), P(a, 1.)], .010)
        for q in (.28, .52, .78, 1.):
            for a, b in zip(A, np.roll(A, -1)):
                p0, p1 = P(a, q), P(b, q)
                m = ((p0[0]+p1[0])/2*.86+cx*.14, (p0[1]+p1[1])/2*.86+cy*.14)
                lines(U, [p0, ((p0[0]+2*m[0])/3, (p0[1]+2*m[1])/3), ((p1[0]+2*m[0])/3, (p1[1]+2*m[1])/3), p1], .008)
        U.ellipse((cx-.028*S, cy-.036*S, cx+.028*S, cy+.036*S), fill=255)
        for s in (-1, 1):                                   # the spider's eight legs, four a side
            for j in range(4):
                lines(U, [(cx, cy), (cx+s*.05*S, cy+(-.05+.03*j)*S), (cx+s*.085*S, cy+(-.03+.034*j)*S)], .007)
    # names cut one under another in the household's own strokes
    y0, y1 = R["names"]
    x = .02*S
    rim(y0, y1, .014)
    while x < N-.04*S:
        w = r.uniform(.030, .060)*S
        for row in (0, 1):
            c, h = y0+(.075+.115*row)*S, .085*S
            kind = r.integers(0, 5)
            W = int(.009*S)
            if kind == 0:                                   # a hook over a dot
                D.arc((x, c, x+w*.85, c+h*.9), 170, 400, fill=255, width=W)
                D.ellipse((x+w*.3, c+h*.62, x+w*.55, c+h*.62+w*.25), fill=255)
            elif kind == 1:                                 # an open eye
                D.arc((x, c, x+w*.85, c+h), 40, 330, fill=255, width=W)
                D.ellipse((x+w*.28, c+h*.38, x+w*.55, c+h*.38+w*.27), fill=255)
            elif kind == 2:                                 # two horns
                D.arc((x-w*.1, c-h*.3, x+w*.45, c+h*.9), 0, 95, fill=255, width=W)
                D.arc((x+w*.35, c-h*.3, x+w*.9, c+h*.9), 85, 180, fill=255, width=W)
            elif kind == 3:                                 # a tail that turns back under itself
                D.arc((x, c, x+w*.8, c+h*.6), 180, 450, fill=255, width=W)
                D.arc((x, c+h*.5, x+w*.8, c+h), 0, 200, fill=255, width=W)
            else:                                           # a bow with its drop
                D.arc((x, c+h*.1, x+w*.8, c+h*1.1), 190, 350, fill=255, width=W)
                D.ellipse((x+w*.28, c+h*.55, x+w*.55, c+h*.95), fill=255)
        x += w+.012*S
    # the laden ships that brought the ash
    y0, y1 = R["ship"]
    rim(y0, y1)
    for i in range(3):
        cx, b, w = (i+.5)*N/3, y1-.10*S, .22*S
        hull = [(cx-w, b-.10*S), (cx-w*.72, b-.03*S), (cx+w*.70, b-.03*S), (cx+w*1.02, b-.14*S), (cx+w*.55, b+.05*S), (cx-w*.5, b+.05*S)]
        for o in (-N, 0, N):
            U.polygon([(p+o, q) for p, q in hull], fill=255)
            U.pieslice((cx+o-.15*S, y0+.035*S, cx+o+.13*S, y0+.40*S), 200, 340, fill=255)
        lines(U, [(cx-.01*S, y0+.05*S), (cx-.01*S, b)], .014)
        for j in range(5):
            U.ellipse((cx+(-.13+.06*j)*S, b-.075*S, cx+(-.085+.06*j)*S, b-.022*S), fill=255)
        for q in range(3):
            X = np.linspace(cx-N/6, cx+N/6, 40)
            lines(D, [(a, b+(.055+.0)*S+q*.014*S+.006*S*math.sin((a-cx)/N*math.tau*9+q)) for a in X], .005)
    # long hollows, for the claws and the ribs
    y0, y1 = R["rib"]
    for t in (.2, .5, .8):
        lines(D, [(0, y0+(y1-y0)*t), (N, y0+(y1-y0)*t)], .040)
    up, dn = (np.asarray(v, "f4")/255 for v in (up, dn))
    px = 1/S
    lift = np.clip(distance_transform_edt(up > .5)*px/.014, 0, 1)**.6
    cut = np.clip(distance_transform_edt(dn > .5)*px/.010, 0, 1)**.7
    L, G = field.grain("dark_rock")
    L, G = (np.asarray(Image.fromarray(np.asarray(v, "f4")).resize((N, N), 3), "f4") for v in (L, G))
    big = n_(31, 2, 12, 1.4, shape=(N, N))
    # Only the outward facing fans are exposed to salt. Lose the relief
    # in patches down to the rough original bed, preserving the inner bands.
    wear=np.zeros_like(big)
    lo,hi=map(int,R["scallop"])
    rough=n_(717,12,114,1.2,shape=(N,N))
    wear[lo:hi]=field.ease((big+.51*rough)[lo:hi],-.29,.92)
    h=(.012*lift-.010*cut)*(1.-.96*wear)+.0016*G+.0012*big+wear*(.0028*rough-.004)
    base = f4(.050, .047, .052)
    C = base*np.clip(L, .5, 1.7)[..., None]**.8*(1+.14*big)[..., None]
    edge = np.clip(field.cavity(h, 9), -1, 1)
    C = field.mix(C, f4(.155, .140, .130), np.clip(edge, 0, 1)*.55)
    C = field.mix(C, f4(.014, .013, .013), np.clip(-edge, 0, 1)*.75)
    green = field.ease(n_(37, 3, 30, 1.2, shape=(N, N))-.8*edge, 1.4, 2.4)
    C = field.mix(C, f4(.075, .070, .030), green*.45)
    C=field.mix(C,f4(.039,.044,.026),.53*wear)
    for y in np.cumsum([0., *TRIM.values()]):               # a joint every metre or so: it is cut from blocks
        pass
    x = np.arange(N)/N*2
    J = np.minimum(np.abs((x*1.0) % 1.-.5), 1)*1.
    j = np.exp(-(J/.0045)**2)[None]
    h, C = h-.008*j, C*(1-.7*j)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((N, N), .20, "f4")+.10*np.clip(edge, 0, 1), TRIM_M, "stone", .9), TRIM_M, None, None)


def ash(n=1024):
    """Funeral ash: finer than sand, blown in small ripples, with flakes of bone and char. White here; the model's own colour says ash, sand or silt."""
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    warp = k(41, 2, 8, 1.4)
    y = np.arange(n)[:, None]/n
    rip = np.sin((y*19+.38*warp+.10*k(42, 8, 30, 1.))*math.tau)
    amp = field.ease(k(43, 2, 7, 1.3), -.9, 1.0)
    fine = k(44, 90, 480, .3)
    h = .0032*rip*amp+.0022*k(45, 8, 60, 1.)+.0005*fine
    C = f4(.33, .32, .31)*(1+.09*rip*amp+.10*warp+.07*fine)[..., None]
    fl = k(46, 120, 400, .2)
    C = field.mix(C, f4(.60, .57, .52), field.ease(fl, 2.5, 2.9))
    C = field.mix(C, f4(.05, .045, .04), field.ease(-fl, 2.4, 2.8))
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .06, "f4"), 2.5, "plaster", .8), 2.5, None, None)


def silk(n=1024):
    """Old silk of the great spiders: sheets of crossed threads with torn holes, dust in them. Two rows: a thick sheet that hides, and a thin torn one."""
    g = np.random.default_rng(9)
    S = 2
    im = Image.new("L", (n*S, n*S), 0)
    d = ImageDraw.Draw(im)
    def thread(x0, y0, x1, y1, w, v):
        q = np.linspace(0, 1, 14)
        s = g.uniform(-.03, .06)*n*S
        P = [((x0+(x1-x0)*t), (y0+(y1-y0)*t)+s*math.sin(math.pi*t)) for t in q]
        for o in (-n*S, 0, n*S):
            d.line([(a+o, b) for a, b in P], fill=v, width=w)
    for i in range(900):
        x, y = g.uniform(0, n*S), g.uniform(0, n*S)
        a, L = g.normal(math.pi/2, .55), g.uniform(.10, .55)*n*S
        thread(x, y, x+L*math.cos(a), y+L*math.sin(a), int(g.choice([1, 1, 2, 3])), int(g.uniform(110, 250)))
    for i in range(260):
        x, y = g.uniform(0, n*S), g.uniform(0, n*S)
        L = g.uniform(.15, .5)*n*S
        thread(x, y, x+L, y+g.uniform(-.12, .12)*n*S, 1, int(g.uniform(90, 200)))
    # Frayed curtains of fibres gathering at the long lower seam. The
    # second row stays airy enough to see the machinery through it.
    for knot in range(12):
        x=g.uniform(0,n*S)
        y=g.uniform(.32,.46)*n*S
        for i in range(36):
            thread(x,y,x+g.normal(0,.12)*n*S,g.uniform(.01,.39)*n*S,
                   int(g.choice([1,1,2])),int(g.uniform(105,245)))
    T = np.asarray(im.resize((n, n), Image.BOX), "f4")/255
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    felt = field.ease(k(51, 2, 14, 1.2, stretch=.5)+.4*k(52, 14, 80, .8), -1.0, .6)
    y = np.arange(n)[:, None]/n
    thick = y < .5
    a = np.where(thick, np.clip(.35*felt+T*1.5, 0, 1), np.clip(.23*field.ease(k(53, 2, 12, 1.2, stretch=.5), .1, 1.5)+1.29*T, 0, 1))
    foot = np.where(thick, y/.5, (y-.5)/.5)
    rag = foot+.10*k(54, 3, 40, .9, stretch=9.)[n//2:n//2+1]
    a = np.where(rag > .90, a*np.clip((1.02-rag)/.12, 0, 1), a)
    hem=np.exp(-((foot-.947)/.032)**2)
    a=np.where(thick,np.maximum(a,hem*(.35+T)),a)
    dust = field.ease(k(55, 2, 20, 1.1), -.6, 1.4)
    C = field.mix(f4(.40, .39, .37)*np.ones((n, n, 3), "f4"), f4(.17, .155, .135), .65*dust)*(.72+.45*T)[..., None]
    h = .004*T+.003*felt
    A = np.where(a > .34, np.clip(a*1.6, .55, 1.), a*.6).astype("f4")
    return C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .16, "f4"), 3., A, None


def shell(n=1024):
    """The plate of a silt strider: brown horn in growth lines, scarred, pale at the rims, dull inside."""
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    y = np.arange(n)[:, None]/n
    w = k(61, 2, 7, 1.5)
    ring = np.sin((y*13+.16*w)*math.tau)
    sharp = np.exp(-((ring-1)/.18)**2)
    fine = k(62, 30, 300, .6, stretch=.35)
    pock = field.ease(k(63, 25, 90, .4), 1.7, 2.2)
    h = .006*ring+.0014*fine-.004*pock+.003*w
    C = f4(.150, .092, .055)*(1+.22*w+.16*fine)[..., None]
    C = field.mix(C, f4(.33, .24, .15), .55*sharp)
    C = field.mix(C, f4(.035, .025, .022), .55*np.clip(-ring, 0, 1)+.4*pock)
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.clip(.28+.10*ring, .05, .6).astype("f4"), 2., "wood", .9), 2., None, None)


def hide(n=2048):
    """Netch hide, scraped thin and sewn: amber where the light comes through, dark at the seams and in the veins. It carries its own light, as a lantern's paper does."""
    k = lambda s, *a, **q: n_(s, *a, shape=(n, n), **q)
    x, y = np.arange(n)[None]/n, np.arange(n)[:, None]/n
    w = k(71, 6, 45, 1.06)
    v = np.abs(k(72, 3, 26, 1.1))                           # veins lie where a slow noise crosses zero
    v2 = np.abs(k(73, 8, 60, 1.0))
    vein = np.exp(-(v/.055)**2)*.8+np.exp(-(v2/.05)**2)*.35
    # Two widths and three courses. The long edges sit on the actual
    # dome laps. Only the cut between two adjacent scraps wanders.
    dy=(3*y+.5)%1-.5
    row=np.floor(3*y)
    cut=.016*np.sin(math.tau*3*y)+.009*np.sin(math.tau*8*y)+.004*w
    dx=(2*x+cut+.5)%1-.5
    hem=np.exp(-(dy/.059)**2)
    welt=np.exp(-(dx/.048)**2)
    seam=np.maximum(hem,welt)
    # Opposing laces over a rolled edge, dark holes and puckering
    # alternating with a narrow, polished ridge in the scraped hide.
    def lace(d,t):
        q=(t+.5)%1-.5
        knot=np.exp(-((np.abs(d)-.054)/.014)**2-(q/.185)**2)
        thread=np.exp(-(d/.062)**8-(((t+4*d+.5)%1-.5)/.119)**2)
        pinch=np.cos(q*math.tau)*np.exp(-np.abs(d)*13)
        return .38*knot+.27*thread+.085*pinch
    st=lace(dx,39*y+.072*w)+lace(dy,58*x+.063*w)
    fold=np.exp(-((np.abs(dx)-.035)/.024)**2)+np.exp(-((np.abs(dy)-.05)/.034)**2)
    grain=k(312,27,390,.65)
    tone=np.sin(row*8+(np.floor(2*x+cut)%2)*3)
    thin=np.clip(.56+.105*w+.142*tone+.067*grain-.17*vein-.28*seam-.064*fold-.67*st,.024,1)
    C = field.mix(f4(.115, .052, .022)*np.ones((n, n, 3), "f4"), f4(.46, .26, .115), thin)
    h = .009*fold+.006*st+.001*vein+.0012*k(74, 40, 300, .5)+.004*w
    g = f4(1., .36, .075)*(thin**1.5)[..., None]*.73
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), np.full((n, n), .22, "f4"), 3., "plaster", .8), 3., None, g.astype("f4"))


# this people's own painters; the shared ones are called with the settings above by cities/show-velothi/paint.py, as a place that takes this kit does


IVY=leaves.Leaf(plants=leaves.CLIMBER+("ivy","flower","beard","curtain"),
                low=(37,64,24),high=(134,159,59),bloom=(201,43,21),
                full=1.41,broad=1.33,size=.88,flowers=.32,dry=.08,seed=92)


def leaf(n=1024):
    """Lay the four shared broad blades over the shaped leaves of Dralas."""
    from scipy.ndimage import map_coordinates
    palettes=(((73,111,38),(128,153,62)), ((47,83,29),(131,152,64)),
              ((66,113,29),(139,147,39)), ((56,107,27),(147,157,67)))
    c,h,shine,_,_=wild.leaf(n,pal=palettes)
    v,u=np.indices((n,n),dtype='f4')*(4./n)
    i,j=np.floor(u),np.floor(v)
    t=.06+.87*np.clip((u%1-.04)/.92,0,1)
    # The mesh already supplies the silhouette and the central fold.
    # Use just the continuous part of each blade across that fold.
    s=(v%1-.5)/.44
    half=.86*np.sin(np.pi*(t*.93+.05)**.72)**.62
    centre=.05*np.sin(t*5+i*2)
    xy=[n*(t+.006*j*np.sin(np.pi*t)),(n/4)*(i+.5+.5*(s*half+centre))]
    def folded(a):
        return map_coordinates(a,xy,order=1,mode='nearest')
    c=np.stack([folded(a) for a in c.transpose(2,0,1)],2)
    c*=1+.095*j[...,None]
    return c.clip(0,1),folded(h)*.24,folded(shine),1.8,None,None


def brine(n=1024):
    """Wet basalt. The white tide at v=.25 leaves long mineral tracks above it."""
    from scipy.ndimage import map_coordinates
    y,x=np.indices((n,n),dtype='f4')/n
    z=.75-y
    def noise(i,lo,hi):
        return n_(i,lo,hi,.79,shape=(n,n))
    pits=noise(711,76,420)
    stone=noise(712,5,164)
    pock=noise(713,19,134)
    bend=noise(714,4,12)
    warp=.005*bend+.0019*pock+.00077*pits
    # Draw the channels down from a higher stand of the water. Each
    # breaks into little parallel rivulets at the lowest tide.
    path=map_coordinates(noise(715,11,153),
                         [n*(.38+z*.087),n*(x+warp+.012*z)],order=1,mode='wrap')
    thin=map_coordinates(noise(716,49,382),
                         [n*(.47+z*.17),n*(x+warp)],order=1,mode='wrap')
    distance=z+.008*bend+.004*pock+.002*pits
    crest=np.exp(-(distance/.011)**2)
    wake=np.exp(-((distance-.041)/.056)**2)
    wash=field.ease(1.16*path+.68*thin+.31*pits+.42*stone,1.12,2.09)
    wash*=field.ease(.202-z+.065*stone,.0,.17)
    crust=np.clip(.93*crest+.47*wake+.86*wash+.088*pits+.15*pock,0,1)
    crust*=field.ease(distance,-.045,-.001)
    base,height,gloss,_,_=wild.river_stone(n)
    c=base*f4(.42,.46,.58)
    c=field.mix(c,f4(.064,.089,.041),np.clip(.72*wake+.16*path,0.,1.))
    c=field.mix(c,f4(.42,.39,.31),crust**1.6)
    h=height*.24+.00025*pits+.0027*crust
    shine=np.clip(gloss*.82-.13*crust,.04,.49)
    return c.clip(.003,1.).astype('f4'),h.astype('f4'),shine.astype('f4'),2.,None,None


def littoral(n=1024):
    """Three metres of tide-scoured basalt. Salt blooms at v=.24 and
    ochre lichen takes hold in the dry channels above the green tide."""
    base, height, gloss, _, _ = wild.river_stone(n)
    y,x = np.indices((n,n),dtype='f4')/n
    z = 3*(.76-y)
    def noise(seed,scale,stretch=1.):
        return n_(seed,scale,min(448,scale*9),1.18,stretch,shape=(n,n))
    pits = noise(831,108)
    grain = noise(832,41)
    fissure = noise(833,16,5.4)
    run = noise(834,6,3.1)
    broad = noise(835,3)
    flecks = noise(836,18)
    dirt = .057*broad+.023*flecks+.012*grain+.006*pits
    high = z-.41+dirt-.066*run
    chalk = field.ease(.21-abs(high)+.11*fissure+.052*grain+.03*pits,0.,.145)
    chalk *= field.ease(grain*.38+run*.7+1.02,-.28,1.)
    bloom = field.ease(.75*run+.71*fissure+.32*grain+.2*pits,.56,1.92)
    bloom *= field.ease(1.4-z+dirt,.1,.94)*field.ease(z,.06,.4)
    salt = np.maximum(chalk,bloom)
    algae = field.ease(.56-z+1.3*dirt+.04*grain,.01,.33)
    growth = .72*broad+.56*flecks+.49*grain+.26*pits
    orange = field.ease(growth,.98,1.57)*field.ease(z+dirt,.44,.87)
    # Thin pale margins, darker centres and new spots inside the rosettes.
    rim = 4*orange*(1-orange)
    stone = base*f4(.51,.53,.58)
    stone = field.mix(stone,f4(.049,.104,.026),algae*.88)
    stone = field.mix(stone,f4(.62,.57,.43),salt**1.31)
    stone = field.mix(stone,f4(.51,.177,.021),orange)
    stone = field.mix(stone,f4(.81,.46,.107),rim*.7)
    stone *= np.clip(1+.19*pits+.12*grain,.39,1.56)[...,None]
    relief = height*.19+.00036*pits+.0029*salt+.0017*orange+.001*rim
    shine = gloss*.68+.12*algae-.17*salt-.21*orange
    return stone.clip(.004,1.).astype('f4'),relief.astype('f4'),shine.clip(.03,.53).astype('f4'),3.,None,None


OWN = dict(VsTrack=lambda: soil.trodden(base=(98,76,59),dark=(46,34,22),pale=(163,128,91)),
           VsLittoral=littoral, VsTrim=carved, VsAsh=ash, VsSilk=silk, VsShell=shell, VsHide=hide,
           VsLeaf=leaf, VsBrine=brine, VsIvy=lambda: leaves.leaf(IVY))
