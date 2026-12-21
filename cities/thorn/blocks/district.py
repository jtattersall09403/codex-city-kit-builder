"""Thorn, surveyed plan from the owner's overview and merchant street. XY east and north."""
from pathlib import Path
import json, math
import shapely as sh
from shapely.geometry import shape, mapping
from shapely import Polygon, LineString, box, Point, unary_union
ROOT=Path(__file__).parent
# Owner's exact selected composition. The inlet study controls only the dry
# southern approach and rain-inlet only the detached hill fort.
OVERVIEW_BLOB='09c9da059e08bb101722ef9d52effb0b3e96e0f4'
OVERVIEW_SHA256='bd4af5a04994cadda92fc991abfbcf04f7515ff9fadc53df4ace2af876db5f39'
SOURCE_COMMIT='440bac5c54587fc5f20f8fdee63db099e572960f'
# Stable identities inherited from the authority table. blueprint.json now
# mirrors the current district instead of constraining a new plan to old lots.
IDS = frozenset(('SaintRoris OldKeep Nine Ulvarys StoneMarket TwoLanterns TollClerk ThornPalace ResinShop Canal04 Canal11 Canal01 Canal02 Canal25 Canal03 HideStore Canal08 Canal05 Canal24 MerchantHall Canal12 Canal13 DockTavern GuildGranary Canal06 Canal07 Canal14 Vicecanons Canal19 Canal09 Cardruhn WestForge Canal15 Canal16 Canal17 Canal18 Canal23 Votives ConclaveOne Canal20 Riana Canal21 Canal10 Canal22 Canal26 TearFactors Canal27 Canal28').split())
COAST=shape(json.loads((ROOT.parent/'terrain/coast.json').read_text())['land'])
GATES={'West':(-162,-59.758620689655174),'Coldbrine':(-73.17143,-154.79857),'Quay':(-13,-94)}
HIST=(-181,-92)
CITY=Polygon([(-162,-55),(-142,-49),(-116,-43),(-99,-43),(-83,-40),(-56,-30),(-41,-22),(-15,-20),
  (-13,-58),(-13,-101),(-24,-128),(-40,-141),(-61,-147),(-69,-154.79857),
  (-91,-154.79857),(-100,-145),(-111,-137),(-125,-129),(-132,-117),
  (-151,-108),(-163,-94),(-168,-76),(-162,-65)])
ISLAND=Polygon([(37,-103),(37,-35),(43,-30),(56,-32),(60,-43),(60,-98),(54,-106),(42,-106)])
BRIDGE=box(-13,-97,37,-91)

# Curves and landings are laid down first. Junctions share one paving owner.
ANCHORS=[(-24.205, -30.442), (-120.666, -69.098), (-99.65, -67.52), (43.656, -45.394), (-82.845, -97.452), (-104.282, -128.051), (-121.357, -92.214), (-61.129, -45.291), (-22.064, -74.528), (-97.227, -87.644), (-73.618, -79.496), (-149.124, -99.016), (-142.917, -58.426), (-125.399, -53.806), (-129.487, -108.234), (45.1, -62.1), (-68.215, -125.288), (-90.872, -143.485), (48.5, -102.0), (-82.361, -118.853), (-84.228, -52.747), (-51.19, -81.846), (49.2, -86.0), (-41.803, -102.178), (-159.37, -74.075), (-145.917, -76.086), (-43.99, -129.506), (-70.677, -64.159), (-38.243, -75.564), (-82.658, -133.092), (-51.769, -95.11), (-139.145, -90.527), (-76.351, -148.379), (-72.534, -137.044), (-42.918, -116.451), (-28.465, -119.052), (-29.586, -107.348), (-28.378, -44.454), (-40.928, -42.964), (38.9, -81.0), (-52.269, -63.931), (-40.907, -64.102), (-111.947, -112.268), (-48.903, -49.874), (-16.613, -89.537)]

def ground():
    inner=CITY.buffer(-2.15,join_style=2)
    core=unary_union([inner,ISLAND])
    spaces={}
    def lay(name,use,floor,focus,g,gate=False):
        p=g.intersection(CITY if gate else core).difference(unary_union([v[-1] for v in spaces.values()]))
        spaces[name]=(use,floor,focus,p)
    def way(name,w,points,focus,stone='setts',gate=False):
        lay(name,name,stone,focus,LineString(points).buffer(w/2,cap_style=2,join_style=1),gate)
    lay('ClaimsStair','Hearing ascent','basalt','six fire bowls, drain shoulders',box(-65.8,-100,-56.2,-60))
    lay('Hearing','Public release and disputes','limestone','writ stone and shaded seats',box(-79,-60,-43,-52))
    lay('Market','Cardruhn and the demonstration','worn stone','flowering stele, sheltered scales and demonstration apron',
        Polygon([(-80,-103),(-72,-99),(-57,-99),(-47,-105),(-47,-117),(-58,-122),(-74,-120),(-81,-113)]))
    lay('Cistern','Water carriers','tile','twin spouts and curved seats',Point(-102,-113).buffer(8,quad_segs=5))
    lay('NineCourt','Imperial worship','brick','shrine and votive ledge',box(-142,-87,-124,-78))
    lay('SmithYard','Smith deliveries','cinder','quench run and workbench',box(-144,-101,-130,-94))
    lay('ShrineCourt','Velothi rites','blue tile','sacred pool and arched footbridge',Point(-33,-55).buffer(9,quad_segs=6))
    lay('WeighYard','Grain porters','stone','suspended weight and cargo ledge',box(-39,-102,-19,-89))
    way('FortRoad',5.8,[(-165,-58.31),GATES['West'],(-147,-67),(-108,-90)],'outer watch to old toll','setts',True)
    way('Coldbrine',5.6,[(-76,-158),GATES['Coldbrine'],(-66.94,-148.56714),(-60.71,-142.34),(-54.48,-136.1),(-50,-130),(-49,-125),(-54,-115)],'field wagons and inset wheel guards','setts',True)
    way('WaterGate',6,[(-32,-94),(-12,-94)],'quay bell and gate booths','basalt',True)
    way('GrainBend',5.5,[(-64,-114),(-45,-110),(-35,-105),(-30,-96)],'wage desk and laden carts')
    way('GableRow',6.4,[(-137,-97),(-120,-102),(-109,-108),(-102,-113),(-94,-114),(-88,-112),(-77,-108),(-67,-109)],'covered bend and public rill','fired tile')
    way('TollArch',5,[(-115,-86),(-106,-91),(-100,-101),(-101,-111)],'occupied arch, toll scales')
    way('BarrackWalk',4,[(-155,-62),(-152,-78),(-151,-89),(-138,-98)],'guards and milestones')
    way('ForgePass',4,[(-152,-84),(-134,-82),(-129,-84),(-135,-97)],'smith delivery arch')
    way('NineWay',3.6,[(-127,-82),(-105,-82),(-91,-75),(-79,-65)],'devotional shelf')
    way('Petitioners',4.2,[(-101,-110),(-93,-99),(-87,-87),(-83,-72),(-78,-55)],'shade and scrivener desk','brick')
    way('WestRim',3.6,[(-143,-69),(-131,-60),(-111,-57),(-92,-57),(-79,-65)],'inlet sentries')
    way('RopeLane',3.4,[(-113,-57),(-110,-69),(-108,-83)],'tackle workshop')
    way('StepsWest',3.4,[(-89,-90),(-77,-89),(-65,-89)],'judges stair landing')
    way('CourtWest',3.4,[(-83,-72),(-77,-70),(-65,-70)],'visitor landing')
    way('Votive',4.2,[(-49,-110),(-45,-95),(-44,-81),(-47,-69),(-45,-57),(-35,-55)],'incense dishes and oil pans')
    way('StepsEast',3.4,[(-57,-89),(-48,-89),(-37,-83),(-30,-77)],'tea and stair rest')
    way('CourtEast',3.4,[(-57,-70),(-46,-70)],'Riana landing')
    way('TempleWalk',4,[(-29,-92),(-31,-75),(-33,-55),(-33,-41),(-42,-37),(-51,-39),(-54,-54)],'procession and font')
    way('BlueArcade',3.6,[(-45,-69),(-29,-69),(-22,-63),(-21,-45),(-28,-39),(-36,-42)],'lantern galleries')
    way('RecordLane',3.4,[(-53,-45),(-40,-48),(-34,-54)],'archive hoist')
    way('SaltCourt',4.4,[(-123,-101),(-121,-112),(-112,-117),(-103,-119),(-89,-124),(-70,-132),(-52,-132)],'salt exchange and porter bench')
    way('RushWalk',3.8,[(-100,-118),(-93,-130),(-83,-141),(-73,-143),(-63,-139),(-57,-137)],'reed mats and tally')
    way('MillAlley',3.6,[(-73,-119),(-77,-133),(-79,-142)],'broken millstone')
    way('DockLane',4,[(-22,-100),(-25,-110),(-33,-118),(-48,-126),(-52,-127)],'stilt lane and net hooks','timber')
    way('DryingLane',4.6,[(-40,-107),(-37,-113),(-35,-118)],'tray shed')
    lay('Arrival','Boatman and wagons','timber','ferry bench and fare mark',box(37,-98,60,-90))
    way('ShipQuay',5.6,[(56,-95),(56,-41),(52,-36),(44,-36)],'ship rails and tied lines','timber')
    way('HideYard',4.4,[(55,-72),(43,-72),(43,-94)],'tanning rack and drip grating','timber')
    way('WestPost',3.6,[(-131,-62),(-131,-36)],'inlet stair')
    way('UpperPass',3.8,[(-91,-56),(-89,-32)],'terrace ascent')
    way('PalaceReturn',3.6,[(-78,-56),(-78,-38),(-70,-27)],'retaining stair')
    way('CrownLane',4,[(-40,-40),(-39,-16)],'observatory walk')
    way('EastWalk',4,[(-23,-60),(-11,-59)],'shrine overlook')
    way('LowerRim',4,[(-27,-93),(-11,-81)],'dock inspection')
    way('PuntLane',4,[(56,-54),(33,-54)],'boatmen lift')
    way('YardCut',3.6,[(51,-70),(33,-70)],'wash stones')
    way('SaltSteps',3.6,[(-151,-79),(-173,-83)],'watch steps')
    way('WagonRest',3.8,[(-138,-96),(-148,-121)],'harness rings')
    way('OldMill',3.5,[(-120,-111),(-120,-145)],'mill leat')
    way('LowerPass',3.8,[(-92,-129),(-103,-155)],'lower gate steps')
    way('ReedEnd',3.8,[(-81,-141),(-85,-163)],'field arch')
    way('DockSteps',3.6,[(-36,-116),(-25,-138)],'net mending')
    way('Dyers',4,[(-48,-110),(-34,-107)],'dye trough')
    # Extend the ship edge to the bank, keeping the counting house on the inland side.
    u,p,f,g=spaces['ShipQuay']
    spaces['ShipQuay']=(u,p,f,g.union(ISLAND.intersection(box(56,-90,60,-41))))
    u,p,f,g=spaces['GrainBend']
    spaces['GrainBend']=(u,p,f+' and dye trough',g.union(spaces.pop('Dyers')[-1]))
    public=unary_union([a[-1] for a in spaces.values()])
    parts=sorted(sh.get_parts(core-public),key=lambda p:-p.area)
    # The narrow outer mooring strip belongs to the quay.
    for part in parts[:]:
        if part.area<1:
            raise ValueError(part)
    spaces['Bridge']=('Quay crossing','timber','guide lamps and refuge',BRIDGE)
    # Each block has an authored interior pin. Geometry order may change.
    assert len(parts)==len(ANCHORS)
    def at(xy):
        found,=[p for p in parts if p.contains(Point(xy))]
        return found
    parts=[at(xy) for xy in ANCHORS]
    assert len(set(parts))==len(ANCHORS)
    return spaces,CITY.difference(inner).difference(public),parts

# Envelopes may include the connected returns and annexes of the named household.
# Index only selects a geometry. The asserted anchor protects against block reorder.
LOTS=[
('SaintRoris','velothi',10,9),('OldKeep','imperial',5,10),('Nine','imperial',6,8),
('Ulvarys','tile',2.4,7),('MerchantHall','tile',4.0148,8),('TwoLanterns','tile',2.4,7),
('TollClerk','imperial',3,6),('ThornPalace','civic',19.2,10),('StoneMarket','civic',2.4,11),
('Canal04','dres',7,8),('Canal11','civic',10.8,7),('Canal01','timber',3,5),('Canal02','dres',4,7),
('Canal25','dres',7,8),('Canal03','dres',3,7),('HideStore','timber',2.4,5),
('Canal08','dres',2.4,6),('Canal05','timber',2.4,5),('Canal24','timber',2.4,6),
('Canal14','reed',2.4,5),('Canal12','civic',15,8),('Canal13','dres',10.8,8),
('DockTavern','timber',2.4,7),('GuildGranary','dres',2.4,8),('Canal06','timber',4,5),
('Canal07','imperial',4,7),('ResinShop','velothi',2.4,6),('Vicecanons','civic',19.2,7),
('Canal19','dres',6.6,7),('Canal09','tile',2.4,6),('Cardruhn','dres',2.4,7),
('WestForge','imperial',3,5),('Canal15','reed',2.4,4),('Canal16','reed',2.4,5),
('Canal17','reed',2.4,4),('Canal18','reed',2.4,4),('Canal23','timber',2.4,6),
('Votives','velothi',9,7),('ConclaveOne','velothi',13,8),('Canal20','timber',2.4,5),
('Riana','dres',19.2,8),('Canal21','velothi',10,7),('Canal10','tile',2.4,6),
('Canal22','dres',16,7),('GatePier','civic',2.4,5)]
CUTS={0:('y',[-37]),1:('x',[-126]),2:('x',[-99]),4:('x',[-83]),5:('x',[-107]),
      6:('x',[-116]),26:('y',[-132.75]),9:('x',[-98]),10:('y',[-80]),11:('y',[-97]),
      12:('x',[-146]),13:('x',[-117,-106]),14:('y',[-111]),15:('x',[45]),
      16:('x',[-64]),17:('x',[-90]),18:('x',[48]),21:('y',[-80])}
EXTRA={(4,0):'Canal26',(21,0):'TearFactors',(10,0):'Canal27',(15,1):'Canal28'}

def review():
    spaces,wall,parts=ground()
    plots={}
    for i,(p,(key,style,z,h)) in enumerate(zip(parts,LOTS,strict=True)):
        axis,cuts=CUTS.get(i,('x',[]))
        main=len(cuts) if i in (4,21,10) else 0
        for j,(lo,hi) in enumerate(zip([-300]+cuts,cuts+[300])):
            slab=box(lo,-300,hi,300) if axis=='x' else box(-300,lo,300,hi)
            q=p.intersection(slab)
            k=key if j==main else EXTRA.get((i,j),key+'Return'+str(j))
            assert q.geom_type=='Polygon' and q.is_valid and q.area>=(10 if k=='GatePier' else 39), k
            plots[k]=dict(style=style,block=i+1,role=key if 'Return' in k else k,z=z,height=h if j==main else max(4,h-1),footprint=mapping(q))
    public=unary_union([v[-1] for v in spaces.values()])
    public_walk=public.buffer(-1.2)
    assert public_walk.geom_type=='Polygon' and all(public_walk.intersects(s[-1]) for s in spaces.values())
    assert COAST.covers(CITY.union(ISLAND)) and all(public.covers(Point(xy)) for xy in GATES.values())
    assert COAST.covers(Point(HIST).buffer(7))
    assert {r['role'] for k,r in plots.items() if k!='GatePier'} == IDS
    for key,row in plots.items():
        q=shape(row['footprint'])
        row['frontage']=round(q.boundary.intersection(public.boundary).length,2)
        assert row['frontage']>=5,key
        row['joins']=[k for k,r in plots.items() if key!=k and r['block']==row['block']
                      and q.boundary.intersection(shape(r['footprint']).boundary).length>1]
    total=unary_union([CITY,ISLAND,BRIDGE])
    all_parts=[wall,*[v[-1] for v in spaces.values()],*[shape(s['footprint']) for s in plots.values()]]
    union=unary_union(all_parts)
    assert total.symmetric_difference(union).area<1e-5 and abs(sum(a.area for a in all_parts)-union.area)<1e-5
    assert spaces['Market'][-1].covers(box(-57,-104,-53,-102))
    areas=dict(assessed=total.area,city=CITY.area,plots=sum(p.area for p in parts),wall=wall.area,public=public.area)
    annex=waterfront()
    proposal=composition(plots,spaces)
    return dict(frame='Local metres EN. Heights are proposed datums above water.',
        design='Owner overview 440bac5c54587fc5f20f8fdee63db099e572960f; working measured composition and eastern shore hall revision, awaiting built verification.',
        composition=proposal, waterfront=annex,
        area_m2={k:round(v,5) for k,v in areas.items()}, Hist=HIST,
        CardruhnStall=dict(host='Market',reserve=mapping(box(-57,-104,-53,-102))),
        plots=plots,spaces={k:dict(use=u,paving=p,focus=f,z={'Hearing':19.2,'CourtWest':15,'CourtEast':15,'StepsEast':6.6,'StepsWest':6.6,'ShrineCourt':9,'RecordLane':16}.get(k,2.4),footprint=mapping(g)) for k,(u,p,f,g) in spaces.items()},gates=GATES,wall=mapping(wall),
        outer_reserves={k:mapping(g) for k,g in [('QuestBerth',box(60,-48,73,-44)),('PublicBerth',box(60,-97,73,-91))]},
        ClaimsStair=dict(start=[-61,-100,2.4],end=[-61,-60,19.2],width=8,risers_per_flight=24,flight_start_north=[-98.5,-89.1,-79.7,-70.3],rise=.175,going=.325))

def waterfront():
    """Working reed row at the surveyed east bank; existing household annexes.
    Their ground plots retain service/storage, no additional ownership inferred.
    This is a separate horizontal account because it stands off the city wall.
    """
    deck=box(-13,-91,-4.5,-61)
    dwellings={}
    for i,key in enumerate(('Canal17','Canal18','Canal23','Canal16')):
        g=box(-10.4,-90.2+6.5*i,-5.,-90.2+6.5*(i+1))
        dwellings[key]=dict(footprint=mapping(g),role=key,use='Reed dwelling annex; retain original household custody',z=2.4,height=4.4)
    houses=unary_union([shape(r['footprint']) for r in dwellings.values()])
    walk=deck.difference(houses)
    assert CITY.intersection(deck).area==0 and ISLAND.intersection(deck).area==0
    assert BRIDGE.touches(deck) and walk.touches(BRIDGE)
    assert box(-13,-91,-10.4,-61).within(walk)
    assert abs(deck.area-houses.area-walk.area)<1e-7 and walk.buffer(-1.2).geom_type=='Polygon'
    for k,v in dwellings.items(): assert deck.covers(shape(v['footprint'])) and COAST.intersection(shape(v['footprint'])).area>0,k
    return dict(scope='Annex envelope and walk only; pile lengths, ownership and boat access require fitted model and game checks.',
                deck=mapping(deck),walk=mapping(walk),area_m2=dict(deck=deck.area,houses=houses.area,public=walk.area),
                joins='Four contiguous bays and a minimum 2.6m inner walk from the north edge of the bridge; outer landing positions pending.',
                dwellings=dwellings)


def composition(plots,spaces):
    """The approved skyline and functional land commitments in measured plans.
    Upper envelopes are proposed masses, not finished interiors.
    """
    import hashlib
    from shapely.affinity import rotate
    from shapely.ops import polylabel
    assert hashlib.sha256((ROOT.parent/'concepts/overview.png').read_bytes()).hexdigest()==OVERVIEW_SHA256
    p={k:shape(r['footprint']) for k,r in plots.items()}
    c=p['ThornPalace']
    low=c
    mid=c.buffer(-1.25,join_style=2).intersection(box(-300,-300,300,-33.0))
    high=mid.buffer(-1.25,join_style=2).intersection(box(-300,-48.5,300,-35.6))
    assert low.covers(mid) and mid.covers(high) and high.area>65
    tiers=[dict(name='Occupied podium',floor=19.2,top=22.6,footprint=mapping(low),use='Palace arrival, reception and offices; hearing remains public on lower apron.'),
           dict(name='Terrace gallery',floor=22.6,top=26.2,footprint=mapping(mid),use='Occupied upper range; stairs and recessed courtyard.'),
           dict(name='Upper apartments',floor=26.2,top=29.4,footprint=mapping(high),use='Private rooms and raised roof court; room and stair check pending.')]
    front=box(-70.3,-52,-61.7,-46.3)
    rear=box(-64.2,-44.1,-57.0,-39.3)
    assert low.covers(front) and high.covers(rear)
    towers=[dict(name='South pylon',footprint=mapping(front),floor=22.6,top=37.9,view_target=[-66,-52,31.0]),
            dict(name='Upper pylon',footprint=mapping(rear),floor=29.4,top=42.1)]
    crowns=[]
    for key,gold,r,h in [('SaintRoris',True,3.9,4.8),('SaintRorisReturn1',False,3.3,9.1),
                         ('ConclaveOne',False,2.0,6.0),('Votives',False,2.0,5.7)]:
        pin=polylabel(p[key],tolerance=.04)
        r=min(r,pin.distance(p[key].boundary)-.15)
        assert r>1.2
        g=pin.buffer(r)
        assert p[key].covers(g)
        crowns.append(dict(host=key,cap='gold dome' if gold else 'blue crown',centre=list(pin.coords[0]),radius=r,
                            floor=plots[key]['z']+plots[key]['height'],shaft=h,footprint=mapping(g)))
    # Relocate the hall to the eastern shore in the measured alternative.
    # Preserve roles; the apothecary now occupies the old south hall plot as
    # a single joined shop + laboratory. The WaterGate remains the only port.
    shore=json.loads((ROOT/'alternatives/shore-hall.json').read_text())
    hall=shape(shore['geometry']['hall'])
    assert p['StoneMarket'].covers(hall) and hall.distance(p['StoneMarket'].boundary)>1.25
    assert p['StoneMarket'].symmetric_difference(shape(shore['geometry']['new']['StoneMarket'])).area<1e-6
    for key in ('ResinShop','ResinShopReturn1'):
        assert p[key].symmetric_difference(shape(shore['geometry']['new'][key])).area<1e-6
    assert p['ResinShop'].touches(p['ResinShopReturn1'])
    door=Point(*shore['proposal']['hallDoor'])
    approach=shape(shore['geometry']['existingRoute'])
    assert hall.intersection(approach).area<1e-7 and hall.distance(door)<1e-6
    # Hall's residual lot is planned, not an undeveloped allotment.
    public=unary_union([v[-1] for v in spaces.values()])
    deck=waterfront()
    assert unary_union([p['StoneMarket'],public,shape(deck['walk'])]).buffer(1e-6).covers(approach)
    hall_walk=approach.intersection(p['StoneMarket'])
    assert hall_walk.area>3
    assert COAST.covers(hall)
    # North-side attached low sales/storage range and west sheltered work
    # bench line, with a shared hall party wall; geometry follows the measured
    # hall axis, exactly clipped to its parcel. Keep full door approach clear.
    import numpy as np
    t=np.deg2rad(75)
    u=np.array([np.cos(t),np.sin(t)]); v=np.array([-np.sin(t),np.cos(t)])
    centre=np.array([-21.61,-76.])
    def frame(l,d,L,D):
        return Polygon([centre+a*u+b*v for a,b in ((l,d),(L,d),(L,D),(l,D))])
    range0=frame(-3,3.5,4.7,6.5).intersection(p['StoneMarket'])
    assert range0.area>10 and range0.boundary.intersection(hall.buffer(1e-6)).length>3
    assert range0.intersection(hall_walk).area<1e-6
    occupied=hall.union(range0)
    yard=p['StoneMarket'].difference(occupied.union(hall_walk))
    assert abs(sum(s.area for s in (occupied,yard,hall_walk))-p['StoneMarket'].area)<1e-6
    assert occupied.intersection(yard).area<1e-6 and occupied.intersection(hall_walk).area<1e-6
    kiosk=box(-20.45,-67.7,-16.55,-65.1)
    bench=box(-17.35,-64.1,-15.45,-63.5)
    users=LineString([(-19.5,-61),(-18.5,-64.72)]).buffer(.85,cap_style=2)
    assert yard.covers(kiosk) and yard.covers(bench) and kiosk.disjoint(bench)
    assert yard.union(public).buffer(1e-6).covers(users)
    assert kiosk.intersection(users).area<1e-6 and bench.intersection(users).area<1e-6
    hall_plan=dict(host='StoneMarket',footprint=mapping(hall),axis_deg=75,external_m=[14,7],
                    floor=2.4,roofTop=13.4,door=shore['proposal']['hallDoor'],
                    approach=mapping(approach),route_m=shore['existingGate']['length_m'],clearWidth_m=2,
                    occupiedAnnex=mapping(range0),annexRoof=7.3,parcelCourt=mapping(yard),
                    courtFittings={'Covered public balance':mapping(kiosk),'Porter bench':mapping(bench)},
                    balanceApproach=mapping(users),balanceApproachWidth_m=1.7,

                    parcelCourtsUse='Covered public balance and grain sampling, open rain-water yard, porter bench, storage access and drenched wall-foot drain. Keep easement and doorway clear.',
                    portal='Existing WaterGate, via LowerRim and WeighYard, no new curtain opening.',
                    groundMin_m=shore['proposal']['groundUnderHall']['groundMin_m'],
                    groundMax_m=shore['proposal']['groundUnderHall']['groundMax_m'],
                    minPlanMargin_m=shore['proposal']['minPlanMargin_m'],
                    deckGap_m=shore['proposal']['hallToDeck_m'],
                    bridgeGap_m=shore['proposal']['hallToBridge_m'],
                    lowerRimGap_m=shore['proposal']['hallToLowerRim_m'],
                    ground='Surveyed low shore, raised structural podium to +2.4; no water or shore change. Real grade, support, path and shell proof pending.',
                    proposalEvidence='blocks/alternatives/shore-hall.json')

    # Latest physical street experiment. Keep its measured coordinates and
    # explicitly re-account for intersections with the re-parcelled city.
    evidence=ROOT.parent/'research/Physical/merchant/landing/widen.json'
    trial=json.loads(evidence.read_text())
    mask=shape(trial['planMass'])
    assert CITY.covers(mask)
    overlaps=lambda ds:{k:round(mask.intersection(g).area,4) for k,g in ds.items() if mask.intersection(g).area>1e-4}
    hard={k:spaces[k][-1] for k in ('ClaimsStair','FortRoad','Coldbrine','NineCourt','NineWay')}
    hard.update(wall=shape(CITY.difference(CITY.buffer(-2.15,join_style=2)).__geo_interface__),cardruhn=box(-57,-104,-53,-102))
    assert all(mask.intersection(g).area<1e-6 for g in hard.values())
    stele=Point(-57.5,-117.5).buffer(2.65)
    assert spaces['Market'][-1].covers(stele) and stele.distance(mask)>1.0 and not stele.intersects(box(-57,-104,-53,-102))
    setback_caps={'Canal26':(4.0148442,7.0148442,10.0148442),'Canal27':(10.8,13.8,16.8),
                  'Canal11':(10.8,13.8,17.8),'Vicecanons':(19.2,22.2,26.2)}
    setbacks={}
    for key,(floor,lower,upper) in setback_caps.items():
        saved=trial['setbacks'][key]
        a,b=(box(*saved[k]['bounds']) for k in ('lowerRectangle','upperRectangle'))
        assert p[key].covers(a) and a.covers(b)
        setbacks[key]=dict(floor=floor,lowerRoofCap=lower,upperRoofCap=upper,
            lowerFootprint=mapping(a),upperFootprint=mapping(b),
            lowerArea_m2=saved['lowerArea_m2'],upperArea_m2=saved['upperArea_m2'],
            minLowerViewClearance_m=saved['towerLower']['minGap_m'],
            minUpperViewClearance_m=saved['towerUpper']['minGap_m'],
            additionalEnvelopeAllowance_m=saved['additionalEnvelopeAllowance_m'],
            horizontalAllowance_m=saved['horizontalAllowance_m'])
    return dict(reference=dict(path='concepts/overview.png',commit=SOURCE_COMMIT,gitBlob=OVERVIEW_BLOB,sha256=OVERVIEW_SHA256),
                marketStele=dict(centre=[-57.5,-117.5],radius=2.65,footprint=mapping(stele),
                    clearTrial_m=round(stele.distance(mask),4),use='Planted stone marker, in view of the offset ascent. Preserve Cardruhn and the demonstration.'),
                palace=dict(tiers=tiers,pylons=towers,roofTail='Low screened garden/tail on the podium, no inaccessible decorative upper mass.'),
                shrine=dict(crowns=crowns,precinct='ShrineCourt ceremonial pool, high eastern blue and gold silhouettes'),
                waterfrontHall=hall_plan,
                merchantTrial=dict(scope='Actual tested sample reservation, not a resolved installed parcel or change to the measured court.',
                    evidence='research/Physical/merchant/landing/widen.json',eye=trial['eye'],selected=trial['selected'],
                    footprint=mapping(mask),intersectedPlots=overlaps(p),intersectedSpaces=overlaps({k:s[-1] for k,s in spaces.items()}),
                    retainedDisplacedUses=list(trial['uses']),stairTarget=trial['views']['stair']['targetWorldXYZ'],
                    targetPylon=[-66,-52,31],setbackRectangles=setbacks,next='Resolve actual sample allocation and setbacks against this changed plan. Keep all nine uses, actual measured walking and shared 1.15m eye interval.'),
                fort=dict(centre=[-245,-35],plateau=mapping(box(-267,-57,-223,-13)),datum=10.286,
                          footprint=mapping(box(-265,-55,-225,-15)),west=[-265,-35],east=[-225,-35],
                          tollRoad=[[-225,-35],[-220,-35],[-209,-46],[-176,-53],list(GATES['West'])],
                          access='Retain separately measured toll road, east postern to jetty and distinct garrison/law.'),
                constraints=['Retain surveyed coast, south gate and Coldbrine, connected fields, separate hill fort, old west keep, existing households and roles.',
                             'Actual stairs remain at east -61; primary aerial angle places them behind and offset from flowering market stele.',
                             'Use daylight and muted costly surfaces, no inferred heraldry.'])


if __name__=='__main__':
    report=json.dumps(review(),indent=1)+'\n'
    (ROOT/'district.json').write_text(report)
    (ROOT/'blueprint.json').write_text(report)
