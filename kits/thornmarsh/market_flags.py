"""Opt-in Thorn market paving repair.

Names locate repair work and worn traffic in the Runoff's local metres.
The outer slabs are partitioned into regions, sharing the original grade.
Drain geometry, lips, silt, collision and outlet/approach sockets are reused
from cistern_court. This is a material repair trial, not a water simulation.
The court remains opt-in until reviewed in the assembled street.
"""
import math
from random import Random

import numpy as np
import shapely as sh
from shapely.geometry import Polygon

import cistern_court

# Stepped rectangular insets are repaved flag and sett beds. Smaller wet
# marks describe film in worn bands along the southern access, around the
# cistern and downhill of the rill. Keep the bulk of the original flags.
# name, centre x/y, extent x/y, material, degrees from the court axes
REPAIRS = (
    ('south access patched bed', 1.0, -17.0, 5.2, 2.15, 'wash', -5),
    ('southern threshold wheel wear', 4.3, -18.45, 2.5, .78, 'wet', -15),
    ('south eastern worn crowns', 10.35, -17.7, 4.6, 2.05, 'wash', 3),
    ('west porters turn', -8.9, -15., 4.9, 2.45, 'wash', 6),
    ('porters trench repair', -5.8, -17.6, 3.65, .95, 'setts', -4),
    ('south rill film', -5., -18.7, 2.65, 1.05, 'wet', 72),
    ('market traverse repair', 2., -14.1, 4.25, 1.72, 'wash', -2),
    ('cistern approach relaid', 6.45, -14.5, 3.95, 1.45, 'wash', 12),
    ('cistern benches overflow', 8.62, -13.6, 3.1, .83, 'wet', -4),
    ('delivery passage', 15.1, -14.1, 5.25, 1.77, 'wash', 8),
    ('delivery trench repair', 13.51, -16.6, 3.4, .82, 'setts', -19),
    ('delivery traffic film', 12.52, -12.69, 2.4, .94, 'wet', -9),
    ('shop walk west', -12.3, -8.9, 4.8, 2.43, 'wash', 1),
    ('shop loading inset', -9.7, -11.4, 2.18, .94, 'setts', -7),
    ('west aisle crowns', -2.2, -10.25, 4.57, 1.97, 'wash', -9),
    ('rill west shoulder', -3.6, -10.8, 2.4, 1.05, 'wet', 25),
    ('rill uphill west', -1.75, -5.44, 3.8, 1.64, 'wash', 8),
    ('shop threshold patch', -7.13, -2.29, 6.1, 1.75, 'wash', -3),
    ('stall side repair', .3, -2.6, 4.7, 1.44, 'wash', 1),
    ('northern inlet side', 9.92, -1.8, 2.1, .91, 'wet', 37),
    ('eastern cistern approach', 13.1, -7.9, 3.67, 2.5, 'wash', -7),
    ('east service cut', 15.5, -4.9, 3.9, .82, 'setts', -5),
    ('east shop drips', 17.3, -2.1, 5.1, 1.5, 'wash', 2),
)


def outline(row):
    name,x,y,w,d,mat,ang = row
    rng = Random(name)
    if mat == 'wet':
        # Break the film into a low scalloped perimeter with no acute tips.
        q = [(math.cos(t)*(.42+rng.uniform(-.08,.08)),
              math.sin(t)*(.46+rng.uniform(-.065,.04)))
             for t in np.arange(16)*math.tau/16]
    else:
        # Repairs to the existing running bond: step the bed edges at the
        # flag cuts. Individual setts are retained in the existing atlas.
        a,b=rng.uniform(.17,.30),rng.uniform(.18,.29)
        q=[(-.5,-.5),(.5-a,-.5),(.5-a,-.34),(.5,-.34),
           (.5,.5),(-.5+b,.5),(-.5+b,.31),(-.5,.31)]
    t=math.radians(ang)
    c,s=math.cos(t),math.sin(t)
    return Polygon([(x+u*w*c-v*d*s,y+u*w*s+v*d*c) for u,v in q])


def _emit(f, mat, region):
    # GEOS constrained triangulation preserves the actual cut boundary,
    # including interior holes. No overdraw, z fight, or second floor.
    for poly in sh.get_parts(region):
        if poly.geom_type!='Polygon' or poly.area<1e-10:continue
        for a in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            xy=np.asarray(a.exterior.coords)[:3]
            xy=xy[::-1] if not a.exterior.is_ccw else xy
            p=np.column_stack([xy,np.zeros(3)])
            f.face(mat,p,uv=xy)


def partition(f):
    # The source only has flat flags, with one section face at each side
    # of the drain. Merge the coplanar field and operate before baking.
    # Source owns this local frame; reject accidental use on other pieces.
    if not (np.allclose(f.org,0) and np.allclose(f.R,np.eye(3))):
        raise ValueError('The market repair expects Runoff local coordinates')
    faces=f.faces.pop('flags',[])
    patches=sorted(REPAIRS,key=lambda row: {'wet':0,'setts':1,'wash':2}[row[5]])
    outlines=[outline(row) for row in patches]
    base=[]
    for points,_,_ in faces:
        if not np.allclose(points[:,2],0):
            raise ValueError('Expected the unbroken outer flag bed')
        poly=Polygon(points[:,:2])
        if not poly.is_valid or poly.area<1e-10:
            raise ValueError('Invalid base flag')
        base.append(poly)
    # Merge coplanar strips first. This removes redundant transverse
    # sections from the broad field while preserving the actual rill edge.
    # No simplification of that curved boundary is permitted.
    remaining=sh.union_all(base)
    for row,outline_ in zip(patches,outlines):
        area=remaining.intersection(outline_)
        if area.area<=1e-10:continue
        remaining=remaining.difference(area)
        _emit(f,row[5],area)
    _emit(f,'flags',remaining)


def court(f):
    cistern_court.court(f)
    partition(f)
