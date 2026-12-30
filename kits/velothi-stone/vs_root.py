"""Plain mangrove roots at two joints left for root-and-sap.
Coordinates in metres. The host supplies the collision at each hole.
"""
import numpy as np

from vs_stock import DARK, Mesh, curve
from lite import cliff
from sheets.cliff import COVER, ROWS


def _limb(m, rng, nodes, sides=7, steps=3):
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
    m.tris(DARK.mat, p, uv, tone[..., None]*[.86, .98, .8], normals)


def crown(r=7., h=6., crack=0., seed=1):
    """Over the split of vs_tomb.shell(r, h, crack). Turn both by the same yaw."""
    rng = np.random.default_rng(seed)
    m = Mesh()
    # The main root hooks over the top lip and divides twice. The thin toes
    # enter different joints along the split, clear of the neighbouring door.
    def root(nodes, sides=7, steps=3):
        A = np.array(nodes)*[r/7, r/7, h/6, min(r/7, h/6)]
        _limb(m, rng, A, sides, steps)

    root([(.72,.86,5.12,.14), (1., .58, 5.55, .32), (1.58, .28, 6.09, .28), (2.5, -.18, 5.98, .23),
          (3.48, .09, 5.47, .29), (4.52, .42, 5.12, .24), (5.37, .08, 4.74, .31),
          (5.94, -.62, 4.37, .18), (6.43, -.84, 3.79, .22), (6.55, -.35, 3.15, .14),
          (6.83, -.2, 2.19, .12), (7.24, -.08, 1.3, .17), (7.39, -.24, .73, .12),
          (7.22, -.18, .12, .082), (6.77, -.24, -.4, .07), (5.78, -.27, -.65, .035)], 10)
    root([(3.48, .09, 5.47, .17), (3.8, -.28, 5.63, .14), (4.32, -.45, 5.12, .09),
          (4.8, -.12, 4.83, .11), (5.37, .08, 4.74, .125)])
    root([(5.37, .08, 4.74, .19), (5.95, .36, 4.27, .16), (6.48, .87, 3.76, .115),
          (6.79, .73, 3.22, .145), (6.93, .6, 2.52, .08), (6.55, .85, 2.09, .04)])
    root([(5.94, -.62, 4.37, .135), (6.04, -1.17, 4.4, .12), (6.24, -1.62, 3.85, .105),
          (6.66, -1.34, 3.46, .08), (6.52, -.8, 2.82, .045)])
    root([(6.43, -.84, 3.79, .15), (6.78, -.92, 3.39, .095), (6.89, -.7, 2.84, .082),
          (7.02, -.86, 2.24, .065), (6.8, -.79, 1.77, .035)])
    root([(7.24, -.08, 1.3, .12), (7.39, .065, 1.05, .082), (7.37, .07, .39, .075),
          (6.94, .035, -.23, .057), (5.77, -.03, -.65, .026)])
    # Fine forks sink into the dark recess behind the break.
    for x, y, z, width in [(2.5, -.18, 5.98, .32), (4.52, .42, 5.12, .56),
                            (5.37, .08, 4.74, .64), (6.55, -.35, 3.15, .42)]:
        for sign in (-1, 1):
            v = sign*rng.uniform(.18, .42)
            root([(x, y, z, .082), (x+width*.6, y+v, z-.33, .058),
                  (x+width, y+v*.5, z-.83, .043), (x-.95, y+v, z-1.58, .018)], 5, 2)
    # Lateral toes clasp the ledge on either side of the slot. Sink the
    # narrow ends back through the shell, well past the exposed return.
    for x,y,z in ((5.37,.08,4.74),(6.43,-.84,3.79),(6.55,-.35,3.15),
                  (6.83,-.2,2.19),(7.24,-.08,1.3)):
        for sign in (-1,1):
            u=x+.31
            v=sign*rng.uniform(1.04,1.58)
            root([(x,y,z,.077),(u,y+.34*sign,z-.16,.066),
                  (u+.17,v*.64,z-.31,.042),(u+.12,v,z-.57,.032),
                  (x-.11,v+.14*sign,z-.65,.019),(x-.68,v,z-.83,.0035)],5,3)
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
    leader=np.array([(3.4,.1,5.51,.24),(5.63,-.02,4.89,.37),(6.42,-.53,4.19,.33),
        (7.14,-.72,3.42,.28),(7.35,-.38,2.75,.33),(7.41,-.69,2.01,.24),
        (7.53,-1.2,1.4,.21),(7.37,-1.91,1.18,.20),(7.11,-2.53,.81,.18),
        (6.81,-3.49,.35,.14),(6.2,-4.1,-.11,.13),(5.53,-4.63,-.53,.08)])
    for i in range(7):
        path=leader.copy()
        if i:
            t=np.linspace(0,7,len(path))
            path[:,0]+=.17*np.cos(t*1.94+i)+.14
            path[:,1]+=.28*np.sin(t*1.74+i)+(.16 if i%2 else -.13)
            path[:,2]+=.21*np.cos(t*2.6+i)
            path[:,3]*=rng.uniform(.18,.47)
        # All seven origins enter the deep bed of the previous step.
        path=np.vstack([[2.76,.81,4.97,.028],path])
        _limb(m,rng,path*[r/7,r/7,h/6,min(r/7,h/6)],7,3)
    for i in range(11):
        a=rng.uniform(.13,.43)
        z=rng.uniform(.46,1.43)
        path=np.array([(7.18,-.42,3.33,.11),(7.41,-a,2.28,.086),
                       (7.44+a,-.38+i*.045,z,.063),(7.72,-a,z-.53,.044),
                       (7.63,-a-.03,-.43,.027),(7.31,-a,-1.13,.018)])
        _limb(m,rng,path*[r/7,r/7,h/6,1],5,2)
    # Sunburn along the exposed ropes. Keep the same beam sheet as
    # the shaded roots and let the grain follow the original turn.
    for i in (0,2,4,6):
        p,uv,c,n=m.parts[DARK.mat][i]
        m.parts[DARK.mat][i]=(p,uv,c*[1.37,1.63,1.74],n)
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


def fork(seed=17):
    """A secondary buttress winding down the dry jamb. Set on the split drum's datum."""
    m=Mesh()
    rng=np.random.default_rng(seed)
    path=np.array([(5.91,-.92,3.83,.08),(6.58,-.42,3.85,.23),(7.35,-.25,3.24,.22),
                   (7.67,.16,2.78,.169),(7.58,.43,2.17,.123),
                   (7.79,.27,1.58,.153),(7.77,.43,.94,.128),
                   (7.84,.27,.38,.111),(7.89,.25,-.41,.099),
                   (7.98,.15,-.98,.131),(7.85,.38,-1.62,.087),
                   (7.91,.33,-2.34,.063),(7.93,.24,-3.08,.046),
                   (8.43,.09,-3.79,.039),(8.74,.29,-4.17,.018)])
    _limb(m,rng,path,10,5)
    for i in range(11):
        start=1+i%6
        end=10+i%5
        strand=path[start:end+1].copy()
        t=np.arange(len(strand))
        r=strand[:,3].copy()
        a=1.8*t+i*2.4
        strand[:,0]+=r*np.cos(a)
        strand[:,1]+=r*np.sin(a)+.14*np.sin(t*.81)*np.sin(i)
        strand[:,3]*=rng.uniform(.16,.39)
        strand[0]=path[start]*[1,1,1,.28]
        strand[-1,0]-=.49
        strand[-1,3]=.004
        strand=np.vstack([strand,strand[-1]+[-.64,.048,-.13,0.]])
        _limb(m,rng,strand,5,3)
    return m


def wedges(seed=9):
    """A set of fine toes levering stones out of the split above the ship."""
    from vs_stock import block, FLOOR, rand
    rng=np.random.default_rng(seed)
    R=rand(("drum wedges",seed))
    m=Mesh()
    # Each starts within the exposed fork and enters the next bed down.
    for j,(x,y,z) in enumerate([(6.58,-.42,3.85),(7.35,-.25,3.24),
                              (7.67,.16,2.78),(7.58,.43,2.17),(7.79,.27,1.58)]):
        for hand in (-1,1):
            step=hand*rng.uniform(.57,1.06)
            path=np.array([[x,y,z,.09],[x+.13,y+.28*step,z-.19,.071],
                           [x+.21,y+.69*step,z-.27,.054],
                           [x+.17,y+step,z-.52,.038],
                           [x-.28,y+step*1.13,z-.64,.021],
                           [x-1.13,y+step*1.18,z-.89,.006]])
            _limb(m,rng,path,7,3)
            for k in (1,2,3):
                fork=path[k:k+3].copy()
                fork[:,3]*=[.46,.53,.26]
                fork[1,:3]+=[.084,-step*.27,-.063]
                fork[2,:3]+=[-.21,-step*.12,-.18]
                _limb(m,rng,fork,5,3)
            if j in (0,2,4):
                # Ends of broken headers. Their long tails disappear
                # into the drum and their fronts tilt under the roots.
                h=z-.54
                block(m,(x-.52,y+step*.6,h), (1.31,.37,.19),R,mat=FLOOR,
                      yaw=hand*.15,tilt=R.uniform(-.12,.11),solid=False)
    # Clamps round the loose bed high on the shoulder. Side roots
    # split just before they disappear under the nearest broken block.
    for x,y,z in ((5.37,.08,4.74),(5.95,.36,4.27),(6.43,-.84,3.79)):
        for side in (-1,1):
            d=side*rng.uniform(.52,1.23)
            b=np.array([x+.17,y+.53*d,z-.29])
            for j in range(3):
                p=b+np.array([.18+.085*j,d*(.28+.26*j),-.101*j])
                _limb(m,rng,[[x,y,z,.071],[*b,.057],[*p,.034],
                       [*(p+[.014,.112*side,-.29]),.018],
                       [*(p+[-.714,.06*side,-.46]),.003]],5,2)
            block(m,b-[.385,0,.145],(.96,.41,.25),R,mat=FLOOR,
                  yaw=.22*side,tilt=R.uniform(-.3,.3),solid=False)
    return m


def crown_break(seed=63):
    """Set on the seven metre split shell with wedges. Broken headers,
    their exposed bedding and the roots gripping them share its support.
    """
    from vs_stock import FLOOR, Z, block, rand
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
            for a,b,col in ((heel,neck,.76),(neck,end,1.34)):
                for j in range(len(rim)):
                    m.quad(FLOOR,a[j-1],a[j],b[j],b[j-1],None,col*rng.uniform(.71,1.22))
            for j in range(len(rim)):
                m.poly(FLOOR,[c,end[j-1],end[j]],None,rng.uniform(1.07,1.83))
            for j in (6,8,10):
                block(m,end[j]+[-.065,0,-.051],(.177,.105,.086),R,mat=FLOOR,
                      yaw=R.uniform(-.43,.43),tilt=R.uniform(-.31,.31),
                      col=R.uniform(1.1,1.62),solid=False)
            # A split root comes forward over the header. Hair roots
            # divide again before turning into the lower mortar bed.
            elbow=c+[.067,-hand*.18,.102]
            knee=c+[.112,-hand*.065,-.13]
            foot=c+[.079,hand*.11,-.34]
            _limb(m,rng,[[x-.54,y,height+.074,.031],
                         [face-.21,y-hand*.16,height+.194,.074],
                         [*elbow,.063],[*knee,.044],[*foot,.024],
                         [x-.56,y+hand*.36,height-.53,.006]],6,2)
            for j,start in enumerate((elbow,knee)):
                d=hand*(.35 if j==0 else -.21)
                tip=start+[.009,.66*d,-.21]
                _limb(m,rng,[[*start,.029],[*(start+[.052,.39*d,-.104]),.019],
                             [*tip,.012],[*(tip+[-.083,.18*d,-.112]),.008],
                             [x-.56,tip[1]+d,tip[2]-.24,.003]],4,2)
            for j in range(8):
                _leaf(m,rng,elbow,.33+j*2.4,rng.uniform(.18,.44),
                      rng.uniform(.36,1.36),broad=j==0)
    return m
