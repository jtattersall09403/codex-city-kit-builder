"""Render close witnesses for construction methods on the frozen game scan.

Run in the same prepared site as stock_evidence.py. The method sampler is a
prioritised inspection queue, never a complete or automated visual judgement.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import stock_pack as pack
import stock_inventory as inv
import stock_lens as lens


def select(directory, number=1, masked=False):
    if number < 1:
        raise ValueError("Positive number of examples required")
    with (directory/'variants.csv').open() as f:
        variants = {r['variantIndex']: r for r in csv.DictReader(f)}
    best = defaultdict(dict)
    with gzip.open(directory/'families.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            v = variants[row['variantIndex']]
            op = row['operator']
            pool = best[op]
            if v['piece'] in ('Water','Land') or (int(v['masked']) and not masked):
                continue
            w = json.loads(row['largestReachable'] or 'null')
            # Favour frequent, near, front-facing issues. Preserve the exact
            # witness including the surface index and incident triangle.
            score = (1 if v['lod']=='0' else .12)*math.log2(int(v['copies'])+1)
            if w:
                reach = np.subtract(w[-1],w[-2])
                score *= (1 if reach[2]>-.08 else .24)*math.log2(max(2,w[1]))
            else:
                score *= .001*math.log2(int(row['faces'])+1)
            k = (v['zone'],v['piece'],int(v['lod']))
            if k in pool and score <= pool[k][0]:
                continue
            pool[k] = (score,dict(op=op,family=row['family'],variant=v['variantIndex'],
                          witness=w,scale=json.loads(v['scale']),geometry=v['geometry'],
                          mesh=v['mesh'],owners=v['owners'],copies=int(v['copies'])))
    jobs = defaultdict(list)
    for op,items in sorted(best.items()):
        for k,(_,target) in sorted(items.items(),key=lambda i:(-i[1][0],i[0]))[:number]:
            jobs[k].append(target)
    return jobs, sorted(k for k,v in best.items() if not v)


def pose(packed, target):
    kind,mm,mat,face,side,aim,eye = target['witness']
    aim, eye = np.asarray(aim),np.asarray(eye)
    # The stored aim marks the edge midpoint. The access probe starts
    # four percent inside a face. Recover that inset before framing it.
    tri=packed[mat][0].reshape(-1,3,8)[face,:,:3]
    centre=tri.mean(axis=0)
    expected=(tri[side]+tri[(side+1)%3])*.5 if side>=0 else centre
    if not np.allclose(expected,aim,atol=2.e-5,rtol=0):
        raise ValueError('Wrong face or scaled centre')
    aim=aim*.96+centre*.04
    if not np.isfinite([aim,eye]).all() or np.linalg.norm(eye-aim)<1.e-6:
        raise ValueError('Unexpected approach ray')
    # Use the surveyed ray, pulling back only when the first surface is
    # still the exact target or an incident facet on the same family.
    normal = lens.unit(eye-aim)
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene = EmbreeScene()
    meshes = []
    tags = []
    for name,(v,ids) in packed.items():
        meshes.append(TriangleMesh(scene,np.ascontiguousarray(v[:,:3].reshape(-1,3,3))))
        tags.append(ids)
    distances = np.array([1.15,.70,.43,.26,.149],dtype='f')
    positions = np.ascontiguousarray(aim+distances[:,None]*normal,dtype='f')
    rays = np.tile(-normal.astype('f'),(len(positions),1))
    hits = scene.run(positions,rays,output=1)
    owner = packed[mat][1][face]
    for k,i in enumerate(hits['geomID']):
        if i>=0 and abs(hits['tfar'][k]-distances[k])<.001 and tags[i][hits['primID'][k]]==owner:
            return positions[k],aim
    return eye,aim


def fallback(packed,parts,target,reverse=False):
    """Use the largest face on the exact owner when no warning is exposed."""
    choices=[]
    for mat,(data,tags) in packed.items():
        ids=np.flatnonzero(np.array([a['id']==target['family'] for a in parts])[tags])
        if len(ids)==0:continue
        triangles=data.reshape(-1,3,8)[ids,:,:3].astype(float)
        normal=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        areas=np.linalg.norm(normal,axis=1)
        j=areas.argmax()
        choices.append((float(areas[j]),mat,int(ids[j]),triangles[j],lens.unit(normal[j])))
    area,mat,i,tri,n=max(choices,key=lambda c:c[0])
    if area<=1e-12:raise ValueError('No face on target')
    aim=tri.mean(axis=0)
    return aim+n*(-.22 if reverse else .22),aim


def inset(packed,parts,maps,target,width,samples):
    """Section camera on the target side. Never infer external visibility."""
    key=target['family']
    choices=[]
    for mat,(data,tags) in packed.items():
        ids=np.flatnonzero(np.array([a['id']==key for a in parts])[tags])
        if not len(ids):continue
        triangles=data.reshape(-1,3,8)[ids,:,:3].astype(float)
        normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        for tri,n in zip(triangles,normals):
            size=np.linalg.norm(n)
            if size>1e-12:choices.append((size,tri.mean(axis=0),n/size))
    best=(0,None,{})
    for _,aim,n in sorted(choices,key=lambda c:-c[0])[:3]:
        for length in (.21,.09,.016):
            shot=aim+length*n
            sun=n*.48+lens.unit(np.cross(n,[.71,.29,.93]))
            try:
                frame,report=lens.snapshot(packed,parts,maps,shot,aim,54,width,sun,samples,
                                           masked='leafcards' in packed)
            except ValueError as error:
                if str(error)!='Empty framing':raise
                continue
            hits=sum(e['pixels']-e['reversePixels']for e in report['exposed']if e['family']==key)
            if hits>best[0]:
                report['sectionCamera']=True
                best=(hits,frame,report)
            if hits>=width*width*.06:return best
    return best

def observe(packed,parts,maps,target,width,samples):
    eye,aim = pose(packed,target) if target.get('witness') else fallback(packed,parts,target)
    direction=lens.unit(eye-aim)
    distance=np.linalg.norm(eye-aim)
    sun=direction*.38+lens.unit(np.cross(direction,[.13,.31,.95]))
    # Move along the verified ray. Keep the nearest successful inspection,
    # never a new angle that could hide a failed or reverse-facing target.
    best=None
    history=[]
    for mm,limit in ((43,distance),(65,.42),(90,.145),(115,.075)):
        point=aim+direction*min(limit,distance)
        try:
            frame,report=lens.snapshot(packed,parts,maps,point,aim,mm,width,sun,samples,masked='leafcards' in packed)
        except ValueError as error:
            if str(error)!='Empty framing':raise
            continue
        hits=sum(e['pixels']-e['reversePixels'] for e in report['exposed']
                 if e['family']==target['family'])
        history.append(dict(lens=mm,distance=float(min(limit,distance)),pixels=hits))
        if best is None or hits>best[0]:
            best=(hits,frame,report)
        if hits>=max(512,width*width*.008):
            break
    if best is None or best[0]<128:
        alternative=inset(packed,parts,maps,target,width,samples)
        if alternative[0]>(0 if best is None else best[0]):best=alternative
    if best is None:return 0,None,{}
    best[2]['attempts']=history
    return best


def sheet(out,records):
    shown=[r for r in records if 'image' in r]
    font=ImageFont.load_default()
    for start in range(0,len(shown),8):
        group=shown[start:start+8]
        page=Image.new('RGB',(1200,260*((len(group)+1)//2)),(25,29,31))
        pen=ImageDraw.Draw(page)
        for j,row in enumerate(group):
            x=(j%2)*600+4
            y=(j//2)*260+4
            with Image.open(out/row['image']) as im:
                page.paste(im.resize((592,222),Image.Resampling.LANCZOS),(x,y))
            label="{}   /   {}   /   {}   /   {} px   /   {}".format(
                row['key'],row['op'],('near','far')[row['lod']],row['pixels'],row['image'])
            pen.text((x+6,y+230),label,font=font,fill='#e6dec6')
        page.save(out/('sheet%03d.jpg'%(start//8+1)),quality=94,subsampling=0)


def run(args):
    root = Path.cwd()
    out = args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    summary = json.loads((args.evidence/'summary.json').read_bytes())
    recipe = summary['recipe']
    if recipe['profile']!='game':
        raise ValueError('Expected game measurements')
    jobs,other = select(args.evidence,args.examples,args.leafcards)
    libraries = {}
    meta = json.loads((root/'materials/index.json').read_bytes())
    finishes = json.loads((root/'plans/finishes.json').read_bytes())
    if recipe['leafcards']:
        import leafsheet
        leafsheet.enable()
        meta['leafcards']=[1.]
    maps = args.maps.resolve()
    records = []
    with (out/'audit.jsonl').open('x') as log:
        for (zone,key,lod),targets in sorted(jobs.items()):
            if args.key and key not in args.key:
                continue
            if zone not in libraries:
                with patch.object(np,'save',lambda *a,**kw:None),patch.object(Image.Image,'save',lambda *a,**kw:None):
                    libraries[zone] = inv.registry(root,out,zone)
            f,digest,total = pack.replay(libraries[zone][key],zone,key,lod,'game',meta,finishes)
            for t in targets:
                packed,geometry = pack.scale_mesh(f.packed,t['scale'])
                if (digest,geometry,pack.owner_digest(f))!=(t['mesh'],t['geometry'],t['owners']):
                    raise ValueError(('Different stock',key,t['op']))
                path = out / ('view%04d'%len(records))
                result=dict(key=key,lod=lod,zone=zone,**t)
                pixels,frame,report=observe(packed,f.parts,maps,t,args.width,args.samples)
                if frame is None:result.update(status='miss')
                else:
                    frame.save(path.with_suffix('.jpg'),quality=94,subsampling=0)
                    sha=hashlib.sha256(path.with_suffix('.jpg').read_bytes()).hexdigest()
                    report.update(**result,profile='game',triangles=total,imageSHA256=sha)
                    path.with_suffix('.json').write_text(json.dumps(report,indent=1)+'\n')
                    result.update(pixels=pixels,image=path.name+'.jpg',imageSHA256=sha,
                                  status='inspect' if pixels>=128 else 'reframe')
                records.append(result)
                log.write(json.dumps(result)+'\n')
                log.flush()
                print(len(records),key,t['op'],result['status'],flush=True)
    if not records:
        raise ValueError('No matching witnesses')
    sheet(out,records)
    report=dict(byStatus=Counter(r['status'] for r in records),otherMethods=other,
                methods=len({r['op'] for r in records}),examples=args.examples,recipe=recipe,
                note='Sampled diagnostic views only. Masked, blocked and low-coverage methods require separate review.')
    (out/'summary.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('evidence',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--maps',type=Path,default=Path('materials'))
    cli.add_argument('--width',type=int,default=384)
    cli.add_argument('--samples',type=int,default=4)
    cli.add_argument('--examples',type=int,default=1)
    cli.add_argument('--leafcards',action='store_true',help='Include masked carriers using the native alpha sheet')
    cli.add_argument('--key',action='append')
    run(cli.parse_args())
