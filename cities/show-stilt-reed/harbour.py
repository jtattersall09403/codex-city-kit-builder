"""Scene 4: two harbours face each other. West, a corner of Archon: the Company's brick arcade with its doors under water and a stilt house on its roof. East, the Topal coast: half a ship for a house, a slip, a haul-wheel, fires in the ground."""
import base  # noqa: F401
from base import *  # noqa: F403
import galley
import hang
import handworn
import shore
import mason
from lite import hoist as hoisting
from lite import tideline

ROOF = House(ARCHON, square(4.8, 4.8), [Door(0, 1.3), Win(0, 3.4), Win(1, 2.4), Win(3, 2.4), Win(2, 2.4)], roof="flare", over=.9, pitch=.95, high=2.4, wall="matband", seed=31)
ROOF_IN = of(ROOF, who=of(ARCHON, dark=True), tread=WOOD)          # the same house from within: its timber has had forty years of a stove
NB, BAYW, X0 = 5, 4.8, -26.
QZ, RZ = 1.2, 4.4
HULLAT = (17.4, 9.0, 1.3)
HTURN = math.pi+.42
HULL = dict(l=12.6, b=5.2, d=2.75, cut=.24, enddoor=0., post=.6, seed=2, lights=((1, .47, .66), (1, .73, .66), (-1, .62, .66)))


PITS = ((12.6, -5.2, 1.3), (11.4, -12.9, 1.4), (8.6, -15.6, 1.5), (13.4, -.4, 1.1), (9.6, -19.0, 1.6))          # where the haulers' feet and keels have worn the bank down to the water


def _plain(x, y):
    west = np.where(y > -.2, np.interp(y, [-.2, 0, 6.2, 9, 20, 46], [-3., -3., 1.0, 1.4, 1.9, 2.6]), -3.0)
    e = x-6.2+.9*np.sin(y*.21)
    east = np.interp(e, [-6, -1, 3, 5.6, 8.6, 28, 46], [-3.0, -2.6, -.9, .45, 1.0, 1.04, 2.0])+.02*np.sin(x*1.1)*np.cos(y*.9)
    return np.where(x < 0, np.maximum(west, np.where(x > -4, east, -9)), np.maximum(east, np.where(y > 8, np.interp(x, [0, 6], [1., -3]), -9)))


def _bank(x, y):
    """The plain bank pushed out in tongues and eaten into hollows, a wide spit of mud to the south; quiet under the slips and the ship's house."""
    calm = np.clip((4.4-y)/2., 0, 1)*(1-.92*np.exp(-((y+9.)/1.9)**2))*(1-.5*np.exp(-((y+3.2)/1.8)**2))
    push = calm*(.80*np.sin(y*.83+.6)+.55*np.sin(y*1.71+2.)+.30*np.sin(y*2.9+x*.4))
    k = np.clip((-10.6-y)/4.2, 0, 1)
    k = k*k*(3-2*k)
    push = push+6.4*k
    h = _plain(np.where(x > 0, np.maximum(x+push*np.clip((15-x)/4, 0, 1), .001), x), y)
    h = np.where((h < .45) & (x > 0), h*(1-.58*k)+.10*k*np.sin(x*2.1+y*.7)*np.sin(y*2.3-x*.6), h)          # the spit shelves out a long way, and comes up in lumps
    for a, b, r in PITS:
        h = h-(h+.12)*np.exp(-((x-a)**2+(y-b)**2)/r**2*1.6)*(h > -.12)
    # Cut the bed down to the two runners. Leave a level hardstanding
    # beside it where the haulers drag their sledge off the slip.
    bed = -1.12 + (x-8.4)*2.14/8.6
    h = np.where((x >= 9) & (x <= 17) & (np.abs(y+9) <= 1), np.minimum(h, bed-.08), h)
    return np.where((x >= 12) & (x <= 15) & (y >= -12) & (y <= -11), .53, h)


def ground(x, y):
    """The bank as the land has it: a height at every metre and straight between them, so what is laid on it lies on it."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    i, j = np.floor(x), np.floor(y)
    u, v = x-i, y-j
    return (_bank(i, j)*(1-u)+_bank(i+1, j)*u)*(1-v)+(_bank(i, j+1)*(1-u)+_bank(i+1, j+1)*u)*v


def turned(p, a, at):
    c, s = math.cos(a), math.sin(a)
    return at[0]+c*p[0]-s*p[1], at[1]+s*p[0]+c*p[1]


def build():
    s = Site("harbour")
    g = lambda x, y: float(ground(x, y))
    for i in range(NB):          # the arcade: quay before the first two bays, water before the rest
        q = i < 2
        s.put(f"Bay{'Q' if q else 'W'}{i % 2}", lambda i=i, q=q: damp(handworn.rebrick(_pale(old.bay(seed=i % 2, lower=not q, doorleaf=True, back=True, plain=True)))), (X0+BAYW*i, 0, 0), 0, f"arcade bay {i}", kind="building")
    for i in range(NB):
        s.put("Mould", mouldings, (X0+BAYW*i, 0, 0), 0, f"the mouldings of its arch {i}", kind="building")
    s.put("BayEnd", lambda: damp(handworn.rebrick(_pale(endwall()))), (X0+BAYW*NB, 0, 0), 0, "the arcade's end", kind="building")
    s.put("BayEndW", lambda: damp(handworn.rebrick(_pale(endwall(-1)))), (X0, 0, 0), 0, "the arcade's west end", kind="building")
    for i in range(2):
        s.put("Quay", lambda: handworn.rebrick(_pale(old.quay(4.8, 4.2, QZ))), (X0+BAYW*i, 0, 0), 0, f"quay {i}")
    s.put("WaterStair", lambda: _pale(old.waterstair(3.6, QZ, -3.)), (X0+2.4, -4.2, 0), 0, "the water stairs")
    vx = X0+BAYW*2.5
    for i in (2, 3, 4):
        s.put(f"QuayFront{i % 2}", lambda i=i: quayfront(i % 2), (X0+BAYW*i, 0, 0), 0, f"the quay before the vaults {i}", kind="building")
    s.put("QuayStair", quaystair, STAIRAT, 0, "the broad stair down the quay's front into the water", kind="building")
    for i, x in enumerate((X0+10.3, X0+19.4)):
        s.put("RopePosts", ropeposts, (x, -2.52, QZ), 0, f"posts and a rope at the quay's edge {i}")
    for i in range(NB):          # one door leads in; the others are stores that another place opens: here each has its leaf, and only these two are used
        x = X0+BAYW*i+2.4
        if i == 2:
            s.door("harbour/vault", "Vault", "LeafVault", lambda: leaf(ARCHON, 1.3, 2.12, "plank", 3), (x, .87, QZ+.01), 0., "the warehouse's upper door", out=1.2)
        else:
            k = (1, 0, None, 0, 1)[i]
            s.put(f"Shut{k}", lambda k=k: shut(k), (x, .84, QZ), 0, f"a store's shut door {i}")
    s.door("harbour/vault-under", "Vault", "LeafUnder", under, (vx, .86, -3.0), 0., "the warehouse's door under the water", partner="Vault/arch", out=2.4)
    for i in range(2, NB):
        if i != 2:
            s.put("LeafUnder", under, (X0+BAYW*i+2.4, .86, -3.0), 0, f"a store's door under the water {i}")
        s.put("LampStoneH", lambda: old.lampstone(1.4, 2), (X0+BAYW*i+3.3, -3.9, -3.0), i, f"lamp stone on the harbour floor {i}")
        if i % 2 == 0: s.light(f"harbour/lampstone{i}", (X0+BAYW*i+3.3, -3.95, -2.1), (.80, .95, .72), .55, .9, "the lamp stone")
    s.put("BenchFloor", lambda: old.bench(1.9, 1, shrine=True), (-8.5, -5.8, -3.0), .3, "bench and shrine on the harbour floor")
    s.put("BenchFloor2", lambda: old.bench(1.9, 2), (-13.5, -6.6, -3.0), -.2, "a bench on the harbour floor")
    s.put("StairRoof", lambda: frame.stair(4.0, 4.0, 1.2, ARCHON, "ns"), (X0-4.2, -1.2, QZ), 0, "stair to the roof road, as high as its parapet")
    s.put("StairHead", lambda: frame.deck(1.3, 2.6, who=ARCHON, edges="es", seed=12), (X0+.45, -.5, QZ+4.0), 0, "the stair's head, over the parapet")
    s.put("StairHeadRail", lambda: [m := Mesh(), frame.rail(m, [(-.56, -.55), (-.56, .75)], ARCHON, seed=4)][0], (X0+.45, 0, QZ+4.0), 0, "its rail to the west")
    s.put("StairHeadLegs", lambda: frame.piles([(X0-.05, -1.65), (X0+.95, -1.65)], QZ-.1, ARCHON, -9., top=QZ+3.74, r=.09), (0, 0, 0), 0, "its legs on the quay")
    s.put("StairDown", lambda: frame.stair(QZ+4.0-RZ, .9, 1.1, ARCHON, ""), (X0+.45, .8+.9, RZ), -math.pi/2, "steps down to the roof road")
    s.put("DeckStair", lambda: frame.deck(2.4, 2.4, who=ARCHON, edges="ws", seed=8), (X0-4.6, -1.2, QZ), 0, "landing of the roof stair")
    s.put("DeckStair2", lambda: frame.deck(2.4, 4.2, who=ARCHON, edges="", seed=9), (X0-4.6, -4.4, QZ), 0, "the quay's timber end")
    s.put("QuayEnd", lambda: handworn.rebrick(old.quay(4.8, 4.2, QZ, rings=False)), (X0-4.8, 0, 0), 0, "quay, its west end")
    s.put("LegsQuayEnd", lambda: frame.piles([(X0-5.6, -6.2), (X0-3.6, -6.2), (X0-5.6, -4.6)], -3., ARCHON, 0., top=QZ-.26, brace=False), (0, 0, 0), 0, "legs of the quay's timber end")
    # the town on the roof
    hx, hz = X0+BAYW*2.3, RZ+1.2
    s.put("RoofHouse", lambda: outside(ROOF), (hx, 3.3+.9, hz), 0, "the stilt house on the roof", kind="building")
    s.put("RoofPorch", lambda: frame.deck(4.8, 1.2, who=ARCHON, edges="", seed=3), (hx, 1.2, hz), 0, "its porch")
    s.put("RoofLegs", lambda: frame.piles([(hx+x, y) for x in (-2.2, 0, 2.2) for y in (.8, 1.9, 4.1, 5.6)], RZ, ARCHON, -9, top=hz-.2, brace=False, r=.10), (0, 0, 0), 0, "its short legs")
    s.put("RoofStair", lambda: frame.stair(1.2, 1.2, 1.1, ARCHON, "s"), (hx-2.4-1.2, 1.2, RZ), 0, "its stair")
    s.put("RoofStair", None, (hx+2.4+1.2, 1.2, RZ), math.pi, "its stair to the east, for the roof road goes over the porch")
    d = ROOF.doors()[0][1]
    s.door("harbour/roof", "RoofHouse", "LeafMat", lambda: leaf(ARCHON, 1.1), (hx+d[0], 4.2+d[1], hz+.01), d[3], "the roof house's door", out=.75)
    s.put("RoofShade", lambda: handworn.awning(3.2, 2.4, 2.7, .55, 5, (.40, .46, .50), sag=.24, valance=.34), (X0+BAYW*3.9, 2.4, RZ), 0, "an awning on the roof road")
    s.put("RoofCounter", lambda: gear.counter(2.2, .7, ARCHON, 2, "mat"), (X0+BAYW*3.9, 1.9, RZ), 0, "the pearl-seller's counter")
    s.put("RoofLamp", lambda: gear.lamp(ARCHON, "post"), (X0+BAYW*.6, .55, RZ), 0, "lamp on the roof road")
    s.put("RoofLamp", None, (X0+BAYW*4.7, .55, RZ), 0, "lamp on the roof road, east")
    s.put("Hoist", lambda: hoist(5.35), (X0+BAYW*1.18, .75, RZ), -.85, "the jib crane over the quay")
    s.put("QuayLamp", lambda: gear.lamp(ARCHON, "post"), (X0+7.0, -3.4, QZ), math.pi/2, "lamp on the quay")
    for i, x in enumerate((X0+.8, X0+5.2, X0+9.2)):
        s.put("Bollard", bollard, (x, -3.75, QZ), i, f"a bollard {i}")
    s.put("Lighter", lambda: water.boat(6.4, 1.9, .7, WOOD, "lapped", seats=2), (X0+7.6, -6.0, -.06), .05, "a lighter at the quay")
    east(s, g)
    import extra
    extra.harbour(s, g)
    base.jungle(s, _plain, [(7, -14, 32, 17), (-33, -12, 0, 7.5)], 15, near=9., trees=120, low=170)
    return s


def _pale(m):
    """The Company's stone is a warm buff; what the sheet has of green belongs at the tide."""
    for k in ("SrWhite",):
        if k in m.parts:
            m.parts[k] = [(P, U, np.clip(C*np.where((np.asarray(P)[..., 2:3] > .9), np.array([1.12, .96, .80]), np.array([1., .98, .86])), 0, 1.2), N) for P, U, C, N in m.parts[k]]
    return m


def damp(m, foot=None, high=1.15):
    """Brick that stands on a wet quay: dark and green from its foot, in tongues, with salt at the line where it dries."""
    foot = QZ if foot is None else foot
    for k in ("SrBrick", "SrHearth"):
        if k in m.parts:
            out = []
            for P, U, C, N in m.parts[k]:
                P_ = np.asarray(P, float)
                h = P_[..., 2:3]-foot
                line = high*(.52+.26*np.sin(P_[..., 0:1]*2.1+P_[..., 1:2])+.20*np.sin(P_[..., 0:1]*5.3+1.)+.10*np.sin(P_[..., 0:1]*13.))
                wet = np.clip((line-h)/.30, 0, 1)*(h > -.3)
                salt = np.exp(-((h-line-.05)/.06)**2)*(.5+.5*np.sin(P_[..., 0:1]*7.))
                streak = .80+.20*np.sin(P_[..., 0:1]*9.+np.sin(P_[..., 0:1]*3.7)*2)
                C = np.broadcast_to(np.asarray(C, float), P_.shape) if np.asarray(C).ndim < 2 else np.asarray(C, float)
                out.append((P, U, np.clip(C*(1-wet*(1-np.array([.40, .46, .38])*streak))*(1+.30*salt), 0, 1.2), N))
            m.parts[k] = out
    return m


def quayfront(seed=0, w=4.8, deep=2.8, half=1.3, spring=-.34, rise=1.0, low=-3.):
    """One bay of the quay before the vaults, x from 0 to w, its face at y = -deep: a solid mass of old stone down to the harbour floor with a low arch through it to the swimmers' door, its ring set in the
    wall, a worn coping over it, slime and moss up from the tide. Set end to end, the courses and the coping run on."""
    m = Mesh()
    R = chance(("quayfront", seed))
    at = lambda x: spring+rise*math.sqrt(max(0., 1-((x-w/2)/half)**2)) if abs(x-w/2) < half else low
    X = np.unique(np.r_[np.linspace(0, w/2-half, 4), w/2-half*np.cos(np.linspace(0, math.pi, 19)), np.linspace(w/2+half, w, 4)])
    top = QZ-.03
    moss = lambda P: np.clip(old._weather(P, .22)*(.50+.20*np.clip(np.asarray(P).reshape(-1, 3)[:, 2:3], 0, 1))*np.array([.80, .84, .66]), 0, 1)
    def panel(P, uv, look, n):
        P = np.array(P)
        q = mesh.normal(P) @ np.asarray(n, float) > 0
        m.quad(WHITE, *(P if q else P[::-1]), uv if q else uv[::-1], look(P) if q else look(P)[::-1])
    for x0, x1 in zip(X, X[1:]):
        inside = abs((x0+x1)/2-w/2) < half
        a, b = (at(x0), at(x1)) if inside else (low, low)
        a, b = (spring if inside and abs(abs(x0-w/2)-half) < 1e-6 else a), (spring if inside and abs(abs(x1-w/2)-half) < 1e-6 else b)
        K = np.linspace(0, 1, 4 if inside else 10)
        for k, l in zip(K, K[1:]):
            P = [(x0, -deep, a+(top-a)*k), (x1, -deep, b+(top-b)*k), (x1, -deep, b+(top-b)*l), (x0, -deep, a+(top-a)*l)]
            panel(P, [(p[0]/4+.31*seed, p[2]/4) for p in P], moss, (0, -1, 0))
        if inside:          # the vault's soffit
            s = (x0-w/2)*.9
            for y0, y1 in ((-deep, -deep*.55), (-deep*.55, 0)):
                P = [(x0, y0, a), (x1, y0, b), (x1, y1, b), (x0, y1, a)]
                panel(P, [(p[1]/4, (s+p[0]-x0)/4+.1) for p in P], lambda P: moss(P)*(.62+.34*(np.array(P)[:, 1:2]/-deep)), (w/2-x0/2-x1/2, 0, spring-.6-(a+b)/2))
    for s in (-1, 1):          # its walls under the spring
        x = w/2+s*half
        for z0, z1 in ((low, -1.2), (-1.2, spring)):
            P = [(x, -deep, z0), (x, 0, z0), (x, 0, z1), (x, -deep, z1)]
            panel(P, [(p[1]/4, p[2]/4) for p in P], lambda P: moss(P)*(.5+.4*(np.array(P)[:, 1:2]/-deep)), (-s, 0, 0))
        x = w/2+s*w/2          # and its ends
        for z0, z1 in ((low, -1.), (-1., 0), (0, top)):
            P = [(x, -deep, z0), (x, 0, z0), (x, 0, z1), (x, -deep, z1)]
            panel(P, [(p[1]/4+.2, p[2]/4) for p in P], moss, (s, 0, 0))
    mason.arch(m, (w/2, -deep, spring), half, rise, .30, .5, .085, 13, col=np.array([.78, .80, .64]), seed=seed)
    for s in (-1, 1):          # the stones its ring springs from, and quoins of other courses standing proud
        craft.member(m, V(w/2+s*(half+.17), -deep+.10, spring-.16), V(w/2+s*(half+.17), -deep+.10, spring+.02), .42, .40, old.STONE, "all", arris=.025, col=np.array([.60, .64, .50]), up=(0, 1, 0), seed=s+seed)
    for k in range(9):
        x = R.choice([R.uniform(.25, .75), R.uniform(w-.75, w-.25)]) if k % 3 else w/2+R.uniform(-.9, .9)
        z = R.choice([.56, .61, .66]) if k % 3 else .88
        l = R.uniform(.34, .56)
        craft.member(m, V(x-l/2, -deep+.07, z), V(x+l/2, -deep+.07, z), .22, .21, old.STONE, "all", arris=.03, col=np.array([.74, .76, .60])*R.uniform(.75, 1.1), seed=k+9*seed)
    x = 0.          # the coping, each stone its own length, its edge worn
    while x < w-.01:
        l = min(R.uniform(.78, 1.15), w-x)
        l = w-x if w-x-l < .5 else l
        craft.member(m, V(x+.008, -deep+.21, QZ-.05+R.uniform(-.008, .008)), V(x+l-.008, -deep+.21, QZ-.05+R.uniform(-.008, .008)), .62, .22, old.STONE, "all", arris=.035, col=np.array([1.2, 1.15, 1.04])*R.uniform(.88, 1.04), seed=int(x*31)+seed)
        x += l
    for i in range(6):          # the paving
        for j in range(3):
            P = [V(w*i/6, -deep+.5+(deep-.5)*j/3, QZ), V(w*(i+1)/6, -deep+.5+(deep-.5)*j/3, QZ), V(w*(i+1)/6, -deep+.5+(deep-.5)*(j+1)/3, QZ), V(w*i/6, -deep+.5+(deep-.5)*(j+1)/3, QZ)]
            m.quad(WHITE, *P, None, np.array([.98, .90, .78])*R.uniform(.80, .95))
    for x in (.42,):          # a mooring ring as broad as a shield, and the rust under it
        c = V(x, -deep-.07, .50)
        craft.rope(m, [c+V(.19*math.sin(a), -.03*math.cos(a), .19*math.cos(a)) for a in np.linspace(0, math.tau, 15)], .026, IRON, "bar", sides=6, tail=False, col=.7)
        craft.pin(m, c+V(0, .12, .19), c+V(0, -.06, .19), .04, IRON, "bar")
        craft.turned(m, c+V(0, .055, .19), (0, -1, 0), [(0, .10), (.03, .10), (.04, .07)], IRON, "plate", sides=10, col=.7)
    m.solid((w/2, -deep/2, (QZ+spring+rise)/2+.02), (w, deep, QZ-spring-rise-.04))
    for s in (-1, 1):
        q = w/2-half
        m.solid((w/2+s*(half+q/2), -deep/2, (QZ+low)/2), (q, deep, QZ-low))
    return m


STAIRAT = (X0+BAYW*NB-4.95, -2.80, 0)
STAIR = dict(w=1.75, run=.42, rise=.19, n=12, land=1.05)          # the broad stair: how wide, each tread, each riser, how many, the landing it starts from


def quaystair(low=-3.):
    """The broad stair down the quay's front and on into the water, towards +x from the edge of its landing at x = 0, its back against the quay's face at y = 0: every tread two or three old stones of their own
    lengths, hollowed where feet go and broken at the nose, slimed from the tide down, over a cheek of coursed stone."""
    m = Mesh()
    R = chance("broadstair")
    w, run, rise, n, land = (STAIR[k] for k in ("w", "run", "rise", "n", "land"))
    tone = lambda z: np.array([1.16, 1.08, .94]) if z > .55 else np.array([.92, .90, .74]) if z > .12 else np.array([.58, .64, .46]) if z > -.25 else np.array([.44, .54, .42])
    def tread(x0, x1, z, s):
        k = 2 if s % 3 else 3
        E = np.r_[0, np.sort([w*(j+R.uniform(-.16, .16))/k for j in range(1, k)]), w]
        for j, (a, b) in enumerate(zip(E, E[1:])):
            mid = math.sin(math.pi*(a+b)/2/w)
            size = (x1-x0+.07+R.uniform(0, .03), b-a-.012, .23)
            mason.rock(m, V((x0+x1)/2+.02+R.uniform(-.012, .012), -(a+b)/2, z-size[2]-.022*mid+.008), size, R.uniform(-.015, .015), (R.uniform(-.02, .02), R.uniform(.0, .05)), tone(z)*R.uniform(.80, 1.10), s*7+j, 3, 9., .05)
    for j, (a, b) in enumerate(((-land, -land*.48), (-land*.47, 0))):
        tread(a, b, QZ, 40+j)
    for i in range(n):
        tread(run*i, run*(i+1), QZ-rise*(i+1), i)
        m.solid((run*(i+.5), -w/2, (QZ-rise*(i+1)+low)/2), (run, w, QZ-rise*(i+1)-low))
    m.solid((-land/2, -w/2, (QZ+low)/2), (land, w, QZ-low))
    moss = lambda P: np.clip(old._weather(P, .22)*(.46+.26*np.clip(np.asarray(P).reshape(-1, 3)[:, 2:3], 0, 1))*np.array([.80, .84, .66]), 0, 1)
    for i in range(-2, n):          # the cheek it stands on, and its two ends
        x0, x1 = (run*i, run*(i+1)) if i >= 0 else (-land*(-i)/2, -land*(-i-1)/2)
        h = (QZ-rise*(i+1) if i >= 0 else QZ)-.16
        for y, s in ((-w+.02, -1), (-.01, 1)):
            for z0, z1 in zip(*(lambda e: (e, e[1:]))(np.linspace(low, h, 5))):
                P = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
                P = P if s < 0 else P[::-1]
                m.quad(WHITE, *P, [(p[0]/4+.1, p[2]/4) for p in P], moss(P))
    for x, h, s in ((-land, QZ-.16, -1), (run*n, QZ-rise*n-.16, 1)):
        for z0, z1 in zip(*(lambda e: (e, e[1:]))(np.linspace(low, h, 5))):
            P = np.array([(x, 0, z0), (x, -w+.02, z0), (x, -w+.02, z1), (x, 0, z1)])
            P = P if s < 0 else P[::-1]
            m.quad(WHITE, *P, [(p[1]/4+.1, p[2]/4) for p in P], moss(P))
    for z0, z1, s in ((-.02, .34, 3), (.36, .70, 5), (.72, 1.02, 7)):          # the cheek's upper courses, stone by stone
        end = (QZ-.16-z1)/rise*run-run
        if end > -land+.3:
            mason.facing(m, (-land, -w+.02), (end, -w+.02), z0, z1, (0, -1), .34, (.40, .78), col=np.array([.84, .86, .66]) if z0 > .3 else np.array([.56, .62, .44]), seed=s, deep=.05, n=(4, 3), proud=.03)
    return m


def tidequay(left=True, right=True, seed=0, half=1.3, spring=-.34, rise=1.0, w=4.8):
    """What grows at the foot of the quay's front where two of its bays meet (x = 0, the face at y = 0): on the wall from arch to arch, and up the feet of the two rings. left, right: which bays there are."""
    m = Mesh()
    grow = dict(crust=handworn.TIDE, leaf=REED)
    a = w/2-half-.10
    tideline.wall(m, (-a*left, -.006, 0), (1, 0), (0, -1), a*(left+right), .42, seed=seed, shells=.7, **grow)
    for s, on in ((-1, left), (1, right)):
        if on:
            ring = lambda q, z, s=s: V(s*(w/2-(half+.31-.31*q)*math.sqrt(max(0., 1-((z-spring)/(rise+.15))**2))), -.088, z)
            tideline._rest(m, ring if s > 0 else lambda q, z, r=ring: r(1-q, z), lambda q: V(0, -1, 0), .31, .34, False, None, REED, None, seed+5+s, .9, 1., .5, 1., 1., None, None, None, handworn.TIDE)
    return m


def tidesteps(w=1.9, run=.36, at=1.8, side=-1, cheek=True):
    """What grows on the last steps out of the water and, with cheek, on the wall under a stair that runs along x."""
    m = Mesh()
    grow = dict(crust=handworn.TIDE, leaf=REED)
    tideline.wall(m, (at+.028, -w/2, 0), (0, 1), (1, 0), w, .15, seed=4, shells=.4, **grow)
    if cheek:
        y = side*(w/2+.004)
        tideline.wall(m, (0, y, 0), (1, 0), (0, side), at-2*run, .36, seed=5, **grow)
        tideline.wall(m, (at-2*run, y, 0), (1, 0), (0, side), 2*run-.02, .15, seed=6, **grow)
    return m


def tidestair():
    """What grows on the broad stair: along its cheek at the water, and over the risers that stand in the tide."""
    m = Mesh()
    grow = dict(crust=handworn.TIDE, leaf=REED)
    w, run, rise = STAIR["w"], STAIR["run"], STAIR["rise"]
    k = int((QZ-.02)/rise)          # the last tread that is dry
    tideline.wall(m, (-STAIR["land"], -w-.035, 0), (1, 0), (0, -1), STAIR["land"]+run*(k-1), .34, seed=15, **grow)
    for i in (k-1, k):
        tideline.wall(m, (run*i+.075, -w, 0), (0, 1), (1, 0), w, max(.08, QZ-rise*i-.03), seed=16+i, shells=.5, **grow)
    return m


def tidelegs(meshes, spots, r=.34):
    """What grows on piles that stand in the water, each as thick as it was built."""
    m = Mesh()
    for i, (x, y) in enumerate(spots):
        tideline.pile(m, (x, y, 0), tideline.girth(meshes, (x, y)), .45, crust=handworn.TIDE, leaf=REED, seed=i+3)
    return m


def ropeposts(n=4, step=1.25, seed=0):
    """Short posts at a quay's edge along x with a slack rope from one to the next."""
    m = Mesh()
    R = chance(("ropeposts", seed))
    T = []
    for i in range(n):
        x = step*i+R.uniform(-.1, .1)
        h = R.uniform(.82, .96)
        handworn.hewn(m, (x, 0, -.02), (x+R.uniform(-.04, .04), R.uniform(-.03, .03), h), .060, WOOD, sides=7, seed=i+seed, steps=3, col=np.array([.62, .52, .42]))
        craft.bind(m, (x, 0, h-.16), Z, .062, 3, REED, .013, col=.8)
        T.append(V(x, -.05, h-.16))
    for a, b in zip(T, T[1:]):
        craft.rope(m, craft.sag(a, b, .16, 7), .016, REED, sides=5, tail=False, col=.8)
    m.solid((step*(n-1)/2, 0, .45), (step*(n-1)+.1, .12, .9))
    return m


def mouldings(w=4.8, arch=2.6):
    """What a mason who was paid by the day puts round an arch: a hood over the ring with a hollow under it, a roll inside it, imposts in three steps, a keystone cut to a face of leaves. Laid on old.bay, at its own x."""
    m = Mesh()
    spring = QZ+1.60
    half, rise = arch/2, 1.0
    buff = np.array([1.12, .97, .82])
    for k, (out, tall, proud, tone) in enumerate(((.30, .055, .10, .62), (.345, .085, .19, 1.), (-.005, .060, .155, 1.04))):
        mason.arch(m, (w/2, 0, spring), half+out, rise+out, tall, .22, proud, 15, col=buff*tone, seed=40+k, key=False, e=.010, joint=None)
    for s in (-1, 1):
        x = w/2+s*(half+.17)
        for z, b, q, h in ((.02, .52, .20, .07), (-.045, .46, .165, .055), (-.10, .40, .135, .05)):
            craft.member(m, V(x-b/2, -q/2+.06, spring+z), V(x+b/2, -q/2+.06, spring+z), q+.12, h, old.STONE, "all", arris=.012, col=buff*(1.-.10*(h < .06)))
    top = spring+rise
    mason.stone(m, (w/2, -.13, top-.06), (.26, .30, .46), 0, 0, old.STONE, buff, 77, .010)
    for s in (-1, 1):
        for a, z in ((.35, .30), (.75, .19), (1.15, .09)):
            craft.member(m, V(w/2, -.285, top+z-.05), V(w/2+s*.11*math.sin(a+.3), -.30, top+z+.07), .05, .03, old.STONE, "all", up=(0, -1, 0), arris=.008, taper=.4, col=buff*1.05)
    return m


def endwall(side=1):
    m = Mesh()
    f = mesh.Face(V(0, 0, -3), V(0, 6, -3), V(0, 0, 4.4), V(0, 6, 4.4)) if side > 0 else mesh.Face(V(0, 6, -3), V(0, 0, -3), V(0, 6, 4.4), V(0, 0, 4.4))
    for a, b in ((-3, -.05), (-.05, .45), (.45, 4.4)):
        y = (0, 6) if side > 0 else (6, 0)
        P = [V(0, y[0], a), V(0, y[1], a), V(0, y[1], b), V(0, y[0], b)]
        m.quad("SrBrick", *P, f.uv(np.array([0, 6, 6, 0]), np.array([a, a, b, b])+3, "SrBrick"), np.clip(old.green(np.array(P), 0.), 0, 1))
    m.box("SrBrick", (.05*side, 3., 4.4), (.24, 6., .62), col=.9, skip="b")
    for k in range(7):
        craft.member(m, V(.05*side, -.1+.886*k+.005, 5.08), V(.05*side, -.1+.886*(k+1)-.005, 5.08), .38, .13, old.STONE, "all", arris=.02, col=.84+.14*(k*7 % 3)/2, seed=k)
    for z in (4.28, 1.08):
        for k in range(6):
            craft.member(m, V(.06*side, k+.004, z), V(.06*side, k+.996, z), .30, .18, old.STONE, "all", arris=.016, col=.84+.14*(k*5 % 3)/2, seed=k)
    for k in range(4):          # its own pier at the corner that looks at the water
        mason.stone(m, (.12*side, .30, -.45+.34*k), (.60, (.74, .56)[k % 2], .34), 0, 0, old.STONE, lambda P: old._weather(P, .1), k+30, .02)
    w = mason.blob(3., 1.6, 1.4, .6, 3).union(mason.blob(4.6, 3.6, .9, .4, 4)).union(mason.blob(1.4, 3.2, .8, .5, 5))
    import shapely
    mason.laid(m, (0, 0) if side > 0 else (0, 6), (0, 6) if side > 0 else (0, 0), 0, 4.1, keep=lambda s, h: w.contains(shapely.Point(s, h)), bed=False, seed=4, col=lambda P: old._weather(P, .1))
    m.solid((-.15*side, 3, .7), (.3, 6, 7.4))
    m.solid((.05*side, 3, 4.75), (.3, 6, .7))
    old.buttress(m, 0, 0, -3., 3.45, ring=True, seed=side+4, plain=True)
    return m


def shut(kind=0):
    """A store that is not in use, seen under its arch. 0: an iron gate with the dark behind it; 1: a planked door in iron straps; 2: a door boarded over with whatever was at hand."""
    m = Mesh()
    if kind == 0:
        m.quad("SrDark", V(-.65, .05, 0), V(.65, .05, 0), V(.65, .05, 2.12), V(-.65, .05, 2.12), None, .10)
        for i in range(8):
            x = -.56+.16*i
            craft.rope(m, [V(x, -.02, .03), V(x, -.02, 2.10)], .016, IRON, "bar", sides=6, tail=False, col=.8)
        for z in (.12, .78, 1.42, 2.0):
            craft.member(m, (-.64, -.03, z), (.64, -.03, z), .022, .065, IRON, "strap", arris=.004, col=.8)
            for i in range(8):
                craft.pin(m, V(-.56+.16*i, .0, z), V(-.56+.16*i, -.045, z), .013, IRON, "bar", heads=(False, True))
        m.box(IRON.mat, (.50, -.05, 1.0), (.14, .06, .20), col=.55)
        m.solid((0, 0, 1.06), (1.3, .1, 2.12))
        return m
    m.add(leaf(ARCHON, 1.3, 2.12, "plank", 6+kind))
    m.solid((0, 0, 1.06), (1.3, .1, 2.12))
    if kind == 1:
        for z in (.34, 1.08, 1.80):
            craft.member(m, (-.63, -.062, z), (.40, -.062, z), .014, .085, IRON, "strap", arris=.004, col=.85)
            for i in range(5):
                craft.pin(m, V(-.56+.22*i, -.03, z), V(-.56+.22*i, -.071, z), .014, IRON, "bar", heads=(False, True))
        craft.rope(m, [V(.48+.075*math.sin(a), -.09, 1.02+.075*math.cos(a)) for a in np.linspace(0, 2*math.pi, 11)], .012, IRON, "bar", sides=5, tail=False, col=.8)
    else:
        for z, t in ((.5, .09), (1.16, -.07), (1.8, .04)):
            craft.member(m, (-.80, -.10, z), (.80, -.10, z+t), .035, .20, WOOD, "board2", up=(0, 0, 1), arris=.008, col=.82, seed=int(z*9))
            for s_ in (-1, 1):
                craft.pin(m, V(s_*.66, -.08, z+t/2+s_*t/2), V(s_*.66, -.122, z+t/2+s_*t/2), .013, IRON, "bar", heads=(False, True))
    return m


def under():
    """A door for swimmers: slats with the water through them, copper straps, a ring in the middle."""
    m = Mesh()
    for i in range(9):
        x = -1.2+.30*i
        h = 1.5+.93*math.sqrt(max(0, 1-(x/1.3)**2))
        craft.member(m, (x, 0, 0), (x, 0, h-.03), .19, .05, WOOD, works.BOARDS[i % 4], arris=.006, up=(0, 1, 0), col=np.array([.55, .66, .52]), seed=i)
    copper = base.COPPER_()
    # Rivet through both straps. The swimmer sees the back of this same leaf.
    for z in (.32, 1.34):
        for side in (-1, 1):
            craft.member(m, (-1.28, side*.039, z), (1.28, side*.039, z), .038, .126, copper, "strap", up=Z, arris=.006)
            for x in (-1.03, 1.03):
                craft.turned(m, (x, side*.085, z-.115), Z, [(0,.052),(.04,.055),(.05,.04),(.18,.04),(.19,.055),(.23,.052)], copper, "bar", sides=8)
        for x in np.arange(-4, 5)*.30:
            craft.pin(m, (x, -.063, z), (x, .063, z), .020, copper, "bar")
    for side in (-1, 1):
        craft.pin(m, (0, side*.02, 1.15), (0, side*.115, 1.15), .035, copper, "bar")
        craft.rope(m, [V(.13*math.cos(a), side*.10, 1.02+.13*math.sin(a)) for a in np.linspace(0, 2*math.pi, 15)], .022, copper, "bar", sides=6, tail=False)
    m.solid((0, 0, 1.2), (2.6, .12, 2.4))
    return m


def bollard():
    m = Mesh()
    craft.turned(m, (0, 0, -.1), Z, [(0, .20), (.12, .21), (.40, .15), (.52, .22), (.60, .20), (.66, .05)], old.STONE, "all", sides=10, col=.95)
    craft.rope(m, [V(.20*math.cos(a), .20*math.sin(a), .22+.02*a/6.28) for a in np.linspace(0, 12.5, 22)], .024, REED, sides=5)
    m.solid((0, 0, .3), (.36, .36, .6))
    return m


def hoist(drop=2.70):
    """A jib crane on the roof's edge: a post in a braced frame, a long jib that leans out along -y with a strut under it and two ties over it, an iron wheel at its nose, a windlass at its foot, and a pallet of goods in its sling."""
    m = Mesh()
    top, nose, foot = V(0, .35, 3.35), V(0, -4.5, 4.35), V(0, .1, .95)
    TAR = np.array([.50, .44, .40])          # she was built of a ship's tarred timbers
    for a, b in (((-1.2, .35), (1.2, .35)), ((0, -.35), (0, 2.3))):
        craft.member(m, (*a, .13), (*b, .13), .24, .24, WOOD, "beam0", arris=.02, col=TAR*.8)
    craft.member(m, (0, .35, .2), top, .32, .32, WOOD, "beam0", arris=.03, col=TAR*.92)
    for q in ((-1.05, .35), (1.05, .35), (0, 2.1)):
        craft.member(m, (*q, .22), (q[0]*.10, .35+(q[1]-.35)*.10, 2.1), .17, .17, WOOD, "beam1", arris=.015, col=TAR*.84)
    craft.member(m, foot, nose, .24, .30, WOOD, "beam1", arris=.025, col=TAR*.98)          # the jib
    k = foot*.42+nose*.58
    craft.member(m, V(0, .3, 2.75), k+Z*.08, .15, .17, WOOD, "beam0", arris=.012, col=TAR*.84)
    for s in (-1, 1):          # braces from the jib to the post's foot and to its head, one on each side
        craft.member(m, V(s*.17, .30, 1.25), V(s*.10, *(foot*.66+nose*.34)[1:]), .12, .15, WOOD, "beam1", arris=.012, col=TAR*.9)
        craft.member(m, V(s*.17, .30, 3.05), V(s*.10, *(foot*.36+nose*.64)[1:]), .11, .14, WOOD, "beam0", arris=.012, col=TAR*.85)
    for x in (-.13, .13):          # iron ties from the post's head
        craft.rope(m, [top+V(x, 0, -.08), nose+V(x*.9, .25, .12)], .022, IRON, "bar", sides=5, tail=False, col=(1., .72, .54))
    for t in (.12, .56, .93):
        craft.hoop(m, foot+(nose-foot)*t, nose-foot, .27, .33, .09, IRON, "strap", col=(1., .74, .56))
    craft.hoop(m, top-Z*.12, Z, .35, .35, .10, IRON, "strap", col=(1., .74, .56))
    c = nose+V(0, -.10, -.02)
    craft.turned(m, c-V(.06, 0, 0), (1, 0, 0), [(0, .25), (.02, .26), (.045, .20), (.075, .20), (.10, .26), (.12, .25)], IRON, "plate", sides=14, col=(1., .80, .64))
    craft.pin(m, c-V(.16, 0, 0), c+V(.16, 0, 0), .03, IRON, "bar")
    craft.turned(m, (-.55, .72, .95), (1, 0, 0), [(0, .10), (1.1, .10)], WOOD, "beam1", sides=10)
    for s_ in (-1, 1):          # the windlass's cranks
        craft.rope(m, [V(s_*.56, .72, .95), V(s_*.60, .98, 1.22), V(s_*.84, .98, 1.22)], .022, IRON, "bar", sides=5, tail=False)
    for i in range(8):
        craft.rope(m, [V(-.2+.055*i, .72+.13*math.sin(a), .95+.13*math.cos(a)) for a in np.linspace(0, 6.28, 9)], .026, REED, sides=4, tail=False)
    d = c+V(0, -.24, -drop)
    craft.rope(m, [V(.05, .62, 1.05), V(0, .30, 1.3), foot*.5+nose*.5+Z*.20, c+V(0, .10, .24), c+V(0, -.18, .16), c+V(0, -.24, 0), d], .026, REED, sides=5, tail=False)
    hoisting.block(m, d+Z*.30, .17, .10, (WOOD, "beam1"), (WOOD, "beam0"), (IRON, "bar"), axis=(1, 0, 0), bowl=.11)          # the block on the fall, with its hook
    hoisting.block(m, V(.02, .30, 2.72), .13, .08, (WOOD, "beam1"), (WOOD, "beam0"), (IRON, "bar"), axis=(1, 0, 0), hang=False)
    craft.rope(m, [d+V(.10, .02, .30), d+V(.11, .05, .9), c+V(.10, -.02, -.10)], .022, REED, sides=5, tail=False)          # the fall's second part, back up to the nose
    z = d[2]-1.25          # the pallet: three bearers, seven boards, a crate, a bale and a jar on it, four ropes to the hook
    for y in (-.5, 0, .5):
        craft.member(m, V(-.62, d[1]+y, z), V(.62, d[1]+y, z), .09, .10, WOOD, "beam1", col=.75)
    for i in range(7):
        x = -.54+.18*i
        craft.member(m, V(x, d[1]-.62, z+.07), V(x, d[1]+.62, z+.07), .165, .035, WOOD, works.BOARDS[i % 4], arris=.004, col=.80+.05*(i % 4), seed=i)
    m.add(wares.crate("roots", WOOD, GOODS, .62, .46, .42), (-.24, d[1]-.30, z+.09))
    m.add(hang.bale(.72, .46, .40, 9), (.02, d[1]+.28, z+.09))
    m.add(wares.jar(GOODS, "ware0", .46, .16, seed=4), (.38, d[1]-.34, z+.09))
    for x in (-.6, .6):
        for y in (-.56, .56):
            craft.rope(m, [V(x, d[1]+y, z-.02), V(x*.75, d[1]+y*.75, z+.62), d-Z*.17], .018, REED, sides=4, tail=False)
    for q, e in (((0, .35, 1.5), (.36, .36, 3.0)), ((0, .5, .9), (1.4, .6, .5))):
        m.solid(q, e)
    return m


def handcart(seed=0):
    """A porter's cart, set down on its legs: two spoked wheels shod with iron, a bed of boards between low rails, two shafts worn round. Its shafts to +x."""
    m = Mesh()
    R = chance(("handcart", seed))
    for s in (-1, 1):
        hoisting.wheel(m, (0, s*.46, .36), (0, 1, 0), .36, WOOD, "beam1", .07, .055, 8, .035, (.065, .17), 18, (IRON, "bar"), .2, np.array([.66, .56, .46]))
        hoisting.ring(m, (0, s*.46, .36), (0, 1, 0), .372, .012, .05, IRON, "strap", 18, .8)
        craft.member(m, V(-.72, s*.33, .47), V(.70, s*.33, .47), .07, .09, WOOD, "beam0", arris=.01, col=.72)
        craft.rope(m, [V(.66, s*.33, .47), V(1.05, s*.32, .50), V(1.42, s*.30, .55)], .030, WOOD, "beam0", sides=7, tail=False, col=.86)
        craft.member(m, V(.62, s*.33, 0), V(.60, s*.33, .46), .05, .05, WOOD, "beam1", arris=.006, col=.66)
        for z in (.66, .80):
            craft.member(m, V(-.70, s*.36, z), V(.60, s*.36, z), .025, .085, WOOD, works.BOARDS[int(z*10) % 4], up=(0, s, 0), arris=.004, col=R.uniform(.66, .92))
        for x in (-.64, -.02, .56):
            craft.member(m, V(x, s*.34, .50), V(x, s*.34, .86), .05, .04, WOOD, "beam0", arris=.004, col=.62)
    craft.turned(m, (0, -.52, .36), (0, 1, 0), [(0, .024), (1.04, .024)], IRON, "bar", 7, .6)
    for i in range(7):
        y = -.30+.10*i
        craft.member(m, V(-.74+R.uniform(0, .03), y, .535), V(.66-R.uniform(0, .03), y, .535), .094, .026, WOOD, works.BOARDS[i % 4], up=(0, 0, 1), arris=.004, col=R.uniform(.62, .95), seed=i)
    craft.member(m, V(1.36, -.33, .545), V(1.36, .33, .545), .04, .04, WOOD, "beam1", arris=.008, col=.9)
    m.solid((0, 0, .5), (1.4, .95, .8))
    return m


def lying(h=.86, r=.29, seed=5):
    """A cask on its side along x, chocked with two wedges."""
    b, m = wares.barrel("salt", WOOD, GOODS, IRON, h=h, r=r, seed=seed), Mesh()
    turn = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])          # its foot to +x
    for k, v in b.parts.items():
        m.parts[k] = [(np.asarray(P) @ turn.T+np.array([h/2, 0, r]), U, C, None if N is None else np.asarray(N) @ turn.T) for P, U, C, N in v]
    craft.turned(m, (h/2-.02, 0, r), (1, 0, 0), [(0, r*.80), (.004, r*.80), (.006, .003)], WOOD, "beam0", 14, .55)          # its head, let in
    for s in (-1, 1):
        craft.member(m, V(.02, s*r*.30, .03), V(.02, s*r*.74, .03), .09, .06, WOOD, "beam1", arris=.006, col=.6)
    m.solid((0, 0, r), (h, 2*r, 2*r))
    return m


def fluted(high=3., r=.32, broken=True, seed=0):
    """A white column that has stood in the marsh: sixteen flutes worn nearly smooth in places, its drums shifted on each other, their edges bitten out, its head gone on a slant; on two worn slabs."""
    m = Mesh()
    g = np.random.default_rng([141, seed])
    for k, (q, z, h) in enumerate(((3.1, -.35, .47), (2.65, .12, .16))):
        mason.rock(m, (0, 0, z), (r*q, r*q, h), g.uniform(-.06, .06), (0, 0), np.array([1., .94, .84])*(.72, .95)[k], seed*5+k, 4, 14., .05)
    n, z0 = max(1, round(high/.85)), .27
    A = np.linspace(0, math.tau, 33)
    for k in range(n):
        h = high/n
        off = g.uniform(-.018, .018, 2)
        twist, w, last = g.uniform(0, .12), r*(1-.10*k/n), k == n-1
        bites = [(g.uniform(0, math.tau), g.choice((0., 1.)), g.uniform(.25, .6), g.uniform(.10, .30), g.uniform(.03, .09)) for _ in range(4)]
        T = np.array([0., .04, .3, .62, .95, 1.])
        worn = .5+.5*np.sin(A*2+g.uniform(0, 6))*np.sin(A*3+g.uniform(0, 6))
        flute = (np.arange(33) % 2 == 1)*.030*(1-.75*np.clip(worn*1.6-.7, 0, 1))
        P, C = np.zeros((6, 33, 3)), np.zeros((6, 33, 3))
        for i, t in enumerate(T):
            bite = np.zeros(33)
            for a, e, wide, deep, b in bites:
                d = np.abs((A-a+math.pi) % math.tau-math.pi)
                bite = np.maximum(bite, b*np.clip(1-(d/wide)**2-(abs(t-e)/deep)**2, 0, 1)**.6)
            q = w*(1-.05*(i in (0, 5)))-flute-bite
            z = z0+h*(k+t)
            if last and broken:
                z = z-(t > .3)*(t-.3)/.7*h*(.34+.34*np.cos(A-1.1)+.10*np.sin(5*A))
            P[i] = np.stack([off[0]+q*np.cos(A+twist), off[1]+q*np.sin(A+twist), np.broadcast_to(z, A.shape)], -1)
            stain = 1-.30*np.clip(np.sin(7*A+seed+k)*np.sin(3*A+2*t), 0, 1)-.25*np.exp(-(z-z0)/.5)
            tone = np.array([1.1, 1.0, .86])*(1-.42*(flute > .012)-.15*(i in (0, 5)))[:, None]*np.broadcast_to(stain, A.shape)[:, None]
            C[i] = np.where((bite > .012)[:, None], tone*np.array([.72, .68, .60]), tone)*(.9+.1*g.random())
        s = A*w
        up = np.abs((T*h/.40+g.random()) % 2-1)[:, None]          # the one stretch of the sheet that is stone without a joint
        m.grid(WHITE, P, np.stack(np.broadcast_arrays(s[None]/4+g.random(), .010+.105*up), -1), C, True, flip=bool(np.cross(P[3, 1]-P[3, 0], P[4, 0]-P[3, 0]) @ V(1, 0, 0) < 0))
        c = P[-1].mean(0)+V(0, 0, .01)
        for i in range(32):
            m.tris(WHITE, [c, P[-1, i], P[-1, i+1]], [(.3+p[0]/4, .062+p[1]/8) for p in (c, P[-1, i], P[-1, i+1])], np.array([1., .93, .80])*(1.05 if last else .5))
    m.hull([V(x, y, z) for x in (-r, r) for y in (-r, r) for z in (-.3, z0+high*.9)])
    return m


def east(s, g):
    hx, hy, hz = HULLAT
    s.put("Hull", lambda: ship.hull(**HULL), (hx, hy, hz), HTURN, "half a ship, upside down", kind="building")
    s.put("HullFloor", lambda: frame.deck(10.4, 5.4, who=SOUL, seed=2), (*turned((1.2, 0), HTURN, (hx, hy)), hz-.02), HTURN, "the hull's floor")
    s.put("HullLegs", lambda: frame.piles([turned((x, y), HTURN, (hx, hy)) for x in (-3.4, -.6, 2.2, 5.0) for y in (-2.3, 2.3)], g, SOUL, 0., top=hz-.26, brace=False), (0, 0, 0), 0, "the hull's legs")
    dx = HULL["l"]*(HULL["cut"]-.5)
    p = turned((dx, 0), HTURN, (hx, hy))
    s.door("harbour/hull", "HullHouse", "LeafShip", lambda: leaf(SOUL, 1.12, 2.05, "plank", 8), (*p, hz+.01), HTURN-math.pi/2, "the door in the sawn end", out=1.3)
    s.put("HullStep", lambda: frame.deck(2.4, 2.4, who=SOUL, edges="n", seed=6), (*turned((dx-1.25, 0), HTURN, (hx, hy)), hz), HTURN, "the hull's step")
    s.put("HullStair", lambda: frame.stair(hz-.62, .9, 1.4, SOUL, ""), (*turned((dx-2.45-.9, 0), HTURN, (hx, hy)), .62), HTURN, "the hull's stair")
    s.put("SideWall", lambda: ship.hullside(4.8, 2.9, holes=[(1.5, 1.6, .24), (3.5, 1.6, .24)], seed=3), (21.6, 14.8, g(22, 15)), .1, "a ship's side for a wall")
    s.put("SideWall2", lambda: ship.hullside(4.8, 2.5, seed=4), (26.4, 15.3, g(27, 15.5)), .1, "a ship's side for a wall, east")
    s.put("HullRoof", lambda: ship.hullroof(), (26.4, 8.2, g(26.4, 8.2)), math.pi/2+.25, "the other half of the ship, a roof for the smith", kind="building")
    s.put("MastA", lambda: ship.mast(12., .22, .10, (8.2, 6.4), seed=1), (12.4, 1.6, g(12.4, 1.6)), .5, "a mast with its yard")
    s.put("MastB", lambda: ship.mast(9.5, .18, -.12, None, seed=2), (20.4, .6, g(20, .6)), .2, "a leaning mast")
    s.put("MastC", lambda: ship.mast(8.5, .17, .06, None, seed=3), (14.6, -5.0, g(14.6, -5)), 1.2, "a mast, south")
    a, b, c = (V(12.9, 2.8, 8.0), V(19.6, .4, 7.4), V(15.0, -4.7, 7.0))
    s.put("NetTent", lambda: galley.slung(a, b, 1.9, .75, 4), (0, 0, 0), 0, "nets hung from the masts")
    s.put("Slip", lambda: shore.rungs(8.6, 2.6, 2.14, 1, .58), (8.4, -9., -1.12), 0., "the slip of logs")
    x, y = 19.4, -9.
    s.put("Capstan", ship.capstan, (x, y, g(x, y)), 0, "the haul-wheel")
    # The raised stem of works.boat, just above the joint with the gunwales.
    bow = V(9.8+2.8+.016, y, -.02+.62*1.12+.087)
    drum = V(x-.115, y+.54, g(x, y)+.34+6*.062)
    def tow():
        m = Mesh()
        craft.bind(m, bow, V(.17, 0, 1), .054, 2, REED, .024, sides=9)
        craft.rope(m, craft.sag(bow+V(.058, .03, 0), drum, .10, 14), .032, REED, sides=7, tail=False)
        return m
    s.put("HaulRope", tow, (0, 0, 0), 0, "the hauling rope")
    s.put("SlipBoat", lambda: water.boat(5.6, 1.7, .62, WOOD, "lapped", oars=True, seed=6), (9.8, y, -.02), 0., "a boat on the slip")
    for key, make, px, py, dz, a, what in (          # the shore itself: what a haulers' beach is covered with
            ("RackEast", lambda: smoked(water.rack(3.2, 2.1, SOUL, seed=9)), 17.6, -1.6, 0, .5, "a fish rack on the shore"),
            ("RackEast", None, 14.0, -4.0, 0, 1.4, "a fish rack by the slip"),
            ("StallSail", lambda: handworn.awning(3.4, 2.6, 2.6, .35, 3, patches=9, bury=.3), 24.6, -2.6, 0, -.5, "the haulers' stall under a sail"),
            ("StallCounter", lambda: gear.counter(2.6, .75, SOUL, 8, "plank"), 24.5, -3.0, 0, -.5, "the haulers' counter"),
            ("Skiff3", lambda: overturned(4.4, 1.35, .5), 12.4, 6.0, .02, 1.2, "a skiff turned over to be tarred"),
            ("Skiff4", lambda: overturned(3.8, 1.2, .46, 5), 14.2, -12.6, .02, -.3, "a skiff turned over, south"),
            ("SideWall", None, 27.4, -8.6, 0, 1.9, "a ship's side for a wall, south"),
            ("SideWall2", None, 22.2, -11.6, 0, .15, "a ship's side for a wall, by the wheel"),
            ("LogPile", logs, 18.4, -12.2, 0, .2, "red gum logs waiting for a ship"),
            ("LogPile", None, 9.6, 12.6, 0, 1.3, "red gum logs by the hull"),
            ("ShelterEast", lambda: house.shelter(3.6, 3.0, 2.2, SOUL, "flare", 6, .8), 30.6, -6.0, 0, .3, "a roof over the pitch pot"),
            ("PitchFire", lambda: gear.hearth(1.2, 1.0, SOUL, seed=14), 30.6, -6.0, 0, .3, "the pitch fire"),
            ("LampSouth", lambda: gear.lamp(SOUL, "post"), 22.0, -6.2, 0, 2., "lamp by the wheel"),
            ("PlinthRow", lambda: fluted(1.0, .36, True, seed=11), 20.0, -2.2, 0, 0, "the stump of a white column")):
        s.put(key, make, (px, py, g(px, py)+dz), a, what)
    for i, (px, py, r) in enumerate(((22.6, -1.4, 0), (30.6, .4, 1), (31.5, 12.0, 2))):
        s.put(f"Embers{i}", lambda i=i: peat_bank(i) if i else shore.campfire(.9, 3), (px, py, g(px, py)-.05), r, f"a bank of peat on fire {i}")
        if i % 2 == 0: s.light(f"harbour/embers{i}", (px, py, g(px, py)+.8), (1., .36, .12), 6., 1.3, "the burning peat")
    for i, (px, py, k) in enumerate(((24.4, 2.6, 1), (27.4, -3.4, 2), (31.0, 5.4, 1), (20.6, -4.4, 0))):
        s.put(f"ColH{k}", lambda k=k: fluted((3.0, 2.2, 4.4)[k], .34, True, seed=k+5), (px, py, g(px, py)), i, f"a white column {i}")
    s.put("ColFallenH", lambda: old.column(3.4, .32, fallen=True, seed=8), (26.4, -.6, g(26, 0)-.1), 1.1, "a fallen column, east")
    for key, make, px, py, a, what in (
            ("TableShip", lambda: gear.table(1.6, .8, who=SOUL, kind="hatch"), 21.0, 5.2, .5, "a hatch cover for a table"),
            ("SeatPlank", lambda: gear.seat(1.7, .36, .44, SOUL, "plank"), 20.8, 4.1, .5, "a plank to sit on"),
            ("SeatPlank", None, 21.2, 6.3, .5, "a plank to sit on, north"),
            ("FireEast", lambda: gear.hearth(1.3, 1.1, SOUL, seed=12), 18.4, 3.4, 0, "the haulers' fire"),
            ("LampEastH", lambda: gear.lamp(SOUL, "post"), 13.4, 4.8, 0, "lamp by the hull")):
        s.put(key, make, (px, py, g(px, py)), a, what)


def smoked(m):
    """A rack whose fish have hung in the smoke: brown ones of three makes, and one in six still silver."""
    m.hung = [(a, p, y, (1, 2, 4, 1, 4, 2, 3)[i*5 % 7]) for i, (a, p, y, k) in enumerate(m.hung)]
    return m


def sledge(l=2.3, w=.95):
    """What nets and wood are dragged up the mud on: two runners hewn out of crooked boughs, five bearers bound across them, a worn floor, a stake at each corner, its rope thrown forward. Along x, its nose to -x."""
    m = Mesh()
    for s in (-1, 1):
        P = [V(x, s*w*.42, z) for x, z in ((-l*.62, .46), (-l*.52, .22), (-l*.36, .09), (0, .06), (l*.46, .07))]
        craft.rope(m, P, .062, WOOD, "beam0", sides=7, tail=False, col=np.array([.56, .48, .40]))
        for x in (-l*.30, l*.40):
            works.pole(m, (x, s*w*.44, .08), (x+.02, s*w*.50, .78), .030, WOOD, sides=6, col=.6)
    for k in range(5):
        x = -l*.36+k*l*.20
        handworn.hewn(m, (x, -w*.55, .17), (x+.02, w*.55, .17), .042, WOOD, sides=6, seed=k, steps=2, col=np.array([.62, .54, .44]))
        for s in (-1, 1):
            craft.bind(m, (x, s*w*.42, .125), V(1, 0, 0), .070, 3, REED, .011, col=.8)
    for k in range(5):
        y = -w*.40+k*w*.20
        craft.member(m, V(-l*.42+.03*(k*3 % 4), y, .232), V(l*.47-.04*(k*2 % 3), y, .232), w*.185, .032, WOOD, works.BOARDS[k % 4], arris=.006, col=np.array([.70, .62, .52])*(.8+.1*(k % 3)), seed=k)
    craft.rope(m, [V(-l*.60, -w*.42, .42), V(-l*.665, -.08, .06), V(-l*.65, .07, .03), V(-l*.56, .13, .035), V(-l*.49, -.11, .04), V(-l*.55, -.21, .03)], .020, REED, sides=5)
    craft.rope(m, [V(-l*.60, w*.42, .42), V(-l*.67, .08, .09), V(-l*.665, -.08, .06)], .020, REED, sides=5)
    m.solid((0, 0, .2), (l*.9, w, .4))
    return m


def overturned(l, b, d, seed=2):
    """A small boat keel up on two trestles."""
    m, q = Mesh(), water.boat(l, b, d, DARK, "lapped", oars=False, seed=seed)
    flip = np.array([1., -1., -1.])
    lo, hi = q.bounds()
    for k, v in q.merged().items():
        m.tris(k, np.asarray(v[0], float)*flip+(0, 0, hi[2]+.42), np.asarray(v[1]).reshape(-1, 2), v[2], np.asarray(v[3])*flip)
    for x in (-l*.28, l*.28):
        works.pole(m, (x, -b*.62, .36), (x, b*.62, .36), .06, WOOD, sides=6)
        for s_ in (-1, 1):
            works.pole(m, (x-.25, s_*b*.5, -.1), (x+.05, s_*b*.5, .42), .045, WOOD, sides=5)
            works.pole(m, (x+.25, s_*b*.5, -.1), (x-.05, s_*b*.5, .42), .045, WOOD, sides=5)
    m.solid((0, 0, .5), (l*.86, b*.86, .8))
    return m


def logs():
    """Seven whole red gum logs, bark on, stacked three courses high against two stakes."""
    m = Mesh()
    k = 0
    for row, n in enumerate((3, 2, 1)):
        for i in range(n):
            y, z = (i-(n-1)/2)*.62, .28+row*.53
            craft.turned(m, (-2.4+.13*(k % 3), y, z), (1, .01*(k % 3-1), 0), [(0, .27), (.4, .29), (4.2, .25), (4.6, .24)], WOOD, "beam0", sides=11, col=np.array([1., .74, .60])*(.72+.08*(k % 4)))
            k += 1
    for x in (-1.6, 1.5):
        for s_ in (-1, 1):
            works.pole(m, (x, s_*1.05, -.4), (x, s_*.98, 1.0), .06, DARK, seed=int(x*3), sides=6)
    m.hull([(x, y, z) for x in (-2.4, 2.3) for y, z in ((-.95, 0), (.95, 0), (-.25, 1.6), (.25, 1.6))])
    return m


def peat_bank(i):
    return burnt.embers(2.8+.4*i, 2.0, .75, i)


ROOMS = {}
HOUR = "dusk"
EXPOSURE = 1.1
VIEWS = dict(basin=((0, -26, 2.4), (2, 4, 3.4), 17), arcade=((-1.5, -9, 1.8), (-17, 1, 2.8), 20), quay=((-27.5, -3.4, 2.9), (-14, 0, 2.6), 18), roof=((-24.5, 1.4, 6.1), (-13, 3.4, 6.2), 18), hull=((8.2, 1.6, 2.1), (19, 8.6, 2.6), 20), yard=((23.6, -1.4, 2.8), (13, 6, 2.6), 18), slip=((7.4, -14.6, 1.9), (17, -5, 1.6), 20), smith=((22.4, 1.8, 2.7), (27.4, 11, 2.4), 20), air=((4, -44, 28), (-2, 2, 1), 22))
