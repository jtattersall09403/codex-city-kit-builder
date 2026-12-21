"""Run at repository root with PYTHONPATH=cities/thorn."""
import json,math
from pathlib import Path
import numpy as np
import shapely as s
from shapely.geometry import shape
from terrain.revision.relief import Relief
plan=json.loads(Path('cities/thorn/blocks/district.json').read_text())
terrain=Relief()
lots={k:shape(v['footprint']) for k,v in plan['plots'].items()}
spaces={k:shape(v['footprint']) for k,v in plan['spaces'].items()}
palace=np.array(lots['ThornPalace'].centroid.coords[0])
base=np.array(spaces['Cistern'].centroid.coords[0])
cx=8.5
dx,dy=11.95,23.3
alpha=math.atan2(dx,dy)
offset=(.85-cx)*math.cos(alpha)+8.5*math.sin(alpha)
def make(c):
    r=target-c
    angle=math.atan2(*r)-math.asin(offset/np.linalg.norm(r))-alpha
    ex=np.array([math.cos(angle),-math.sin(angle)])
    ey=np.array([math.sin(angle), math.cos(angle)])
    def pt(x,y):return c+(x-cx)*ex+(y+10)*ey
    def rect(x0,y0,x1,y1):return s.Polygon([pt(x0,y0),pt(x1,y0),pt(x1,y1),pt(x0,y1)])
    return angle,pt,rect
def overlaps(poly,pool):
    return {k:round(h,2) for k,v in pool.items() if v.intersects(poly) and (h:=poly.intersection(v).area)>.005}
def geometry(c):
    a,p,rect=make(c)
    return dict(row=rect(-17.6,0,17.6,9.6),hall=rect(-8,0,8,9.6),apron=rect(-17.6,-3,17.6,0),cistern=s.Point(c).buffer(5,quad_segs=64),
                archClear=rect(10.7,0,14.9,9.6),exit=rect(10.7,9.6,14.9,16.6))
hard=s.union_all([spaces[k] for k in ('ClaimsStair','FortRoad','NineWay','NineCourt','Coldbrine')]+[shape(plan['CardruhnStall']['reserve']),shape(plan['wall'])])
other=s.union_all([v for k,v in lots.items() if k!='MerchantHall'])
s.prepare(hard);s.prepare(other)
def score(c):
    g=geometry(c)
    length=np.linalg.norm(c-base)
    if length>21 or any(hard.intersects(x) for x in g.values()):
        return float('inf')
    # All weights are heuristic. Arch lane is open only at street level.
    solid=g['row']-g['archClear']
    return (other.intersection(g['row']).area+other.intersection(g['cistern']).area+
            other.intersection(g['apron']).area+4*other.intersection(g['exit']).area+
            3*spaces['Market'].intersection(solid).area+
            3*length+.6*(lots['MerchantHall']-g['row']).area+
            .4*sum(spaces[k].intersection(solid).area for k in ('GableRow','TollArch','Petitioners')))
candidates=[base+[x/2,y/2] for x in range(-16,37) for y in range(-42,11)]
def find():
    ranked=sorted((score(c),i) for i,c in enumerate(candidates))
    summary={}
    for limit in [3,10,16,21]:
        for value,i in ranked:
            c=candidates[i]
            if np.linalg.norm(c-base)<=limit:
                summary[str(limit)]=dict(score=round(value,2),centre=xy(c)) if np.isfinite(value) else None;break
    return candidates[ranked[0][1]],summary
def xy(p):return np.round(p,4).tolist()

def describe(c):
    angle,p,r=make(c)
    g=geometry(c)
    g.update(archLane=r(10.7,-3,14.9,16.6),
             entryArch=r(-1.16,-17.92,8.06,-16.32),trialStair=s.Polygon([p(20.8+x*math.cos(.47)+y*math.sin(.47),21-x*math.sin(.47)+y*math.cos(.47)) for x,y in [(-4.8,0),(4.8,0),(4.8,18.8),(-4.8,18.8)]]))
    area={k:dict(plots=overlaps(q,lots),spaces=overlaps(q,spaces)) for k,q in g.items()}
    gaps={k:round(g['row'].distance(spaces[k]),3) for k in ('FortRoad','Market','ClaimsStair','Coldbrine')}
    gaps['shore']=round(g['row'].distance(terrain.land.boundary),3)
    beds={}
    for k,q in g.items():
        x0,y0,x1,y1=q.bounds
        x,y=np.meshgrid(np.arange(x0,x1,.25),np.arange(y0,y1,.25))
        ok=s.contains_xy(q,x,y)
        z=terrain(x[ok],y[ok])
        beds[k]=dict(count=len(z),range=xy([z.min(),z.max()]),southOfUnchangedLine=int((y[ok]<=-115).sum()))
    eye=p(.85,-18.5)
    portal=p(12.8,4.8)
    assert s.LineString([eye,target]).distance(s.Point(portal))<1e-6
    dist=np.linalg.norm(target-eye)
    segment=s.LineString([eye,target])
    z0=2.4+1.65
    palaceZ=target_z
    slope=(palaceZ-z0)/dist
    threats={}
    for k,v in lots.items():
        q=v.intersection(segment)
        if k in ['ThornPalace','MerchantHall'] or q.is_empty:continue
        z=sum(plan['plots'][k][j] for j in ('z','height'))
        start=q.distance(s.Point(eye))
        threats[k]=dict(near_m=round(start,2),roof_z=z,roof_minus_ray_m=round(z-z0-slope*start,2))
    return dict(cistern=xy(c),shift_m=round(np.linalg.norm(c-base),2),origin=xy(p(0,0)),yaw_deg=round(-math.degrees(angle),5),
                eye=xy(eye),archStart=xy(p(12.8,0)),archEnd=xy(p(12.8,9.6)),oldHallArea_m2=round(lots['MerchantHall'].area,2),rowGap_m=gaps,
                feet_m=beds,overlaps_m2=area,
                sightline=dict(distance_m=round(dist,2),target=xy(target),assumedEyeZ=z0,assumedTargetZ=palaceZ,
                                rearSoffitMargin_m=round(2.4+3.53+2.34*math.sqrt(1-(4.8*dx/dy/3.89)**2)-z0-28.1/math.cos(alpha)*slope,3),otherPlots=threats),
                trialStairFoot=xy(p(20.8,21)),trialStairToTrueFirst_m=round(np.linalg.norm(p(20.8,21)-[-61,-98.5]),3),trialStairGapToClaimsStair_m=round(g['trialStair'].distance(spaces['ClaimsStair']),3))
if __name__=='__main__':
    output=dict(note='Draft only. XY east north in metres. Search 0.5 m cistern grid [-8,+18] by [-21,+5] within 21 m of existing centre. L1 fit only. Force ray from (.85,-18.5) through (12.8,4.8) toward each target, with 5m radius at (8.5,-10). Reject conflicts with FortRoad, NineWay, NineCourt, Coldbrine, ClaimsStair, Cardruhn reserve and curtain. Minimise one unit per m2 of other plots on row, apron and basin, four on passage exit, three per m2 of solid row in Market, 0.4 for GableRow/TollArch/Petitioners, 0.6 for unused old MerchantHall area and three units per m of shift. Subareas overlap. A 4.2 m clear passage and a 3 m apron are reserved. The entry arch and trial stair are diagnostics outside the score. Terrain is the unpinned revision replay at 25cm samples. Positive roof-minus-ray is a potential blockage assuming full-height flat roofs, from the approach. Arch margin is analytic below the rear ellipse, before trim. Camera sightlines and route continuity require fresh checks.')
    for name,target,target_z in [('foot',np.array([-61,-98.5]),2.4),('landing',np.array([-61,-90]),6.6),('middle',np.array([-61,-80]),10.8),('palace',palace,29.2)]:
        c,bands=find()
        output[name]=dict(bestByMaximumShift=bands,proposed=describe(c),retainedCistern=describe(base))
    print(json.dumps(output,indent=1))
