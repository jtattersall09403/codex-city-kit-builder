"""Measure cargo wall offsets directly on two generations of decoded game files."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image,ImageDraw

from grille_trial import digest


def grid(plan,sign):
    # Keep clear of the mast, deck, transverse beams and end bulkheads.
    L=plan['length']/2
    x=np.arange(-.578*L+.23,.686*L-.23,.01)
    z=np.arange(plan['transform'][2]-.28,.11,-.01)
    p,h=np.meshgrid(x,z)
    y=np.full_like(p,sign*.65)
    return np.stack([p,y,h],axis=2).astype('f'),np.array([0,sign,0],'f')


def depth(tri,eye,ray):
    from watchproof import scene
    start=eye.reshape(-1,3)
    index,keep=scene(tri)
    hit=index.run(start,np.tile(ray,(len(start),1)),output=1)
    if np.any(hit['geomID']<0):
        raise ValueError(('open hold side',int(np.sum(hit['geomID']<0))))
    return hit['tfar'].reshape(eye.shape[:2])


def errors(visible,solid):
    if visible.shape!=solid.shape or not np.all(np.isfinite([visible,solid])):
        raise ValueError('incomplete transect')
    mm=(visible-solid)*1000
    return dict(samples=int(mm.size),absoluteMM=np.percentile(abs(mm),[50,95,99,100]).tolist(),
                solidAhead100=int((mm>100).sum()),visualAhead100=int((mm<-100).sum()))


def run(old,new,data,out):
    import mesh_lens,mesh_audit,packcheck,roomcheck
    out.mkdir(parents=True,exist_ok=True)
    report=dict(script=digest(Path(__file__)),rooms={})
    w,h=mesh_lens.W,mesh_lens.H
    sheet=Image.new('RGB',(w*5,(h+22)*4),'#172024')
    pen=ImageDraw.Draw(sheet)
    with TemporaryDirectory() as tmp:
        report['recast'],driver=roomcheck.recast(Path(tmp))
        for i,key in enumerate(('QueenHold','PacketHold')):
            dest=new/key
            plan=json.loads((dest/'atlas/../room.json').read_bytes())
            poses=json.loads((dest/'atlas/views.json').read_bytes())
            sites=[packcheck.Site(root/key) for root in (old,new)]
            visible,control=[mesh_audit.placed(site,'render') for site in sites]
            if not np.array_equal(visible,control):
                raise ValueError('changed visible fabric')
            solids=[mesh_audit.placed(site,'collision') for site in sites]
            walk=mesh_audit.walk(dest,driver)
            if not all(item['ok'] for item in walk['streams'].values()):
                raise ValueError('lost walk')
            row=report['rooms'][key]=dict(walk=walk,renderTris=len(visible),
                hullTris=list(map(len,solids)),sides={},views={})
            row["outsideLadder"]={}
            for sign in (-1,1):
                eye,ray=grid(plan,sign)
                target=depth(visible,eye,ray)
                bodies=[depth(t,eye,ray) for t in solids]
                row['sides'][sign]=[errors(target,d) for d in bodies]
                # Omit the full ladder width in both directions, even where
                # the inclined proxy falls behind the starting plane.
                keep=abs(eye[:,:,0]-plan['transform'][0])>.5
                row['outsideLadder'][sign]=[errors(target[keep],d[keep]) for d in bodies]
                print(key,sign,row['sides'][sign],flush=True)
            for j,(label,pose) in enumerate(poses.items()):
                frames=[]
                stats=[]
                for site in sites:
                    seq,record=mesh_lens.render(site,pose,data/'textures/Argonia/Gideon')
                    frames.append(seq)
                    stats.append(record)
                row['views'][label]=stats
                tiles=[frames[1][0],frames[0][2],frames[1][2],frames[0][3],frames[1][3]]
                for col,(pixels,tag) in enumerate(zip(tiles,['Diffuse','Old hull','New hull','Old error','New error'],strict=True)):
                    x,y=col*w,(2*i+j)*(h+22)
                    pen.text((x+6,y+4),key+' / '+label+' / '+tag)
                    sheet.paste(Image.fromarray(pixels.reshape(h,w,3)),(x,y+22))
    chart=out/'holds.jpg'
    sheet.save(chart,quality=92,subsampling=0)
    report['image']=digest(chart)
    (out/'holds.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('old','new','data','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    run(args.old,args.new,args.data,args.out)
