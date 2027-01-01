"""What the Velothi made for their dead: low tombs, fronts cut in rock, ash pits, the split dome of a buried hall.

    low()              a small black house for one: a bed of stone, a stepped lid. open=True shows what is inside
    front(w)           a doorway with its hood and name, to set against a cliff, a bank or a hall's side
    ash_pit()          an eight-sided basin of ash, warm at the middle
    shell(r, h)        a stepped dome on the ground: whole, or split from its crown to the grass
    ribs(L, w, h)      a house of stone ribs; roof=True has its shell of slabs
"""
from vs_stock import *  # noqa: F401,F403
from vs_stock import WALL, TRIM, FLOOR, METAL, ASH, BRZ, CUT, Face, Mesh, Polygon, block, box, craft, curve, damp, egg, faced, math, mesh, np, parts, rand, row, sh, strip, sweep, tube, unit
import vs_tower as T

STONE = craft.Stock(TRIM, dict(a=CUT["plain"], names=CUT["names"], rib=CUT["rib"], end=CUT["plain"]), 2., "stone")


def low(L=2.5, w=1.25, h=1.35, open_=False, seed=0, sunk=.4, *, dressed=False, lantern=0):
    """Its name faces -y. dressed: carved courses at their native height.
    lantern: signed end along x, -1 or 1. Its light is at
    (lantern*(L/2+.18), -.34, h*.72-.28) before the burial tips.
    """
    m, R = Mesh(), rand(f"low{L}{h}{seed}")
    A = lambda a, b, z: [np.array((x*a/2, y*b/2, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lv = [(L+.34, w+.34, -sunk), (L+.34, w+.34, .16), (L+.18, w+.18, .24), (L, w, .24), (L-.12, w-.10, h*.72)]
    if not open_:
        lv += [(L+.16, w+.18, h*.72), (L+.16, w+.18, h*.72+.13), (L-.16, w-.14, h*.72+.20), (L-.16, w-.14, h*.72+.32), (L-.56, w-.50, h*.72+.40), (L-.56, w-.50, h)]
    for i, ((a0, b0, z0), (a1, b1, z1)) in enumerate(zip(lv, lv[1:])):
        P, Q = A(a0, b0, z0), A(a1, b1, z1)
        for k in range(4):
            j = (k+1) % 4
            d = np.linalg.norm(P[j]-P[k])
            u = R.random() if i == 3 else k*.3+i*.21
            tall = z1-z0 > .3 and i == 3
            if dressed and i == 0:
                m.quad(WALL, P[k], P[j], Q[j], Q[k], None, [.46, .46, .78, .78])
                continue
            if dressed and tall:
                # The short ends show two complete ships, one third of a
                # repeat each. A narrow register of names runs down the sides.
                end = k in (1, 3)
                band = "ship" if end else "names"
                length = np.linalg.norm(Q[k]-P[k])
                rise = min(.40 if end else .28, length)
                t = rise/length
                a = P[k]*(1-t)+Q[k]*t
                b = P[j]*(1-t)+Q[j]*t
                start = (seed % 3)/3 if end else u
                stop = start+max(1, round(d*1.5))/3 if end else start+d/2
                v0, v1 = row(band, .985), row(band, .015)
                m.quad(TRIM, P[k], P[j], b, a,
                       [(start, v0), (stop, v0), (stop, v1), (start, v1)], .98)
                if t < 1:
                    m.quad(WALL, a, b, Q[j], Q[k], None, .82)
                continue
            s = "names" if tall and k in (0, 2) else "ship" if tall else "plain"
            v0, v1 = (row(s, 1), row(s, 0)) if tall else (row("plain", .9), row("plain", max(.1, .9-np.linalg.norm(Q[k]-P[k])/.32)))
            m.quad(TRIM, P[k], P[j], Q[j], Q[k], [(u, v0), (u+d/2, v0), (u+d/2, v1), (u, v1)], [.5, .5, .85, .85] if i == 0 else .78 if z0 < .3 and i < 3 else 1.02 if abs(z1-z0) > .05 else 1.12)
    top = A(*lv[-1])
    if open_:
        I, B = A(L-.44, w-.42, h*.72), A(L-.50, w-.48, .30)
        for k in range(4):
            j = (k+1) % 4
            u = np.linalg.norm(top[j]-top[k])/2 if dressed else 1.
            v = .6 if dressed else .5
            m.quad(TRIM, top[k], top[j], I[j], I[k], [(0, row("plain", .1)), (u, row("plain", .1)), (u, row("plain", v)), (0, row("plain", v))], 1.1)
            m.quad(WALL, I[k], I[j], B[j], B[k], None, .5)
        g = [p+[0, 0, .12] for p in B]
        m.poly(ASH, g, None, .5)
        q = Mesh()                                          # its lid, slid off and broken in two
        for x, t in ((-.62, .05), (.68, -.09)):
            block(q, (x, w*.92, .06), (L*.46, w*.86, .17), R, yaw=t, tilt=.42)
        m.add(q)
        for x, y, a, b in ((0, -w/2+.1, L, .22), (0, w/2-.1, L, .22), (-L/2+.1, 0, .22, w), (L/2-.1, 0, .22, w)):
            m.solid((x, y, h*.36), (a, b, h*.72))
        m.solid((0, 0, .2), (L, w, .4))
    else:
        m.poly(TRIM, top, [(p[0]/2, row("plain", .5)+p[1]*.12) for p in top], 1.12)
        m.solid((0, 0, h*.42-sunk/2), (L+.16, w+.18, h*.84+sunk))
        craft.turned(m, (0, 0, h-.01), T.Z_, [(0, .13), (.05, .13), (.10, .07), (.19, .09), (.27, .02)], BRZ, "plate", 7)
    if lantern:
        from vs_made import _glass
        from vs_stock import LAMP
        # The robbers lifted the lid. The bronze end plate below it
        # still binds the lower courses even on the opened grave.
        u=lantern
        f=Face((u*(L/2-.01),-u*w/2,0),(u*(L/2-.01),u*w/2,0),
               (u*(L/2-.06),-u*w/2,h),(u*(L/2-.06),u*w/2,h))
        o=egg(w/2,.055,.48*w,h*.57,foot=.96)
        T.surround(m,f,o,.105,.151,"names",False)
        m.poly(METAL,f.at(o[:,0],o[:,1],.11),o*.34,.58)
        for t in (.18,.37):
            craft.member(m,f.at(.31*w,t*h,.128),f.at(.69*w,t*h,.128),
                         .036,.047,BRZ,"strap",arris=.004)
            for side in (.34,.66):
                craft.turned(m,f.at(side*w,t*h,.133),f.out,
                             [(0,.029),(.034,.025),(.044,.012)],BRZ,"plate",8)
        a=np.linspace(0,math.tau,19)
        tube(m,METAL,f.at(w/2+.106*np.cos(a),.37*h-.106+.106*np.sin(a),.193),.021,7,1.46)
        craft.turned(m,f.at(.5*w,.37*h,.141),f.out,
                     [(0,.062),(.031,.045),(.082,.038)],BRZ,"plate",10)
        for i in range(2):
            z=h*.72-.052+i*.078
            c=A(L+.07,w+.086,z)
            for a,b in zip(c,c[1:]+c[:1]):
                craft.member(m,a,b,.077,.075,BRZ,"strap",arris=.012)
            for k in range(9):
                craft.turned(m,(u*(L/2+.066),(k-4)*w*.118,z),f.out,
                             [(0,.027),(.022,.023)],BRZ,"plate",6)
        x, y, z = lantern*(L/2+.18), -.34, h*.72-.28
        craft.member(m, (x-lantern*.34, y, z+.29), (x+lantern*.045, y, z+.29),
                     .07, .055, BRZ, "bar", arris=.006)
        craft.member(m, (x-lantern*.29, y, z+.18), (x-lantern*.06, y, z+.29),
                     .035, .04, BRZ, "strap", arris=0.)
        lamp = Mesh()
        _glass(lamp, (x, y, z-.15), .13, .30)
        lamp.parts[LAMP] = [(p, uv, c*[1., .12, .15], n) for p, uv, c, n in lamp.parts[LAMP]]
        m.add(lamp)
    return m


def front(w=3.2, h=3.7, door=True, deep=.6, seed=0, mark="names"):
    """A tomb's face: its plane is y = 0, looks to -y. door: shut with a dark leaf's place; False: an open mouth to join a passage."""
    m, R = Mesh(), rand(f"front{w}{seed}")
    f = Face((-w/2, 0, 0), (w/2, 0, 0), (-w/2+.12, .10, h), (w/2-.12, .10, h))
    o = egg(w/2, 0, *T.DOOR)
    g = Polygon([(0, -.3), (w, -.3), (w, h*.86), (w*.80, h*.86), (w*.80, h), (w*.2, h), (w*.2, h*.86), (0, h*.86)])
    faced(m, f, WALL, g, [o, np.array([(w/2-.54, -.4), (w/2+.54, -.4), (w/2+.54, .01), (w/2-.54, .01)])], (.6,), tint=damp(0, 1.5), turn=R.random())
    parts.opening(m, f, o, deep, TRIM, back=None if door else False, backmat=METAL, rect=lambda uv: uv*.02+.3, col=.85, inner=.5)
    if door:
        m.parts[METAL][-1] = tuple(v*.12 if i == 2 else v for i, v in enumerate(m.parts[METAL][-1]))
        m.solid((0, deep+.1, 1.4), (1.7, .3, 2.8))
    T.surround(m, f, o, .30, .15, "web")
    craft.member(m, f.at(w*.12, 3.18, .10), f.at(w*.88, 3.18, .10), .30, .34, craft.Stock(TRIM, dict(a=CUT[mark], end=CUT["plain"]), 2., "stone"), "a", arris=.02, col=1.1)
    craft.member(m, f.at(-.02, h*.86+.05, .02), f.at(w+.02, h*.86+.05, .02), .62, .12, STONE, "a", arris=.02, col=1.1)
    if mark == "ship":
        outline = egg(w/2, 3.01, w*.65, .85, foot=.94)
        pos = f.at(outline[:,0],outline[:,1],.294)
        uv = np.stack([.5+(outline[:,0]/w-.5)/1.95, row(mark,1)+(row(mark)-row(mark,1))*(outline[:,1]-3.01)/.85],1)
        m.poly(TRIM,pos,uv,1.22)
        for i in range(len(pos)):
            a,b=pos[i-1],pos[i]
            m.quad(WALL,a,a+[0,.34,0],b+[0,.34,0],b,None,.83)
    T.shells(m, (-w*.29, .12), (w*.29, .12), h, high=.62, each=.95, thick=.3)
    for s in (0., w):
        P = curve([f.at(s, -.3, .5), f.at(s, .6, .30), f.at(s, 1.8, .12), f.at(s, h*.84, .06), f.at(s, h*1.03, .20), f.at(s, h*1.13, -.02)], 3)
        d = np.gradient(P, axis=0)
        O = unit(np.stack([0*d[:, 0], -d[:, 2], d[:, 1]], 1))
        q = np.linspace(0, 1, len(P))
        sweep(m, TRIM, P-O*.12, .40*(1.2-.75*q**3), .40*(1.2-.7*q**3), O, .8+.3*q)
    for s, (a, b) in enumerate(((-w/2-.05, -.62), (.62, w/2+.05))):
        m.solid(((a+b)/2, .3, h*.43), (b-a, .8, h*.86))
    m.solid((0, .3, (2.7+h)/2), (1.4, .7, h-2.7))
    for x in (-w/2, w/2):                                   # its two flanks, for a front that stands clear of the rock
        q = [(x, 0, -.3), (x, .9, -.3), (x, .9, h*.86), (x, .1, h*.86)]
        m.quad(WALL, *(q if x > 0 else q[::-1]), None, .75)
    T_ = [(-w/2, .1, h*.86), (w/2, .1, h*.86), (w/2, .9, h*.86), (-w/2, .9, h*.86)]
    m.quad(FLOOR, *T_, None, .8)
    return m


def ash_pit(r=1.35, h=.46, warm=True, n=8, seed=0):
    m, R = Mesh(), rand(f"pit{r}")
    A = np.arange(n+1)*math.tau/n+math.pi/n
    ring = lambda q, z: np.array([(q*math.cos(a), q*math.sin(a), z) for a in A])
    lv = [(r+.12, -.05), (r+.12, .10), (r, .16), (r-.03, h-.10), (r+.09, h-.06), (r+.09, h), (r-.24, h), (r-.30, h-.22)]
    for i, ((a, z0), (b, z1)) in enumerate(zip(lv, lv[1:])):
        P = np.stack([ring(a, z0), ring(b, z1)])
        s = "names" if i == 2 else "plain"
        v = (row(s, 1), row(s)) if i == 2 else (row(s, .7), row(s, .4))
        m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*r/2)[None], np.array(v)[:, None]), -1), (.8, .9, 1.05, .8, 1.05, 1.15, .7)[i], False)
        T.assert_out(m, TRIM, (0, 0, 1)) if i in (1, 5) else None
    G = np.stack([ring(q, z) for q, z in ((r-.28, h-.20), (r*.62, h-.13), (r*.30, h-.03), (.01, h+.02))])
    c = np.array([(.50, .49, .48), (.62, .60, .58), (.40, .36, .34), (.20, .16, .15)])
    m.grid(ASH, G, G[..., :2]/2.5, c[:, None]*np.ones((4, n+1, 3)), True)
    T.assert_out(m, ASH, (0, 0, 1))
    m.hull([p for q, z in ((r+.1, 0.), (r+.05, h)) for p in ring(q, z)[:-1]])
    return m


def shell(r=6., h=5.4, crack=None, steps=6, n=30, base=1.2, seed=0, thick=.5):
    """A stepped dome on a low drum. crack: the direction, in radians, that it is split along: it opens at the crown and runs down to the grass."""
    m, R = Mesh(), rand(f"shell{r}")
    half = lambda t: 0. if crack is None else .055+.17*t**1.4     # how wide the split is, in radians, by height
    lv = [(r+.35, -.8), (r+.35, base-.25), (r+.10, base-.12), (r, base)]
    for i in range(1, steps+1):
        t = i/steps*math.pi/2*.93
        z = base+(h-base)*math.sin(t)
        q = r*math.cos(t)
        lv += [(lv[-1][0]-.05, z), (max(q, .4), z+.06)]
    for i, ((a, z0), (b, z1)) in enumerate(zip(lv, lv[1:])):
        t = np.clip((z0-base*.3)/h, 0, 1)
        g = half(t)
        rough = [R.uniform(-.035, .035) for _ in range(2)] if crack is not None else (0, 0)
        c0 = 0. if crack is None else crack
        A = np.linspace(c0+g+rough[0], c0+math.tau-g+rough[1], n+1)
        P = np.array([[(q*math.cos(t_), q*math.sin(t_), z) for t_ in A] for q, z in ((a, z0), (b, z1))])
        flat = abs(z1-z0) < .2 and i > 0
        bare = flat and crack is not None and abs(a-b) > .53
        if bare:
            # On the wide treads the carved edge has fallen away.
            # Keep the paving at metre scale even at the narrowing crown.
            pool=.5+.5*np.sin(A*7+i)*np.cos(A*3-i)
            tint=np.array([.72,.88,.61])*(1.-pool[None,:,None]*.34)
            m.grid(FLOOR,P,P[...,:2]/4,tint*np.array([1.,.64])[:,None,None],True)
        elif flat:
            m.grid(TRIM, P, np.stack(np.broadcast_arrays((A*a/2)[None], np.array([row("scallop", .98), row("scallop", .02)] if i > 2 else [row("plain", .2), row("plain", .8)])[:, None]), -1), 1.05, True)
        else:
            m.grid(WALL, P, np.stack(np.broadcast_arrays((A*a/4)[None]+z0*.3, np.array([z0, z1])[:, None]/4+z0*.2), -1), np.array([.58 if i == 0 else .8, 1.05])[:, None, None]*np.ones((2, n+1, 3)), True)
        T.assert_out(m, FLOOR if bare else TRIM if flat else WALL, P[:, n//2].mean(0)*[1, 1, .6])
        if crack is not None:                               # the wall's thickness in the split
            for s, k in ((0, 0), (1, n)):
                p, q = P[0, k], P[1, k]
                e = lambda v: v*[1-thick/max(np.hypot(*v[:2]), thick*1.1)]*3 if False else np.array([v[0]*(1-thick/max(np.hypot(*v[:2]), .7)), v[1]*(1-thick/max(np.hypot(*v[:2]), .7)), v[2]-.15])
                Q = [p, q, e(q), e(p)]
                m.quad(WALL, *Q, None, .55)
                m.quad(WALL, *Q[::-1], None, .55)
    if crack is not None:                                   # the dark inside, so that nobody looks through it at grass
        A = np.linspace(crack-.5, crack+.5, 5)
        P = np.array([[(q*math.cos(t_), q*math.sin(t_), z) for t_ in A] for q, z in ((r-.9, -.5), (r-.9, base), (r*.62, base+(h-base)*.7), (.2, h-.5))])
        m.grid(ASH, P, P[..., [0, 2]]/2.5, .035, True)
        T.assert_out(m, ASH, (math.cos(crack), math.sin(crack), .3))
    else:
        craft.turned(m, (0, 0, lv[-1][1]-.05), T.Z_, [(0, .46), (.14, .48), (.24, .26), (.42, .20), (.66, .34), (.86, .30), (1.05, .14), (1.7, .06), (2.4, .015)], BRZ, "plate", 9)
    for k in range(8):
        a = k*math.tau/8
        if crack is not None and abs((a-crack+math.pi) % math.tau-math.pi) < .2:
            continue
        # Trace the projecting edge of every course. The tail beds in
        # the last step instead of slicing up out of the next riser.
        L = [(r+.66,-.7),(r+.52,base-.25),(r+.32,base)]
        L += [(rad+.14,z) for rad,z in lv[4::2]]
        L += [(lv[-1][0]+.12,lv[-1][1]-.09)]
        P = curve([(q*math.cos(a), q*math.sin(a), z) for q,z in L], 3)
        d = np.gradient(P, axis=0)
        o = np.array([math.cos(a), math.sin(a), 0.])
        O = unit(np.array([o*v[2]-T.Z_*(v@o) for v in d]))
        q = np.linspace(0, 1, len(P))
        depth = .60-.29*q**2
        sweep(m, TRIM, P-O*(depth-.105)[:,None], .62*(1.25-.9*q**1.5), depth, O, .72+.35*q)
    m.hull([(q*math.cos(a), q*math.sin(a), z) for a in np.arange(10)*math.tau/10 for q, z in ((r+.35, -.8), (r+.3, base), (r*.72, base+(h-base)*.68), (r*.2, h))])
    return m


def ribs(L=9., w=6., h=5.2, n=5, roof=None, seed=0, down=()):
    """A house of stone ribs, pair by pair along y; roof: the share of its shell that is still on it, from the far end. down: numbers of ribs that have fallen, one side."""
    m, R = Mesh(), rand(f"ribs{L}{seed}")
    Y = np.linspace(0, L, n)
    prof = lambda s: [(s*(w/2+.45), -.5), (s*(w/2+.25), .4), (s*(w/2+.12), 1.6), (s*w*.46, h*.52), (s*w*.33, h*.80), (s*w*.12, h*.97), (-s*w*.05, h*1.06)]
    for i, y in enumerate(Y):
        for s in (-1, 1):
            k = (i, s)
            Q = prof(s)
            if k in down:
                Q = Q[:3]+[(s*w*.485, h*.42)]
            P = curve([(x, y, z) for x, z in Q], 4)
            d = np.gradient(P, axis=0)
            O = unit(np.stack([s*d[:, 2], 0*d[:, 0], -s*d[:, 0]], 1))
            q = np.linspace(0, 1, len(P))
            rib=sweep(m, TRIM, P-O*.2, .60*(1.2-.65*q), .62*(1.15-.6*q), O, .75+.3*q, fracture=.43 if k in down else 0.)
            # Both faces of the bare arches are exposed. Close the
            # underside along the two original spring lines.
            arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
            uv=np.stack(np.broadcast_arrays(arc[:,None]/2,[row("plain",.06),row("plain",.94)]),2)
            m.grid(TRIM,rib[:,[5,0]],uv,.74)
            for a, b in ((0, len(P)//3), (len(P)//3, 2*len(P)//3), (2*len(P)//3, len(P)-1)):
                m.hull([P[t]+[0, e, 0]+O[t]*g for t in (a, b) for e in (-.25, .25) for g in (-.25, .3)])
    for s in (-1, 1):                                       # the sill they stand on, and what is left of the walls between
        f = Face((s*(w/2+.1), 0 if s > 0 else L, 0), (s*(w/2+.1), L if s > 0 else 0, 0), (s*(w/2+.05), 0 if s > 0 else L, 3), (s*(w/2+.05), L if s > 0 else 0, 3))
        T.broken(m, f, T.ragged(L, 1.9, .3, seed*3+s+5), .5, tint=damp(0, 1.4))
    if roof:
        y0, y1 = L*(1-roof)-.2, L+.25
        count = max(1, round((y1-y0)/1.15))
        for s in (-1, 1):
            # The ribs cross at the crown. The beds instead meet on the
            # centreline, with a common joint for both neighbouring courses.
            C = curve([(x, 0, z) for x, z in prof(s)[2:-1]]+[(0, 0, h*1.06)], 3)
            C = C[np.linspace(0, len(C)-1, 7).round().astype(int)]
            d = np.gradient(C, axis=0)
            N = unit(np.stack([s*d[:, 2], 0*d[:, 0], -s*d[:, 0]], 1))
            N[-1] = (0, 0, 1)
            bed = C+.08*N
            for j, (a, b) in enumerate(zip(bed, bed[1:])):
                # A continuous soffit under the lapped stones leaves no
                # daylight in the narrow joints, even at the springing.
                Q = [a+[0,y0,0], a+[0,y1,0], b+[0,y1,0], b+[0,y0,0]]
                m.quad(FLOOR, *Q, None, .65)
                T.assert_out(m, FLOOR, -N[j])
                m.quad(FLOOR, *Q, None, .46)
                T.assert_out(m, FLOOR, N[j])
                E = np.linspace(y0, y1, count+1)
                if j % 2:
                    E = np.r_[y0, (E[:-1]+E[1:])/2, y1]
                for u, v in zip(E, E[1:]):
                    u, v = u+.006, v-.006  # hairline joint above the continuous bed
                    # Set the toe down over the course below and vary the
                    # amount of worn stone left on its exposed edge.
                    toe = a+N[j]*R.uniform(.18,.24)-unit(b-a)*R.uniform(.07,.13)
                    head = b+N[j+1]*.09
                    P = [toe+[0,u,0], toe+[0,v,0], head+[0,v,0], head+[0,u,0]]
                    A, B = a+[0,u,0], a+[0,v,0]
                    c = R.uniform(.70,1.08)
                    x = R.randrange(8)/8
                    dx = (.125 if v-u < .76 else .25)
                    if R.random() < .5:
                        x, dx = x+dx, -dx
                    low, high = row("scallop", R.uniform(.87,.99)), row("scallop", .025)
                    m.quad(TRIM, *P, [(x,low),(x+dx,low),(x+dx,high),(x,high)],
                           [c, c*R.uniform(.8,1.1), c*.84, c*.84])
                    T.assert_out(m, TRIM, N[j])
                    m.quad(FLOOR, P[0], P[1], B, A, None, c*.81)
                    T.assert_out(m, FLOOR, a-b)
                    for i, sign in ((0,-1),(1,1)):
                        m.quad(FLOOR, P[i], P[3-i], b+[0,(u,v)[i],0], (A,B)[i], None, c*.63)
                        T.assert_out(m, FLOOR, (0,sign,0))
    return m


def niche(w=3.25, h=4., ledge=.82, depth=1.12):
    """An outdoor recess cut into a bank, with a stone for fresh offerings."""
    m = Mesh()
    f = Face((-w/2,0,0),(w/2,0,0),(-w/2,.06,h),(w/2,.06,h))
    o = egg(w/2,ledge,w-.8,h-ledge-.43)
    faced(m,f,WALL,holes=[o],cuts=(.45,1.2),tint=damp(0,1.5))
    parts.opening(m,f,o,depth,WALL,back=False,col=.8,inner=.62)
    m.poly(WALL,f.at(o[:,0],o[:,1],-depth),None,.62)
    T.surround(m,f,o,.27,.14,"plain",notch=True)
    for side in (-1,1):
        m.solid((side*(w/2-.2),.45,h/2),(.4,1.,h))
        X=side*w/2
        q=[(X,0,0),(X,depth+.3,0),(X,depth+.3,h),(X,.06,h)]
        m.quad(WALL,*(q if side>0 else q[::-1]),None,.78)
    m.solid((0,depth+.24,h/2),(w,.25,h))
    m.solid((0,.25,ledge/2),(w,1.55,ledge))
    craft.member(m,(-w/2,-.12,ledge-.1),(w/2,-.12,ledge-.1),1.02,.2,STONE,"rib",arris=.02)
    block(m,(0,.66,0),(w,1.12,ledge),rand("back"),mat=FLOOR)
    block(m,(0,.65,h-.04),(w+.25,1.55,.23),rand("niche"),mat=FLOOR)
    return m


def leaning(angle=.22, **kwargs):
    """A collapsed burial. Carry the collision into the fall about local X."""
    src=low(**kwargs)
    c,s=math.cos(angle),math.sin(angle)
    Q=np.array([[1,0,0],[0,c,-s],[0,s,c]])
    m=Mesh()
    for k,(p,uv,col,n) in src.merged().items():
        m.tris(k,p@Q.T,uv,col,n@Q.T)
    for x,y,z,w,d,h,a in src.boxes:
        ca,sa=math.cos(a),math.sin(a)
        axes=np.array([[ca,sa,0],[-sa,ca,0],[0,0,1.]])
        m.hull([(np.array([i,j,k])@axes+[x,y,z])@Q.T for i in (-w/2,w/2)
                for j in (-d/2,d/2) for k in (-h/2,h/2)])
    for hull in src.hulls:
        m.hull(np.asarray(hull)@Q.T)
    return m
