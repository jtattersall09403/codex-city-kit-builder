"""Carved picture stones. Supply strokes in a square of 100 units, origin lower left.
Width zero fills a closed outline. Later colours are laid over earlier ones.
The dry and painted faces have exactly the same outline and pivot.
"""
import math
import random

import numpy as np
import shapely as sh
from shapely import affinity

from lite.mesh import Mesh
from stones import block, SLAB

PIGMENT = dict(jade=(.12,.77,.68), ochre=(.97,.61,.24), rust=(.93,.25,.12),
               bone=(1.,.92,.69), dark=(.18,.19,.15), blue=(.17,.5,.70))
SUBJECTS = ('fish','foot','hand','bird','bearer','sprout')


def drawing(name):
    """The same language is used for small marks, large panels and doors."""
    paths = []
    def pen(col, width, *points):
        paths.append((col,width,points))
    def oval(col,x,y,w,h):
        pen(col,0,*[(x+w*math.cos(t),y+h*math.sin(t)) for t in np.arange(16)*math.pi/8])
    if name == 'tree':
        pen('bone',0,(40,18),(46,32),(47,69),(50,94),(53,69),(54,32),(60,18))
        for s in (-1,1):
            for j in range(4):
                x = 50+s*(12+j*8)
                pen('bone',3.5,(50,28),(x,18),(x,10),(x+s*4,10),(x+s*4,4))
            for j,y in enumerate((32,49,66,78)):
                x = 50+s*(40-1.55*j*j)
                pen('bone',4,(50,y),(50+s*10,y+7),(x-s*6,y+8),(x,y+15))
                pen('bone',2,(x-s*8,y+8),(x-s*13,y+16))
                for dx,dy in ((0,15),(-13,16),(-6,4)):
                    u,v = x+s*dx,y+dy
                    pen('bone',0,(u-s*2.5,v-2),(u+s*1.4,v-2.4),(u+s*4.1,v),
                        (u+s*4.7,v+3.2),(u,v+2.6),(u-s*2.8,v+.6))
                    pen('ochre',.98,(u-s*2.1,v-1.4),(u+s*2.9,v+1.9))
                pen('bone',1.55,(x-s*16,y+8),(x-s*21,y+12),(x-s*20,y+15))
                oval('bone',x-s*20,y+15,2.65,1.83)
                pen('ochre',.98,(50+s*2,y-1),(50+s*11,y+6),(x-s*6,y+7))
            for j in range(3):
                x = 50+s*(12+j*8)
                pen('ochre',1,(50,25),(x,17),(x,9),(x+s*4,9),(x+s*4,5))
        pen('ochre',1.3,(48,23),(49,35),(50,77),(52,41),(52,27))
    elif name == 'serpent':
        for y in (9,18):
            pen('jade',4,*[(x,y+3*math.sin(x*.31)) for x in range(5,97,3)])
        spine = [(7,27),(19,36),(19,56),(25,62),(48,62),(54,68),(54,80),(61,86),(81,86)]
        for c,w in (('bone',15),('rust',11),('jade',5)): pen(c,w,*spine)
        pen('bone',0,(70,91),(95,89),(97,83),(77,79),(95,69),(92,64),(69,77))
        oval('dark',76,86,2,3)
        for x in (82,87,92): pen('ochre',0,(x,81),(x+2,81),(x,77))
        for x in (32,40,75,83): pen('ochre',0,(x,22),(x-4,43),(x,36),(x+5,49))
    elif name == 'fish':
        pen('rust',0,(6,24),(32,39),(50,28),(75,33),(94,49),(74,68),(47,73),(27,58),(6,77),(13,52))
        pen('ochre',4,(59,69),(52,49),(63,32))
        oval('bone',74,54,8,9)
        oval('dark',75,54,3,5)
        for x in (25,35,45): pen('jade',4,(x+5,61),(x,51),(x+5,41))
    elif name in ('hand','foot'):
        foot = name == 'foot'
        oval('ochre',48,49,25,19)
        oval('ochre',53,26,14 if foot else 19,20)
        for j in range(5):
            x = 25+12*j
            if foot: oval('rust',x,79-3*j,6-j*.55,9-j*.8)
            else: pen('rust',8,(x,53),(x+(j-2)*5,90-5*(j-2)**2))
    elif name == 'bird':
        pen('jade',0,(6,88),(47,62),(80,72),(96,62),(75,58),(54,36),(18,8),(31,42))
        pen('bone',5,(15,73),(48,50),(63,58))
        oval('ochre',72,65,3,3)
        for i in range(3): pen('rust',4,(20+i*7,61-i*6),(6+i*7,45-i*6))
    elif name == 'bearer':
        oval('ochre',49,78,12,12)
        pen('jade',16,(48,59),(43,38))
        pen('rust',7,(22,9),(42,39),(69,27),(76,9))
        pen('bone',6,(44,54),(68,48),(84,69))
        pen('ochre',6,(50,60),(66,60),(78,78))
        pen('jade',4,(56,84),(24,94),(35,84),(16,85),(34,77))
    elif name == 'sprout':
        for x in (12,29,50,71,88):
            y = 97-.8*abs(x-50)
            pen('jade',6,(50,23),((x+50)/2,41),(x,y-8))
            oval('ochre',x,y-8,6,7)
        pen('rust',9,(15,15),(85,15))
    else: raise ValueError(name)
    return paths


def cut(m, subject, w, h, y, wet=True, course=0, count=1, invert=False, mirror=False, depth=.05):
    """Centre x at zero, z at the bottom of the selected horizontal course."""
    paths = drawing(subject) if isinstance(subject,str) else subject
    panel = sh.box(.01,100*course/count+.36,99.99,100*(course+1)/count-.36)
    layers = {}
    for pigment,width,xy in paths:
        region = (sh.LineString(xy).buffer(width/2,quad_segs=3) if width else sh.Polygon(xy))
        region = affinity.scale(region,-1 if mirror else 1,-1 if invert else 1,origin=(50,50)) & panel
        if not region.is_empty: layers.setdefault(pigment,[]).append(region)
    # Keep intersections on separate levels. Each stone can be lifted out
    # without a triangle of its neighbour coming with it.
    for j,(pigment,regions) in enumerate(layers.items()):
        region = sh.union_all(regions).simplify(.18)
        if region.area < .01: continue
        col = np.array(PIGMENT[pigment] if wet else ((.53,.48,.38) if subject=="tree" and pigment=="ochre" else (.89,.85,.75)))
        relief = depth*(1+.095*j)
        def xyz(points,d):
            x,z = np.moveaxis(points,-1,0)
            return np.stack(((x*.01-.5)*w,0*x+y-d,(z*.01-course/count)*h),axis=-1)
        inner = region.buffer(-.54,quad_segs=1)
        for surface,flat in ((inner,True),(region-inner,False)):
            if surface.is_empty: continue
            tri = sh.constrained_delaunay_triangles(surface)
            if tri.is_empty: continue
            q = sh.get_coordinates(sh.orient_polygons(tri)).reshape(-1,4,2)[:,:3]
            a = np.ones(q.shape[:-1]) if flat else np.minimum(1,sh.distance(sh.points(q),region.boundary)/.50)
            p = xyz(q,relief*(.58+.42*a))
            tint = (.6+.4*a)[...,None]*col
            m.tris(SLAB,p,p[...,[0,2]]/2,tint)
        for poly in sh.get_parts(region):
            if poly.geom_type != 'Polygon': continue
            for ring in sh.get_rings(sh.orient_polygons(poly)):
                q = sh.get_coordinates(ring)
                v = np.stack((xyz(q,-.006),xyz(q,relief*.58)))
                uv = v[...,[0,2]]*.5+v[...,1:2]*.32
                m.grid(SLAB,v,uv,col*.54,smooth=False)


def tablet(subject='fish', w=1.24, h=1.52, t=.18, wet=True, course=0, count=1,
           invert=False, mirror=False, seed=1):
    """h includes every course. Stand at z = course*h/count for a complete picture."""
    m = Mesh()
    rng = random.Random(seed+course)
    if not 0 <= course < count: raise ValueError('course outside picture')
    H = h/count
    block(m,(0,t/2,0),(w,t,H-.008),ch=.034,tone=.68,R=rng)
    d = min(.028,w*.018)
    for s in (-1,1):
        block(m,(s*(w/2-2*d),0,0),(d*2,.064,H-.008),ch=.008,R=rng)
    for z in (d,H-3*d):
        block(m,(0,0,z),(w-6*d,.058,1.6*d),ch=.007,R=rng)
    cut(m,subject,w-7*d,h,0.,wet,course,count,invert,mirror,min(.095,w*.048))
    m.solid((0,t/2,H/2),(w,t,H))
    return m
