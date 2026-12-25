"""WestRim workbay, four windows, five solid bays and a separate counter.

From the prepared site with --shell and --fitted pointing at the bare and
fitted HomeThorn_Canal25 directories, --walls the exterior diagnostic bake,
--writer the SSE writer and --out a fresh receipt. Set KIT_PROFILE=game.
"""
import argparse
from collections import Counter
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import numpy as np

import dres_section_check as checks
from dres_section_check import nav, clearance, bearing, room_occupancy, door_pairs
from dres_section_check import require, digest, ray_heights, span

ROOM = 'HomeThorn_Canal25'
STOCK = 'DresLedgerCounter'


def fitted_check(shell, fitted):
    r, c = checks.read(shell)
    job = nav.read(fitted/'room.json')
    city = nav.read(fitted/'atlas/city.json')
    files = [fitted/'atlas'/f for f in ('city.json','city0.bin','city1.bin')]
    require(nav.digest(files)==job['revision'], 'stale fitted atlas')
    require(city['layout'][:-1]==c['layout'] and city['layout'][-1][0]==STOCK,
            'unexpected additional reference')
    require(set(city['pieces'])==set(c['pieces'])|{STOCK}, 'unexpected stock')
    for key,info in c['pieces'].items():
        require(city['pieces'][key]==info, 'shell piece changed')
    for attr in ('lights','reserves','arrival','transform','checks','routes','services',
                 'slot','exteriorPose','programme'):
        require(r.get(attr)==job.get(attr), 'changed '+attr)
    for p in files[1:]:
        require(p.read_bytes().startswith((shell/'atlas'/p.name).read_bytes()),
                'base buffers changed')
    item, = job['fixedFurnishings']
    require(item['geometry']=='STAT' and not item['additionalUseConfirmed']
            and item['actualForm'] is None and item['user'] is None,
            'unexpected native use')
    require(item['pose']==city['layout'][-1][1:5], 'counter pose mismatch')
    return r,c,job,city


def trace(t, origins, directions):
    scene = nav.EmbreeScene()
    keep = nav.TriangleMesh(scene,np.ascontiguousarray(t,'f'))
    hits = scene.run(np.ascontiguousarray(origins,'f'),np.ascontiguousarray(directions,'f'),output=1)
    return np.where(hits['geomID']<0,np.nan,hits['tfar'])


def material_faces(t, city, cut, piece):
    start = 0
    for key,*_ in city['layout']:
        groups = {}
        for m,_,n in city['pieces'][key][cut]:
            groups[m] = t[start:start+n//3]
            start += n//3
        if key == piece:
            return groups
    raise ValueError(piece)


def apertures(t, city, room, mode, ext, exterior):
    # Reconstruct each panel placement from the measured entry frame.
    # No inferred daylight from colour or a count of window-shaped motifs.
    cut = '1' if mode.endswith('Mid') else '0'
    collision = mode.endswith('Collision')
    outside = exterior['layout']
    entry, = [v for v in outside if v[0]=='TmDresEntry']
    leaf, = [v for v in outside if v[0]=='Leaf']
    require(np.allclose(leaf[1:5],room['exteriorPose'],rtol=0,atol=1e-6),'leaf pose')
    sockets = [s[1:] for s in city['pieces'][ROOM]['sockets'] if s[0]=='daylight']
    require(len(sockets)==len(room['lights'])==4,'four daylight hosts required')
    require(Counter(v[0] for v in outside)=={'TmDresLight':4,'TmDresEntry':1,
                                         'TmDresSolid':5,'Leaf':1},'changed exterior schedule')
    if not collision:
        mats = material_faces(t,city,cut,ROOM)
        require({'amber','dresochre','dreslime'}<=mats.keys(),'missing workbay material')
        outside_mats = material_faces(ext,exterior,cut,'TmDresLight')
    results = {}
    used = []
    for i,row in enumerate(outside):
        if row[0] not in ('TmDresLight','TmDresSolid'):
            continue
        origin = nav.frame(-entry[4]) @ np.subtract(row[1:4],entry[1:4]) + [0,-3.2,0]
        basis = nav.frame(row[4]-entry[4])
        inward = basis[:,1]
        window = row[0]=='TmDresLight'
        require(window == bool(inward[0]>.99 or inward[1]>.99), 'wrong side for glazing')
        local = np.array([[u,.52,z] for z in np.linspace(1.08,2.38,27)
                          for u in np.linspace(-.51,.51,35)])
        O = local @ basis.T + origin
        D = np.tile(-inward,(len(O),1))
        inside = .52-trace(t,O,D)
        item = dict(panel=row[0],localOrigin=origin.round(6).tolist(),
                    inward=inward.round(6).tolist(),frontM=span(inside))
        if not collision:
            glass = .52-trace(mats['amber'],O,D)
            hit = np.isfinite(glass)&(glass>0)&(glass<.15)
            item['glassHits']=int(hit.sum())
            require(hit.all() if window else not hit.any(),'amber coverage mismatch')
            if window:
                item.update(glassFaceM=span(glass),visibleSamples=int((abs(inside-glass)<.0005).sum()))
        if window:
            pos = origin+basis@[0,.254,1.73]
            j, = [j for j,s in enumerate(sockets)
                  if np.linalg.norm(pos-s[:3])<1e-5 and abs(nav.frame(s[3])[:,1]-inward).max()<1e-5]
            used.append(j)
            light, = [l for l in room['lights'] if np.linalg.norm(pos-l['position'])<1e-5]
            require(np.allclose(light['direction'][:2],inward[:2]),'wrong preview direction')
            item.update(socket=sockets[j],previewW=light['watts'])
            # The outside sample was independently baked at its own exterior
            # coordinates. Cast from the weather side, away from the room.
            P = np.array(local)
            P[:,1] = -.4
            P = P @ nav.frame(row[4]).T + row[1:4]
            N = np.tile(nav.frame(row[4])[:,1],(len(P),1))
            skin = trace(ext,P,N)-.4
            item['exteriorFirstM'] = span(skin)
            if not collision:
                # Measure outside bars and the fixed pane on the first
                # representative. Repeated identical panels have unit scale.
                if i==0:
                    item['exteriorMaterials']=sorted(outside_mats)
                    for mat in ('quarry','amber','cedar'):
                        if mat in outside_mats:
                            sample = trace(outside_mats[mat],P,N)-.4
                            item[mat+'ExteriorM'] = span(sample)
        results[str(i)]=item
    require(sorted(used)==list(range(4)),'orphan window')
    return results


def counter(t, piece, item, roomtri):
    p = np.array(item['pose'][:3])
    M = nav.frame(item['pose'][3])
    top = item['surface']['roomSupportZ']
    require(np.isclose(top,p[2]+.99),'work height')
    feet = np.array([[s*.385+u,.012+v,0] for s in (-1,1)
                     for u in np.linspace(-.14,.14,11) for v in np.linspace(-.21,.21,15)])@M.T+p
    floor = ray_heights(roomtri, feet+[0,0,.1], -1)
    base = ray_heights(piece,feet-[0,0,.06],1)
    # Independently reconstruct the counter supports. Distinguish the rear
    # shelf's overhang from the clear writing area promised to the game.
    points = []
    for poly in item['surface']['roomPolygons']:
        a,b = np.min(poly,0),np.max(poly,0)
        points.extend([[x,y,top] for x in np.linspace(a[0],b[0],17)
                       for y in np.linspace(a[1],b[1],11)])
    points = np.array(points)
    surface = ray_heights(piece,points+[0,0,.09],-1)
    overhead = ray_heights(t,points+[0,0,.006],1)-top
    # Structured grid on the actual blind shelf centred on x=4.576.
    sill = np.array([[x,y,1.055] for x in np.linspace(4.475,4.59,13)
                     for y in np.linspace(-2.17,-1.03,39)])
    underside = ray_heights(roomtri,sill,1)
    below = ray_heights(piece,sill,-1)
    both = np.isfinite(underside)&np.isfinite(below)
    # Full prism test independent of the sample grid.
    lo,hi = piece.min((0,1)),piece.max((0,1))
    walls = roomtri[roomtri.max(1)[:,2]>.035]
    hits = clearance.triangles(walls-(lo+hi)/2,(hi-lo)/2)
    return dict(topM=top, topErrorMm=span((surface-top)*1000), footGapMm=span((base-floor)*1000),
                footAirSamples=int((base>floor+.00025).sum()), overheadM=span(overhead),
                shelfBottomM=span(underside), commonVerticalRays=int(both.sum()),
                shelfGapMm=span((underside-below)[both]*1000),
                boundsM=[lo.tolist(),hi.tolist()], nonfloorPrismHits=int(hits.sum()))


def scan(mode,t,room,city,data,driver,ext,exterior):
    collision = mode.endswith('Collision')
    cut = '1' if mode.endswith('Mid') else '0'
    fixture = city['pieces'][STOCK]
    n = 12*len(fixture['hulls']) if collision else sum(c//3 for _,_,c in fixture[cut])
    require(n>0,'missing counter')
    roomtri = t[:-n]
    item = room['fixedFurnishings'][0]
    # Include the provisional approach in both graphs, keeping it out of
    # the authoritative actor/owner records.
    approach = item['approachProbe']['position'][:3]
    targets = dict(data['markers'],probe=approach)
    paths = {**data['paths'],**door_pairs.inside(room),'desk':[targets['centre'],approach]}
    local = dict(city,pieces={k:{**v,'0':v[cut]} for k,v in city['pieces'].items()})
    slots = clearance.reservations(room)
    hits = clearance.contacts(t,local,'collision' if collision else 'render',slots,.003)
    blocked = [k for k,v in hits.items() if any(h['intersections'] or h.get('insideSolid') for h in v)]
    out = dict(sha256=checks.sha256(t.tobytes()).hexdigest(),triangles=len(t),blocked=blocked,
               contacts=hits, routes={}, support={}, boundary={})
    lo,hi = t.min(1),t.max(1)
    for slot in slots:
        q = bearing.nearby(t,lo,hi,slot)
        _,half,_ = clearance.box(slot)
        z,samples = bearing.sample(q,bearing.grid(half))
        out['support'][slot['role']] = dict(samples,gapMm=span(-1000*z))
    for phase,mesh in [('fixtureOnly',t),('occupied',np.concatenate([t,data['solids']]))]:
        report = nav.validate(mesh,driver,4,targets,paths,ROOM)
        samples = [nav.samples(route['path']) for route in report.get('routes',{}).values() if route['path']]
        if samples:
            p = np.concatenate(samples)+[0,0,.65]
            gap = ray_heights(mesh,p,1)-ray_heights(mesh,p,-1)
            report['headroomM'] = span(gap)
        out['routes'][phase] = report
    out['counter'] = counter(t,t[-n:],item,roomtri)
    out['apertures'] = apertures(roomtri,city,room,mode,ext,exterior)
    xyz = t.reshape(-1,3)
    for label,axis,sign,limit in [('west',0,-1,4.8),('east',0,1,4.8),
                                  ('south',1,-1,3.2),('north',1,1,3.2),('roof',2,1,3.4)]:
        excess = sign*xyz[:,axis]-limit
        out['boundary'][label]=dict(maximumMm=round(float(excess.max())*1000,6),
                                    overMicrometre=int((excess>1e-6).sum()))
    return out


def run(shell,fitted,walls,writer):
    baseline,bare,job,city = fitted_check(shell,fitted)
    exterior = nav.read(walls/'atlas/city.json')
    require(exterior['layout']==nav.read(shell.parent.parent/'wall-layout.json')['layout'],
            'exterior held back from another survey')
    data = room_occupancy.claims(job,city)
    require(not data['conflicts'],'marker conflict')
    out = dict(script=digest(Path(__file__)),helpers=digest(Path(checks.__file__)),writer=digest(writer),
               bare=baseline['revision'],fitted=job['revision'],room=digest(fitted/'room.json'),
               wallAtlas=nav.digest([walls/'atlas'/x for x in ('city.json','city0.bin','city1.bin')]),
               placements=city['layout'],sockets={k:p['sockets'] for k,p in city['pieces'].items()},
               scans={})
    with TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        out['recast'],driver = nav.recast(tmp)
        before,_ = checks.decode(shell,bare,tmp/'before',writer)
        final,native = checks.decode(fitted,city,tmp/'after',writer)
        require(all(final[k]==v for k,v in before.items()),'base native mesh changed')
        out['native'] = final
        meshes = checks.source_meshes(fitted,city)
        meshes.update(native)
        external = checks.source_meshes(walls,exterior)
        for mode,t in meshes.items():
            ext = external[mode.replace('native','source')]
            out['scans'][mode] = scan(mode,t,job,city,data,driver,ext,exterior)
            r = out['scans'][mode]
            print(mode,len(t),r['blocked'],[s['issues'] for s in r['routes'].values()],r['counter'],flush=True)
    return out


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ('shell','fitted','walls','writer','out'):
        cli.add_argument('--'+field,type=Path,required=True)
    a=cli.parse_args()
    require(__debug__,'enable native assertions')
    result = run(a.shell,a.fitted,a.walls,a.writer)
    with a.out.open('x') as dest:
        json.dump(result,dest,indent=1,allow_nan=False)
        dest.write('\n')
