"""Audit each named open space: use, underfoot, fixed stock, envelopes, routes and views.

    python realm.py                          # Review/realm.json and Review/realm.md
    python realm.py --views Review/ZoneCross --strict

A row lists what stands in the surveyed polygon of the final layout. It does
not judge whether the space looks used. Read every view named in the row.
"""
import argparse,json,re
from collections import Counter
from pathlib import Path
import numpy as np
import shapely as sh
import zones

# Fixed stock by what it offers a visitor. Facade panels, roofs and paving are not fixtures.
ROLES={'drain':('Drain','QuayScupper','Catch','Grate','Scupper','Runoff','ProcessionRunoff'),'cover':('Cover',),
 'guard':('RubStone','RubPost','BootScroll','BootPin'),'seat':('StoneSeat','ProcessionSeat','StairSeat','ArcadeSeat'),
 'water':('WallFont','Cistern','FontRoof','Lily'),'light':('WallLamp','ProcessionLamp'),
 'sign':('ReedSign','GuildBoard','Mark','Medallion','RimBanner','Standard','WritFrame','SessionBell'),
 'tether':('RingBitt','WarpEye','Capstan'),'stall':('RimStall','RimRack','RimSmithBay','RimClothBay','LeanTo','Shade'),
 'monument':('Stele','Shard','UrnPier','Twyllbek','Compass','Petal','Order','Pronaos'),'growth':('Ivy','Creeper'),
 'threshold':('Stoop','DoorFlags','Leaf','Hatch','PassageArch','ProcessionArch','Throat'),'stair':('Stair','Tread','ProcessionTread','WatchFlight','TowerStep')}
PAVING=('Yard','Lane','Apron','DoorFlags','Border','Compass','Petal','Plinth','RimWalk','RimLanding','ReedCourt','Terrace','WatchFoot')

def role(key):
    return next((r for r,stems in ROLES.items() if key.startswith(stems)),None)
def family(key):
    return re.sub(r'\d+x\d+|[EW]\d+[NS]\d+$|\d+$','',re.sub(r'[0-9a-f]{8,}$','',key))

def underfoot(city,spaces,path,pitch=.25):
    """Share of each polygon whose first surface below 1.4 m is paving within one step of its level."""
    blocks,points,_,top,ids,slopes=zones.gather(dict(layout=city['layout'],pieces=city['pieces']),path,spaces,pitch)
    ends=np.cumsum([len(b) for b in blocks])
    for end,block,zone in zip(ends,blocks,spaces):
        ix=np.arange(end-len(block),end);tally=Counter()
        for i,z,n in zip(ids[ix],top[ix],slopes[ix]):
            if i<0:tally['off grade']+=1;continue
            key=family(city['layout'][i][0])
            level=abs(z-zone['centre'][2])<=zones.STEP
            tally['paving' if key.startswith(PAVING) and level and n>=zones.SLOPE else 'off grade' if key.startswith(PAVING) else key]+=1
        yield {k:round(v/len(ix),3) for k,v in tally.most_common(5)}

def audit(city,spaces,ledger,programme,routes,reservations,views,path='atlas/city0.bin'):
    layout=city['layout']
    at=sh.points([(r[1],r[2]) for r in layout])
    stations=ledger.get('stations',{})
    rows=[]
    for zone,floor in zip(spaces,underfoot(city,spaces,path)):
        name=zone['name'];pg=sh.geometry.shape(zone['geometry']).buffer(.3)
        inside=np.flatnonzero(sh.contains(pg,at))
        stock=Counter();kinds=Counter()
        for i in inside:
            r=role(layout[i][0])
            if r:stock[r]+=1;kinds[family(layout[i][0])]+=1
        want=programme.get(name,{})
        envelopes=[r['role'] for r in stations.get('reserved',()) if r['zone']==name]
        furniture=[r['slot'] for r in reservations if pg.contains(sh.Point(r['position'][:2]))]
        unmet=[f'{n} {k}' for z,k,n in stations.get('unmet',()) if z==name]
        both=[]
        for tag,data in routes.items():
            goal=data.get('Ground '+name)
            both.append(dict(stream=tag,passable=bool(goal and goal['passable']),out=goal and goal['distance'],back=goal and goal.get('returnDistance')))
        key='Ground-'+name.replace(' ','-')
        seen=sorted(p.stem[len(key)+1:] for d in views for p in Path(d).glob(key+'-*.png') if p.stem[len(key)+1:] in ('Cross','Foot','Plan','Edge','Front','Block','Return'))
        fixed={k:v for k,v in stock.items() if k not in ('growth','threshold','stair')}
        missing=[*unmet]
        if zone['kind']!='arena':
            if floor.get('paving',0)<.6:missing.append(f"only {floor.get('paving',0):.0%} level paving")
            if not fixed.get('drain') and not fixed.get('cover'):missing.append('no drain or cover')
            if not fixed.get('light'):missing.append('no fixed light')
            if len(fixed)<3:missing.append(f'{len(fixed)} kinds of fixed stock')
            if not all(b['passable'] for b in both) and zone['kind']!='closed yard':missing.append('route')
            if not {'Cross','Foot'}&set(seen):missing.append('no ground view')
        rows.append(dict(name=name,kind=zone['kind'],area=round(zone['area'],1),use=want.get('use',zone['purpose']),
            underfoot=floor,fixed=dict(sorted(stock.items())),stock=dict(kinds.most_common()),envelopes=envelopes,
            furniture=furniture,routes=both,views=seen,missing=missing))
    return rows

def table(rows):
    yield '| Space | Use | Level paving | Fixed stock | Envelopes | Out / back (m) | Views | Open |'
    yield '| --- | --- | --- | --- | --- | --- | --- | --- |'
    for r in rows:
        fixed=', '.join(f'{k} {v}' for k,v in r['fixed'].items()) or 'none'
        slots=', '.join(r['envelopes']+[f"{len(r['furniture'])} furniture"]*bool(r['furniture'])) or '-'
        way=' · '.join(f"{b['out']}/{b['back']}" if b['passable'] else 'blocked' for b in r['routes']) or '-'
        yield f"| {r['name']} ({r['kind']}, {r['area']:.0f} m²) | {r['use']} | {r['underfoot'].get('paving',0):.0%} | {fixed} | {slots} | {way} | {' '.join(r['views']) or '-'} | {'; '.join(r['missing']) or '-'} |"

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--views',action='append',default=[]);cli.add_argument('--out',type=Path,default=Path('Review'))
    cli.add_argument('--strict',action='store_true')
    a=cli.parse_args()
    def read(p,empty):
        p=Path(p);return json.loads(p.read_text()) if p.exists() else empty
    programme=read('plans/stations.json',{}).get('zones',{})
    routes={tag:read(f'Review/nav-{tag}.json',{}) for tag in ('render','collision')}
    rows=audit(read('atlas/city.json',None),read('survey/spaces.json',None)['zones'],read('survey/ground-dressing.json',{}),
               programme,routes,read('survey/reservations.json',[]),a.views)
    (a.out/'realm.json').write_text(json.dumps(dict(zones=rows),indent=1)+'\n')
    (a.out/'realm.md').write_text('\n'.join(table(rows))+'\n')
    open_=[(r['name'],r['missing']) for r in rows if r['missing']]
    print(len(rows),'spaces',len(open_),'with open items',open_)
    if a.strict and open_:raise SystemExit(1)
if __name__=='__main__':main()
