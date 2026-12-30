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
    forks = [(-2.23, -.52, 2.28, .24), (-.74, -.19, 1.94, .23), (-.25, .14, 1.71, .3),
             (.27, .34, 1.23, .18), (.56, .12, .82, .265), (.87, -.33, .47, .16),
             (1.26, -.54, .29, .123), (1.66, -.37, .145, .084), (2.07, -.23, -.17, .037)]
    _limb(m, rng, forks, 10)
    _limb(m, rng, [(-2.15, .75, 1.83, .14), (-.73, .36, 1.6, .12), (-.08, -.22, 1.54, .147),
                   (.26, -.43, 1.12, .095), (.56, .12, .82, .135)])
    _limb(m, rng, [(.56, .12, .82, .165), (.83, .58, .57, .114), (1.21, .78, .41, .145),
                   (1.47, .72, .17, .084), (1.95, .94, -.18, .049)])
    _limb(m, rng, [(-.25, .14, 1.71, .14), (.17, .57, 1.57, .135), (.25, .81, .97, .09),
                   (.59, .92, .54, .086), (.7, 1.03, -.15, .036)])
    for i, sign in enumerate((-1, 1, -1, 1, -1, 1)):
        x, y, z = forks[2+i//2][:3]
        b = rng.uniform(.23, .55)*sign
        _limb(m, rng, [(x, y, z, .09), (x+.3, y+b, z*.72, .066),
                       (x+.47, y+b*1.15, z*.37, .053), (x+.83, y+b*.69, .23, .036),
                       (x+rng.uniform(1., 1.46), y+b, -.18, .018)], 5, 2)
    return m
