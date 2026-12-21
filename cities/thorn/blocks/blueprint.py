"""Proposed Thorn ground plan. Local metres from the project pin, east and north."""
from pathlib import Path
import json

from shapely import Polygon, LineString, box, unary_union, set_precision
from shapely.geometry import shape, mapping
from shapely.ops import split

ROOT = Path(__file__).parent
COAST = shape(json.loads((ROOT.parent/'terrain/coast.json').read_text())['land'])
CITY = Polygon([(-108,-112),(-108,-49),(-77,-42),(-45,-27),(-13,-23),
                (-13,-104),(-37,-134),(-89,-134)])
ISLAND = box(39,-102,58,-32)
BRIDGE = box(-13,-79,39,-73)
GATES = dict(West=(-108,-90), Coldbrine=(-52.34,-134), Quay=(-13,-76))

# Named public ground first. Bounds are west, south, east, north.
SPACES = [
 ('ClaimsStair',(-65,-100,-57,-60),'Hearing ascent','basalt','lantern pylons and rain runnels'),
 ('Hearing',(-77,-60,-45,-53),'Claims and release','worn limestone','writ stone, waiting bench and rain chain'),
 ('RecordLane',(-62,-41,-45,-38),'Archive deliveries','brick','sealed chests beneath a projecting hoist'),
 ('Market',(-74,-113,-45,-100),'Cardruhn trade and demonstration','dark flagstones','carved stele, grain balance and public drain'),
 ('Coldbrine',(-55.34,-135,-49.34,-113),'Southern cart arrival','setts','salt tally and inset wheel guards'),
 ('GateStreet',(-109,-93,-81,-87),'West gate patrol','setts','watch bell, covered scales and lamp niche'),
 ('SmithYard',(-106,-87,-90,-77),'Forge and deliveries','cinder brick','smelter, quench trough and tool rail'),
 ('NineCourt',(-106,-70,-81,-64),'Devotions','reused limestone','oil table beneath the old keep'),
 ('Petitioners',(-81,-104,-77,-42),'Climb to the hall','stair brick','scrivener ledge and shaded seat'),
 ('Cistern',(-91,-108,-74,-100),'Merchant street','fired tile','Tsonac cistern, seats and jade spouts'),
 ('WashLane',(-106,-112,-91,-108),'Cloth rinsing','grated stone','wash vats and line posts'),
 ('SelothLane',(-91,-119,-88,-93),'Timber row deliveries','timber','hand winch and net pegs'),
 ('RushWalk',(-91,-122,-40,-119),'Route to the fields','brick','cart rests and a broken millstone'),
 ('Votive',(-45,-100,-41,-23),'Pilgrim stair','limestone','incense dishes, weathered relief and oil pans'),
 ('ShrineCourt',(-41,-48,-21,-39),'Roris offerings','blue tile','family niches and covered font'),
 ('RelicLane',(-29,-73,-26,-48),'Bronze and relics','brick','old workbench, lamp and crate shelves'),
 ('Wage',(-45,-108,-41,-100),'Wage disputes','limestone','bench and stone ledger'),
 ('GrainBend',(-41,-108,-35,-78),'Grain wagons','setts','bollards and awning over the wage desk'),
 ('WaterGate',(-41,-79,-12,-73),'Dock gate arrival','setts','bell and mooring rings in reused stone'),
 ('WeighYard',(-31,-88,-15,-79),'Storage and weighing','stone','beam, weights and bonded chest'),
 ('DryingLane',(-35,-104,-23,-101),'Crop drying','terracotta','drying trays under a shed'),
 ('StoreLane',(-26,-101,-23,-88),'Guild store deliveries','brick','sack slide and tool hooks'),
 ('Bridge',(-13,-79,39,-73),'Channel crossing','timber','shelter at the bridgehead and guide lamps'),
 ('ShipQuay',(52,-73,58,-32),'Quest boarding','timber','gangway winch, cargo nets and guard lantern'),
 ('Arrival',(39,-79,58,-73),'Public boatman and waiting','stone','bollards and carved fare post'),
 ('SouthQuay',(52,-102,58,-79),'Quiet deliveries','timber','low tide ladder, net mending bench and lantern'),
 ('HideYard',(45,-66,52,-58),'Hide curing','wood grating','tanning rack and drip channels'),
]

PIERS = {'QuestBerth': box(58,-48,73,-44), 'PublicBerth': box(58,-79,73,-73)}

def ground():
    inner = set_precision(CITY.buffer(-2,join_style="mitre"), 0.0000001)
    occupied = {}
    for name, rect, use, paving, focus in SPACES:
        mask = CITY if name in ('WaterGate','Coldbrine','GateStreet') else inner
        if rect[0] >= 39:
            mask = ISLAND
        if name == 'Bridge':
            mask = BRIDGE
        occupied[name] = set_precision(box(*rect), 0.0000001).intersection(mask).difference(unary_union(list(occupied.values())))
    public = unary_union(list(occupied.values()))
    wall = CITY.difference(inner).difference(public)
    blocks = inner.union(ISLAND).difference(public)
    return occupied, public, wall, sorted(blocks.geoms,key=lambda p: (p.bounds[0],p.bounds[1]))

# Each run has a real plot seam at each cut. A change of axis makes a return.
RUNS = [
 ('timber','x',[-101,-96],['Canal01','Canal02','Canal03']),
 ('imperial','x',[-90],['WestForge','TollClerk']),
 ('imperial','x',[-96,-87],['OldKeep','Nine','Canal25']),
 ('timber','x',[-89,-80,-72,-64],['Canal04','Canal05','Canal06','Canal07','Canal08']),
 ('tile','x',[-74,-65],['MerchantHall','Canal09','Canal10']),
 ('timber','x',[],['TwoLanterns']),
 ('civic','y',[-91,-84,-77,-70],['StoneMarket','Canal26','Canal11','Canal12','Vicecanons']),
 ('civic','x',[],['ThornPalace']),
 ('dres','y',[-91,-84,-77,-70],['Cardruhn','TearFactors','Canal27','Canal13','Riana']),
 ('reed','y',[-122,-111,-104,-96],['Canal14','Canal15','Canal16','Canal17','Canal18']),
 ('velothi','y',[-65,-57,-48,-39],['Canal19','Canal21','Canal22','Votives','SaintRoris']),
 ('velothi','y',[-65,-57],['ResinShop','Canal23','ConclaveOne']),
 ('dres','x',[],['GuildGranary']),
 ('timber','y',[-94],['Canal20','DockTavern']),
 ('timber','y',[-66,-58,-42],['Canal28','HideStore','Ulvarys','Canal24'])
]

def parcels(blocks):
    for index,(block,run) in enumerate(zip(blocks,RUNS,strict=True)):
        style,axis,cuts,ids=run
        for key,lo,hi in zip(ids,[-200]+cuts,cuts+[200],strict=True):
            part=block.intersection(box(lo,-200,hi,200) if axis=='x' else box(-200,lo,200,hi))
            yield key, style, index, part.buffer(0)

def review():
    spaces,public,wall,blocks = ground()
    sites = list(parcels(blocks))
    ids = {s[0] for s in sites}
    legacy = json.loads((ROOT.parent/'plan.json').read_text())
    required = {s['id'] for s in legacy['buildings'] if not s['id'].startswith('Moth')}
    assert required <= ids and len(ids)==len(sites)
    assert COAST.covers(CITY.union(ISLAND))
    walk = public.buffer(-1.2)
    assert walk.geom_type == 'Polygon' and not walk.is_empty
    assert all(walk.intersects(g) for g in spaces.values())
    for xy in GATES.values():
        assert public.covers(LineString([xy,(xy[0],xy[1]+.05)]))
    plots = {}
    for key,style,run,g in sites:
        frontage = g.boundary.intersection(public.boundary).length
        assert g.geom_type == 'Polygon' and g.is_valid and g.area >= 40 and frontage >= 5, key
        shared = [n for n,_,j,p in sites if run==j and n!=key and
                  g.boundary.intersection(p.boundary).length>1]
        assert shared or key in ('ThornPalace','GuildGranary','TwoLanterns')
        plots[key] = dict(style=style,block=run+1,frontage=round(frontage,2),
                          joins=shared,footprint=mapping(g))
    total = unary_union([CITY,ISLAND,BRIDGE])
    all_parts = [wall,*spaces.values(),*[s[-1] for s in sites]]
    union = unary_union(all_parts)
    overlap = sum(a.area for a in all_parts)-union.area
    residual = total.symmetric_difference(union).area
    assert abs(overlap)<1e-5 and residual<1e-5
    for key,pier in PIERS.items():
        assert pier.touches(public) and COAST.disjoint(box(72,pier.bounds[1],73,pier.bounds[3]))
    assert spaces['Market'].covers(box(-57,-104,-53,-102))
    areas = dict(assessed=total.area,plots=sum(s[-1].area for s in sites),
                 wall=wall.area,public=public.area,overlap=max(0,overlap),residual=residual)
    return dict(frame='local metres EN from Thorn pin, planning envelopes only',
                area_m2={k:round(v,5) for k,v in areas.items()},
                gates=GATES, outer_reserves={k:mapping(g) for k,g in PIERS.items()}, plots=plots, wall=mapping(wall),
                spaces={k:dict(use=u,paving=m,focus=f,footprint=mapping(spaces[k]))
                        for k,_,u,m,f in SPACES},
                CardruhnStall=dict(host='Market',reserve=mapping(box(-57,-104,-53,-102))),
                ClaimsStair=dict(start=[-61,-100,2.4],end=[-61,-60,19.2],
                                 width=8,risers_per_flight=24,
                                 flight_start_north=[-98.5,-89.1,-79.7,-70.3],
                                 rise=.175,going=.325))

def draw(report):
    import matplotlib.pyplot as plt
    from shapely.plotting import plot_polygon
    fig = plt.figure(figsize=(15,10),facecolor='#18232a')
    ax=fig.add_axes([.02,.085,.96,.78])
    ax.set_facecolor('#203d45')
    def fill(g,c,edge='#282828',lw=.7):
        plot_polygon(g,ax=ax,add_points=False,facecolor=c,edgecolor=edge,linewidth=lw)
    fill(COAST,'#485547','#8da992',1.5)
    palette=dict(timber='#836751',imperial='#7c7172',velothi='#386263',dres='#965640',
                 civic='#924432',reed='#7e723e',tile='#895044')
    ss,p,w,b=ground()
    fill(w,'#272425')
    for key,style,index,g in parcels(b):
        fill(g,palette[style])
    for key,g in ss.items():
        fill(g,'#e2cc9e' if key in ('Market','Cistern','Hearing','ShrineCourt','WeighYard','SmithYard') else '#b7ae95','#938366',.35)
    for pier in PIERS.values():
        fill(pier,'#b7ae95')
    for y in report['ClaimsStair']['flight_start_north']:
        for i in range(24):
            ax.plot([-65,-57],[y+i*.325]*2,color='#41332f',lw=.45)
    fill(shape(report['CardruhnStall']['reserve']),'#611f12')
    def label(x,y,t,s=9,c='#fff5da',a=0):
        ax.text(x,y,t,fontsize=s,color=c,ha='center',va='center',rotation=a)
    for x,y,t in [(-61,-48,'PALACE'),(-71,-64,'Hall'),(-51,-64,'Riana'),(-29,-33,'St Roris'),
                 (-35,-52,'One'),(-101,-57,'Keep'),(-92,-56,'Nine'),(-98,-74,'Forge'),
                 (-71,-95,'Market\nhall'),(-51,-95,'Cardruhn'),(-81,-113,'Merchants'),
                 (-35,-69,'Resin'),(-31,-95,'Store'),(45,-50,'Ulvarys'),(46,-86,'Tavern'),
                 (42,-62,'Hides')]:
        label(x,y,t,8)
    for x,y,t in [(-61,-109,'GRAIN MARKET'),(-61,-56.5,'HEARINGS'),(-32,-43.5,'RITES'),
                 (-23,-83,'WEIGH'),(-98,-82,'SMITHY'),(-83,-105,'CISTERN'),(13,-76,'GRAIN BRIDGE')]:
        label(x,y,t,8,'#302b26')
    label(-117,-90,'Fort   ←',11)
    label(-52.34,-138,'↓   Coldbrine',10)
    label(14,-62,'INLET',11,'#8eb9bc')
    label(65,-83,'Boatman',9,'#c1dbdc')
    label(65,-52,'Quest ship',9,'#c1dbdc')
    ax.plot([2,22],[-123,-123],color='#fff5da',marker='|')
    label(12,-119,'20 m')
    label(-119,-36,'↑\nN',14)
    ax.set(xlim=(-126,69), ylim=(-143,-17),aspect='equal',xticks=[],yticks=[])
    fig.text(.027,.929,'THORN     /     THE GRAIN ROAD',size=24,color='#f4e6c9')
    fig.text(.027,.889,'PROPOSED GROUND PLAN     •     48 plots, 15 blocks, 27 public spaces     •     16.8 m climb to the hearings',size=13,color='#bccdcc')
    for i,(name,c) in enumerate(palette.items()):
        fig.text(.033+.135*i,.034,'  '+name.capitalize()+'  ',color='#fff5da',fontsize=13,bbox=dict(facecolor=c,edgecolor='none'))
    fig.savefig(ROOT/'plan.png',dpi=130)
    plt.close(fig)

if __name__ == '__main__':
    report = review()
    print(report['area_m2'])
    (ROOT/'blueprint.json').write_text(json.dumps(report,indent=1)+'\n')
    draw(report)
