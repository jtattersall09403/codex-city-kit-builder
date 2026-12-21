"""Isolated StoneMarket/eastern shore fit; does not edit the adopted district.
Run from repo root: python cities/thorn/blocks/alternatives/shore_hall.py
Uses only actual district shapes, surveyed coast, relief and field network.
A choice of building envelopes/paths, no assembled mesh or room proof.
"""
from pathlib import Path
import json
import hashlib
import sys
import numpy as np
import shapely as sh
from shapely.geometry import shape, box, Point, LineString, mapping
from shapely.affinity import rotate

ROOT=Path.cwd()/'cities/thorn'
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from blocks.district import CITY,COAST
from terrain.revision.relief import Relief


def experiment():
    base=OUT/'shore-base-district.json'
    d=json.loads(base.read_text())
    plots={k:shape(v['footprint']) for k,v in d['plots'].items()}
    spaces={k:shape(v['footprint']) for k,v in d['spaces'].items()}
    wall=shape(d['wall']); public=sh.union_all(list(spaces.values()))
    bridge=spaces['Bridge']; lower=spaces['LowerRim']
    deck=shape(d['waterfront']['deck']); deckwalk=shape(d['waterfront']['walk'])
    oldHall=shape(d['composition']['waterfrontHall']['footprint'])
    oldHouse=plots['StoneMarket']
    p=sh.union_all([plots['ResinShop'],plots['ResinShopReturn1']])
    assert p.geom_type=='Polygon'
    x,y,angle=-21.61,-76.,75.
    hall=rotate(box(x-7,y-3.5,x+7,y+3.5),angle,origin=(x,y))
    assert p.covers(hall) and hall.distance(p.boundary)>=1.25
    assert COAST.covers(p) and CITY.covers(p)
    # New sales and lab remain in one joined apothecary. Its role and service
    # key transfer intact to the vacated southern lot. Split as two adjoining
    # ranges with usable continuous public frontage, not two independent shops.
    cuts=[(a,oldHouse.intersection(box(-300,-300,300,a)),
             oldHouse.intersection(box(-300,a,300,300))) for a in np.arange(-138.,-126.,.25)]
    cands=[(a,b,c) for a,b,c in cuts if b.geom_type=='Polygon' and c.geom_type=='Polygon'
           and min(b.area,c.area)>=80 and b.boundary.intersection(c.boundary).length>=5
           and min(b.boundary.intersection(public.boundary).length,c.boundary.intersection(public.boundary).length)>=5]
    a,shop,lab=min(cands,key=lambda i:abs(i[1].area-i[2].area))
    new={**plots,'StoneMarket':p,'ResinShop':shop,'ResinShopReturn1':lab}
    assert set(new)==set(plots)
    assert sh.union_all(list(new.values())).symmetric_difference(sh.union_all(list(plots.values()))).area<1e-6
    assert abs(sum(g.area for g in new.values())-sum(g.area for g in plots.values()))<1e-6
    assert shop.touches(lab)
    # Keep the tested court, Cardruhn, field access, roads and old curtain.
    m=shape(d['composition']['merchantTrial']['footprint'])
    fields=json.loads((ROOT/'fields/network.json').read_text())
    farm=sh.union_all([box(*f['bounds']) for f in fields['plots']]+[
        LineString(np.asarray(f['xy'])[:,:2]).buffer(f['width']/2) for f in fields['paths']]+[
        LineString(np.asarray(f['xyz'])[:,:2]).buffer(f['width']/2) for f in fields['water'] if f['width']])
    preserve=sh.union_all([m,shape(d['CardruhnStall']['reserve']),farm,
        *[spaces[k] for k in ('ClaimsStair','FortRoad','Coldbrine','NineWay','NineCourt')]])
    original=sh.union_all([p,oldHouse])
    assert original.intersection(preserve).area<1e-6 and hall.distance(preserve)>1
    u=np.array([np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))])
    door=np.array([x,y])-u*7
    # Use existing public WeighYard route. No alteration to access or curtain.
    path=LineString([door,door-u*1.6,[-23.5,-87.7],[-23,-91],[-21,-94],[-13,-94],[-11.7,-94],[-11.7,-84.1]])
    route=path.buffer(1,cap_style=2,join_style=1)
    avail=sh.union_all([p,public,deckwalk])
    assert avail.buffer(1e-6).covers(route) and hall.intersection(route).area<1e-7
    assert route.intersection(preserve).area<1e-7 and route.intersection(wall).area<1e-7
    # Optional distinct controlled postern: only if gameplay/law approves;
    # opens an exact 3.4 x 2.15 m area of existing curtain on LowerRim.
    gate=box(-15.15,-85.8,-13,-82.4)
    assert wall.buffer(1e-6).covers(gate)
    assert gate.touches(lower) and gate.touches(deckwalk)
    shorter=LineString([door,door-u*1.6,[-19.25,-84.75],[-15.15,-84.1],[-13,-84.1],[-11.7,-84.1]])
    shortBand=shorter.buffer(1,cap_style=2,join_style=1)
    assert avail.union(gate).buffer(1e-6).covers(shortBand)
    assert hall.intersection(shortBand).area<1e-7 and shortBand.intersection(wall.difference(gate)).area<1e-7
    # Actual sampled revision heights: explicitly a raised structural floor,
    # not permission to reclaim land or change the water.
    terrain=Relief()
    def sample(q):
        ar=q.bounds
        X,Y=np.meshgrid(np.arange(ar[0],ar[2]+.125,.25),np.arange(ar[1],ar[3]+.125,.25))
        ok=sh.contains_xy(q,X,Y); vals=terrain(X[ok],Y[ok])
        return dict(samples=len(vals),groundMin_m=round(float(vals.min()),4),groundMax_m=round(float(vals.max()),4),
                    toFloor2_4_m=[round(2.4-float(vals.max()),4),round(2.4-float(vals.min()),4)])
    report=dict(status='Isolated unadopted plan option. No physical or gameplay verification.',
      source='alternatives/shore-base-district.json (previous owner-selected plan, before shore relocation)',
      sourceSHA256=hashlib.sha256(base.read_bytes()).hexdigest(),
      old=dict(hallCentre=list(oldHall.centroid.coords[0]),hallArea_m2=oldHall.area,
        hallToDeck_m=oldHall.distance(deck),hallToBridge_m=oldHall.distance(bridge)),
      proposal=dict(hallCentre=[x,y],angle_deg=angle,dimensions_m=[14,7],hallArea_m2=hall.area,
        hallToDeck_m=hall.distance(deck),hallToBridge_m=hall.distance(bridge),hallToLowerRim_m=hall.distance(lower),
        minPlanMargin_m=hall.distance(p.boundary),occupiedLot_m2=p.area,
        formerSouthLot_m2=oldHouse.area,shopSplitY=a,shopArea_m2=shop.area,labArea_m2=lab.area,
        shopLabPartyWall_m=shop.boundary.intersection(lab.boundary).length,
        publicFrontage_m={k:new[k].boundary.intersection(public.boundary).length for k in ('StoneMarket','ResinShop','ResinShopReturn1')},
        hallDoor=list(door),floor_m=2.4,roofTarget_m=13.4,curtainProxyTop_m=9.34,
        plannedUpperDecorationVisibleAboveCurtain_m=13.4-9.34,
        groundUnderHall=sample(hall),groundUnderShop=sample(oldHouse)),
      existingGate=dict(length_m=path.length,width_m=2,route=list(path.coords),
        extraWallOpening=False,landChange=False,
        hallParcelPublicEasement_m2=round(route.intersection(p).area,5)),
      optionalPostern=dict(length_m=shorter.length,width_m=2,route=list(shorter.coords),
        curtainOpening_m=[2.15,3.4],curtainAreaRemoved_m2=gate.area,
        gateBounds=list(gate.bounds),needsAuthorityAndDefenceReview=True,landChange=False,
        note='Shorter alternative. Keep closed/controlled unless authorised. Existing watergate route remains usable.'),
      invariants=dict(unchangedRoles=len(set(r['role'] for r in d['plots'].values())-{'GatePier'}),
        unchangedEnvelopeCount=len(new), unchangedPublicSpaces=len(spaces),
        footingOnSurveyedLand=COAST.covers(hall),allocatedPlotContactGap_m=original.distance(preserve),
        allocatedPlotProtectedOverlap_m2=original.intersection(preserve).area,hallToProtected_m=hall.distance(preserve),
        unionDifference_m2=sh.union_all(list(new.values())).symmetric_difference(sh.union_all(list(plots.values()))).area,
        noChangesToChartOrAdoptedPlan=True),
      geometry=dict(new={k:mapping(new[k]) for k in ('StoneMarket','ResinShop','ResinShopReturn1')},
        hall=mapping(hall),originalHall=mapping(oldHall),oldLot=mapping(oldHouse),
        gate=mapping(gate),existingRoute=mapping(route),optionalRoute=mapping(shortBand)),
      open=['Real foundation/raised podium above low shoreline ground; verify wet edge and terrain protections.',
        'Actual fixed furnishings, room layout, service signs, owner and two shop door positions.',
        'Hall roof profile and raised stone façade reading above the eastern curtain; human-height and aerial camera.',
        'Full render/collision, 2 m path body clearance and grades; plans do not prove navigation.',
        'Optional architectural postern changes security and public entrance; no adoption without authority review.'])
    return report,d


def chart(res,d):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from shapely.plotting import plot_polygon
    fig,axes=plt.subplots(1,2,figsize=(13.5,7),facecolor='#183033')
    for ax,after in zip(axes,(False,True)):
        ax.set_facecolor('#345963')
        def fill(g,c,e='#263734',lw=.65,zorder=None):
            kw=dict(ax=ax,add_points=False,facecolor=c,edgecolor=e,linewidth=lw)
            if zorder is not None:kw['zorder']=zorder
            plot_polygon(g,**kw)
        fill(COAST,'#74846c')
        fill(shape(d['wall']),'#d3c0a0')
        for k,v in d['spaces'].items():fill(shape(v['footprint']),'#bdb39c')
        for k,v in d['plots'].items():
            if after and k in res['geometry']['new']:continue
            fill(shape(v['footprint']),'#a07856' if k!='ResinShopReturn1' else '#9c897d')
        fill(shape(d['waterfront']['walk']),'#c0a376')
        for v in d['waterfront']['dwellings'].values():fill(shape(v['footprint']),'#847c54')
        if after:
            for k,g in res['geometry']['new'].items():
                fill(shape(g),'#ad7e55' if k=='StoneMarket' else '#77978e','#e2dabc',1)
            fill(shape(res['geometry']['hall']),'#d9ab65','#643c2f',1.4)
            for k,colour,sty in [('existingGate','#fff0b3','-'),('optionalPostern','#5aefe3','--')]:
                xy=res[k]['route']; ax.plot(*zip(*xy),ls=sty,color=colour,lw=2.5,zorder=5)
            fill(shape(res['geometry']['gate']),'#5bf0d4','#26685e',.9,zorder=6)
            ax.text(-23,-70,'NEW HALL',color='white',size=9,ha='center',weight='bold')
            ax.text(-46,-136,'Apothecary\njoined lab and sales',color='white',ha='center',size=9)
            ax.text(-21,-89,'WeighYard',color='#342e25',size=8,ha='center')
            title='Candidate: hall at real waterfront'
        else:
            fill(shape(res['geometry']['oldLot']),'#aa8251','#e6cc88',1)
            fill(shape(res['geometry']['originalHall']),'#d9ab65','#643c2f',1.4)
            ax.text(-43,-134,'Current hall',color='white',size=9,ha='center')
            ax.text(-23,-77,'Apothecary',color='white',size=9,ha='center')
            title='Current adopted proposal'
        ax.set(xlim=(-68,9),ylim=(-152,-50),aspect='equal',xticks=[],yticks=[])
        ax.set_title(title,color='#f5dfb7',fontsize=14)
        for side in ax.spines.values():side.set_color('#778b84')
    fig.text(.04,.96,'THORN / STONE HALL AT EASTERN SHORE',size=21,color='#f5dfb7',weight='bold')
    fig.text(.04,.02,'Gold: existing 2m route via WaterGate (31.15m)   Cyan: optional controlled 3.4m postern (13.81m)   Both preserve measured shore and fields.',size=10,color='#d6d9bf')
    fig.subplots_adjust(top=.90,bottom=.07,wspace=.06,left=.03,right=.97)
    fig.savefig(OUT/'shore-hall.png',dpi=145)


if __name__=='__main__':
    report,d=experiment()
    (OUT/'shore-hall.json').write_text(json.dumps(report,indent=2)+'\n')
    chart(report,d)
    print(json.dumps({k:v for k,v in report.items() if k not in ('geometry',)},indent=2))
