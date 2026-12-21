"""Ray-traced working model of the plan. Roofs and planting are illustrative.
From repo root run python cities/thorn/blocks/massing.py. Requires Embreex,
Shapely 2.1+, numpy and Pillow. Coordinates in metres east, north, above sea.
"""
import json
from math import sin,cos,pi,tau,hypot
from shapely.affinity import scale as scale_plan
from pathlib import Path
from random import Random

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from PIL import Image
import shapely as sh
from shapely.geometry import shape

ROOT = Path(__file__).parent
INK = '493837'
GOLD = 'bc914c'
CREAM = 'd0b99a'
DARK = '695449'
BLUE = '3a596a'
LEAF = ['696e3a','404f36','838447','485d37','4d6945']
STONE = 'aa9782'
SEA = '2d5961'
rng = Random(91)
faces = []
colours = []


def face(pts, colour):
    for j in range(2,len(pts)):
        faces.append([pts[0],pts[j-1],pts[j]])
        colours.append(colour)


def bridge(a,b,c):
    for i in range(len(a)):
        face([a[i-1],a[i],b[i],b[i-1]],c)


def bulk(p,z,t,c,inset=0):
    """Exact lower contour. Taper towards each connected polygon's centroid."""
    for poly in sh.get_parts(p):
        if poly.area < 1.e-4: continue
        x,y = poly.centroid.coords[0]
        scale = 1-inset
        def cap(a,b):
            return (x+(a-x)*scale,y+(b-y)*scale,t)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            face([cap(*pt) for pt in list(tri.exterior.coords)[:3]],c)
        if z==t: continue
        for ring in [poly.exterior,*poly.interiors]:
            xy = list(ring.coords)[:-1]
            bridge([(a,b,z) for a,b in xy],[cap(a,b) for a,b in xy],c)


def rect(x,y,z,w,d,h,c,top=1.0):
    def ring(a,k):
        return [(x+i*w*k/2,y+j*d*k/2,a) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a,b = ring(z,1),ring(z+h,top)
    bridge(a,b,c)
    face(b,c)


def turned(x,y,z,profile,c,n=12):
    last = None
    for h,r in profile:
        row = [(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+h) for i in range(n)]
        if last: bridge(last,row,c)
        last = row
    face(last,c)


def tree(x,y,z,h):
    turned(x,y,z,[(0,h*.05),(.75*h,h*.025)],DARK,6)
    for _ in range(5):
        r = h*rng.uniform(.16,.26)
        turned(x+rng.uniform(-r,r),y+rng.uniform(-r,r),z+h*rng.uniform(.44,.68),
               [(0,.22*r),(.65*r,r),(1.49*r,.86*r),(1.91*r,.24*r)],rng.choice(LEAF),7)


def beacon(x,y,z,r,h,gilt=False):
    turned(x,y,z,[(0,r),(.66*h,.84*r),(h,.67*r)],CREAM)
    for i in (.38,.68,.97):
        a = r*(1.05-.33*i)
        turned(x,y,z+i*h,[(0,a),(.23,a)],BLUE if i>.8 else DARK)
    turned(x,y,z+h,[(.75*r*sin(i*pi/16),.72*r*cos(i*pi/16)) for i in range(8)],
           GOLD if gilt else BLUE,24)
    for i in range(12):
        a = i*tau/12
        for j in range(4):
            b = j*pi/8
            def pin(a,b):
                return (x+.734*r*cos(a)*cos(b),y+.734*r*sin(a)*cos(b),z+h+.767*r*sin(b))
            face([pin(a,b),pin(a+.045,b),pin(a+.045,b+pi/8),pin(a,b+pi/8)],GOLD)
        rect(x+.8*r*cos(a),y+.8*r*sin(a),z+.72*h,.13*r,.13*r,.15*h,INK,.58)
    turned(x,y,z+h+.69*r,[(0,.13*r),(.48*r,.02*r)],GOLD)


def tower(x,y,z,h=12,wings=True,turn=0):
    def pt(u,v,a):
        return (x+(u*cos(turn)-v*sin(turn))*h,y+(v*cos(turn)+u*sin(turn))*h,z+a*h)
    for side in [-1,1]:
        prev = None
        for i in range(13):
            a = i*.05
            u = side*.152*(1-(a/.6)**2)
            v = .186-a*.086
            row = [pt(j,k,a) for j,k in [(u,-v),(side*(.28-.15*a),-v),
                                          (side*(.28-.15*a),v),(u,v)]]
            if prev: bridge(prev,row,CREAM)
            prev = row
        for i in range(5):
            w = .033*i
            q = [pt(side*u,v,a) for u,a in [(.047+w*.5,.687),(.084+w*.5,.687),
                                              (.063+w*.5,.77)] for v in [-.144]]
            if i%2==0: face(q,INK)
        if wings:
            for j in range(4):
                u = .022+j*.044
                b = .87+.33*u
                row = [pt(side*a,-.017,d) for a,d in ((u,b),(u+.037,b+.018),
                                                       (u+.065,b+.078),(u,b+.06))]
                back = [pt(side*a,.017,d) for a,d in ((u,b),(u+.037,b+.018),
                                                      (u+.065,b+.078),(u,b+.06))]
                bridge(row,back,GOLD)
                face(row,GOLD)
                face(back,GOLD)
    for layer,w,c in [(.045,.393,DARK),(.113,.374,CREAM)]:
        for i in (-1,1):
            xx = x+cos(turn)*h*.215*i
            yy = y+sin(turn)*h*.215*i
            rect(xx,yy,z+h*layer,.148*h,.35*h,h*.06,c,.93)
    rect(x,y,z+.6*h,.38*h,.28*h,.22*h,CREAM,.81)
    rect(x,y,z+.812*h,.347*h,.272*h,.034*h,'943e35')
    rect(x,y,z+.846*h,.359*h,.284*h,.017*h,DARK)
    if wings: rect(x,y,z+.86*h,.068*h,.066*h,.082*h,GOLD,.76)


def palace(row,plan):
    p=shape(row['footprint'])
    bulk(p,1.3,row['z'],STONE)
    for i,layer in enumerate(plan['composition']['palace']['tiers']):
        g,z,t=shape(layer['footprint']),layer['floor'],layer['top']
        bulk(g,z,t,CREAM,.012)
        rim=g.difference(g.buffer(-.38,join_style=2))
        bulk(rim,t-.11,t+.8,CREAM)
        bulk(rim,t+.48,t+.68,'764a48')
        # Repeating slender recesses across the courtyard-facing fronts;
        # do not create an occupied roof beyond its measured tier.
        for poly in sh.get_parts(g):
            pts=list(poly.exterior.coords)
            for (x,y),(X,Y) in zip(pts,pts[1:]):
                d=hypot(X-x,Y-y)
                if d<5:continue
                for j in range(max(1,int(d/3.4))):
                    k=(j+.5)/max(1,int(d/3.4))
                    px,py=x+(X-x)*k,y+(Y-y)*k
                    rect(px,py,z+.55,.75,.75,min(2.2,t-z-.85),INK,.67)
        # Place trees on the measured residual terrace and not under volumes.
        if i<2:
            upper=shape(plan['composition']['palace']['tiers'][i+1]['footprint'])
            walk=g.difference(upper)
            for x in np.arange(g.bounds[0]+.7,g.bounds[2],4.1):
                for y in np.arange(g.bounds[1]+.8,g.bounds[3],4.1):
                    if walk.covers(sh.Point(x,y).buffer(.65)) and rng.random()>.42:
                        tree(x,y,t,2.7+rng.random()*1.1)
    for pylon in plan['composition']['palace']['pylons']:
        g=shape(pylon['footprint']); x,y=g.centroid.coords[0]
        tower(x,y,pylon['floor'],pylon['top']-pylon['floor'])


def shorehall(row,plan):
    """Measured 14 x 7 m hall mass, roof cap +13.4, joined storage range.
    Ordinary daylight visual proxy; detailed openings are illustrative.
    """
    q=plan['composition']['waterfrontHall']
    hall=shape(q['footprint']); p=shape(row['footprint'])
    annex=shape(q['occupiedAnnex']); z=q['floor']
    x,y=hall.centroid.coords[0]
    angle=q['axis_deg']*pi/180
    def pin(l,d,zz):
        return (x+l*cos(angle)-d*sin(angle),y+l*sin(angle)+d*cos(angle),zz)
    # All residual land is the raised court, easement, porter stations and
    # wet wall-foot drain; do not fill parcel to the height of the hall.
    bulk(p,.25,z,STONE)
    bulk(shape(q['parcelCourt']),z-.025,z+.025,'978474')
    bulk(annex,z,q['annexRoof']-.4,'8a735f')
    bulk(annex.buffer(.08),q['annexRoof']-.4,q['annexRoof'],'795746',.87)
    bulk(hall,z,9.58,'8e8375')
    # Recessed upper arches on the actual long east-facing wall; proxy panels.
    def band(l,d,L,D,Z,T,c):
        bridge([pin(a,b,Z) for a,b in [(l,d),(L,d),(L,D),(l,D)]],
               [pin(a,b,T) for a,b in [(l,d),(L,d),(L,D),(l,D)]],c)
        face([pin(a,b,T) for a,b in [(l,d),(L,d),(L,D),(l,D)]],c)
    for D in (-3.5,3.5):
        out=.06 if D>0 else -.06
        for i in (-5.2,-1.74,1.74,5.2):
            # Semicircular blind arches above curtain at upper clerestory.
            pts=[pin(i-.66,D+out,7.48),pin(i+.66,D+out,7.48)]
            pts.extend(pin(i+.66*cos(a),D+out,8.42+.66*sin(a)) for a in np.linspace(0,pi,13))
            face(pts,'493f35')
            for l in (i-.91,i+.91):
                band(l-.12,min(D,D+out*3),l+.12,max(D,D+out*3),6.9,9.37,CREAM)
        band(-7.05,min(D,D+out*3),7.05,max(D,D+out*3),9.2,9.58,'595248')
    roofz=9.58
    # Curved regional stone/tile roof from sampled cross-section, gable rises
    # held to the +13.4 envelope, muted wet stone rather than bright colour.
    N=24
    section=[(3.52*cos(k*pi/N),roofz+3.72*sin(k*pi/N)) for k in range(N+1)]
    a=[pin(-7.12,d,w) for d,w in section]; b=[pin(7.12,d,w) for d,w in section]
    for i in range(N):
        face([a[i],a[i+1],b[i+1],b[i]], '645e56' if i%2 else '797067')
    for l in (-7.12,7.12):
        face([pin(l,d,w) for d,w in section], '857666')
        for k in range(N):
            d,w=section[k]; D,W=section[k+1]
            face([pin(l,d,w-.22),pin(l,D,W-.22),pin(l,D,W),pin(l,d,w)],'b1a18b')
    # Tall stone arch motif at public hall's actual south doorway. This is
    # a massing panel, not a working portal or a clear collision opening.
    pts=[pin(-7.15,-1.4,z+.15),pin(-7.15,1.4,z+.15)]
    pts.extend(pin(-7.15,1.4*cos(a),z+4.8+1.4*sin(a)) for a in np.linspace(0,pi,20))
    face(pts,'443a32')
    for d in (-2.75,2.75):
        band(-7.21,d-.24,-6.9,d+.24,z,9.75,'796f64')
    band(-7.15,-3.5,-6.93,3.5,8.86,9.22,'918a72')
    band(-.15,-.17,.15,.17,13.28,q['roofTop'],GOLD)
    # Exact proposed court fittings; user approach remains a separate clear band.
    a=shape(q['courtFittings']['Covered public balance'])
    A,B,C,D=a.bounds
    for X in (A+.15,C-.15):
        for Y in (B+.15,D-.15):rect(X,Y,z,.2,.2,2.5,DARK)
    bulk(a,z+2.5,z+3.07,'8a5146',.96)
    bulk(a.buffer(-.35),z,z+.91,CREAM,.84)
    b=shape(q['courtFittings']['Porter bench'])
    X,Y=b.centroid.coords[0]
    rect(X,Y,z,.4,.48,.53,STONE)
    bulk(b,z+.48,z+.67,'8a6b54')



def house(key,row,plan):
    if key=='ThornPalace':
        palace(row,plan)
        return
    if key=='StoneMarket':
        shorehall(row,plan)
        return
    p = shape(row['footprint'])
    if key in plan['composition']['merchantTrial']['setbackRectangles']:
        d=plan['composition']['merchantTrial']['setbackRectangles'][key]
        lo,hi=(shape(d[k]) for k in ('lowerFootprint','upperFootprint'))
        z,lt,ht=(d[k] for k in ('floor','lowerRoofCap','upperRoofCap'))
        # Conservative trial rectangles; residual lot is a low provisional
        # court. No extra roof/cap above the tested envelopes.
        bulk(p,1.3,z,STONE)
        bulk(lo,z,lt,CREAM)
        bulk(hi,lt,ht,CREAM)
        for g,h in ((lo,lt),(hi,ht)):
            bulk(g.difference(g.buffer(-.28)),h-.48,h,DARK)
            x,y=g.centroid.coords[0]
            rect(x,g.bounds[1],h-2.3,.98,.5,1.51,INK,.8)
        return
    a,b,c,d = p.bounds
    x,y = sh.maximum_inscribed_circle(p,tolerance=.15).coords[0]
    w,l = c-a,d-b
    r = p.boundary.distance(sh.Point(x,y))
    style = row['style']
    z,h = row.get('z',2.4),row.get('height',7)
    t = z+h
    timber = style in ('tile','timber','imperial','reed') or key in ('OldKeep','MerchantHall')
    bulk(p,1.3,z,STONE)
    bulk(p,z,t,rng.choice(['af9275','c19d7b','b18e6d'] if timber else
                          ['d8ba95','d5b694','ebd4b3']),0 if timber else .061)
    if not timber:
        bulk(p.buffer(.15),z+.65,z+.89,'93765d')
        bulk(p.buffer(.21),z-.48,z-.03,'d0b78f')
        rim=scale_plan(p,.972,.972,origin='centroid')
        bulk(rim,t-.72,t-.42,'874137')
    if timber:
        shade = 'ad8d54' if style=='reed' else rng.choice(['895042','665448','975d41','8f6148'])
        # Hips follow the plan. Long plots get a run of cross ridges.
        bulk(p,t,t+.24,DARK)
        along = w>l
        n = max(1,round(max(w,l)/7.6))
        for i in range(n):
            u,v = (i/n* (w if along else l),(i+1)/n*(w if along else l))
            part = p.intersection(sh.box(a+u,b,a+v,d) if along else sh.box(a,b+u,c,b+v))
            for g in sh.get_parts(part):
                if g.area<3: continue
                ll,bb,rr,tt = g.bounds
                # Cross ridge at each party cut, including long returns.
                panels = max(1,round(min(l,w)/10.6))
                for j in range(panels):
                    ya,yb = j/panels,(j+1)/panels
                    mask = (sh.box(ll,bb+(tt-bb)*ya,rr,bb+(tt-bb)*yb) if along else
                            sh.box(ll+(rr-ll)*ya,bb,ll+(rr-ll)*yb,tt))
                    for piece in sh.get_parts(g.intersection(mask)):
                        if piece.area<.1:continue
                        colour = rng.choice([shade,shade,'b9885b' if style=='reed' else '825344'])
                        rise = min(4, .44*min(rr-ll,tt-bb))
                        bulk(piece,t+.24,t+.24+rise,colour,.87)
                        if piece.area>37:
                            mx,my=piece.representative_point().coords[0]
                            rect(mx,my,t+.18,.79,.94,rise+.56,STONE)
                            rect(mx,my,t+.74+rise,.96,1.08,.24,DARK)
        bulk(p.buffer(.12),t-.72,t-.54,DARK)
        if key=='OldKeep':
            for u in (-1,1):
                rect(x+u*.69*r,y,t-2,4,4,6.7,STONE)
                rect(x+u*.69*r,y,t+4.7,4.6,4.6,2.7,shade,.18)
    else:
        cap = scale_plan(p,.962,.962,origin='centroid')
        bulk(cap,t,t+.3,DARK)
        bulk(cap.difference(cap.buffer(-.38,join_style=2)),t+.3,t+1,CREAM)
        crowns=[v for v in plan['composition']['shrine']['crowns'] if v['host']==key]
        if crowns:
            for d in crowns:
                cx,cy=d['centre']
                beacon(cx,cy,t+.3,d['radius'],d['shaft'],d['cap']=='gold dome')
        elif key=='Riana':
            # Separate shrine, a lower carved arch under the palace skyline.
            tower(x,y,t+.25,min(5.4,2.3*r),False)
        elif key=='Vicecanons':
            # Tested low envelope and retained upper setback: do not add a
            # second tall tower in front of the palace.
            pass
        elif r>2:
            rect(x,y,t+.27,1.34*r,1.38*r,2.6,CREAM,.85)
            rect(x,y,t+2.82,1.2*r,1.25*r,.38,'7f4840')
            tree(x-r*.66,y-r*.67,t+.35,3.6)
            if r>3.0:
                rect(x,y-r*.64,t+2.61,r*1.32,2.1,.48,'9a2f42',.58)
                tree(x+r*.64,y+r*.38,t+.35,3.02)
    for g in sh.get_parts(p):
        if g.area<.1: continue
        pts = list(g.exterior.coords)
        for (u,v),(q,s) in zip(pts,pts[1:]):
            length = hypot(q-u,s-v)
            if length<3.8:continue
            m = max(1,int(length/3.3))
            for j in range(m):
                k = (j+.5)/m
                px,py=u+(q-u)*k,v+(s-v)*k
                rect(px,py,t-2.4,.56,.56,1.35,INK,.85)
                if h>6.3:rect(px,py,z+.5,.71,.74,2.34,INK,.68)
                if not timber and j%2==0:
                    rect(px,py,z+3.7,2.75,2.42,.54,rng.choice(['8e3a40','cb873f','8f433f']),.62)


def trace(width,height,span,centre,direction=(-.30,1.,-.73)):
    """Orthographic projection. Ray cast shadow and directional sky visibility."""
    scene = EmbreeScene()
    pts = np.array(faces,dtype='f')
    obj = TriangleMesh(scene,pts)
    def unit(x):
        return (x/np.maximum(1.e-7,np.linalg.norm(x,axis=-1,keepdims=True))).astype('f')
    normals = unit(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]))
    colours_rgb = np.array([list(bytes.fromhex(v)) for v in colours],dtype='f')
    forward = unit(np.array(direction))
    right = unit(np.cross(forward,[0,0,1]))
    up = np.cross(right,forward)
    sun = unit(np.array([-.67,-.49,.81]))
    rgb = np.zeros((height,width,3),dtype='uint8')
    for start in range(0,height,68):
        y,x = np.mgrid[start:min(height,start+68),:width]
        rays = np.tile(forward,(x.size,1))
        at = np.array(centre)-400*forward+span/width*((x.ravel()[:,None]-width/2)*right+
                                                     (height/2-y.ravel()[:,None])*up)
        hits = scene.run(at.astype('f'),rays,output=1)
        ids = hits['primID']
        assert (ids>=0).all()
        n = normals[ids]
        n[(n@forward)>0]*=-1
        origins = (at+hits['tfar'][:,None]*rays+.007*n).astype('f')
        light = scene.run(origins,np.tile(sun,(len(n),1)))<0
        ao = np.zeros(len(n))
        for i in range(7):
            v = unit(np.array([cos(i*2.4),sin(i*2.4),.41+.183*i]))
            r = scene.run(origins,unit(v+.58*n),output=1)
            ao += np.where(r['geomID']<0,1.,np.minimum(1,r['tfar']/9))/7
        base = colours_rgb[ids]
        wash = np.clip((hits['tfar']-369)/650,0,.27)
        sea = origins[:,2]<.05
        xx,yy = origins[:,0],origins[:,1]
        base[sea] *= (1+.04*np.sin(xx*.57+yy*4)+.037*np.sin(yy*9+np.sin(xx)))[sea,None]
        tone = (.39+.39*ao[:,None])*[.93,.993,1.08]+(.62*light*np.maximum(0,n@sun))[:,None]*[1.12,.971,.78]
        colour = base*tone*(1-wash[:,None])+[181,190,184]*wash[:,None]
        rgb[start:start+len(x)] = np.clip(colour,0,255).reshape(*x.shape,3)
    return Image.fromarray(rgb)


def build(plan):
    rng.seed(91)
    faces.clear()
    colours.clear()
    rect(0,0,-2,1200,1200,2,SEA)
    shore = shape(json.loads((ROOT.parent/'terrain/coast.json').read_text())['land'])
    bulk(shore.intersection(sh.box(-320,-290,180,140)),0,1.78,'77794d')
    fields = json.loads((ROOT.parent/'fields/network.json').read_text())
    for bed in fields['plots']:
        a,b,c,d = bed['bounds']
        bulk(sh.box(a,b,c,d),1.79,1.86,'557573')
        for i in range(round((c-a)/1.12)):
            rect(a+.54+i*1.12,(b+d)/2,1.87,.8,d-b-.64,.24,rng.choice(['8c8b49','a69854','928e56']))
    for path in fields['paths']:
        p = sh.LineString(path['xy']).buffer(path['width']/2)
        bulk(p,1.78,1.96,'baa17b')
    wall = shape(plan['wall'])
    bulk(wall,1.72,8.73,'c2a685')
    bulk(wall,8.73,9.09,'824a41')
    bulk(wall,9.09,9.34,CREAM)
    from district import CITY
    for i in range(int(CITY.length/2.2)):
        x,y = CITY.exterior.interpolate(2.2*i).coords[0]
        if wall.distance(sh.Point(x,y))<.12:
            if i%4==0 and CITY.exterior.distance(sh.Point(x,y))<.2:
                rect(x,y,2.23,.66,.78,6.87,'9a836c',.65)
            rect(x,y,9.18,.74,.74,.86,CREAM,.73)
            rect(x,y,9.91,.68,.68,.16,DARK)
    for x,y in list(CITY.exterior.coords)[:-1]:
        if any(hypot(x-u,y-v)<7 for u,v in plan['gates'].values()):continue
        rect(x,y,1.75,5,5,9.5,CREAM,.685)
        rect(x,y,10.63,3.71,3.71,.4,'8c3a36')
        rect(x,y,11.24,3.82,3.82,.34,DARK)
        rect(x,y-1.87,9.61,.48,.49,.8,INK)
    for key,(x,y) in plan['gates'].items():
        tower(x,y,2.4,15,False,-.47 if key=='Coldbrine' else pi/2)
    for _,res in plan.get('outer_reserves',{}).items():
        pier = shape(res)
        bulk(pier,.59,2.4,'896747')
        a,b,c,d = pier.bounds
        for x in np.arange(a+.52,c,3):
            for y in (b+.3,d-.3):
                turned(x,y,0,[(0,.21),(2.91,.21)],DARK,7)
        x,y = c+3.8,(b+d)/2
        for side in (-1,1):
            pts = [(x+side*h,y+k) for h,k in [(0,-9),(2.4,-5),(2.5,3),(1.46,7),(0,9)]]
            bridge([(u,v,.05) for u,v in pts],[(u,v,2.56) for u,v in pts],DARK)
            face([(u,v,2.56) for u,v in pts],'bb9260')
        turned(x,y,2.56,[(0,.19),(14,.086)],DARK,7)
        face([(x,y,15.95),(x-2,y+6,5),(x-.31,y+.31,5)],CREAM)
        face([(x,y,14.5),(x+2,y-6,4),(x+.31,y-.31,4)],'a54f34')
    # Four authored joined stilt units with continuous inner pedestrian deck.
    annex=plan['waterfront']
    deck=shape(annex['deck'])
    bulk(deck,2.08,2.4,'947052')
    for y in np.arange(deck.bounds[1]+.55,deck.bounds[3],2.7):
        for x in (-12.5,-9.6,-5.1):
            turned(x,y,0,[(0,.24),(2.25,.19)],DARK,7)
    for j,d in enumerate(annex['dwellings'].values()):
        g=shape(d['footprint'])
        x,y=g.centroid.coords[0]
        bulk(g,2.4,5.8,'a58b65')
        bulk(g.buffer(.16),5.8,7.95,'a18a61' if j%2 else '8d7955',.81)
        rect(g.bounds[0]-.03,y,2.4,.19,1.27,2.1,INK)
        # The hull, mooring and real water depth are not yet assigned.
        x=g.bounds[2]+2.3
        rim=[(x+u,y+v,.84) for u,v in [(0,-3.2),(1,-1.3),(.93,1.5),(0,3.65),(-.93,1.5),(-1,-1.3)]]
        bridge([(x+.67*(u-x),y+.8*(v-y),0) for u,v,_ in rim],rim,'a97f4f')
        face(rim,DARK)
        for a in (-1,1):rect(x,y+a,.84,1.82,.42,.16,'b78e5e')
    # A separate hilltop fort at the registered rise. Stepped bands indicate
    # terrain volume only; use terrain/revision for the real sampled slopes.
    fort=plan['composition']['fort']
    pad=shape(fort['plateau'])
    for i in range(7):
        spread=14-2*i
        terrain=pad.buffer(spread,join_style=1).intersection(shore)
        bulk(terrain,1.78+1.19*i,1.78+1.19*(i+1),'78775a')
    base=fort['datum']; f=shape(fort['footprint'])
    bulk(pad,1.78+1.19*7,base,'898369')
    wall=f.difference(f.buffer(-1.8)).difference(sh.box(-267,-37,-263,-33)).difference(sh.box(-227,-37,-223,-33))
    bulk(wall,base,base+6.6,'aaa08d')
    bulk(f.buffer(-1.8),base-.1,base,'777064')
    for x in (-263,-227):
        for y in (-53,-17):
            rect(x,y,base,5.1,5.1,8.4,STONE)
            rect(x,y,base+8.4,5.5,5.5,2.2,'875744',.18)
    for x,y,w,l,h in [(-245,-21,27,8,7.4),(-245,-50,27,7,5.9),(-255,-35,8,12,5),(-235,-35,7,12,5)]:
        rect(x,y,base,w,l,h,CREAM)
        rect(x,y,base+h,w+.4,l+.4,2.1,'895544',.12)
    route=sh.LineString(fort['tollRoad']).buffer(2.9)
    bulk(route,1.78,1.99,'b69e81')
    for key,row in plan['spaces'].items():
        p = shape(row['footprint'])
        t = row.get('z',dict(Hearing=19.2,StepsWest=6.6,StepsEast=6.6,
                           CourtWest=15,CourtEast=15,RecordLane=16).get(key,2.4))
        if key=='ShrineCourt':
            turned(-33,-55,t,[(0,4.62),(.66,4.35)],CREAM,20)
            turned(-33,-55,t+.667,[(0,3.92),(.02,3.92)],SEA,20)
            rect(-33,-55,t+.73,1.03,9.3,.38,DARK)
        if key=='Bridge':
            for side in (-1,1):
                for a in range(-10,37,7):
                    rect(a,-94+side*2.8,t,.57,.57,1.76,DARK)
                    rect(a,-94+side*2.8,t+1.76,.59,.59,.39,GOLD)
                rect(12,-94+side*2.8,t+.7,50,.29,.27,DARK)
            for a in range(-10,37,7): rect(a,-94,0,1.75,6,t+.09,STONE)
            bulk(p,t-.47,t,'ae8a63')
        elif key!='ClaimsStair':
            # Indicate stepped shelves bordering the major ascent. These
            # are diagrammatic surfaces, not a grade or navmesh acceptance.
            if key in ('Petitioners','Votive','TempleWalk','PalaceReturn','UpperPass','CrownLane'):
                for lo,hi,z in [( -300,-100,2.4),(-100,-90,4.0),(-90,-80,6.6),(-80,-70,10.8),(-70,-60,15),(-60,300,19.2)]:
                    section=p.intersection(sh.box(-400,lo,400,hi))
                    if section.area>1.e-5:bulk(section,1.47,z,'b3aa94')
            else:
                bulk(p,1.47,t,rng.choice(['ad9e8c','b49e86','b7ab97']))
    stair = plan['ClaimsStair']
    x,y,z=stair['start']
    front = y
    width = stair['width']
    for start in stair['flight_start_north']:
        rect(x,(front+start)/2,1.5,width,start-front,z-1.5,STONE)
        for i in range(stair['risers_per_flight']):
            z+=stair['rise']
            front=start+(i+1)*stair['going']
            rect(x,front-stair['going']/2,1.46,width,stair['going'],z-1.46,'b29a7c' if i%3==0 else 'c2ae95')
            for s in (-1,1):
                rect(x+s*(width/2-.24),front-stair['going']/2,z,.5,stair['going'],.57,CREAM)
        for s in (-1,1):
            rect(x+s*3.73,front,z,.89,.89,2.4,DARK,.62)
            turned(x+s*3.73,front,z+2.4,[(0,.31),(.56,.78),(.68,.81)],GOLD)
    rect(x,(front+stair['end'][1])/2,1.5,8,stair['end'][1]-front,z-1.5,STONE)
    for key,row in plan['plots'].items():
        house(key,row,plan)
    # Bonded cargo stacks and paired mooring piles break up the long
    # quay. This is a density diagram, with the lane width to be proven.
    for y in range(-88,-40,4):
        for x in (58.47,59.55):
            rect(x,y,2.4,1.02,1.33,1.13 if x>59 else 1.78,'996945')
            rect(x,y,3.43 if x>59 else 4.08,1.05,1.34,.13,DARK)
        turned(60,y+1.48,0,[(0,.26),(3.42,.26)],DARK,7)
    stall = shape(plan['CardruhnStall']['reserve'])
    bulk(stall,2.4,3.44,DARK)
    bulk(stall,5.14,5.92,'853642',.38)
    for x,y in list(stall.exterior.coords)[:-1]:
        rect(x,y,2.4,.14,.14,2.86,DARK)
    for x,y in [(-75,-107),(-75,-112),(-71,-116),(-63,-116),(-53,-113),(-53,-108),
                (-33,-98),(-30,-90),(-26,-90),(-23,-99),(-106,-110),(-98,-111)]:
        for i in (-1,1):
            rect(x+i*1.76,y,2.4,.14,.14,3.48,DARK)
        rect(x,y,5.52,4.24,3,.76,rng.choice(['a43238','bc6c31','6f2542','cd8743']),.68)
    for x,y in [(-74,-105),(-77,-114),(-98,-117),(-105,-117),(-111,-107),(-139,-82),
                (-128,-92),(-28,-55),(-33,-48),(-25,-98),(-40,-56),(-38,-96)]:
        tree(x,y,9.02 if y in (-55,-48,-56) else 2.4,rng.uniform(4.5,7.5))
    turned(-102,-113,2.42,[(0,3.8),(.77,3.72)],CREAM,24)
    turned(-102,-113,3.19,[(0,3.1),(.04,3.1)],SEA,24)
    turned(-102,-113,3.23,[(0,.8),(2.3,.38),(2.58,1.4)],DARK)
    stx,sty=plan['composition']['marketStele']['centre']
    rect(stx,sty,2.4,3,3,7.9,'554e40',.55)
    for _ in range(12):
        tree(stx+rng.uniform(-1,1),sty+rng.uniform(-1,1),2.42,rng.uniform(3,7))
    for i in range(220):
        x,y=rng.uniform(-65,22),rng.uniform(-176,-104)
        if shore.contains(sh.Point(x,y)) and CITY.distance(sh.Point(x,y))>3:
            tree(x,y,1.75,rng.uniform(1.7,6.2))
    # The Hist retains the ground around the trunk. The grove dots and
    # orchard trees illustrate scale, without assigning a planting count.
    hx,hy = plan['Hist']
    tree(hx,hy,1.79,25)
    for a in np.arange(0,tau,tau/9):
        tree(hx+cos(a)*5,hy+sin(a)*5,1.79,rng.uniform(11,18))
    for a in np.arange(0.,CITY.length,3.6):
        x,y = CITY.exterior.interpolate(a).coords[0]
        if wall.distance(sh.Point(x,y))<.18 and shore.contains(sh.Point(x,y)):
            for _ in range(4):
                turned(x+rng.uniform(-1,1),y+rng.uniform(-1,1),2.42,
                       [(0,.3),(1.52,1.16),(2.74,.67)],rng.choice(LEAF))
            if rng.random()<.32:
                for _ in range(5):
                    turned(x+rng.uniform(-.81,.81),y+rng.uniform(-.81,.81),rng.uniform(4.3,6.3),
                           [(0,.21),(1.2,.89),(1.76,.6)],rng.choice(['9c3b52','833747','6d5c36']))
    for _ in range(2000):
        x,y = rng.uniform(-255,123),rng.uniform(-217,60)
        if pad.buffer(19).contains(sh.Point(x,y)):continue
        if shore.contains(sh.Point(x,y)) and (x<-201 or y>-17 or
              (x<-104 and y>-120 and CITY.distance(sh.Point(x,y))>6)):
            tree(x,y,1.77,rng.uniform(2.4,8.1))


if __name__=='__main__':
    build(json.loads((ROOT/'district.json').read_text()))
    image = trace(2340,1460,270,(-53,-94,11),direction=(-.32,1.,-.79))
    image.resize((1800,1123),Image.Resampling.LANCZOS).save(ROOT/'massing.png')
    image = trace(1900,1188,396,(-104,-98,8),direction=(-.18,1.,-.8))
    image.resize((1520,950),Image.Resampling.LANCZOS).save(ROOT/'regional.png')
    image=trace(1900,1188,152,(-18,-82,8),direction=(-1.,.34,-.73))
    image.resize((1520,950),Image.Resampling.LANCZOS).save(ROOT/'eastern.png')
