"""Alpha-aware render of exact transformed crop and crossing triangles.
Uses the established cutout lens for all primary/sun/ambient ray visibility.
All views use the original camera and daylight direction. Scope: dry stock.
"""
from pathlib import Path
import json,hashlib,argparse
from collections import defaultdict
import numpy as np
from fabric import frame
import stock_lens,leaf_transfer
from leaf_transfer import bindings

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def world(a,l):
    a=Path(a);j=json.loads((a/'city.json').read_text());g=np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8)
    parts=[];b=defaultdict(list);own=defaultdict(list)
    for key,x,y,z,angle,*q in j['layout']:
        rr=frame(angle).astype('f');scale=np.array(q[1:4] or [1.,1.,1.],'f')
        pos=np.array([x,y,z],'f');p=len(parts);parts.append({'id':key+'-'+str(p),'operator':'saltrice coupon'})
        for m,i,n in j['pieces'][key][str(l)]:
            d=g[i//32:i//32+n].copy()
            d[:,:3]=d[:,:3]@(rr*scale).T+pos
            d[:,3:6]=stock_lens.unit(d[:,3:6]@(rr/scale).T)
            b[m].append(d);own[m].append(np.full(n//3,p,'int'))
    return {k:(np.concatenate(b[k]),np.concatenate(own[k])) for k in b},parts

def shot(a,pose,l,mats,out,tag):
    P,parts=world(a,l);cards='leafcards' in P
    with bindings(cards):
        im,r=stock_lens.snapshot(P,parts,mats,*pose,1200,(.39,-.74,.88),ambient_samples=5,masked=cards)
    r.update(atlas=sha(a/'city.json'),mesh=sha(a/f'city{l}.bin'),level=l,view=pose,renderer=sha(Path(stock_lens.__file__)),sunDirection=(.39,-.74,.88),triangles=sum(len(q)//3 for q,_ in P.values()))
    data={}
    for grey,name,img in ((True,tag+'-grey.jpg',im.crop((0,0,1200,900))),(False,tag+'.jpg',im.crop((1200,0,2400,900)))):
        img.save(out/name,quality=90,optimize=True)
        data[name]=dict(r,grey=grey,image=sha(out/name));print(name,flush=True)
    return data

def run(root,old,control,mat,orig):
    j=json.loads((root/'physical.json').read_text());j0=json.loads((old/'physical.json').read_text())
    poses={k:j0['views'][k+'.jpg']['view'] for k in ('eye','close','held','alternate')}
    report=dict(scope='Material key leafcards belongs to standalone rice-only coupon. Existing leafcards atlas must never be overwritten in combined city.',source=j['source'],atlas=j['atlas'],alternate=j['alternate']['atlas'],views={})
    for l in (0,1):
        report['views'].update(shot(root/'primary'/'atlas',poses['eye'],l,mat,root,'eye'+('-mid' if l else '')))
    for p in ('close','held','alternate'):
        report['views'].update(shot(root/('alternate' if p=='alternate' else 'primary')/'atlas',poses[p],0,mat,root,p))
    for l in (0,1):
        report['views'].update(shot(old/'primary'/'atlas',poses['eye'],l,orig,root,'opaque-control'+('-mid' if l else '')))
    # Baseline close is same measured camera.
    report['views'].update(shot(old/'primary'/'atlas',poses['close'],0,orig,root,'opaque-control-close'))
    (root/'views.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--old',type=Path,required=True);p.add_argument('--control',type=Path,required=True);p.add_argument('--mat',type=Path,required=True);p.add_argument('--orig',type=Path,required=True);a=p.parse_args()
    run(a.root,a.old,a.control,a.mat,a.orig)
