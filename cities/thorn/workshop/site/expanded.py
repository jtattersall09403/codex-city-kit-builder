"""Replay from the workshop root with python PATH/expanded.py --out work/thorn-expanded.
District-only L1 proportion and style diagnostic. No game export or city assembly.
"""
import argparse
from hashlib import sha256
import json
from math import pi, tau, hypot, cos, sin
from pathlib import Path
import sys

import numpy as np
import shapely as sh
from shapely.geometry import shape

def setup(site_root):
    # Each pass imports the staged survey as an isolated private package.
    # Avoid pulling in an unrelated kit's "terrain" or "district" modules.
    from importlib import import_module
    from types import ModuleType
    global SITE,ROOT,m,district,Relief,GRID,roof,REPORT
    SITE=Path(site_root).resolve()
    ROOT=SITE/'blocks'
    if not (ROOT/'district.json').is_file():
        raise ValueError('Expected a Thorn site root containing blocks/district.json')
    prefix='_thorn_survey_'+sha256(str(SITE).encode()).hexdigest()[:16]
    if prefix not in sys.modules:
        package=ModuleType(prefix)
        package.__path__=[str(SITE)]
        sys.modules[prefix]=package
    district=import_module(prefix+'.blocks.district')
    m=import_module(prefix+'.blocks.massing')
    relief=import_module(prefix+'.terrain.revision.relief')
    Relief,GRID=relief.Relief,relief.GRID
    local=prefix+'_roof'
    package=ModuleType(local)
    package.__path__=[str(Path(__file__).resolve().parent)]
    sys.modules[local]=package
    roof=import_module(local+'.roof_geometry').roof
    for name in ('face','rect','bulk','turned','bridge','tree','tower','INK','DARK',
                 'STONE','BLUE','CREAM','GOLD','SEA','LEAF','rng','faces','colours'):
        globals()[name]=getattr(m,name)
    REPORT={'groups':{},'roof':{}}


def cut_fields(triangles):
    """Display the proposed basin cuts as distinct overlays.
    Retain every surviving LAND edge on the source NW-SE plane.
    """
    beds=json.loads((SITE/'fields/network.json').read_bytes())['plots']
    cut=sh.union_all([sh.box(*b['bounds']) for b in beds])
    sh.prepare(cut)
    plan=sh.polygons(triangles[:,:,:2])
    affected=sh.intersects(cut,plan)
    source=triangles[affected]
    pieces=sh.difference(plan[affected],cut)
    parts,which=sh.get_parts(sh.constrained_delaunay_triangles(pieces),return_index=True)
    xy=sh.get_coordinates(parts).reshape(-1,4,2)[:,:3]
    coeff=np.linalg.solve(np.concatenate((source[:,:,:2],np.ones((len(source),3,1))),axis=2),source[:,:,2:])
    height=np.concatenate((xy,np.ones((*xy.shape[:2],1))),axis=2)@coeff[which]
    interpolated=np.concatenate((xy,height),axis=2)
    result=np.concatenate((triangles[~affected],interpolated))
    loss=sh.area(plan[affected]).sum()-sh.area(parts).sum()
    if abs(loss-cut.area)>1.e-5:
        raise ValueError('Field extent outside LAND')
    REPORT['fieldDisplayCutM2']=float(loss)
    return result


CAMERAS={
    'regional':(1520,950,396,(-104,-98,8),(-.18,1.,-.80)),
    'city':(1800,1123,270,(-53,-94,11),(-.32,1.,-.79)),
    'eastern':(1520,950,152,(-18,-82,8),(-1.,.34,-.73)),
}


def mark(label):
    REPORT['groups'][label]=len(faces)


def terrain(r,field_cuts):
    """Use the quantised north-up revision at native spacing. NW to SE diagonal."""
    u=(r.east>=-365)&(r.east<=165)
    v=(r.north>=-310)&(r.north<=123)
    x,y=np.meshgrid(r.east[u],r.north[v])
    h=r.z[v][:,u]/70
    grid=np.stack([x,y,h],axis=-1)
    quads=np.stack((grid[:-1,:-1],grid[1:,:-1],grid[1:,1:],grid[:-1,1:]),axis=2)
    tris=quads.reshape(-1,4,3)[:,[[0,1,2],[0,2,3]]].reshape(-1,3,3)
    tris=tris[tris[:,:,2].max(1)>0]
    REPORT['fieldDisplayCutM2']=0.
    if field_cuts:
        tris=cut_fields(tris)
    centres=tris.mean(1)
    steep=np.ptp(tris[:,:,2],axis=1)>.92
    tone=np.where(steep,'89745a',np.where(centres[:,2]<.65,'807852','74824e'))
    faces.extend(tris)
    colours.extend(tone.tolist())
    REPORT['terrain']=dict(window=[x.min(),y.min(),x.max(),y.max()],
                            samples=int(h.size),step=GRID,triangles=len(tris),changedSamples=int(r.change.sum()),
                            diagonal='NW-SE',source=r.info['source'],pinned=bool(r.info['pinned']),
                            gridSHA=sha256(r.z.astype('<i2').tobytes()).hexdigest())


def road(r,points,width,material,lift):
    """Offset a survey polyline across a measured height field at 0.6 m stations."""
    line=sh.LineString(points)
    s=np.linspace(0,line.length,int(np.ceil(line.length/.6))+1)
    q=sh.get_coordinates(sh.line_interpolate_point(line,s))
    tangent=np.gradient(q,axis=0)
    normal=tangent[:,::-1]*[-1,1]/np.linalg.norm(tangent,axis=1)[:,None]
    for start,end in zip((-width/2,0),(0,width/2)):
        def edged(k):
            xy=q+k*normal
            return np.column_stack((xy,r(*xy.T)+lift))
        left,right=edged(start),edged(end)
        for j in range(1,len(q)):
            face([left[j-1],left[j],right[j],right[j-1]],material)


def fields(r,field_cuts):
    network=json.loads((SITE/'fields/network.json').read_bytes())
    # Show the design planting and standing water at each recorded elevation.
    # No implicit corrective cut into the protected terrain.
    plots={}
    for bed in network['plots']:
        a,b,c,d=bed['bounds']
        level=bed['water']
        basin=sh.box(a,b,c,d)
        bulk(basin,bed['bed'],level,'476966')
        if field_cuts:
            edge=np.asarray(sh.segmentize(basin,.52).exterior.coords)[:-1]
            relief=r(*edge.T)
            bank=np.maximum(level+.04,relief)
            bridge(np.column_stack((edge,np.minimum(relief,bed['bed'])-.03)),
                   np.column_stack((edge,bank)),'726147')
            inset=basin.buffer(-.27,join_style=2)
            bulk(basin.difference(inset),level,level+.05,'93804a')
        for i in range(round((c-a)/1.12)):
            rect(a+.54+i*1.12,(b+d)/2,level+.005,.80,d-b-.64,.29,
                 rng.choice(['929548','aa9e51','889847']))
        x,y=np.meshgrid(np.arange(a,c,.5),np.arange(b,d,.5))
        plots[bed['id']]=dict(water=level,fractionTerrainAboveWater=float(np.mean(r(x,y)>level)))
    for p in network['paths']:
        road(r,p['xy'],p['width'],'b79766',.085)
    for w in network['water']:
        if w['width']<=0: continue
        for start,end in zip(w['xyz'],w['xyz'][1:]):
            P,Q=np.asarray(start,float),np.asarray(end,float)
            dx,dy=(Q-P)[:2]
            if hypot(dx,dy)<1e-7: continue
            n=np.asarray([-dy,dx,0.])*(w['width']*.5/hypot(dx,dy))
            face([P-n,Q-n,Q+n,P+n],'426764')
    REPORT['fieldSurvey']=plots


def roof_limits(p):
    """Evaluate the expanded massing height convention without emitting hips.
    Retain roof and separate chimney maxima as two distinct constraints.
    """
    a,b,c,d=p.bounds
    w,l=c-a,d-b
    along=w>l
    n=max(1,round(max(w,l)/7.6))
    peak,limit=.24,.24
    flues=[]
    for i in range(n):
        u,v=(i/n*(w if along else l),(i+1)/n*(w if along else l))
        part=p.intersection(sh.box(a+u,b,a+v,d) if along else sh.box(a,b+u,c,b+v))
        for g in sh.get_parts(part):
            if g.area<3:continue
            ll,bb,rr,tt=g.bounds
            panels=max(1,round(min(l,w)/10.6))
            for j in range(panels):
                ya,yb=j/panels,(j+1)/panels
                mask=(sh.box(ll,bb+(tt-bb)*ya,rr,bb+(tt-bb)*yb) if along else
                      sh.box(ll+(rr-ll)*ya,bb,ll+(rr-ll)*yb,tt))
                for piece in sh.get_parts(g.intersection(mask)):
                    if piece.area<.1:continue
                    rise=min(4.,.44*min(rr-ll,tt-bb))
                    peak=max(peak,.24+rise)
                    if piece.area>37:
                        limit=max(limit,.98+rise)
                        x,y=piece.representative_point().coords[0]
                        if p.covers(sh.box(x-.48,y-.54,x+.48,y+.54)):
                            flues.append((x,y,rise))
    return peak,max(limit,peak),flues


def cover(key,style,p,wall,cap,limit):
    stream,tones,n,k=roof(key,style,p,wall,cap,limit)
    projected=sh.polygons(stream[:k,:,:2])
    union=sh.union_all(projected,grid_size=1.e-7)
    delta=sh.symmetric_difference(p,union,grid_size=1.e-7).area
    assert abs(sh.area(projected).sum()-p.area)<1.e-5 and delta<1.e-5
    assert sh.covers(p.buffer(1.e-6),sh.points(stream[:,:,:2].reshape(-1,2))).all()
    assert stream[:k,:,2].max()<=cap+1.e-6 and stream[:,:,2].max()<=limit+1.e-6
    REPORT['roof'][key]=dict(style=style,ridges=n,area=p.area,xorArea=delta,wall=wall,
            roofCap=cap,topLimit=limit,roofTop=stream[:k,:,2].max(),highestDetail=stream[:,:,2].max())
    faces.extend(stream)
    colours.extend(tones)
    return union


def parcel(key,row,plan):
    style=row['style']
    if style not in ('reed','tile','timber') or key in plan['composition']['merchantTrial']['setbackRectangles']:
        m.house(key,row,plan)
        return
    p=shape(row['footprint'])
    z,h=row['z'],row['height']
    t=z+h
    bulk(p,.35,z,STONE)
    tint={'tile':'b59671','timber':'9b795a','reed':'b89157'}[style]
    bulk(p,z,t-.32,tint)
    bulk(p,t-.12,t,tint)
    bulk(p,t-.32,t-.12,'60422e')
    peak,limit,flues=roof_limits(p)
    cover(key,style,p,t,t+peak,t+limit)
    if style!='reed' and key!='MerchantHall':
        for x,y,rise in flues:
            rect(x,y,t+.18,.79,.94,rise+.56,STONE)
            rect(x,y,t+.74+rise,.96,1.08,.24,DARK)
    for poly in sh.get_parts(p):
        xy=list(poly.exterior.coords)
        for (u,v),(q,s) in zip(xy,xy[1:]):
            length=hypot(q-u,s-v)
            if length<2.95: continue
            count=max(1,int(length/3.2))
            for j in range(count):
                f=(j+.5)/count
                px,py=u+(q-u)*f,v+(s-v)*f
                rect(px,py,t-2.42,.58,.58,1.26,INK,.88)
                if h>6.3:rect(px,py,z+.48,.75,.75,2.21,INK,.76)
                if style in ('reed','timber'):
                    px,py=u+(q-u)*j/count,v+(s-v)*j/count
                    rect(px,py,z,.24,.24,h,'5b3f2e')
                    for band in (z+.42,t-1.17):
                        rect(px,py,band,.28,.28,.17,'b0945e')


def annexes(plan):
    annex=plan['waterfront']
    deck=shape(annex['deck'])
    bulk(deck,2.08,2.4,'947052')
    for y in np.arange(deck.bounds[1]+.55,deck.bounds[3],2.7):
        for x in (-12.5,-9.6,-5.1):
            turned(x,y,0,[(0,.24),(2.25,.19)],DARK,7)
    lots={key:shape(row['footprint']) for key,row in annex['dwellings'].items()}
    projections=[]
    for key,g in lots.items():
        row=annex['dwellings'][key]
        cap=row['z']+row['height']
        # Keep 2.48 m of body below the cap. The actual 4 m eave is a
        # separate L1 trial. Never stretch it to fill this provisional arc.
        wall=row['z']+2.48
        p=g.buffer(.16)
        l,b,r,t=g.bounds
        for other,q in lots.items():
            if other==key or g.boundary.intersection(q.boundary).length<.1:continue
            if abs(q.bounds[3]-b)<1.e-7:p=p.intersection(sh.box(l-1,b,r+1,t+1))
            elif abs(q.bounds[1]-t)<1.e-7:p=p.intersection(sh.box(l-1,b-1,r+1,t))
            else:raise ValueError('review new joint axis')
        projections.append(cover('deck-'+key,'reed',p,wall,cap,cap))
        x,y=g.centroid.coords[0]
        bulk(g,row['z'],wall,'a58b65')
        rect(l-.03,y,row['z'],.19,1.27,2.1,INK)
        for yy in (b+.13,y,t-.13):
            rect(r,yy,2.4,.23,.23,wall-2.4,'583b29')
        for yy in (b+1.51,t-1.51):
            rect(r+.02,yy,3.08,.16,.92,1.02,INK)
        x=r+2.3
        rim=[(x+u,y+v,.84) for u,v in [(0,-3.2),(1,-1.3),(.93,1.5),(0,3.65),(-.93,1.5),(-1,-1.3)]]
        bridge([(x+.67*(u-x),y+.8*(v-y),0) for u,v,_ in rim],rim,'a97f4f')
        face(rim,DARK)
    def overlap(gs):
        return sum(a.intersection(b).area for j,a in enumerate(gs) for b in gs[j+1:])
    joints=[a.boundary.intersection(b.boundary).length for j,a in enumerate(projections) for b in projections[j+1:] if a.touches(b)]
    REPORT['annexes']=dict(independentlyBufferedOverlap=overlap([q.buffer(.16) for q in lots.values()]),
                           roofOverlap=overlap(projections),joints=joints)
    assert len(joints)==3 and min(joints)>5.7 and overlap(projections)<1.e-8


def build(plan,r,field_cuts):
    rng.seed(91)
    faces.clear()
    colours.clear()
    shore=r.land
    rect(0,0,-2,1200,1200,2,SEA)
    terrain(r,field_cuts)
    mark('LAND and water')
    fields(r,field_cuts)
    mark('field network')
    wall = shape(plan['wall'])
    bulk(wall,.05,8.73,'c2a685')
    bulk(wall,8.73,9.09,'824a41')
    bulk(wall,9.09,9.34,CREAM)
    CITY=district.CITY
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
        tower(x,y,float(r(x,y)),15,False,-.47 if key=='Coldbrine' else pi/2)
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

    mark('curtain, gates and harbour piers')
    annexes(plan)
    mark('four deck annexes')
    fort=plan['composition']['fort']
    assert fort['centre']==[-245,-35] and np.allclose(fort['tollRoad'],r.approach)
    base=float(r(*fort['centre']))
    assert abs(base-fort['datum'])<.001
    f=shape(fort['footprint'])
    pad=shape(fort['plateau'])
    bulk(pad,base-.12,base+.05,'968362')
    wall=f.difference(f.buffer(-1.8)).difference(sh.box(-267,-37,-263,-33)).difference(sh.box(-227,-37,-223,-33))
    bulk(wall,base,base+6.6,'aaa08d')
    bulk(f.buffer(-1.8),base+.05,base+.10,'777064')
    for x in (-263,-227):
        for y in (-53,-17):
            rect(x,y,base,5.1,5.1,8.4,STONE)
            rect(x,y,base+8.4,5.5,5.5,2.2,'875744',.18)
    for x,y,w,l,h in [(-245,-21,27,8,7.4),(-245,-50,27,7,5.9),(-255,-35,8,12,5),(-235,-35,7,12,5)]:
        rect(x,y,base,w,l,h,CREAM)
        rect(x,y,base+h,w+.4,l+.4,2.1,'895544',.12)

    road(r,r.road,3.,'b69e81',.16)
    road(r,r.postern,2.4,'bc9e78',.12)
    REPORT['fort']=dict(centre=fort['centre'],datum=base,separation=f.distance(CITY),
                         approachLength=sh.LineString(r.approach).length)
    mark('detached fort and measured road axes')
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
                # A thin wearing course keeps paved aprons distinct from
                # the level grade. No alteration to the LAND samples.
                bulk(p,1.47,t+.035,rng.choice(['ad9e8c','b49e86','b7ab97']))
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

    mark('public ground and climb')
    for key,row in plan['plots'].items():
        parcel(key,row,plan)
        mark('plot/'+key)
    mark('end plots')
    # Floral breaks on the retained front, kept out of gate openings.
    wall=shape(plan['wall'])
    for length in np.arange(0,CITY.length,3.6):
        x,y=CITY.exterior.interpolate(length).coords[0]
        if wall.distance(sh.Point(x,y))>.18:continue
        if any(hypot(x-u,y-v)<7 for u,v in plan['gates'].values()):continue
        if rng.random()<.58:
            for k in range(4):
                a=x+rng.uniform(-.81,.81)
                b=y+rng.uniform(-.81,.81)
                turned(a,b,rng.uniform(4.3,7.2),[(0,.23),(1.7,.84),(2.6,.4)],
                       rng.choice(['7a883f','614f35','9c3a56','ad445c']),7)
    mark('curtain planting')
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
    for j in range(38):
        az=j*2.4
        radius=1.38 if j<24 else 1.64
        turned(stx+radius*cos(az),sty+radius*sin(az),3.4+j*.17,
               [(0,.4),(.73,.96),(1.51,.33)],rng.choice(['9f385b','b13963','894155','53703d']),7)
    for _ in range(12):
        tree(stx+rng.uniform(-1,1),sty+rng.uniform(-1,1),2.42,rng.uniform(3,7))

    hx,hy=plan['Hist']
    tree(hx,hy,float(r(hx,hy)),25)
    for a in np.arange(0.,tau,tau/9):
        x,y=hx+cos(a)*5,hy+sin(a)*5
        tree(x,y,float(r(x,y)),rng.uniform(11,18))
    road_strip=sh.LineString(r.road).buffer(5)
    garden=district.CITY.buffer(2).union(district.ISLAND.buffer(2))
    # Respect the separate western plateau, field beds and the dry southern road.
    avoid=sh.union_all([garden,pad.buffer(16),road_strip,sh.LineString(r.postern).buffer(4),
                        sh.LineString(r.source['road335']).buffer(5),
                        *[sh.box(*b['bounds']).buffer(5) for b in json.loads((SITE/'fields/network.json').read_bytes())['plots']]])
    sh.prepare(avoid)
    for i in range(1050):
        x,y=rng.uniform(-322,118),rng.uniform(-229,65)
        if not ((x < -283 or y > -12 or x > -61 and y < -127) and
                sh.contains_xy(shore,x,y) and not sh.contains_xy(avoid,x,y)):continue
        level=float(r(x,y))
        if level>.7:tree(x,y,level,rng.uniform(2.,8.5))
    mark('working quay market trees and Hist')
    assert len(REPORT['roof'])==27
    assert len(plan['plots'])==64 and len(plan['spaces'])==51


def hash_file(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def stream(site_root, *, field_cuts=False):
    """Return float32 ENZ triangle vertices (N,3,3), uint8 colours (N,3),
    and a verification record. Pass a directory containing blocks and terrain.
    Serial calls only. No site files written and no prior scene reused.
    """
    setup(site_root)
    plan=json.loads((ROOT/'district.json').read_bytes())
    assert plan['composition']['reference']['sha256']==hash_file(SITE/'concepts/overview.png')==district.OVERVIEW_SHA256
    assert (ROOT/'district.json').read_bytes()==(ROOT/'blueprint.json').read_bytes()
    expected=sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest()
    build(plan,Relief(),field_cuts)
    assert expected==sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest()
    names=['blocks/district.json','blocks/blueprint.json','blocks/district.py','blocks/massing.py',
           'terrain/trial.json','terrain/coast.json','terrain/source.json',
           'terrain/grading.py','terrain/trial.py','terrain/window.py','terrain/revision/relief.py',
           'fields/network.json','concepts/overview.png','concepts/merchants.png',
           'concepts/day-market.png','concepts/harbour.png','concepts/rain-inlet.png']
    REPORT['inputs']={name:hash_file(SITE/name) for name in names}
    REPORT['scripts']={p.name:hash_file(p) for p in [Path(__file__),Path(__file__).with_name('roof_geometry.py')]}
    xyz=np.asarray(faces,dtype='<f4')
    rgb=np.frombuffer(bytes.fromhex(''.join(colours)),dtype='u1').reshape(-1,3)
    assert np.isfinite(xyz).all() and len(xyz)==len(rgb)
    REPORT['mesh']=dict(triangles=len(xyz),positionsSHA=sha256(xyz.tobytes()).hexdigest(),
                            colourSHA=sha256(rgb.tobytes()).hexdigest(),unit='metres EN up water zero')
    return xyz,rgb,REPORT


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',type=Path,default=Path('cities/thorn'))
    parser.add_argument('--field-cuts',action='store_true')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--view',choices=CAMERAS,action='append',default=[])
    parser.add_argument('--stream',action='store_true',help='save a local triangle and colour stream')
    parser.add_argument('--geometry-only',action='store_true')
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    out=args.out.resolve()
    if out==(args.site/'blocks').resolve():parser.error('Choose a separate diagnostic directory')
    out.mkdir(parents=True,exist_ok=True)
    xyz,rgb,report=stream(args.site,field_cuts=args.field_cuts)
    if args.stream:
        np.savez(out/'district-stream.npz',xyz=xyz,rgb=rgb)
    REPORT['renders']={}
    def save():
        (out/'report.json').write_text(json.dumps(REPORT,indent=2)+'\n')
    save()
    print(REPORT['mesh'],REPORT['annexes'],REPORT['fort'],flush=True)
    if args.geometry_only:return
    for key in args.view or ['regional','city']:
        w,h,span,centre,direction=CAMERAS[key]
        if args.preview:w,h=w//2,h//2
        img=m.trace(w,h,span,centre,direction)
        path=out/(key+'.png')
        img.save(path,compress_level=2)
        REPORT['renders'][key]=dict(width=w,height=h,span=span,centre=centre,direction=direction,
                                    sha256=hash_file(path))
        save()
        print(path,flush=True)


if __name__=='__main__':
    main()
