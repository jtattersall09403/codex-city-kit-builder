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
from stones import block, SLAB, weather, noise

PIGMENT = dict(jade=(.12,.77,.68), ochre=(.97,.61,.24), rust=(.93,.25,.12),
               bone=(1.,.92,.69), dark=(.18,.19,.15), blue=(.17,.5,.70), ivory=(1.,.93,.68),
               reed=(.27,.67,.48), ink=(.13,.19,.14))
SUBJECTS = ('fish','foot','hand','bird','bearer','sprout')


def sacred_tree():
    """Tapering boughs cut as one silhouette. A recessed vein down each leaf."""
    out = []
    rng = random.Random(85)
    def polygon(*pts):
        out.append(('bone',0,pts))
    def limb(points):
        for (x,y,r),(u,v,t) in zip(points,points[1:]):
            d = math.hypot(u-x,v-y)
            a,b = (y-v)/d,(u-x)/d
            polygon((x+a*r,y+b*r),(u+a*t,v+b*t),(u-a*t,v-b*t),(x-a*r,y-b*r))
        for x,y,r in points[:-1]:
            polygon(*[(x+r*math.cos(i*math.pi/4),y+r*math.sin(i*math.pi/4)) for i in range(8)])
    def leaf(x,y,a,size):
        def at(t,w):
            return (x+size*(t*math.cos(a)-w*math.sin(a)),y+size*(t*math.sin(a)+w*math.cos(a))*.72)
        polygon(at(-.1,0),at(.24,.32),at(.61,.31),at(1.,0),at(.6,-.34),at(.26,-.29))
        out.append(('ochre',.81,(at(.06,0),at(.47,.035),at(.8,0))))
    limb([(50,18,7),(49,28,4.1),(51,44,3.4),(49,57,2.93),(51,72,2.1),(49,85,1.4),(51,94,.74)])
    for s in (-1,1):
        # Each pair of roots advances by a different number of steps.
        for j in range(5):
            x = 50+s*(3+j*9)
            z = 14+j*1.36+rng.uniform(-2,1)
            limb([(50,22+j*1.26,2.4),(x-s*2,z,1.66),(x,z-5,1.34),
                  (x+s*4,z-6,1.02),(x+s*4,4,.77),(x+s*6,2.4,.44)])
            limb([(x,z-4,1),(x-s*3,z-6,.72),(x-s*3,5,.46)])
        for j,(y,end) in enumerate(((28,41),(46,39),(61,40),(77,33))):
            y += rng.uniform(-1.8,1.8)
            v = y+rng.uniform(5.8,9.3)
            x = 50+s*end
            limb([(50,y,2.34),(50+s*11,v-1,2.02),(50+s*22,v+1,1.59),
                  (x-s*5,v,.99),(x,v+4,.63)])
            leaf(x,v+4,.65 if s>0 else 2.49,6)
            for i in range(3):
                t = 12+i*(end-17)/2
                u = 50+s*t
                for sign in (1,-1):
                    dy = rng.uniform(3.2,6.)*sign
                    X,Y = u+s*rng.uniform(-3,3),v+dy
                    limb([(u,v,1.),(X,Y,.66)])
                    angle = sign*math.pi/2+rng.uniform(-.23,.23)
                    for a in (-.74,.74):
                        leaf(X,Y,angle+a,rng.uniform(4.6,6.5))
        leaf(50,92,math.pi/2+s*.68,6.)
    return out


def drawing(name):
    """The same language is used for small marks, large panels and doors."""
    paths = []
    def pen(col, width, *points):
        paths.append((col,width,points))
    def oval(col,x,y,w,h):
        pen(col,0,*[(x+w*math.cos(t),y+h*math.sin(t)) for t in np.arange(16)*math.pi/8])
    if name == 'tree': return sacred_tree()
    elif name in ('serpent','river'):
        spine = [(7,27),(19,36),(19,56),(25,62),(48,62),(54,68),(54,80),(61,86),(81,86)]
        for c,w in (('bone',15),('rust',11),('jade',5)): pen(c,w,*spine)
        for y in (9,18):
            pen('jade',4,*[(x,y+3*math.sin(x*.31)) for x in range(5,97,3)])
        for x in range(27,49,5):
            pen('ochre',1.6,(x-1,59),(x+1,62),(x-1,65))
        for z in range(36,56,6):
            pen('ochre',1.7,(16,z),(19,z+2),(22,z))
        for j in range(5):
            x=49-j*6
            pen('rust',2.6,(x,73),(x-4,79),(x-2,92-j*2))
            pen('ochre',1.3,(x+1,73),(x-1,79),(x,89-j*2))
        pen('bone',0,(70,91),(95,89),(97,83),(77,79),(95,69),(92,64),(69,77))
        oval('ochre',76,86,4,5)
        oval('dark',76,86,2,3)
        oval('dark',92,86,1,1.6)
        pen('rust',1.7,(74,76),(91,67))
        for x in range(4):
            pen('bone',1.65,(64+x*5,36),(65+x*5,47),(64+x*5,56))
            oval('rust',64+x*5,57,1.38,3.5)
        for x in (82,87,92): pen('ochre',0,(x,81),(x+2,81),(x,77))
        for x in (32,40,75,83): pen('ochre',0,(x,22),(x-4,43),(x,36),(x+5,49))
        if name == 'river':
            # The full lintel adds the saw edge of the open jaw and its reflection.
            for x in (6,11,25,46,50,54,58,86,91,95):
                z = 37+x%7*4
                pen('reed',0,(x,19),(x-2,z-8),(x-4,z),(x+.8,z-6),(x+1,24),(x+4,z-11),(x+1.5,20))
                pen('ochre',0,(x,22),(x-1,z-6),(x+.2,z-8))
            for x in (11,32,52,72,92):
                pen('ivory',1.18,(x-8,13),(x-5,19),(x,22),(x+3,20),(x+2,17),(x,18))
            pen('ink',1.07,(73,82),(80,80),(95,82))
            pen('ink',1.11,(68,86),(73,91),(79,91),(83,88),(88,87))
            pen('ivory',.94,(69,84),(71,89),(75,93),(79,93),(84,89))
            for x in range(81,96,2):
                pen('ivory',0,(x,80),(x+1.68,80.5),(x+.94,73+x%3))
                pen('ivory',0,(x,76-(x-81)*.56),(x+1.75,75-(x-81)*.56),(x+1,79-(x-81)*.45))
            for x in range(26,58,5):
                pen('ivory',.94,(x,53),(x+2,56),(x+4,53))
            for x in range(52,70,4):
                pen('ochre',1.,(x,82),(x+2,86),(x,89))
            oval('ivory',75.6,87,.59,1.)
    elif name == 'fish':
        pen('rust',0,(6,24),(32,39),(50,28),(75,33),(94,49),(74,68),(47,73),(27,58),(6,77),(13,52))
        pen('ochre',4,(59,69),(52,49),(63,32))
        oval('bone',74,54,8,9)
        oval('dark',75,54,3,5)
        for x in (25,35,45): pen('jade',4,(x+5,61),(x,51),(x+5,41))
        for y in (37,47,57):
            pen('bone',1.8,(12,y-3),(27,50))
        for x in (31,41):
            for y in (42,49,56): oval('bone',x,y,2.2,2.4)
        pen('dark',1.6,(75,43),(84,45),(91,48))
    elif name in ('hand','foot'):
        foot = name == 'foot'
        oval('ochre',48,49,25,19)
        oval('ochre',53,26,14 if foot else 19,20)
        for j in range(5):
            x = 25+12*j
            if foot: oval('rust',x,79-3*j,6-j*.55,9-j*.8)
            else: pen('rust',8,(x,53),(x+(j-2)*5,90-5*(j-2)**2))
        for r in (9,15):
            pen('bone',2,*[(49+r*math.cos(a),42+r*math.sin(a)) for a in np.arange(.3,5.6,.34)])
        pen('dark',2,(49,49),(42,43),(48,36),(55,42),(50,44))
    elif name == 'bird':
        pen('jade',0,(6,88),(47,62),(80,72),(96,62),(75,58),(54,36),(18,8),(31,42))
        pen('bone',5,(15,73),(48,50),(63,58))
        oval('ochre',72,65,3,3)
        for i in range(3): pen('rust',4,(20+i*7,61-i*6),(6+i*7,45-i*6))
        for j in range(5):
            x=16+6*j
            pen('ochre',1.85,(x,80-3*j),(x+5,70-3*j),(x+12,66-3*j))
            pen('bone',1.9,(29+4*j,41),(22+5*j,17+4*j))
        pen('rust',2,(54,61),(67,66),(77,63))
        oval('dark',72,65,1.6,1.8)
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


def cut(m, subject, w, h, y, wet=True, course=0, count=1, invert=False, mirror=False, depth=.05, window=None):
    """Centre x at zero, z at the bottom of the selected horizontal course."""
    paths = drawing(subject) if isinstance(subject,str) else subject
    panel = sh.box(.01,100*course/count+.36,99.99,100*(course+1)/count-.36)
    if window is not None: panel = panel & sh.box(*window)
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
        col = np.array(PIGMENT[pigment] if wet else ((.44,.36,.24) if subject=="tree" and pigment!="bone" else (.89,.85,.75)))
        relief = depth*(1+.23*j)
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
            p = xyz(q,relief-depth*.18*(1-a))
            tint = (.6+.4*a)[...,None]*col
            patina = noise(p.reshape(-1,3),.187,13).reshape(a.shape)
            m.tris(SLAB,p,p[...,[0,2]]/2,tint*np.clip(.92+.35*patina,.59,1.08)[...,None])
        for poly in sh.get_parts(region):
            if poly.geom_type != 'Polygon': continue
            for ring in sh.get_rings(sh.orient_polygons(poly)):
                q = sh.get_coordinates(ring)
                v = np.stack((xyz(q,-.006),xyz(q,relief-depth*.18)))
                length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[0],axis=0),axis=1))]
                uv = np.stack((np.broadcast_to(length,v.shape[:2]),v[...,1]),axis=-1)*.63
                m.grid(SLAB,v,uv,col*.54,smooth=False)


def tablet(subject='fish', w=1.24, h=1.52, t=.18, wet=True, course=0, count=1,
           invert=False, mirror=False, seed=1, carving=None):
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
    cut(m,subject,w-7*d,h,0.,wet,course,count,invert,mirror,carving or min(.095,w*.048))
    if carving:
        # A paired surround of rushes and a second line of flight.
        paths = []
        for i in range(2):
            paths.append(('ochre',1.6,[(u,8+5*i+2*math.sin(u*.35)) for u in range(6,58,2)]))
        for u in (67,72,77,82,87,92):
            paths.append(('rust',0,((u-2,9),(u+1,28+(u%4)*4),(u+2,13))))
        for i in (0,1,2):
            paths.append(('bone',2,((51+13*i,91),(56+13*i,84),(63+13*i,92))))
        cut(m,paths,w-7*d,h,0.,wet,course,count,invert,mirror,carving*.58)
    m.solid((0,t/2,H/2),(w,t,H))
    return weather(m,damp=.21,green=.17)


def picture_gate(part='leaf',subject='fish',w=5.,h=3.8,opening=1.64,
                 head=2.45,t=.33,wet=True,invert=False):
    """Cut through a single picture. Only the leaf turns around its left jamb."""
    if not (0 < opening < w-.36 and 0 < head < h-.18):
        raise ValueError('leave stone above and beside the opening')
    lo,hi,b,z = dict(left=(-w/2,-opening/2,0,h),right=(opening/2,w/2,0,h),
                     lintel=(-opening/2,opening/2,head,h),
                     leaf=(-opening/2,opening/2,0,head))[part]
    window = (50+100*lo/w,100*b/h,50+100*hi/w,100*z/h)
    m,relief = Mesh(),Mesh()
    pivot = -opening/2 if part=='leaf' else 0.
    x = (lo+hi)/2-pivot
    block(m,(x,t/2,b),(hi-lo-.01,t,z-b-.01),ch=.018,tone=.69)
    cut(relief,subject,w,h,0.,wet=wet,invert=invert,depth=.072,window=window)
    m.add(relief,(-pivot,0,0))
    m.solid((x,t/2,(b+z)/2),(hi-lo-.01,t,z-b-.01))
    return weather(m,damp=.34,green=.17)
