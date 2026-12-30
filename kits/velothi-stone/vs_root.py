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
    path, radii = spline[:, :3], np.maximum(.012, spline[:, 3])
    phase = rng.uniform(0, 6.28)
    # The shared sweep carries a frame round each bend. Map its folded bark
    # strip to a single beam on the dark timber sheet, grain along the root.
    b = Mesh()
    cliff.tube(b, path, radii, sides=sides, slide=rng.uniform(0, 2))
    p, uv, _, normals = b.parts['cover'][0]
    a, h = ROWS['bark']
    t = (1-uv[..., 1]-a)/(h-a)
    length = uv[..., 0]*COVER
    uv[..., 0] = length/DARK.metres
    uv[..., 1] = DARK.v(rng.choice(['beam0', 'beam1']), t)
    # Raised sinews wind slowly round the bark. Give the hollows a cool,
    # dark stain and catch more light along the shoulders and exposed ridges.
    x, y, z = np.moveaxis(normals, -1, 0)
    ridge = np.sin(6*x+3*y-4*z+length*1.6+phase)
    scale = (1+.095*ridge+.06*np.sin(length*7+phase))
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    thick = np.interp(length-length.min(), s, radii)
    p += normals*((scale-1)*thick)[..., None]
    tone = .74+.23*z+.19*ridge+.05*np.cos(9*length+phase)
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

    root([(1., .58, 5.55, .32), (1.58, .28, 6.09, .28), (2.5, -.18, 5.98, .23),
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
    # Mirror the grain twice round each half of the two thick limbs. The
    # folds land on ring vertices, so there are no seams across a triangle.
    for (_, uv, _, _), mid in zip(m.parts[DARK.mat], (.5, .6)):
        v = uv[..., 1]
        t = (v-v.min())/np.ptp(v)
        fold = np.minimum(t/mid, (1-t)/(1-mid))
        v[:] = v.min()+np.ptp(v)*fold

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
            _limb(m,rng,nodes,6,2)
    from vs_stock import WOOD
    m.parts[WOOD.mat]=[(p,uv,c*[.94,.97,.81],n) for p,uv,c,n in m.parts.pop(DARK.mat)]
    return m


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
        _limb(m,rng,path*[r/7,r/7,h/6,min(r/7,h/6)],7,3)
    for i in range(11):
        a=rng.uniform(.13,.43)
        z=rng.uniform(.46,1.43)
        path=np.array([(7.18,-.42,3.33,.11),(7.41,-a,2.28,.086),
                       (7.44+a,-.38+i*.045,z,.063),(7.72,-a,z-.53,.044),
                       (7.63,-a-.03,-.43,.027),(7.31,-a,-1.13,.018)])
        _limb(m,rng,path*[r/7,r/7,h/6,1],5,2)
    return m
