"""Tsonac's measured concept allocation. East, north and water-relative height in metres."""
from pathlib import Path
import json
from itertools import combinations
from shapely import Polygon, Point, box, LineString, unary_union
from shapely.geometry import mapping, shape

ROOT = Path(__file__).resolve().parent
CITY = Polygon([(-51,-33),(-38,-39),(-16,-40),(5,-44),(21,-44),(38,-35),(50,-22),
                (50,23),(44,30),(26,38),(9,45),(-19,48),(-35,48),(-48,34),
                (-54,18),(-54,-20)])
ARCHES = {'WestWay':(-30,44),'ThornCauseway':(12,-42),'Quay':(49,-5),'RootLanding':(34,-6)}
RINGS = {'SleepingHist':(0,0,6),'Mud':(34,0,4.5)}
def streets():
    spaces = {}
    def lay(name, use, paving, focus, z, g, study):
        p = g.intersection(CITY).difference(unary_union([shape(v['footprint']) for v in spaces.values()]))
        spaces[name] = dict(use=use,paving=paving,focus=focus,z=z,reference=study,footprint=mapping(p))
    def street(name,use,focus,z,w,points,study,paving='grooved ashlar'):
        lay(name,use,paving,focus,z,LineString(points).buffer(w/2,cap_style='flat',join_style='mitre'),study)
    lay('HistSquare','Shrine blessing, audiences and meeting place','broad rubbed flags',
        'triple stone ring, root void, recessed offering ledge and water slots',10,box(-17,-13,15,13),'05')
    lay('RootLanding','Helstrom transfer and wait','drained setts','mud ring, caller perch, bubble socket and drain',2,box(27,-9,40,6),'04')
    lay('Quay','Thorn raft and rope cart','tidal blocks','landing steps, post sockets, paired moorings and cart stand',1.5,box(40,-14,52,6),'03')
    lay('Cargo','Xanuc blocks for Thorn','ribbed loading flags','winch, tackle seat, rub rails and squared timber beds',1.5,box(40,6,52,20),'03')
    street('MarketStair','Arrival climb','two resting ledges, stair cheeks, roof drains and display recess',5,8,[(13,-3),(20,-5),(29,-5)],'04')
    street('ThornCauseway','Low forest approach','lintelled watch, brazier, carved drain and guard recess',3.5,6,[(12,-47),(12,-34),(9,-26),(9,-11)],'01')
    street('Arcade','Market frontage','woven discs, scales, wet counter edge and standing pitches',5,5,[(9,-17),(15,-17),(21,-6)],'08')
    spaces['Arcade']['footprint']=mapping(shape(spaces['Arcade']['footprint']).union(box(11,-15,18,-6)).difference(unary_union([shape(v['footprint']) for k,v in spaces.items() if k!='Arcade'])))
    street('BankWalk','Thorn connection via shore','handrails, rope cleats, lantern recesses, spout and water steps',1.5,4,
           [(12,-37),(22,-37),(34,-31),(43,-20),(44,-12)],'01')
    street('WestWay','High road from Tselan','carved watch lintel, brazier and porter rest',17,5,
           [(-30,50),(-30,33),(-22,20),(-12,10)],'02')
    street('MasonsLane','Turn beneath occupied link','chalk line, lintel bearings, kerb drain and split stone',11,4,
           [(4,11),(4,22),(1,30),(1,35)],'06')
    street('RoofWalk','Homes and cistern approach','stepped channel, wash ledge, wall rings and rope eyes',15,4,
           [(-29,31),(-13,33),(1,35),(16,31),(24,26)],'13')
    street('WaterStair','Work terrace to loading court','recessed tool bench, cistern overflow and lamp niches',6,5,
           [(11,9),(21,14),(32,17),(43,15)],'03')
    street('CartPass','Service return and hunter deliveries','covered stretch, paired wear ruts and ledger shelf',8,4,
           [(24,15),(24,25),(32,29),(51,18)],'06')
    lay('BreakersCourt','Mason families split and dress stone','chip bed','dressing block, shear legs, catch trench and shade socket',12,box(-13,19,-3,28),'13')
    street('ToolPass','Carry cut stones','wheel guards and return drain',12,3,[(-4,23),(5,23)],'06')
    lay('HearthCourt','Meals and laundry','fired paving','communal hob, wash trough, clothesline posts, wood niche',12,box(10,20,17,24),'13')
    street('HearthPass','Laundry and water','tiled drip edge and tank',12,3,[(2,22),(11,22)],'13')
    lay('PetitionCourt','Two elders and guests','stone pavers','shaded bench, petition ledge and lamp',12,box(-45,15,-33,24),'05')
    street('EldersTurn','Court to high way','carved threshold and council bench',12,3.5,[(-34,18),(-19,18)],'02')
    lay('ResinCourt','Prepare remedies','sealed flags','resin trough, pot seats and drying trays',5,box(22,-29,30,-22),'08')
    street('ResinLane','Apothecary supplies','wash drain and shelf',5,3,[(26,-23),(26,-7)],'08')
    lay('DreamCourt','Visitors and students','cool shaded flags','carved bowl, reading bench and screen supports',9,box(-11,-32,0,-24),'12')
    street('PupilPass','Inner court entrance','seating return, drip ledge and book niche',9,3,[(-1,-28),(11,-28)],'12')
    lay('BankApron','Ties and passing boats','dressed tidal edge','silt marks, reed pockets, rope rings and spillway',1,Polygon([(15,-46),(15,-37),(22,-37),(34,-31),(43,-20),(44,-14),(52,-14),(52,-46)]),'03')
    street('CouncilWalk','Upper circuit below elders','seating strip, closed channel and cup seats',11,4,[(-56,8),(-16,8)],'05')
    street('TempleBack','Service and drainage access','sheet drain, spout mouths and retaining nibs',10,3,
           [(-51,9),(-51,-30.5),(-16,-30.5),(-14,-29),(-10,-29)],'05')
    lay('Fountain','Watch water reserve','grooved steps','rain cistern, grating, trough and tablets',16,box(-42,30,-36,37),'02')
    street('WaterRun','Watch change','pitcher niches, flood slots and strap hooks',16,3,[(-37,33),(-30,35)],'02')
    lay('RainGarden','Catch runoff from summit','gravel bed','root checks, stone lip and splash strip',9,box(-54,-27,-52.5,7),'05')
    return spaces


def trimmed(g):
    """Remove zero-width reversals left by intersections of collinear plot edges."""
    if g.interiors:
        raise ValueError("Courts must have an access passage")
    pts=list(g.exterior.coords)[:-1]
    for _ in range(len(pts)):
        for i,(x,y) in enumerate(pts):
            X,Y=pts[i-1]; u,v=pts[(i+1)%len(pts)]
            if abs((X-x)*(v-y)-(Y-y)*(u-x))<1e-9 and (X-x)*(u-x)+(Y-y)*(v-y)>0:
                del pts[i]
                break
        else:
            break
    result=Polygon(pts)
    assert g.symmetric_difference(result).area<1e-7
    return result


def blocks(s):
    lots=CITY.difference(unary_union([shape(v['footprint']) for v in s.values()]))
    plots={}
    def neighbourhood(i,x,y):
        mass=next(q for q in lots.geoms if q.contains(Point(x,y)))
        def parcel(name,use,z,height,cut=None):
            nonlocal mass
            g=mass if cut is None else mass.intersection(cut).buffer(0)
            mass=mass.difference(g)
            if g.geom_type=="MultiPolygon":
                whole=g.area
                g=max(g.geoms,key=lambda p:p.area)
                assert whole-g.area<1e-8,(name,whole-g.area)
            assert g.geom_type=='Polygon' and g.area>18,(name,g.wkt)
            plots[name]=dict(block=i,role=use,style='Tsona-Kaleel stone',z=z,height=height,
                             footprint=mapping(trimmed(g)))
        return parcel

    put=neighbourhood(1,-33,-13)
    put('Xanmeer','Open summit, flanking stairs, portal to council and lower halls',10,18,box(-49,-29,-17,3))
    put('PyramidSkirt','Drain courses and planted plinth joined to north and west returns',10,1.2,
        box(-54,-40,-17,10))
    put('ListeningRoom','Students and dream visitors',10,4.3,box(-4,-34,7,-13))
    put('TreeMindersHall','Sisei-Xul teaching hall, spell trader and dwelling',10,5.2)

    put=neighbourhood(2,-40,27)
    put('HighWatch','Watch shelter and shared cistern',16,3.5,box(-55,19.75,-20,50))
    put('ElderWest','Elder household and household yard',12,4.1,box(-55,8,-39,29))
    put('ElderEast','Elder household and petition threshold',12,4.7)

    put=neighbourhood(3,-16,23)
    put('QuarryHouse','Kaochalit crew lodge backing onto splitting yard',13,4.1,box(-28,12,-10,35).union(box(-25,24.5,3,35)))
    put('MasonWest','Seam claimant and chisel search',11.5,4.4)

    put=neighbourhood(4,8,16)
    put('Forge','Gam-Meesh, grave-iron, anvil, grindstone and bench',11.5,4.7,box(1,12,23,20.5))
    put('MasonEast','Other seam claimant and family',12,4.5,box(2,20.5,12,34))
    put('GamMeeshHouse','Mason-smith household beside forge',12,4.1)

    put=neighbourhood(5,9,38)
    put('QuarryBunks','Second sleeping wing and porter stairs',16,4.3,box(-31,30,-11,49))
    put('CookRow','Shared household kitchens and roof ovens',15,3.8,box(-11,28,6,49))
    put('HuntersHouse','Hunters and hide preparation',14,4.2,box(6,25,21,49))
    put('SmokeHouse','Hides, drying racks and rain screens',12,3.4,box(21,23,34,42))
    put('RaftStore','Pole and rope loft above cart lane',8,3.6)

    put=neighbourhood(6,33,22)
    put('CartStore','Caravan tools and tack',7,3.8,box(24,13,32,30))
    put('Wheelwright','Axle bench and guarded wheel recess',6,3.5)

    put=neighbourhood(7,23,5)
    put('CarversYard','Open cutting and amulet pavilion',2.5,4.4,box(29,0,42,20))
    put('QuayHouse','Lodgings, provisions, hearth and Thorn buyer',4.5,6.6,box(14,-3,29,8))
    put('CaravanHouse','Owners, ledger and guards’ families',6,4.3)

    put=neighbourhood(8,18,-21)
    put('SapSeller','Apothecary, home and alchemy lab',2.5,4.3,box(27.5,-19,45,0))
    put('LowerMarket','Stone arcade, cloth, fruit, tools and stone goods',5,4.8,box(8,-22,25,0))
    put('ApothecaryStores','Inward-facing potter and resin workrooms',4,3.9,box(27,-41,44,-19))
    put('FruitReturn','Loading arcade and fruit store around market bend',4.5,4.1)

    put=neighbourhood(9,-17,-36)
    put('CarversHomes','Carver households on the southern return',9,4.1,box(-56,-46,-28,-28))
    put('DreamLodgings','Sleeping gallery for visiting families',9,4.1,box(-28,-46,-13,-28))
    put('MarketHomes','Stall keepers and leafy inner court',8,4.3,box(-13,-46,0,-28))
    put('LowWatch','Stone watch shelter and communal cistern',5,3.8)
    return plots

# Proposed upper links. Each rectangle crosses a public lane with bearing at both ends.
# Height to underside will be re-tested with the actual stair run and built shell.
LINKS={
 'CouncilGallery':('PyramidSkirt','ElderEast',(-32,5,-28,11),'covered route from elders'),
 'PorterLoft':('HighWatch','QuarryBunks',(-33.5,39,-26.5,42),'sheltered porter post'),
 'BunkStair':('QuarryHouse','QuarryBunks',(-20,29,-17,36),'sleeping gallery'),
 'BridgeRoom':('MasonWest','Forge',(1,16,7,20),'occupied room over Masons Lane'),
 'AxleGallery':('GamMeeshHouse','CartStore',(21,21,27,23),'covered tack lift'),
 'LoadBridge':('CartStore','CaravanHouse',(27,12,29,20),'ledger and stores'),
 'RoofGardens':('TreeMindersHall','DreamLodgings',(-16,-33,-14,-26),'roof garden scupper'),
 'LowLintel':('LowWatch','FruitReturn',(7.5,-34,16,-31),'market bind over watch street')
}
# Ordered preferences for the street or court outside each principal threshold.
PREFS={
 'Xanmeer':['HistSquare'],'TreeMindersHall':['HistSquare'],'ListeningRoom':['DreamCourt'],
 'ElderWest':['PetitionCourt'],'ElderEast':['PetitionCourt'],'QuarryHouse':['BreakersCourt'],
 'MasonWest':['MasonsLane'],'MasonEast':['MasonsLane'],'Forge':['HistSquare'],
 'GamMeeshHouse':['HearthCourt'],'CarversYard':['Cargo'],'CaravanHouse':['WaterStair'],
 'LowerMarket':['Arcade'],'SapSeller':['RootLanding'],'QuayHouse':['MarketStair'],
 'FruitReturn':['BankWalk'],'HuntersHouse':['RoofWalk'],'SmokeHouse':['CartPass'],'HighWatch':['WestWay']
}

def approach(g, k, spaces, core, walk):
    """Reserve a 1.8 m bay, landing centre 1.35 m outside and a clear entry return."""
    from shapely.geometry.polygon import orient
    pts=list(orient(g).exterior.coords)
    options=[]
    for (x,y),(X,Y) in zip(pts,pts[1:]):
        length=((X-x)**2+(Y-y)**2)**.5
        if length<2.2:continue
        a,b=(X-x)/length,(Y-y)/length
        for t in [length/2]+[i/2 for i in range(3,int(length*2)-2)]:
            u,v=x+a*t,y+b*t
            if k=='Xanmeer':
                if abs(u+17)>.01 or not y<=-10<=Y:continue
                v=-10
            station=Point(u+1.35*b,v-1.35*a)
            if not core.contains(station):continue
            landing=Polygon([(u+a*s+b*d,v+b*s-a*d)
                            for s,d in [(-.9,.03),(.9,.03),(.9,1.45),(-.9,1.45)]])
            inner=Polygon([(u+a*s+b*d,v+b*s-a*d)
                            for s,d in [(-.9,-.03),(.9,-.03),(.9,-1.3),(-.9,-1.3)]])
            if not g.covers(inner) or not walk.covers(landing):continue
            target=next(name for name,zone in spaces.items() if zone.covers(station))
            score=100*(target in PREFS.get(k,[]))+min(t,length-t)
            options.append((score,dict(on=target,xy=[u,v],normal=[b,-a],station=list(station.coords[0]))))
    assert options,k
    return max(options,key=lambda item:item[0])[1]


def public_floor(s):
    return unary_union([g for k,g in s.items() if k not in ('RainGarden','BankApron')]).difference(
        unary_union([Point(x,y).buffer(r,quad_segs=16) for x,y,r in RINGS.values()]))

def review():
    s=streets(); p=blocks(s)
    places={k:shape(row['footprint']) for k,row in s.items()}
    parcels={k:shape(row['footprint']) for k,row in p.items()}
    geometry=[*places.values(),*parcels.values()]
    assert all(g.is_valid and g.geom_type=='Polygon' and g.area>5 for g in geometry)
    total=unary_union(geometry)
    assert total.symmetric_difference(CITY).area<1e-6
    assert abs(sum(g.area for g in geometry)-CITY.area)<1e-6
    walk=public_floor(places)
    core=walk.buffer(-1)
    assert core.geom_type=='Polygon'
    assert all(core.covers(Point(xy)) for xy in ARCHES.values())
    assert places['HistSquare'].covers(Point(0,0).buffer(6))
    assert places['RootLanding'].covers(Point(34,0).buffer(4.5))
    access={}
    for k,g in places.items():
        if k in ('RainGarden','BankApron'):continue
        centre=core.intersection(g).representative_point()
        assert not centre.is_empty,k
        access[k]=list(centre.coords[0])
    for k,g in parcels.items():
        if k!='PyramidSkirt':
            p[k]['door']=approach(g,k,places,core,walk)
    seams=[]
    for a,b in combinations(parcels,2):
        length=parcels[a].boundary.intersection(parcels[b].boundary).length
        if length>.5:seams.append(dict(a=a,b=b,length_m=round(length,3)))
    links={}
    for name,(a,b,bounds,detail) in LINKS.items():
        mask=box(*bounds)
        bearing=[round(mask.intersection(parcels[k]).area,2) for k in (a,b)]
        assert min(bearing)>=1.5,(name,bearing)
        assert mask.intersection(walk).area>1,name
        links[name]=dict(hosts=[a,b],bearing_m2=bearing,role=detail,
                         min_soffit_clear_m=3.2,footprint=mapping(mask))
    mass=unary_union([*parcels.values(),*[shape(v['footprint']) for v in links.values()]])
    assert mass.geom_type=='Polygon'
    return dict(frame='East, north, metres from Hist. Proposed elevations in metres above water.',
      design='Image-led concept. Street and bearing reservations await terrain fit, kit geometry and walking tests.',
      city=mapping(CITY),area_m2=dict(city=CITY.area,plots=round(sum(g.area for g in parcels.values()),3),
        public=round(sum(g.area for g in places.values()),3),walkingCore=round(core.area,3)),
      Hist=[0,0],gates=ARCHES,rings=RINGS,plots=p,spaces=s,links=links,seams=seams,stations=access,
      outer_reserves=dict(ThornRaft=mapping(box(50,-12,55,1)),XanucStone=mapping(box(50,6,56,18))),
      composition=dict(discovery='a1c95b0804fd48e0ac686db9931da2a75ef640613a54c9e9bc6c13436f5b6851',
                       east='d1e7596310cfc59c948c0ce70d39f0e7023e04fe7ff83c8aa30fbeade47fcb32'))

if __name__=='__main__':
    data=review()
    (ROOT/'district.json').write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
    print(data['area_m2'])
    print(len(data['plots']),len(data['spaces']),len(data['stations']),len(data['seams']),len(data['links']))
