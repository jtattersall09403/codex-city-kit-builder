"""Try glancing approaches on families missed by the orbit and normal cameras.

Run from the exact prepared project behind the scan. Supply game.db, triage
targets.jsonl.gz and a fresh JSON path. Use --maps DIR for native leaf alpha.
Proof is local to one isolated mesh. A camera can be inside a joint or wall. Misses cannot prove burial.
"""
import argparse, gzip, json, sqlite3
from collections import Counter,defaultdict
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
import numpy as np
import stock_focus as focus
from stock_focus import sight, lens, require

def investigate(scene, owner, ids, directions=72):
    selected=np.flatnonzero(scene.owners==owner)
    require(len(selected)>0,'empty group')
    j=np.arange(directions)
    z=1-2*(j+.5)/directions
    rho=np.sqrt(1-z*z)
    a=j*2.399963229728653
    sphere=np.stack((rho*np.cos(a),rho*np.sin(a),z),axis=1)
    probes=0
    blocked=Counter()
    best=None
    for start in range(0,len(selected),64):
        take=selected[start:start+64]
        points=focus.WEIGHTS@scene.data[take,:,:3].astype(float)
        n=scene.normal[take].astype(float)
        corners,idx=np.nonzero(n@sphere.T>.12)
        dirs=np.repeat(sphere[idx],len(focus.WEIGHTS),axis=0)
        faces=np.repeat(take[corners],len(focus.WEIGHTS))
        centre=points[corners].reshape(-1,3)
        probes+=len(faces)
        tri,back=focus.hits(scene,centre+.21*dirs,-dirs)
        failed=tri!=faces
        blocked.update(scene.owners[tri[failed&(tri>=0)]].tolist())
        live=np.flatnonzero(~failed&~back)
        if not len(live):continue
        # The same target must also be reached from beyond the entire
        # carrier before an approach is labelled as an outside view.
        reach=np.linalg.norm(np.ptp(scene.data[:,:,:3].reshape(-1,3),axis=0))+1.
        tri,back=focus.hits(scene,centre[live]+reach*dirs[live],-dirs[live])
        outside=(tri==faces[live])&~back
        angles=(scene.normal[faces[live]]*dirs[live]).sum(axis=1)
        rank=outside*2+angles
        for k in np.argsort(-rank)[:4]:
            i=live[k]
            eye=centre[i]+.21*dirs[i]
            rays=lens.camera(eye,centre[i],54,97,73)
            tri,back=focus.hits(scene,np.tile(eye,(len(rays),1)),rays)
            front=(tri>=0)&~back&(scene.owners[tri]==owner)
            if not front.any():continue
            score=(bool(outside[k]),int(front.sum()))
            if best is None or score>best[0]:
                best=score,dict(eye=eye.tolist(),aim=centre[i].tolist(),triangle=int(faces[i]),
                        frontPixels=score[1],outside=score[0],outerDistanceM=float(reach))
    return dict(probes=probes,blockers=[[ids[j],c]for j,c in blocked.most_common(3)],
                camera=best[1]if best else None)

def run(args):
    stream=sight.replay_frames(args)
    header=next(stream)
    rows=[]
    for row,packed,ids,stats,alpha in stream:
        index=row['variantIndex']
        if index not in args.want:continue
        scene=sight.Carrier(packed,len(ids),alpha)
        for rec in args.want[index]:
            require(all(rec[k]==row[k] for k in ('piece','zone','lod')),'wrong variant')
            owner=ids.index(rec['family'])
            require(stats[owner][0]==rec['faces'],'wrong triangle count')
            receipt=investigate(scene,owner,ids,args.directions)
            rows.append(dict(index=index,geometry=row['geometry'],owners=row['owners'],
                 **{k:rec[k]for k in ('piece','zone','lod','family','method','faces')},**receipt))
    require(len(rows)==sum(map(len,args.want.values())),'missing result')
    return dict(packSHA256=header['packSHA256'],targetSHA256=sight.sha(args.targets),
        alphaSHA256=header['alphaSHA256'],directions=args.directions,
        scope='97 by 73 pixels at 54 mm, 210 mm local distance. Outside checks the same triangle from beyond the isolated assembly. Unresolved means no proof. No placement, collision or visual approval.',
        rows=rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('database','targets','output'):p.add_argument(name,type=Path)
    p.add_argument('--maps',type=Path,default=Path('materials'))
    p.add_argument('--method',action='append')
    p.add_argument('--include-reverse',action='store_true')
    p.add_argument('--directions',type=int,default=72)
    args=p.parse_args()
    require(8<=args.directions<=512 and not args.output.exists(),'check output and directions')
    receipt=json.loads(args.targets.with_name('summary.json').read_text())
    require(receipt['inputs']['game.db']==sight.sha(args.database),'different target pack')
    args.want=defaultdict(list)
    with gzip.open(args.targets) as src:
        for row in map(json.loads,src):
            if args.method and row['method'] not in args.method:continue
            if not max(row[k]for k in ('orbit','focus','render')) or (args.include_reverse and not row['orbit'] and row['orbitBack']):
                args.want[row['index']].append(row)
    require(args.want,'no matching rows')
    args.piece=sorted({r['piece'] for group in args.want.values() for r in group})
    args.zone=args.lod=args.limit=None
    args.width,args.poses=97,12
    args.digest=sight.sha(args.database)
    with closing(sqlite3.connect(args.database.resolve().as_uri()+'?mode=ro',uri=True)) as args.con:
        args.con.execute('BEGIN')
        args.receipt=json.loads(args.con.execute('SELECT stamp FROM receipt').fetchone()[0])
        args.leafcards=args.receipt['leafcards']
        with patch.object(sight.inv,'run',run):result=sight.inv.with_foliage(args)
    with args.output.open('x')as out:json.dump(result,out,indent=1)
    print(Counter('miss' if not r['camera'] else 'outside' if r['camera']['outside'] else 'local' for r in result['rows']))

if __name__=='__main__':main()
