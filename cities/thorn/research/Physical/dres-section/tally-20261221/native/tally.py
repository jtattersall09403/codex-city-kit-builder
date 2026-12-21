"""Measure the fitted tally and corresponding amber windows. Run from work/Thorn."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np
sys.path.insert(0,str(Path.cwd()/'../../cities/thorn/workshop/export'))
import dres_workbay_check as wb
import triangle_gap

check = wb.checks


def panels(room,city,cut):
    offsets = [0]
    for row in city['layout']:
        groups = city['pieces'][row[0]][cut]
        step = offsets[-1]
        mats = {}
        for name,_,n in groups:
            mats[name] = room[step:step+n//3]
            step += n//3
        offsets.append(step)
        yield row,mats


def first(mats,origins,d):
    scene = check.nav.EmbreeScene()
    names = []
    keep = []
    for k,t in mats.items():
        names.append(k)
        keep.append(check.nav.TriangleMesh(scene,np.ascontiguousarray(t,'f')))
    h = scene.run(np.ascontiguousarray(origins,'f'), np.tile(d,(len(origins),1)).astype('f'),output=1)
    check.require((h['geomID']>=0).all(),'open window')
    return np.array(names)[h['geomID']],h['tfar']


def runs(mask, axis):
    lo = np.flatnonzero(mask & ~np.r_[False,mask[:-1]])
    hi = np.flatnonzero(mask & ~np.r_[mask[1:],False])
    return [[round(float(axis[i]),4),round(float(axis[j]),4)] for i,j in zip(lo,hi)]


def cast(t, points, axis, direction):
    directions = np.zeros_like(points,dtype='f')
    directions[:,axis]=direction
    return points[:,axis]+direction*wb.trace(t,points,directions)


def hanging(inside):
    # Work in elevation coordinates along the east wall. Y is the distance
    # into the room from the party line, X points north and Z is elevation.
    groups = {name:np.stack([t[:,:,1]+1.6,4.8-t[:,:,0],t[:,:,2]],axis=2)
              for name,t in inside.items()}

    def select(names,lo,hi):
        t = np.concatenate([groups[k] for k in names])
        return t[((t>=lo)&(t<=hi)).all((1,2))]

    def bounds(t):
        return np.stack((t.min((0,1)),t.max((0,1)))).round(7).tolist()

    tally = select(['bronze','cord','lozenge','madder','smoked'],
                    [-.56,.14,1.46],[.56,.30,2.19])
    bronze = select(['bronze'],[-.56,.14,1.46],[.56,.30,2.19])
    fabric = select(['cord','lozenge','madder','smoked'],[-.56,.14,1.46],[.56,.30,2.19])
    wall = groups['dresochre']
    sill = select(['freestone'],[-.71,.08,1.11],[.71,.4,1.22])
    jambs = []
    for u,v in [(-.90,-.62),(.62,.90)]:
        jamb=select(['freestone'],[u,.06,.265],[v,.4,2.32])
        check.require(len(jamb)>0 and (abs(jamb[:,:,0])>.62).all(),'ambiguous pillar')
        jambs.append(triangle_gap.closest(tally,jamb))
    arch = select(['patina','bronze','glaze','freestone'],[-1,.05,2.25],[1,.4,2.71])
    rib = select(['bronze','freestone','patina'],[-6.,.06,2.71],[6.,.4,3.09])
    check.require(arch[:,:,2].max()<rib[:,:,2].min() and
                  tally[:,:,2].max()<arch[:,:,2].min() and
                  sill[:,:,2].max()<tally[:,:,2].min(),'overlapping vertical envelopes')
    out = dict(bounds={k:bounds(v) for k,v in [('tally',tally),('sill',sill),('arch',arch),('rib',rib)]},
               hangingJambs=jambs,archRib=triangle_gap.closest(arch,rib),
               hangingArch=triangle_gap.closest(tally,arch,.45),
               hangingSill=triangle_gap.closest(tally,sill,.35),mounts=[])
    # Probe each plate behind the wall and compare the first axial hit
    # to the stone face. Omit perimeter bevels.
    for x in [-.485,.485]:
        points=np.array([(x+r*np.cos(a),.14,2.120+r*np.sin(a))
                         for r in (.024,.026,.028,.030)
                         for a in np.arange(48)*np.pi/24])
        face=cast(wall,points+[0,.20,0],1,-1)
        rear=cast(bronze,points,1,1)
        buried=1000*(face-rear)
        # Near omits the buried cap. Follow the cylindrical perimeter
        # through the measured receiving face at 0.5 mm pitch. Check
        # the wall at each actual flange hit to account for local wear.
        a,h=np.meshgrid(np.arange(48)*np.pi/24,np.arange(-8,6.1,.5)*.001)
        a,h=a.ravel(),h.ravel()
        rim=np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],axis=1)
        start=np.stack([np.full_like(a,x),.1665+h,np.full_like(a,2.120)],axis=1)+.060*rim
        dist=wb.trace(bronze,start,-rim)
        p=start-dist[:,None]*rim
        check.require(np.isfinite(p).all(),'incomplete flange perimeter')
        wallFace=cast(wall,p+[0,.10,0],1,-1)
        offset=((p[:,1]-wallFace)*1000).reshape(-1,48)
        out['mounts'].append(dict(axis=x,faceM=check.span(face),
            rearInsideWall=int((buried>0).sum()),
            firstAxialHitBehindFaceMm=check.span(buried),
            transverseRadiiMm=check.span((.06-dist)*1000),
            innerDepthMm=check.span(-offset.min(0)),
            outerDepthMm=check.span(offset.max(0)),
            unseatedColumns=int(((offset.max(0)<=0)|(offset.min(0)>=0)).sum())))
    points=np.array([(x,.31,z) for x in np.linspace(-.44,.44,89)
                     for z in np.linspace(1.501,1.99,51)])
    air=cast(fabric,points-[0,.15,0],1,1)-cast(wall,points,1,-1)
    out['straps']=[]
    turns=select(['smoked'],[-.43,.181,1.91],[.43,.27,2.19])
    for x in (-.368,0.,.368):
        # From the rod centre look outward across the bent hide. Compare
        # its inner face and the actual shaft circumference on each ray.
        u,a=np.meshgrid(x+np.linspace(-.022,.022,23),np.linspace(0,np.pi,65))
        a,u=a.ravel(),u.ravel()
        centre=np.stack([u,np.full_like(u,.2185),np.full_like(u,2.120)],axis=1)
        d=np.stack([np.zeros_like(u),np.cos(a),np.sin(a)],axis=1)
        inner=wb.trace(turns,centre,d)
        shaft=wb.trace(bronze,centre,d)
        gap=(inner-shaft).reshape((-1,23))*1000
        # Hidden inside faces may be removed during burial. Check direct
        # crossings of actual hide side edges into the bronze. These are
        # independent of retained inner faces and tangent directions.
        band=turns[(abs(turns[:,:,0]-x)<.05).all(1)]
        edges=np.concatenate([band,np.roll(band,1,axis=1)],axis=2).reshape(-1,6)
        edges=np.unique(np.where((edges[:,0]<edges[:,3])[:,None],
                                 edges,np.roll(edges,3,axis=1)),axis=0)
        vec=edges[:,3:]-edges[:,:3]
        length=np.linalg.norm(vec,axis=1)
        dist=wb.trace(bronze,edges[:,:3],vec/length[:,None])
        ok=(dist>1e-6)&(dist<length-1e-6)
        hit=edges[ok,:3]+(dist[ok]/length[ok])[:,None]*vec[ok]
        check.require((hit[:,0]<x-.02).any() and (hit[:,0]>x+.02).any(),
                      'both strap edges should engage the rod')
        crown=band[(band[:,:,2]>2.085).all(1)&(band[:,:,0].max(1)>x)&(band[:,:,0].min(1)<x)]
        r=np.linalg.norm(crown[:,:,1:] - [.2185,2.120],axis=-1)
        out['straps'].append(dict(axis=x,spanningAboveRod=len(crown),
                                   allOuter=int((r.min(1)>.022).sum()),edgeHitsM=hit.astype(float).round(6).tolist(),firstRadialGapMm=check.span(gap.ravel()),
                                   lanesWithOverlap=int((gap.min(0)<0).sum()),
                                   contactPerLaneMm=check.span(gap.min(0))))
    out['wallToWeaveMm']=check.span(1000*air)
    return out


def mismatch(src,dst,mask):
    from collections import Counter
    n=len(mask)
    changed=(src[:n]=='amber')!=(dst[:n]=='amber')
    p=mask[changed]
    # Nominal silhouette of each 37 mm upright and the single 42 mm rail.
    delta=np.minimum(np.abs(abs(p[:,0,None]-.194*np.arange(-2,3))-.0185).min(1),
                     abs(abs(p[:,2]-2.145)-.021))
    return dict(outsideToRoom=dict(Counter(str(a)+'-'+str(b) for a,b in
             zip(src[:n][changed],dst[:n][changed]))),
             toBarEdgeMm=check.span(delta*1000),
             beyond3mm=p[delta>.003].tolist())


def compare(room,city,ext,exterior,cut):
    _,inside = next(panels(room,city,cut))
    entry, = [r for r in exterior['layout'] if r[0]=='TmDresEntry']
    horizontal = np.linspace(-.50,.50,501)
    vertical = np.linspace(1.08,2.38,651)
    mask = np.array([[u,0.,z] for z in np.linspace(1.08,2.38,66)
                    for u in np.linspace(-.51,.51,103)])
    scan = np.vstack([mask,[[u,0.,1.79] for u in horizontal],
                      [[.09,0.,z] for z in vertical],[[0.,0.,1.73]]])
    n,m = len(mask),len(horizontal)
    shutter = np.array([[s*x,-.5,z] for s in (-1,1) for z in np.linspace(1.15,2.31,7)
                        for x in np.linspace(.78,1.26,21)])
    out = {}
    for i,(row,outer) in enumerate(panels(ext,exterior,cut)):
        if row[0] not in ('TmDresLight','TmDresSolid'):
            continue
        N = check.nav.frame(row[4])
        A = check.nav.frame(row[4]-entry[4])
        c = check.nav.frame(-entry[4]) @ np.subtract(row[1:4],entry[1:4])+[0,-3.2,0]
        fields = {}
        out[str(i)] = fields
        if row[0]=='TmDresSolid':
            check.require(not {'amber','quarry','cedar'}&set(outer),'false external window')
            fields.update(role='solid')
            continue
        cedar = wb.trace(outer['cedar'], shutter@N.T+row[1:4],np.tile(N[:,1],(len(shutter),1)))
        fields.update(role='window',shutterSamplesPerSide=len(shutter)//2,
                      fixedCedarHits=[int(np.isfinite(v).sum()) for v in np.split(cedar,2)])
        src,sd = first(outer,(scan-[0,.5,0])@N.T+row[1:4],N[:,1])
        dst,dd = first(inside,(scan+[0,.51,0])@A.T+c,-A[:,1])
        # A pane hit from one side can still miss on the opposite side.
        a,b = src[:n]=='amber',dst[:n]=='amber'
        fields['disagreement']=mismatch(src,dst,mask)
        fields.update(maskSamples=n,exteriorClear=int(a.sum()),interiorClear=int(b.sum()),
                      bothClear=int((a&b).sum()),changed=int((a!=b).sum()),
                      exteriorFirstAtAxis=str(src[-1]),interiorFirstAtAxis=str(dst[-1]),
                      insideSetbackM=check.span(.51-dd[:n][b]),outsideSetbackM=check.span(sd[:n][a]-.5))
        for where,h in [('outside',src),('inside',dst)]:
            fields[where] = dict(postsM=runs(h[n:n+m]=='oak',horizontal),
                                 railsM=runs(h[n+m:-1]=='oak',vertical))
    return out


def main(folder, walls, proof, writer):
    ref = check.nav.read(proof)
    city = check.nav.read(folder/'atlas/city.json')
    ext = check.nav.read(walls/'atlas/city.json')
    external = check.source_meshes(walls,ext)
    check.require(ref['fitted']==check.nav.digest([folder/'atlas'/n for n in
                  ('city.json','city0.bin','city1.bin')]), 'stale room')
    check.require(ref['wallAtlas']==check.nav.digest([walls/'atlas'/n for n in
                  ('city.json','city0.bin','city1.bin')]), 'stale exterior')
    with TemporaryDirectory() as root:
        receipt, meshes = check.decode(folder,city,Path(root),writer)
        check.require(ref['native']==receipt,'NIF replay mismatch')
    results = {}
    for name,t in meshes.items():
        collision = name.endswith('Collision')
        cut = '1' if name.endswith('Mid') else '0'
        n = receipt[wb.STOCK+('Mid' if cut=='1' else 'Near')]['collisionTriangles' if collision else 'triangles']
        counter = t[-n:]
        shell = t[:-n]
        # Worktop and blind sill have disjoint plan extents. Check true
        # closest distance above floor rather than assuming vertical overlap.
        lo,hi = counter.min((0,1)),counter.max((0,1))
        near = shell[(shell.max(1)[:,2]>.035)&((shell.max(1)>lo-.2)&(shell.min(1)<hi+.2)).all(1)]
        check.require(not check.clearance.triangles(near-(lo+hi)/2,(hi-lo)/2).any(),'counter prism occupied')
        gap = triangle_gap.closest(counter,near)
        r = results[name]=dict(nonfloorGap=gap)
        if not collision:
            r['hanging'] = hanging(next(panels(shell,city,cut))[1])
            r['panels'] = compare(shell,city,external[name.replace('native','source')],ext,cut)
    return dict(script=check.digest(Path(__file__)),proof=check.digest(proof),results=results)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('fitted','walls','proof','writer','out'):
        cli.add_argument('--'+arg, type=Path, required=True)
    a = cli.parse_args()
    out = main(a.fitted,a.walls,a.proof,a.writer)
    with a.out.open('x') as dest:
        json.dump(out,dest,indent=1,allow_nan=False)
        dest.write('\n')
