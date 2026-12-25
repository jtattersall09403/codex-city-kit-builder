"""Optional L1 silhouette diagnostic. Run with --blocks PATH/TO/cities/thorn/blocks.
Select --view massing, --view eastern, --view regional. Outputs to --out only.
No change to the city or authored source. Requires the workshop's Python dependencies.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import shapely as sh
from shapely.geometry import shape

CAMERAS = {
    'massing': (2340,1460,270,(-53,-94,11),(-.32,1.,-.79),1800,1123),
    'eastern': (1900,1188,152,(-18,-82,8),(-1.,.34,-.73),1520,950),
    'regional': (1900,1188,396,(-104,-98,8),(-.18,1.,-.8),1520,950)
}


def digest(vertices, colours):
    h = hashlib.sha256()
    h.update(np.asarray(vertices,dtype='<f8').tobytes())
    h.update(''.join(colours).encode())
    return h.hexdigest()


def collect(m, plan, waterfront=False):
    """Mark exactly the old hip + chimney spans. Run the stock builder once
    intact to preserve its RNG consumption, minute proxy differences and order.
    """
    spans = []
    house, bulk = m.house, m.bulk
    current = None
    start = None
    decks = {name: shape(r['footprint']).buffer(.16) for name,r in plan['waterfront']['dwellings'].items()}

    def record_house(key, row, plan):
        nonlocal current, start
        eligible = row['style'] in {'tile','reed','timber'} and key not in plan['composition']['merchantTrial']['setbackRectangles']
        if eligible:
            current = (key,row['style'],shape(row['footprint']),row['z']+row['height'])
        house(key,row,plan)
        if eligible:
            assert start is None and spans[-1][2]==key
        current = None

    def record_bulk(p,z,t,c,inset=0):
        nonlocal start
        if current:
            key,style,lot,wall = current
            if z==wall and t==wall+.24 and c==m.DARK and p.equals_exact(lot,1.e-7):
                assert start is None
                start = len(m.faces)
            if start is not None and z==wall-.72 and t==wall-.54 and c==m.DARK:
                spans.append((start,len(m.faces),key,style,lot,wall))
                start = None
        if waterfront and current is None and z==5.8 and t==7.95 and inset==.81:
            matching = [name for name,lot in decks.items() if p.equals_exact(lot,1.e-7)]
            assert len(matching)==1
            i = len(m.faces)
            bulk(p,z,t,c,inset)
            spans.append((i,len(m.faces),'deck-'+matching[0],'reed',p,z))
            return
        bulk(p,z,t,c,inset)

    m.house,m.bulk = record_house,record_bulk
    try:
        m.build(plan)
    finally:
        m.house,m.bulk = house,bulk
    assert len(spans)==23+4*waterfront
    return spans


def frame(p,key):
    corners = np.asarray(p.minimum_rotated_rectangle.exterior.coords)
    edges = np.diff(corners,axis=0)
    lengths = np.linalg.norm(edges,axis=1)
    v = edges[np.argmax(lengths)] / max(lengths)
    if key in {'MerchantHall','Ulvarys'}:
        v = np.array([0.,1.])
    if v[1]<0 or (v[1]==0 and v[0]<0):
        v = -v
    # Columns map world to cross-ridge x and down-ridge y.
    return np.column_stack(([v[1],-v[0]],v))


def roof(key,kind,lot,wall,cap):
    """Cut an oriented swept height field by the actual nonrectangular lot.
    Each tile or thatch band is a pitched surface, never a translated texture.
    """
    basis = frame(lot,key)
    origin = np.asarray(lot.centroid.coords[0])
    p = sh.transform(lot,lambda a:(a-origin)@basis)
    a,b,c,d = p.bounds
    width,depth = c-a,d-b
    reed = kind=='reed'
    tile = kind=='tile'
    count = max(1,round(width/(10.6 if tile else 9.5)))
    stride = width/count
    # One continuous apex per span. Deep tied reed with curved shoulders,
    # concave swept fired tile, or ventilated, slightly off-centre plank roofs.
    spacing = 1.58 if reed else (4.8 if tile else 3.25)
    ties = np.linspace(b,d,max(2,round(depth/spacing))+1)
    half = .093 if reed else (.14 if tile else .085)
    ys = np.unique(np.r_[b,d,ties[1:-1]-half,ties[1:-1]+half,b+half*1.6,d-half*1.6])
    if tile:
        ys = np.unique(np.r_[ys,b+.08*depth,b+.22*depth,d-.08*depth,d-.22*depth])
    half_knots = np.array([0,.045,.21,.43,.66,.83,.94,1])
    knots = np.r_[-half_knots[:0:-1],half_knots]
    if not (tile or reed):
        knots = knots+.12*(1-abs(knots))
    xs = np.unique(np.round(np.concatenate([a+stride*(i+.5+.5*knots) for i in range(count)]),10))
    xs[0],xs[-1] = a-1.e-7,c+1.e-7
    ys[0],ys[-1] = b-1.e-7,d+1.e-7
    x,y = np.meshgrid(xs,ys)
    clips = sh.intersection(p,sh.box(x[:-1,:-1],y[:-1,:-1],x[1:,1:],y[1:,1:]).ravel())
    clips = sh.get_parts(clips)
    clips = clips[sh.area(clips)>1.e-10]
    triangles = sh.get_parts(sh.constrained_delaunay_triangles(clips))
    top = sh.get_coordinates(triangles).reshape(-1,4,2)[:,:3]
    # GEOS intersection with a second copy of a sloping edge can lose
    # line segments. Split original edges at all actual sweep crossings.
    rows = []
    for ring in [p.exterior,*p.interiors]:
        pts = np.array(ring.coords)
        for e,f in zip(pts,pts[1:]):
            u = f-e
            cuts = [0.,1.]
            for axis,grid in enumerate([xs,ys]):
                if abs(u[axis])>1.e-9:
                    cuts.extend(k for k in (grid-e[axis])/u[axis] if 1.e-8<k<1-1.e-8)
            points = e+np.unique(np.round(cuts,10))[:,None]*u
            rows.append(np.stack([points[:-1],points[1:]],axis=1))
    boundary = np.concatenate(rows)
    boundary = boundary[np.linalg.norm(boundary[:,1]-boundary[:,0],axis=1)>1.e-7]
    assert abs(np.linalg.norm(boundary[:,1]-boundary[:,0],axis=1).sum()-p.length)<1.e-5

    def parameters(xy):
        x,y = xy[...,0],xy[...,1]
        q = (x-a)/stride
        side = 2*(q-np.floor(q)) - 1
        if not (tile or reed):
            side = np.where(side>.12,(side-.12)/.88,(side-.12)/1.12)
        return abs(side),np.minimum(y-b,d-y)/depth,np.min(abs(y[...,None]-ties),axis=-1)

    def elevation(xy):
        t,v,belt = parameters(xy)
        t=np.clip(t,0,1)
        if reed:
            return .17+.795*np.sqrt(1-t**2)+.035*np.maximum(0,1-belt/(2*half))
        if tile:
            return .08+.725*(1-t)**1.91+.195*np.maximum(0,1-4*v)**2+.13*t**8
        return .11+.80*(1-t)+.09*np.maximum(0,1-t/.06)

    high = elevation(top).max()
    def world(xy):
        return np.concatenate((xy@basis.T+origin,(wall+(cap-wall)*elevation(xy)/high)[...,None]),axis=-1)
    faces = world(top)
    centre = top.mean(axis=1)
    u,v,rib = parameters(centre)
    if reed:
        colour = np.where(u>.93,'89613c',np.where(u>.67,'ad854e',np.where(u>.43,'b6945b','c3a467')))
        colour[rib<half*1.6]='644831'
        colour[u<.045]='87643c'
    elif tile:
        colour = np.where(u>.82,'764133',np.where(u>.43,'91513a','9e5d42'))
        colour[(rib<half*1.6)|(u>.94)]='583a32'
        colour[u<.045]='b48554'
    else:
        colour = np.where(u>.83,'574233',np.where(u>.44,'775742','876048'))
        colour[rib<half*1.6]='47352c'
        colour[u<.045]='b49467'
    capline = world(boundary)
    def band(f):
        q = capline.copy()
        q[:,:,2] = wall+(q[:,:,2]-wall)*f
        return q
    # Recessed dark eave edge over a ventilated gable infill.
    parts = [faces]
    tones = [colour]
    u,v,rib = parameters(boundary.mean(axis=1))
    for lo,hi in [(0,.18),(.18,.8),(.8,.92),(.92,1)]:
        A,B = band(lo),band(hi)
        rings = np.concatenate((A,B[:,::-1]),axis=1)
        if lo==.18:
            c = np.where(u<.43,'ca883a' if tile else '94714d','846144')
            c[(u<.045)|(rib<half) & (v>.05)]='4c392d'
        else:
            c = np.full(len(rings),'46322a' if lo!=.8 else ('d0a45b' if tile else '987046'))
        parts += [rings[:,[0,1,2]],rings[:,[0,2,3]]]
        tones += [c,c]
    return np.concatenate(parts),np.concatenate(tones).tolist(),count,len(faces)


def replace(m, spans):
    before = np.asarray(m.faces)
    colours = m.colours
    chunks,tones,records = [],[],{}
    keep0,keep1 = np.ones(len(before),bool),[]
    cursor = 0

    def add(i,j):
        chunks.append(before[i:j])
        tones.extend(colours[i:j])
        keep1.append(np.ones(j-i,bool))

    for i,j,name,style,lot,wall in spans:
        add(cursor,i)
        keep0[i:j] = False
        cursor = j
        old = before[i:j]
        cap = old[:,:,2].max()
        pts,cs,n,nt = roof(name,style,lot,wall,cap)
        polygons = sh.polygons(pts[:nt,:,:2])
        cover = sh.union_all(polygons,grid_size=1.e-7)
        delta = sh.symmetric_difference(lot,cover,grid_size=1.e-7).area
        projected = sh.area(polygons).sum()
        assert delta<1.e-4 and abs(projected-lot.area)<1.e-5
        assert abs(pts[:,:,2].min()-wall)<1.e-7 and abs(pts[:,:,2].max()-cap)<1.e-7
        assert np.isfinite(pts).all()
        records[name] = dict(style=style,spans=n,wall=wall,oldPeak=float(cap),
                             trialPeak=float(pts[:,:,2].max()),area=lot.area,
                             projectedArea=float(projected),differenceArea=delta,
                             oldFaces=j-i,trialFaces=len(pts))
        chunks.append(pts)
        tones.extend(cs)
        keep1.append(np.zeros(len(pts),bool))
    add(cursor,len(before))
    after = np.concatenate(chunks)
    keep1 = np.concatenate(keep1)
    def fixed(pts,colours,mask):
        return digest(pts[mask],[v for k,v in enumerate(colours) if mask[k]])
    oldhash = fixed(before,colours,keep0)
    newhash = fixed(after,tones,keep1)
    assert oldhash==newhash
    m.faces = after
    m.colours = tones
    return dict(old=len(before),trial=len(after),unchanged=int(keep0.sum()),
                fixedBefore=oldhash,fixedAfter=newhash,roofData=records)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blocks',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--view',action='append',choices=CAMERAS,default=[])
    parser.add_argument('--waterfront',action='store_true')
    args=parser.parse_args()
    path=args.blocks.resolve()
    out=args.out.resolve()
    if out==path:
        parser.error('Keep diagnostic files outside blocks.')
    out.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(path))
    import massing as m
    plan=json.loads((path/'district.json').read_bytes())
    spans=collect(m,plan,args.waterfront)
    report=replace(m,spans)
    report['cameras']={v:CAMERAS[v] for v in args.view}
    report['sha256']={name: hashlib.sha256((path/name).read_bytes()).hexdigest()
                      for name in ('district.json','massing.py','../terrain/coast.json','../fields/network.json','district.py')}
    report['script']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    print(len(spans),'roofs,',report['unchanged'],'of',report['old'],'unchanged,',report['trial'],'trial faces', flush=True)
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    for key in args.view:
        w,h,span,centre,direction,wo,ho=CAMERAS[key]
        image=m.trace(w,h,span,centre,direction)
        image.resize((wo,ho),Image.Resampling.LANCZOS).save(out/(key+'.png'))
        print('saved',key,flush=True)


if __name__=='__main__':
    main()
