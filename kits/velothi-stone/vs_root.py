"""Plain mangrove roots at two joints left for root-and-sap.
Coordinates in metres. The host supplies the collision at each hole.
"""
import numpy as np

from vs_stock import DARK, Mesh, curve
from lite import cliff, grown
from sheets.cliff import COVER, ROWS


def _limb(m, rng, nodes, sides=7, steps=3, *, exposed=False):
    """Nodes include the radius at a throat or a swollen fork. Ends are buried."""
    spline = curve(nodes, steps)
    path, radii = spline[:, :3], np.maximum(.0025, spline[:, 3])
    phase = rng.uniform(0, 6.28)
    # The shared sweep carries a frame round each bend. Map its folded bark
    # strip to a single beam on the dark timber sheet, grain along the root.
    b = Mesh()
    cliff.tube(b, path, radii, sides=sides, slide=rng.uniform(0, 2))
    p, uv, _, normals = b.parts['cover'][0]
    a, h = ROWS['bark']
    t = (1-uv[..., 1]-a)/(h-a)
    length = uv[..., 0]*COVER
    # Narrow roots follow the same handful of fibres down to the tip.
    # A gradual twist obscures the transition at a swollen branch.
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    thick = np.interp(length-length.min(), s, radii)
    width = np.clip(thick*8.,.15,1.)
    uv[..., 0] = (length+.053*width*np.sin(t*4.1+phase+length*3))/DARK.metres
    across = .5+(t-.5)*width+.046*np.sin(phase+length*2.6)
    uv[..., 1] = DARK.v(rng.choice(['beam0', 'beam1']), across)
    # Raised sinews wind slowly round the bark. Give the hollows a cool,
    # dark stain and catch more light along the shoulders and exposed ridges.
    x, y, z = np.moveaxis(normals, -1, 0)
    ridge = np.sin(6*x+3*y-4*z+length*1.6+phase)
    scale = (1+.095*ridge+.06*np.sin(length*7+phase))
    p += normals*((scale-1)*thick)[..., None]
    tone = .83+.18*z+.13*ridge+.041*np.cos(6*length+phase)
    tint = tone[..., None]*[.86, .98, .8]
    if exposed:
        # Dry, worn crests on the open drum. Keep colour in the furrows.
        wear = .5+.5*ridge
        tint *= (1.13+.47*wear[..., None])*[1., 1.08, 1.21]
    m.tris(DARK.mat, p, uv, tint, normals)


def crown(r=7., h=6., crack=0., seed=1):
    """Over the split of vs_tomb.shell(r, h, crack). Turn both by the same yaw."""
    rng = np.random.default_rng(seed)
    m = Mesh()
    # The main root hooks over the top lip and divides twice. The thin toes
    # enter different joints along the split, clear of the neighbouring door.
    def root(nodes, sides=7, steps=3):
        A = np.array(nodes)*[r/7, r/7, h/6, min(r/7, h/6)]
        # The finer toes taper continuously from their attachment.
        if A[0, 3] >= A[:, 3].max():
            grown.root(m, curve(A[:, :3], steps), A[0, 3], A[-1, 3], DARK,
                       row="beam0", moss=.35, sides=sides, seed=rng.integers(10000))
            return
        _limb(m, rng, A, sides, steps, exposed=True)

    root([(.72,.86,5.12,.07), (1.,.58,5.55,.25), (1.58,.28,6.09,.24),
          (2.5,-.18,5.98,.21), (3.48,.09,5.47,.29), (4.52,.42,5.12,.22),
          (5.37,.08,4.74,.27), (5.94,-.62,4.37,.17), (6.43,-.84,3.79,.18),
          (6.55,-.57,3.15,.12), (6.83,-.68,2.19,.086), (7.24,-.87,1.3,.07),
          (7.32,-1.17,.79,.037), (6.94,-1.41,.66,.008)], 10, 4)
    root([(3.48,.09,5.47,.13), (3.8,-.28,5.63,.12), (4.32,-.45,5.12,.07),
          (4.8,-.12,4.83,.08), (5.37,.08,4.74,.095)])
    root([(5.37,.08,4.74,.15), (5.95,.36,4.27,.15), (6.48,.87,3.76,.11),
          (6.79,.73,3.22,.092), (6.93,.86,2.52,.047), (6.55,1.15,2.09,.006)])
    root([(5.94,-.62,4.37,.11), (6.04,-1.17,4.4,.092), (6.24,-1.62,3.85,.074),
          (6.66,-1.34,3.46,.042), (6.52,-1.17,2.82,.009)])
    # The smaller forks turn away from the slot into alternating beds.
    for x,y,z,reach,step,drop in ((2.5,-.18,5.98,.32,-.54,.69),
                                  (4.52,.42,5.12,.71,.77,.49),
                                  (5.95,.36,4.27,.5,.81,.67),
                                  (6.55,-.57,3.15,.51,-.96,.89),
                                  (6.83,-.68,2.19,.27,-.65,.44)):
        v=step*rng.uniform(.84,1.08)
        root([(x,y,z,.063),(x+reach*.62,y+v*.18,z-drop*.28,.054),
              (x+reach,y+v*.56,z-drop*.44,.037),(x+reach-.05,y+v,z-drop,.018),
              (x+reach-.54,y+v*1.21,z-drop-.19,.004)],6,3)
    # The loose moss takes the wet sides of the ledges adjoining the roots.
    from vs_green import fringe
    for i,(x,y,z) in enumerate(((5.94,-1.39,3.81),(6.65,1.02,2.55),(6.94,-.87,1.15))):
        m.add(fringe(.58,.66,seed+i), (x*r/7,y*r/7,z*h/6),np.pi/2,scale=min(r/7,h/6))
    return Mesh().add(m, yaw=crack)


def breach(seed=1):
    """Through the b side of a hall, from the cavity into +x. Centre y=0."""
    m, rng = Mesh(), np.random.default_rng(seed)
    # Enter under the crown of the opening. The knuckles swell upstream
    # of each fork, where both limbs still follow the parent's tangent.
    _limb(m, rng, [(-2.6, -.14, 1.34, .245), (-1.15, -.09, 1.2, .21),
                   (-.52, .12, 1.16, .255), (-.05, .21, 1.23, .245),
                   (.38, .14, 1.12, .19), (.68, .04, .84, .255),
                   (.94, -.31, .61, .17), (1.33, -.56, .49, .122),
                   (1.76, -.63, .37, .077), (2.07, -.54, .19, .046),
                   (2.32, -.61, .055, .022), (2.43, -.71, -.34, .012)], 12, 5)
    _limb(m, rng, [(.38, .14, 1.12, .116), (.66, .15, .87, .19),
                   (.88, .28, .67, .134), (1.19, .64, .49, .115),
                   (1.52, .75, .32, .082), (1.86, .68, .17, .045),
                   (2.16, .83, .055, .023), (2.33, .88, -.39, .012)], 10, 5)
    _limb(m, rng, [(-.52, .12, 1.16, .115), (-.07, .33, 1.19, .15),
                   (.29, .59, 1.04, .113), (.43, .78, .69, .094),
                   (.68, .9, .44, .065), (.8, 1.04, .21, .034),
                   (.78, 1.09, -.07, .018), (.94, 1.1, -.41, .012)], 8, 4)
    _limb(m, rng, [(-1.15, -.09, 1.2, .10), (-.54, -.17, 1.09, .13),
                   (-.13, -.39, .98, .106), (.21, -.66, .71, .098),
                   (.35, -.7, .44, .065), (.65, -.86, .21, .028),
                   (.87, -.91, -.31, .012)], 8, 4)
    # Slender runners continue over the crest before entering the drift.
    for nodes in [
        [(.68, .04, .84, .095), (.93, -.09, .63, .105), (1.32, -.08, .45, .062),
         (1.69, .07, .33, .038), (2., .03, .12, .018), (2.18, .11, -.37, .012)],
        [(.94, -.31, .61, .074), (1.32, -.62, .5, .081), (1.53, -.88, .44, .044),
         (1.74, -1.06, .19, .022), (1.99, -1.04, -.38, .012)],
        [(1.19, .64, .49, .071), (1.48, .81, .35, .065), (1.56, 1., .21, .035),
         (1.83, 1.18, .085, .019), (2.09, 1.21, -.39, .012)],
        [(.38, .14, 1.12, .084), (.49, -.05, .91, .078), (.54, -.24, .57, .06),
         (.74, -.36, .31, .029), (.8, -.3, -.34, .012)],
    ]:
        _limb(m, rng, nodes, 6, 3)
    # An old branch scar: oblique flared collar, two broken growth rings,
    # recessed dark knot. The skirt closes inside the swelling at the fork.
    def knot(at, face, r):
        n = np.array(face)/np.linalg.norm(face)
        u = np.cross([0., 0., 1.], n)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        a = np.linspace(0., 2*np.pi, 13)
        phase = rng.uniform(0, 6.28)
        irregular = 1+.08*np.sin(3*a+phase)+.065*np.sin(5*a)
        radial = irregular[:, None]*(.51*np.cos(a[:, None])*u+.81*np.sin(a[:, None])*v)
        profile = [(1., .43, .68), (.81, .91, .88), (.66, 1.14, 1.12),
                   (.57, 1.06, .55), (.43, 1.2, .93), (.29, 1.22, 1.14),
                   (.18, 1.12, .52), (.07, .86, .38)]
        q = np.array([at+r*(radial*k+n*(d+.06*np.sin(2*a[:, None]+k*3)))
                      for k, d, _ in profile])
        along = a*.65*r/DARK.metres
        across = DARK.v('beam0', np.linspace(.08, .92, len(profile)))
        uv = np.stack(np.broadcast_arrays(along, across[:, None]), axis=-1)
        c = np.array([k for _, _, k in profile])[:, None]*np.ones_like(q[..., 0])
        m.grid(DARK.mat, q[:3], uv[:3], c[:3], True)
        m.grid(DARK.mat, q[2:6], uv[2:6], c[2:6], True)
        m.grid(DARK.mat, q[5:], uv[5:], c[5:], True)
    knot([.68, .04, .84], [.82, .29, .63], .275)
    knot([1.19, .64, .49], [.86, -.38, .63], .148)
    knot([-.05, .21, 1.23], [.4, .97, .2], .244)
    # Exposed toes lace across the glassy mud along the sloping front.
    for i,(x,y,z) in enumerate([(1.33,-.56,.49),(1.19,.64,.49),(.68,.04,.84),
                                (.43,.78,.69),(.21,-.66,.71),(1.76,-.63,.37)]):
        side = -1 if y<0 else 1
        for j in range(2):
            r = .056 if j else .035
            nodes = [(x,y,z,r)]
            for k in range(1,6):
                run = k*.225
                v = y+side*(run*(.52+.46*j)+.13*np.sin(4*run+i))
                u = x+run*(1.03-.38*j)+.087*np.sin(6*run+j)
                nodes.append((u,v,z*(1-run)+.085*np.sin(4*run+i)-.13*run,r*(1-run*.76)))
            _limb(m,rng,nodes,5,2)
            _twig(m,rng,nodes,side*(-1 if j else 1),i+j)
    from vs_stock import WOOD
    m.parts[WOOD.mat]=[(p,uv,c*[.94,.97,.81],n) for p,uv,c,n in m.parts.pop(DARK.mat)]
    return m


def _twig(m,rng,nodes,side,phase):
    """A fine root peels from an exposed leg and runs along the ash.
    The final turn pierces the bank even where it falls away to the aisle.
    """
    from vs_bank import level
    nodes=np.asarray(nodes)
    ground=level(nodes[:,0]-4.04,nodes[:,1]+10.5)-.58
    k=max(0,np.argmax(nodes[:,2]<ground+.086)-1)
    x,y,z,r=nodes[k]
    t=np.linspace(0.,1.,6)
    X=x+t*rng.uniform(.36,.67)
    Y=y+side*(.37*t+.086*np.sin(6*t))
    bed=level(X-4.04,Y+10.5)-.58
    height=bed+(z-bed[0])*(1.-t)**3+.047*np.sin(7*t+phase)*t-.205*t**6
    radius=min(r*.78,.024)*(1.-.91*t)
    _limb(m,rng,np.stack([X,Y,height,radius],1),5,1)


def curtain(r=7., h=6., seed=14):
    """The split feeds a fan of long roots over the lintel and around the foot of the shell."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    scale=[r/7,r/7,h/6,min(r/7,h/6)]
    def root(nodes, sides=7, steps=3):
        _limb(m,rng,np.array(nodes)*scale,sides,steps,exposed=True)

    # Start within the crown. Halfway down the cleft the weight shifts
    # onto the lintel, then the root curls under the projecting course.
    root([(3.48,.09,5.47,.125),(4.58,.19,5.03,.21),(5.63,-.02,4.89,.258),
          (6.42,-.53,4.19,.18),(7.01,-.66,3.42,.195),(7.19,-.46,2.75,.226),
          (7.34,-.81,2.08,.176),(7.51,-1.2,1.4,.159),(7.37,-1.91,1.18,.17),
          (7.11,-2.53,.81,.123),(6.81,-3.49,.35,.089),(6.2,-4.1,-.11,.045),
          (5.53,-4.63,-.53,.009)],12,4)
    root([(7.19,-.46,2.75,.115),(7.25,-.93,2.36,.111),(7.16,-1.48,2.19,.102),
          (7.18,-1.89,1.75,.076),(7.37,-1.91,1.18,.093),
          (7.12,-2.55,1.04,.052),(6.78,-2.98,1.11,.029),(6.31,-3.18,.79,.006)])
    root([(7.37,-1.91,1.18,.095),(7.45,-2.31,.91,.082),(7.34,-2.74,.85,.068),
          (7.09,-3.18,.54,.041),(6.98,-3.24,.09,.023),(6.35,-3.36,-.14,.005)])
    # Separate toes run into the ash at different heights.
    for x,y,z,d,bed in ((7.01,-.66,3.42,.27,1.95),(7.19,-.46,2.75,-.04,1.19),
                        (7.34,-.81,2.08,.17,.61),(7.51,-1.2,1.4,.06,.27)):
        bend=rng.uniform(.12,.26)
        root([(x,y,z,.072),(x+.18,y+d*.65,.74*z+.26*bed,.058),
              (x+.19+bend,y+d,.45*z+.55*bed,.039),
              (x+.27,y+d-bend,bed,.021),(6.82,y+d-bend,bed-.33,.004)],6)
    return m


def feeders(seed=15):
    """Fine roots wrapped round the upstream forks of breach, same origin."""
    rng=np.random.default_rng(seed)
    m=Mesh()
    # The thick ends dive inside the fork. Keep the thin ones below the
    # mud even at the driest part of the approach.
    for side in (-1,1):
        for i in range(7):
            t=np.linspace(0.,1.,14)
            run=1.08+.095*i
            turn=t*(6.5+i*.49)+i*2.21
            reach=.62+run*t+.08*np.sin(turn)
            y=.04+side*(.73*t+.22*np.sin(t*3.2)+.15*np.sin(turn*1.61))
            h=.87-.81*t+.17*np.cos(turn)*np.sin(np.pi*t)-.46*t**5
            r=(.042-.002*i)*(.95-.74*t)
            nodes=np.stack([reach,y,h,r],1)
            nodes[0]=(.68,.04,.84,r[0])
            _limb(m,rng,nodes,6,2)
            _twig(m,rng,nodes,side,i)
    from vs_stock import WOOD
    m.parts[WOOD.mat]=[(p,uv,c*[.78,.91,.66],n) for p,uv,c,n in m.parts.pop(DARK.mat)]
    return m


# Landmarks shared by the secondary fork and the toes that grip the headers.
_JAMB = np.array([(5.37,.08,4.74,.082),(5.95,.36,4.27,.119),
                  (6.67,.48,3.89,.154),(7.12,.72,3.24,.132),
                  (7.38,.58,2.78,.118),(7.49,.73,2.17,.096),
                  (7.62,.52,1.58,.117),(7.53,.78,.94,.087),
                  (7.59,.65,.38,.082),(7.74,.49,-.41,.068),
                  (7.98,.38,-.98,.08),(7.85,.47,-1.62,.056),
                  (7.91,.33,-2.34,.044),(7.93,.24,-3.08,.036),
                  (8.14,.09,-3.46,.019),(7.56,-.07,-3.72,.004)])


def fork(seed=17):
    """A secondary buttress winding down the dry jamb. Set on the split drum's datum."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    _limb(m,rng,_JAMB,10,4,exposed=True)
    # Fine feeders double back into open joints. Their narrow ends
    # disappear behind the lip of the broken drum.
    for i in range(2,12):
        for side in (-1,1):
            t=np.linspace(0.,1.,10)
            x,y,z,r=_JAMB[i]
            X=x+.14*np.sin(t*4.9)-.54*t**4
            Y=y+side*(t*rng.uniform(.36,.79)+.064*np.sin(8*t))
            Z=z-t*rng.uniform(.28,.83)+.11*np.sin(7*t)
            _limb(m,rng,np.stack([X,Y,Z,r*.29*(1-.87*t)],1),5,2)
    # Short runners peel off at successive knuckles and seek the inside
    # arris. Let the parent show through between them.
    for start,end,side in ((2,5,1),(4,7,-1),(7,10,1),(10,13,-1)):
        strand=_JAMB[start:end+1].copy()
        t=np.linspace(0.,1.,len(strand))
        strand[:,0]+=.125*np.sin(t*3.8)
        strand[:,1]+=side*rng.uniform(.14,.29)*np.sin(t*2.6)
        strand[:,3]*=.46-.27*t
        strand=np.vstack([strand,[*(strand[-1,:3]+[-.59,-.12,-.16]),.004]])
        _limb(m,rng,strand,6,3,exposed=True)
    return m


def _fragment(m, at, size, R, **opts):
    """The cleft exposes the underside of every levering stone."""
    from vs_stock import block, FLOOR
    start=len(m.parts.get(FLOOR,()))
    block(m,at,size,R,mat=FLOOR,solid=False,**opts)
    corners=[face[0][0,0] for face in m.parts[FLOOR][start:start+4]]
    m.quad(FLOOR,*corners[::-1],None,.64)


def wedges(seed=9):
    """Fine toes levering stones out of the split above the ship."""
    from vs_stock import rand
    rng=np.random.default_rng(seed)
    R=rand(("drum wedges",seed))
    m=Mesh()
    # Follow one broken header at a time. The heel stays in the wall
    # while the front projects just short of the knuckles.
    for (x,y,z,r),reach,drop in zip(_JAMB[2:7],(.84,.51,.88,.61,.68),
                                    (.49,.42,.56,.37,.59)):
        step=reach*rng.uniform(.91,1.08)
        _fragment(m,(x-.61,y+step*.61,z-drop-.068), (1.31,.37,.19),R,
              yaw=R.uniform(-.16,.17),tilt=R.uniform(-.1,.11))
        path=np.array([[x,y,z,r*.57],[x+.068,y+.28*step,z-.14,r*.46],
                       [x+.158,y+.69*step,z-drop+.179,.038],
                       [x+.14,y+step,z-drop-.04,.024],
                       [x-.21,y+step*1.13,z-drop-.14,.013],
                       [x-1.13,y+step*1.18,z-drop-.29,.004]])
        _limb(m,rng,path,7,3,exposed=True)
        if reach>.65:
            _limb(m,rng,[[*path[2,:3],.026],[x+.12,y+.51*step,z-drop,.019],
                         [x+.08,y+.31*step,z-drop-.18,.012],
                         [x-.89,y+.21*step,z-drop-.28,.003]],5,3,exposed=True)
    # Clamps round the loose bed high on the shoulder.
    for x,y,z,side in ((5.37,.08,4.74,-1),(5.95,.36,4.27,1),(6.43,-.84,3.79,-1)):
        d=side*rng.uniform(.69,1.12)
        b=np.array([x+.17,y+.53*d,z-.29])
        _fragment(m,b-[.456,0,.251],(.96,.41,.25),R,
              yaw=.22*side,tilt=R.uniform(-.16,.16))
        p=b+[.21,.28*d,-.093]
        _limb(m,rng,[[x,y,z,.068],[*b,.052],[*p,.033],
                     [*(p+[.014,.112*side,-.29]),.018],
                     [*(p+[-.714,.06*side,-.46]),.003]],6,3,exposed=True)
    return m


def crown_break(seed=63):
    """Set on the seven metre split shell with wedges. Broken headers,
    their exposed bedding and the roots gripping them share its support.
    """
    from vs_stock import FLOOR, rand
    from vs_overgrowth import _leaf
    m=Mesh()
    rng=np.random.default_rng(seed)
    R=rand(("split headers",seed))
    # Short ends of the radial courses, top down. Leave the narrow
    # centre open to the ash, and the two lamp reveals clear.
    for i,(x,z,reach) in enumerate(((5.16,5.12,.81),(6.10,4.31,1.01),
                                    (6.61,3.39,1.21),(6.83,2.81,1.14),
                                    (6.91,2.29,1.06))):
        for hand in (-1,1):
            y=hand*(reach+rng.uniform(-.071,.112))
            face=x+rng.uniform(.21,.46)
            height=z+rng.uniform(-.065,.084)
            c=np.array([face,y,height])
            # Work round the broken face in Y,Z. A deep diagonal
            # cleft interrupts the arris beneath the clump of leaves.
            rim=np.array([[-1.,-.66],[-.69,-1.],[.41,-1.],[.89,-.81],
                          [1.,-.39],[1.,.74],[.76,1.],[.16,1.],
                          [-.21,.49],[-.34,.74],[-.68,.85],[-1.,.32]])
            rim*=rng.uniform(.86,1.08,(len(rim),1))*[.36,.178]
            rim[:,1]+=rim[:,0]*rng.uniform(-.34,.34)
            end=c+np.c_[rng.uniform(-.076,.052,len(rim)),rim]
            end[8,0]-=.142
            heel=c+np.c_[np.full(len(rim),x-.74-face),rim*1.08]
            neck=c+np.c_[np.full(len(rim),-.255),rim*1.13]
            m.poly(FLOOR,heel[::-1],None,.56)
            for a,b,col in ((heel,neck,.76),(neck,end,1.34)):
                for j in range(len(rim)):
                    m.quad(FLOOR,a[j-1],a[j],b[j],b[j-1],None,col*rng.uniform(.71,1.22))
            for j in range(len(rim)):
                m.poly(FLOOR,[c,end[j-1],end[j]],None,rng.uniform(1.07,1.83))
            for j in (6,8,10):
                _fragment(m,end[j]+[-.065,0,-.051],(.177,.105,.086),R,
                      yaw=R.uniform(-.43,.43),tilt=R.uniform(-.31,.31),
                      col=R.uniform(1.1,1.62))
            # Leave a few sheared ends bare on opposing sides of the slot.
            if (i,hand) in ((0,1),(2,-1),(3,1)):
                continue
            # A split root comes forward over the header. Hair roots
            # divide again before turning into the lower mortar bed.
            elbow=c+[.067,-hand*.18,.102]
            knee=c+[.112,-hand*.065,-.13]
            foot=c+[.079,hand*.11,-.34]
            width=rng.uniform(.65,1.08)
            _limb(m,rng,[[x-.54,y,height+.074,.008],
                         [face-.21,y-hand*.16,height+.194,.074*width],
                         [*elbow,.063*width],[*knee,.044*width],[*foot,.024*width],
                         [x-.56,y+hand*.36,height-.53,.004]],7,3,exposed=True)
            for j,start in enumerate((elbow,knee)[:1+i%2]):
                d=hand*(.35 if j==0 else -.21)
                tip=start+[.009,.66*d,-.21]
                _limb(m,rng,[[*start,.029],[*(start+[.052,.39*d,-.104]),.019],
                             [*tip,.012],[*(tip+[-.083,.18*d,-.112]),.008],
                             [x-.56,tip[1]+d,tip[2]-.24,.003]],5,2,exposed=True)
            for j in range(int(rng.integers(4,10))):
                _leaf(m,rng,elbow,.33+j*2.4,rng.uniform(.18,.44),
                      rng.uniform(.36,1.36),broad=j==0)
    return m
