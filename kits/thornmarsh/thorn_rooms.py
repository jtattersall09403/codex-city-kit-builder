"""Bake the same measured Thorn plots as individual cells.

From a staged site run python src/thorn_rooms.py [--only ID ...] [--walk].
A selection is an isolated trial. Only a successful complete run publishes
atlas/rooms/index.json. A service is a programme, not an installed game actor.
"""
from pathlib import Path
import argparse
import math
import tempfile

import numpy as np

import clearance
import homestead
import housing
import roomcheck
import roomkit
from fabric import frame
from roomkit import check, read, write

# Paired to the wall stock in house. Each occupied service needs both
# an object volume and a separate reachable use or inspection point.
USES = {
    'home': ('household chest', 'resident'),
    'inn': ('cooking pot', 'cook'),
    'apothecary': ('alchemy laboratory station', 'alchemist'),
    'smithy': ('stock chest', 'smith'),
    'palace': ('audience seat', 'petitioner'),
    'vicecanons': ('council stolen goods chest', 'clerk'),
    'riana': ('reading desk', 'reader'),
    'one': ('arcane enchanter', 'enchanter'),
    'temple': ('Saint Roris shrine', 'devotee'),
    'nine': ('Nine shrine', 'devotee'),
    'store': ('saltrice sacks', 'porter'),
    'factor': ('ledger desk', 'factor'),
    'trader': ('vendor inventory container', 'merchant'),
    'safehouse': ('member chest', 'keeper'),
    'chainbreakers': ('member chest', 'keeper'),
    'cardruhn': ('shipping strongbox', 'factor'),
    'ulvarys': ('letter chest', 'factor'),
    'guard': ('arms chest', 'guard'),
}
MATERIALS = {'reed':'wicker', 'dres':'ochre', 'imperial':'plaster',
             'palace':'oldstone', 'temple':'plaster'}
COUNTERS = {'inn','apothecary','one','trader','factor','ulvarys','cardruhn','smithy','vicecanons'}
BEDS = {'inn','home','guard','safehouse','chainbreakers'}


def survey(b,source):
    w,d,n = b['w'],b['d'],b['levels']
    check(all(type(v) is int for v in (w,d,n)) and w in (3,5)
          and d in (2,3) and n in (1,2), b['id'], 'unsupported spans')
    style,service = b['style'],b.get('service','home')
    check(style in MATERIALS and service in USES, b['id'], style, service)
    # Verify all four actual courses, including the two side returns.
    # Reuse housing's checks for bay pitch, handedness, duplications and level.
    family = 'palace' if style=='temple' else style
    prefix = 'Tm'+family.title()
    parts = {prefix+'Entry':'plasterentry', prefix+'Light':'plasterlight'}
    rows = []
    for key,*pose in source['layout']:
        if pose[4]!=b['id']:
            continue
        if key in parts or key in ('Leaf','Casement'):
            rows.append([parts.get(key,key), *pose])
    actual = housing.recover(rows,b['id'],dict(bays=[w,d],levels=n,service=service,
                             centre=[b['x'],b['y'],b['z']],yawDegrees=math.degrees(b['a'])))
    walls = [['W'*k for k in (w,d,w,d)] for _ in range(n)]
    walls[0][0] = 'W'*(w//2)+'D'+'W'*(w//2)
    check(actual['walls']==walls, b['id'], 'window or door mismatch')
    return dict(walls=actual['walls'], style=[MATERIALS[style]]*n, tradition=style, trade=service,
                flue=None, rank=2 if style in ('temple','palace') else 1,
                paving='clay' if style in ('temple','dres') else 'flags',
                leaves=[['Leaf',0,-d*1.6+.103,0,math.pi]])


class Cell(housing.Dwelling):
    """Keep the homestead structure, return stair, deck cuts and load leaf."""
    def programme(self):
        W,D = self.W,self.D
        self.trade = service = self.spec['trade']
        self.hearthY = None
        obj,user = USES[service]
        X = W - 1.6
        # Keep the west bay accessible beside the stair foot. The service
        # station faces into the room, across the opposite public counter.
        def actor(label,x,y,z=.017,a=0.):
            self.station(label+' access',x,y,z,a)
        self.checks['centre'] = [0,0,.018]
        lab = service in ('apothecary','one')
        self.reserve(obj,-X,-D+1.,.017,2.06 if lab else 1.56,1.1,2.04 if lab else 1.53,math.pi)
        actor(user,-X,-D+2.21,a=math.pi)
        self.views['Service'] = [[-.38,-D+2.7,1.55],[-X,-D+1.,1.09],20]
        if service in COUNTERS:
            actor('seller',X,-D+.91)
            actor('buyer',X,-D+2.73,a=math.pi)
            self.reserve('till',X+.58,-D+1.778,1.069,.417,.338,.4)
        if service in BEDS:
            loft = (self.levels-1)*homestead.H
            y = -D+.84 if loft else D-.84
            self.reserve({'inn':'rented bed','safehouse':'member bed','chainbreakers':'member bed'}.get(service,'single bed'),X,y,loft+.009,2.05,.87,1.25)
            self.station('wake',X,y+(1.055 if loft else -1.04),loft+.009)
        elif service not in COUNTERS:
            self.reserve('offerings' if service in ('temple','nine') else 'records chest',
                         X,-D+.94,.017,1.49,.89,1.14)
            actor('visitor',X,-D+2.03,a=math.pi)
        if self.levels>1:
            self.checks['loft'] = [0,-D+1.41,homestead.H]
            if service not in BEDS:
                self.reserve('private container',-X,-D+.825,homestead.H+.009,1.33,.74,1.06)
                actor('archive',-X,-D+1.92,homestead.H+.009,math.pi)
        if service=='inn':
            check(self.levels==2 and self.d==3,self.name,'dock inn needs a separate loft and social bay')
            actor('purse-cutter',-X,.42)
            actor('trainee',-X+1.18,.42)
            self.views['Guest']=[[X,.57,homestead.H+1.47],[X,-D+.82,homestead.H+1.10],20]
        if service=='vicecanons':
            actor('log handover',1.83,-1.31)
            actor('Vicecanon',1.83,-2.62, a=math.pi)
        if service=='ulvarys':
            check((self.n,self.d,self.levels)==(5,3,2),self.name,'stack aisles require five by three bays and a loft')
            self.reserve('factor strongbox',-4.54,-3.8,.017,.83,.58,.68,math.pi)
            actor('strongbox',-4.54,-2.71,a=math.pi)
            actor('watch west',-1.85,.62)
            actor('watch east',2.05,.62)
            # A hiding place on the screened side of the winnowing bins.
            hide=[-2.27,-3.22,.017]
            self.checks['wait until close']=hide
            self.checks['factor room']=[-5.42,-2.58,.017]
            hidden=[self.arrival[:3],hide,[-3.92,-2.89,.017],self.checks['factor room'],self.checks['factor access']]
            self.routes.update(quiet=hidden,escape=hidden[::-1],
                               exposed=[hidden[0],[2.39,-3.33,.017],[2.39,-.21,.017],[-1.91,-.21,.017]],
                               westPatrol=[[-2.48,.62,.017],[-1.85,.62,.017],[-.9,.62,.017]],
                               eastPatrol=[[1.18,.62,.017],[2.05,.62,.017],[2.49,.62,.017]])
            self.views["Service"]=[[-5.43,-.18,1.49],[-6.21,-3.51,1.22],21]
            self.views["Stacks"]=[[2.76,-3.55,1.48],[-3.09,-1.66,1.44],19]
            self.views['Factor']=[[-4.32,-.04,1.51],[-6.41,-3.68,1.13],20]
        self.spec['services']=[dict(service=service,reserves=[r['role'] for r in self.reserves])]

    def fitting(self,f):
        W,D = self.W,self.D
        if self.trade in COUNTERS:
            with f.at(W-1.6,-D+1.778,0,math.pi):
                homestead.counter(f,[(-.563,1.126,1.061),(.563,1.126,1.061)],True)
        if self.trade=='ulvarys':
            counting_house(f)
        if self.trade=='vicecanons':
            with f.at(-W+3.2,0):
                homestead.screen(f,D,.43)
        if self.trade=='inn' and self.levels==2:
            with f.at(W-3.2,0,homestead.H):
                homestead.screen(f,D,.57)
        for r in self.reserves:
            f.socket('reserve-'+r['role'].replace(' ','-'),*r['position'])
        for j,masks in enumerate(self.spec['walls']):
            for side,mask in enumerate(masks):
                for i,c in enumerate(mask):
                    with f.at(a=side*math.pi/2), f.at((i-(len(mask)-1)/2)*3.2,
                                                       -W if side%2 else -D,j*homestead.H):
                        self.trim(f,c)

    def trim(self,f,c):
        style = self.spec['tradition']
        if style=='reed':
            import reedrooms
            with f.at(y=.122):
                reedrooms.border(f,2.93,2.819,.272,'straw',mounted=True)
        elif style!='imperial':
            # Matching curved inner relieving arch against the plaster return.
            door = c=='D'
            radius = .861 if door else .704
            f.arch('ivory' if style=='palace' else 'patina',0,.151,
                   2.49 if door else 2.655,radius,.123,.134,11,.321)
            for sign in (-1,1):
                f.box('bronze',sign*(radius+.056),.152,2.463 if door else 2.627,.19,.154,.059,.008)


def counting_house(f):
    # West office has an open 2.3 m passage to the front aisle.
    def partition(length):
        f.box('plaster',0,0,1.56,length,.133,3.12,.01,True)
        for z in (.18,1.01,2.38,2.99):
            f.box('oak',0,0,z,length,.158,.107,.008)
        for x in (-length/2,0,length/2):
            f.box('cedar',x,0,1.56,.152,.176,3.117,.011)
    with f.at(-3.2,-.41,0,math.pi/2): partition(3.64)
    with f.at(-5.56,1.41): partition(4.72)
    # Tall, iron-strapped storage bins. The contents are separate game objects.
    f.box("drift",-.82,-1.628,1.047,4.597,.109,2.074,.009,True)
    for x in (-2.34,-.82,.70):
        f.box('wicker',x,-2.02,1.045,1.47,.827,2.07,.012,True)
        for z in (.09,.99,1.96):
            f.box('drift',x,-2.02,z,1.51,.91,.139,.012)
        for sign in (-1,1):
            f.box('iron',x+sign*.37,-2.02,1.05,.058,.88,2.084,.006)
            f.box('oak',x+sign*.697,-2.02,1.053,.098,.884,2.1,.007)


def visibility(folder,model,record):
    # Test a moving guard at 125 mm increments on each of the two patrols.
    import watchproof
    report={}
    for mode in ('collision','render'):
        scene=watchproof.scene(roomcheck.geometry(folder/'atlas',model,mode))
        rows=report[mode]={}
        for patrol in ('westPatrol','eastPatrol'):
            samples=roomcheck.samples(record['routes'][patrol])
            hits={'quiet':0,'exposed':0}
            for point in samples:
                probe=dict(record,checks={'sentry marker':point})
                for route in hits:
                    hits[route]+=watchproof.sight(scene,probe,route)['visible']
            rows[patrol]=dict(guardSamples=len(samples),**hits)
            check(not hits['quiet'] and hits['exposed'],mode,patrol,hits)
    return report


def bind(b,source):
    host = roomkit.valid(b['id'])
    cell = Cell(host,survey(b,source))
    cell.shell = roomkit.valid('HomeThorn_'+host)
    record = cell.room()
    record.update(roomkit.exterior(source,record),name=host,operator='homestead')
    x,y,z,a = record['exteriorPose']
    local = (np.array([x,y,z])-[b['x'],b['y'],b['z']])@frame(b['a'])
    scale = source['layout'][record['exteriorOrdinal']][6:]
    check(np.allclose(local,cell.entry[:3],atol=.0001,rtol=0)
          and np.allclose(scale,[1,1,1]) and abs(math.cos(a-b['a'])-1)<1e-8,
          host,'exterior door does not match the cell')
    return record,cell.build


def bake_one(output,b,source,meta):
    record,build = bind(b,source)
    key = record['shell']
    folder = output/key
    layout = [[key,0,0,0,0,b['id'],1,1,1],['Leaf',*record['transform'],b['id'],1,1,1]]
    model,counts = roomkit.bake(folder,{key:build,'Leaf':roomkit.leaf},layout,meta)
    roomkit.seat(folder,model,record)
    sockets = model['pieces'][key]['sockets']
    for role,field in [('load','transform'),('arrival','arrival')]:
        rows = [p for tag,*p in sockets if tag==role]
        check(len(rows)==1 and np.allclose(rows[0],record[field],rtol=0,atol=.0001),key,role)
    check(sum(tag=='daylight' for tag,*_ in sockets)==2*(b['w']+b['d'])*b['levels']-1,key,'window count')
    record.update(lights=roomkit.lights('homestead',model),triangles=counts,
                  boxes=sum(len(model['pieces'][row[0]]['hulls']) for row in layout),
                  enclosure=roomkit.enclosure(folder,record,model),
                  revision=roomcheck.digest([folder/'atlas'/p for p in ('city.json','city0.bin','city1.bin')]))
    if b.get('service')=='ulvarys':
        record['visibility']=visibility(folder,model,record)
    write(folder/'room.json',record)
    write(folder/'atlas/views.json',record['views'])
    result = clearance.inspect(output,record,.003)
    write(folder/'clearance.json',result)
    check(result['status']=='clear' and not record['bearing']['review'],key,'inspect clearance and bearing',result['blocked'])
    print(key,counts,'triangles,',len(record['reserves']),'clear volumes',flush=True)
    return record


def occupied(output,jobs):
    """Include boat cargo claims in the same occupied Recast trial as buildings."""
    cases = {}
    for host,record in jobs.items():
        slots = clearance.reservations(record)
        objects = [row for row in slots if row['kind']=='object']
        check(not any(row['role'] in record.get('checks',{}) for row in objects),
              host,'station has an object role')
        cases[host] = dict(record,reserves=objects,checks=record.get('checks',{}))
    housing.occupied(output,cases)


def entrances(output,atlas):
    """Sweep visible doors, then repeat exterior approaches against collision."""
    import door_pairs
    jobs = read(output/'index.json')
    exterior = read(atlas/'city.json')
    for r in jobs.values():
        entry = roomkit.exterior(exterior,r)
        check(all(entry[key]==r[key] for key in ('slot','exteriorOrdinal','exteriorPose')),
              r['name'],'stale exterior binding')
    report = door_pairs.run(output,atlas)
    # Keep all collision triangles, including long spans crossing the approach.
    tri = roomcheck.geometry(atlas,exterior,'collision')
    check(len(tri),'empty collision atlas')
    lines = {r['slot']+'|'+side:path for r in jobs.values()
             for side,path in door_pairs.outside(r['door'],r['exteriorPose']).items()}
    probes = roomcheck.direct(tri,lines)
    blocked=[]
    for slot,row in report['doors'].items():
        approaches = {k.split('|',1)[1]:v for k,v in probes.items() if k.startswith(slot+'|')}
        limit = .24 if row['kind']=='Hatch' else door_pairs.STEP
        row['collisionApproach'] = approaches
        if not any(r['clear'] and r['floorError'] is not None
                   and abs(r['floorError'])<=limit for r in approaches.values()):
            blocked.append(slot)
    report['collisionBlocked']=blocked
    report['scope']+=' A separate exterior sweep uses the full collision stream with the same paths.'
    roomcheck.save(output/'Review/entrances.json',report)
    check(not blocked and report['totals']['clear']==len(jobs),
          'blocked entrance, inspect Review/entrances.json',blocked)
    return report


def generate(buildings,root,*,only=None,walk=False,workers=1):
    root=Path(root).resolve()
    source,meta=read(root/'atlas/city.json'),read(root/'materials/index.json')
    ids={b['id'] for b in buildings}
    check(ids and len(ids)==len(buildings) and not set(only or [])-ids,'duplicate, missing or unknown room')
    target=root/('Review/room-trial' if only else 'atlas/rooms')
    target.parent.mkdir(exist_ok=True,parents=True)
    output=Path(tempfile.mkdtemp(dir=target.parent,prefix='.room-build-'))
    print('Baking into',output,flush=True)
    chosen=[b for b in buildings if not only or b['id'] in only]
    if workers>1:
        from concurrent.futures import ProcessPoolExecutor
        import multiprocessing
        # Keep cells independent. Spawning avoids inherited Embree thread pools.
        with ProcessPoolExecutor(workers,mp_context=multiprocessing.get_context('spawn')) as pool:
            tasks={b['id']:pool.submit(bake_one,output,b,{'layout':source['layout']},meta) for b in chosen}
            jobs={name:job.result() for name,job in tasks.items()}
    else:
        jobs={b['id']:bake_one(output,b,source,meta) for b in chosen}
    if not only:
        if any(row[0]=='Hatch' for row in source['layout']):
            import thorn_water
            ships=thorn_water.ship_rooms(root,output)
            check(not jobs.keys() & ships.keys(), 'boat and house names collide')
            for room in ships.values():
                result=clearance.inspect(output,room,.003)
                write(output/room['shell']/'clearance.json',result)
                check(result['status']=='clear',room['shell'],'inspect hold clearance',result['status'])
            jobs.update(ships)
        expected={i for i,row in enumerate(source['layout']) if row[0] in ('Leaf','Hatch','Casement')}
        paired={r['exteriorOrdinal'] for r in jobs.values()}
        check(expected==paired and len(paired)==len(jobs),'unpaired or duplicate entrances',expected^paired)
    write(output/'index.json',jobs)
    if walk:
        report=roomcheck.run(output,output/'Review'/'roomcheck')
        check(report['clear']==len(jobs),'check room walks',output)
        occupied(output,jobs)
        if not only:entrances(output,root/'atlas')
    if target.exists():
        backup=output.with_suffix('.old')
        target.rename(backup)
        try:output.rename(target)
        except Exception:
            backup.rename(target)
            raise
        print('Earlier rooms and review evidence retained at',backup)
    else:output.rename(target)
    return jobs


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--only',nargs='+')
    cli.add_argument('--walk',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    args=cli.parse_args()
    generate(read(Path('survey/plan.json'))['buildings'],Path.cwd(),only=args.only,walk=args.walk,workers=args.workers)
