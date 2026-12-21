"""Market way, eight metres along X, thresholds Y = +/-3 at Z = 0.

The two wheel tracks sweep through the overlay of earth. Raise the trampled
berms and bury the overlay under exposed paving in the very same section.
One continuous collision deck bridges the narrow open stone channel.
"""
from math import cos, sin, exp, tau
from random import Random
import numpy as np
from pavers import paver


def _seat(material, before, vertices):
    # Join at the same metric stations independent of stone displacement,
    # variant and LOD. The skirts of the mud lie inside the stone margins.
    p = before.reshape(-1, 3)
    edge = (abs(p[:, 0]) == 4) | (abs(p[:, 1]) == 3)
    vertices[edge, :3] = p[edge]
    # Only the channel walls have non-upward seam normals.
    if material == 'basalt':
        wall = edge & (abs(vertices[:, 4]) > .5)
        vertices[wall, 3:6] = np.column_stack([np.zeros(wall.sum()),
                                              np.sign(vertices[wall, 4]),
                                              np.zeros(wall.sum())])
        edge &= ~wall
    vertices[edge, 3:6] = (0., 0., 1.)


def _bed(f):
    # Metric UV charts close on an integer number of repeats across the bay.
    # A narrow channel follows the low side of the carriageway.
    course = [
        (-3., 0.), (-1.79, -.005), (-1.605, -.006), (-1.605, -.058),
        (-1.395, -.058), (-1.395, -.006), (-1.21, -.006),
        (.58, -.002), (2.26, -.009), (3., 0.)
    ]
    mats = ['wash', 'patina', 'basalt', 'basalt', 'basalt', 'patina',
            'setts', 'setts', 'wash']
    pitch = {'setts': 3.12, 'wash': 3.2, 'basalt': 2., 'patina': 2.}
    for mat, (a, h), (b, k) in zip(mats, course, course[1:]):
        count = 8 if f.lod else 24
        for i in range(count):
            lo = -4 + 8*i/count
            hi = -4 + 8*(i+1)/count
            pts = [(lo,a,h), (hi,a,h), (hi,b,k), (lo,b,k)]
            scale = round(8/pitch[mat])*pitch[mat]/8
            f.face(mat, pts, uv=[(x*scale, y if a != b else z) for x,y,z in pts])


def _silt(f, variant):
    # A common cross section at the ends survives any pairing of variants.
    # The raised wheel shoulders flank clear stone in the bottom of each rut.
    rng = Random(f'silt:{variant}')
    phase = rng.uniform(0, tau)
    nx = 16 if f.lod else 58
    ny = 12 if f.lod else 32

    def vertex(i, j):
        x = -4 + 8*i/nx
        y = -1.2 + 3.85*j/ny
        if i in (0,nx):
            return (x, y, -.021)
        x += rng.uniform(-.19,.19)*8/nx
        if j in (0,ny):
            return (x, y, -.021)
        y += rng.uniform(-.26,.26)*3.85/ny
        lane = y - .25 - .084*sin(x*1.52+phase) - .036*cos(x*3.62)
        d = abs(lane) - .686
        berm = .029*exp(-((abs(d)-.171)/.105)**2)
        rut = -.028*exp(-(d/.102)**2)
        basin = .018*sin(x*1.85 + phase + 1.92*y) + .011*cos(y*4.12-x*.88)
        clod = .013*sin(x*8.3+y*3.5+phase) + rng.uniform(-.018,.018)
        z = min(.049, -.004 + berm + rut + basin + clod)
        return (x, y, z)

    prev = [vertex(0,j) for j in range(ny+1)]
    for i in range(1,nx+1):
        cur = [vertex(i,j) for j in range(ny+1)]
        for j in range(ny):
            ring = [prev[j],cur[j],cur[j+1],prev[j+1]]
            if max(p[2] for p in ring) < -.017:
                continue
            if rng.random() < .5:
                ring = ring[1:] + ring[:1]
            f.face('earth', ring, uv=[p[:2] for p in ring])
        prev = cur


def _lips(f, variant):
    rng = Random(f'curb:{variant}')
    for side in (-1,1):
        left = -4.
        for i in range(1,15):
            right = 4. if i == 14 else -4 + 8*i/14 + rng.uniform(-.11,.11)
            paver(f, 'patina', (left+right)/2, -1.5+side*.1975,
                  rng.uniform(-.021,-.006), right-left-.012, .174,
                  .064, lip=.009, traffic=.82)
            left = right
    # A short group of loose, scuffed pitching stones emerges through the silt.
    for n in range(3):
        x = -3.4+n*2.34+rng.uniform(-.32,.32)
        y = rng.choice([-.81,-.32,.54,1.25,1.88])
        for j in range(3):
            paver(f, 'basalt', x+j*.299, y+rng.uniform(-.018,.018),
                  rng.uniform(-.016,-.009), .282, .221, .072,
                  lip=.011, traffic=.98)


def _scatter(f, variant):
    # Clods dragged out along the wheel rims, spoil thrown up by gutter
    # cleaning. Each skirt passes below the continuous stone bed.
    rng = Random(f'spoil:{variant}')
    for i in range(26):
        x = rng.uniform(-3.51,3.51)
        y = rng.choice([-1.082, -.6, -.24, .754, 1.11, 2.16])
        for j in range(rng.randint(3,6)):
            a = x+rng.uniform(-.31,.31)
            b = y+rng.uniform(-.047,.156)
            scale = rng.uniform(.024,.104)
            h = .47*scale
            phase = rng.uniform(0,tau)
            mid = (a+.11*scale,b,h)
            skirt = []
            for k in range(6):
                angle = phase + k*tau/6
                r = scale*rng.uniform(.74,1.29)
                skirt.append((a+r*cos(angle),b+.73*r*sin(angle),-.019))
            mat = rng.choice(['earth','earth','basalt'])
            for k in range(6):
                pts = [skirt[k-1],skirt[k],mid]
                f.face(mat, pts, uv=[p[:2] for p in pts])


def build(f, variant=0):
    """Use as a stand-alone piece in the Street surfaces section."""
    vars(f).setdefault('normal_guides', []).append(_seat)
    f.hit(0, 0, -.155, 8., 6., .31)
    _bed(f)
    _silt(f, variant)
    if not f.lod:
        _lips(f, variant)
        _scatter(f, variant)
