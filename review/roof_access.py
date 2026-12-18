"""Conservative shortlist before roofing.compact_hips. Metres, Z up.

Call with a complete site layout, stock-local bounds including ALL nearby eaves,
and reviewed access zones [(name, polygon_xy, maximum_foot_elevation), ...].
They must cover every possible visitor approach from all walkable surfaces,
including neighbouring sites, landings, water, rooftops and gameplay additions.
A partial survey is diagnostic only. Reassess after any site change.
"""
from math import cos,sin,isfinite
import re
from shapely import Polygon, Point, union_all, box

def shortlist(layout,bounds,access=(),*,reviewed=False,profile='game',distance=4.,eye=1.83):
    if profile not in ('game','source') or type(reviewed)!=bool:
        raise ValueError('Unknown profile or review state')
    if not all(isfinite(v) for v in (distance,eye)) or distance<4 or eye<1.83:
        raise ValueError('Only stricter clearances are accepted')
    zones=[]
    for name,ring,z in access:
        polygon=Polygon(ring)
        if polygon.is_empty or not polygon.is_valid or not isfinite(z):
            raise ValueError('Invalid access envelope')
        zones.append((str(name),polygon,float(z)))
    footprint=union_all([p for _,p,_ in zones])
    roofs=[]
    anchors=[]
    for idx,row in enumerate(layout):
        k,x,y,z,a,host,sx,sy,sz=row
        if not all(isfinite(q) for q in (x,y,z,a,sx,sy,sz)) or min(sx,sy,sz)<=0:
            raise ValueError('Invalid placement')
        if k in ('Casement','GalleryBay','WatchWalk','Leaf'):
            anchors.append((k+'@'+str(idx),Point(x,y),z))
        if re.fullmatch(r'Hip[1-9][0-9]*x[1-9][0-9]*|ArcadeRoof[1-9][0-9]*|WatchRoof|QuayCanopy',k):
            roofs.append((idx,row))
    results={}
    for idx,(k,x,y,z,a,host,sx,sy,sz) in roofs:
        row={'ordinal':idx,'section':host,'status':'missing bounds'}
        results.setdefault(k,[]).append(row)
        if k not in bounds:continue
        lo,hi=bounds[k]
        if len(lo)!=3 or len(hi)!=3 or not all(isfinite(l) and isfinite(h) and h>l for l,h in zip(lo,hi)):
            raise ValueError('Invalid roof bounds')
        pts=[(x+u*sx*cos(a)-v*sy*sin(a),y+u*sx*sin(a)+v*sy*cos(a))
             for u in (lo[0],hi[0]) for v in (lo[1],hi[1])]
        # Enclose the entire rotated, scaled part. Use a larger rectangle
        # than a rounded buffer so the clear zone contains its corners.
        xx,yy=zip(*pts)
        window=box(min(xx)-distance,min(yy)-distance,max(xx)+distance,max(yy)+distance)
        if not footprint.covers(window):
            row['status']='uncovered approach'
            continue
        top,nearest=max((h,name) for name,p,h in zones+anchors if window.intersects(p))
        clear=z+lo[2]*sz-top-eye
        row.update(maxFoot=top,access=nearest,eyeGap=clear,window=list(window.bounds))
        row['status']='close access' if clear<=distance else 'eligible'
        # Veto known player galleries even if their current height is
        # unusually low. A parapet or stair may lead up beside the eave.
        balcony=sorted(name for name,p,_ in anchors if not name.startswith('Leaf@') and window.intersects(p))
        if balcony:
            row.update(status='player gallery',anchors=balcony)
    selected=sorted(k for k,v in results.items() if profile=='game' and reviewed and
                    all(r['status']=='eligible' for r in v))
    return dict(selected=selected,instances=results,reviewed=reviewed,profile=profile,
                eyeHeight=eye,minimumClearance=distance)
