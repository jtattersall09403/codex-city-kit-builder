"""Reproduce a measured isolated Barsaebic remnant and alternate joined case."""
from pathlib import Path
import argparse,json,hashlib
from functools import partial
import numpy as np
import roomkit,roomcheck,thorn_lens
from fabric import frame
from barsaebic import foundation,SPAN
from test_barsaebic import proof
MATS=Path('work/Thorn/materials').resolve()
VIEWS={'eye':[[2.8,-7.1,1.84],[0,0,1.26],36.],
       'rim':[[1.55,-3.8,1.25],[0,-.57,.83],27.0],
       'upper':[[3.76,-5.6,3.06],[.5,-.4,2.04],30.],
       'rear':[[-4.3,7.7,1.65],[0,0,1.19],29.],
       'far':[[9.,-25.,1.65],[0,0,1.19],29.]}
JOIN={'joined':[[12.,-12.,3.7],[3.2,0,1.86],29.]}
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(root,joined=False,context=False):
    lib={'OldFoundationDrain':foundation,'OldFoundationPlain':partial(foundation,drain=False)}
    rows=[['OldFoundationDrain',0,0,0,0,'Remnant',1.,1.,1.]]
    if joined:rows.append(['OldFoundationPlain',SPAN,0,0,0,'Remnant',1.,1.,1.])
    if context:
        def grade(f):f.box('flags',0,0,-.16,15.5 if joined else 8.5,8.4,.32,.006,True,exposed=True)
        lib['Grade']=grade
        rows.append(['Grade',SPAN/2 if joined else 0,0,0,0,'Grade',1.,1.,1.])
    if joined and context:
        def overbuilt(f):f.box('ochre',0,0,.45,12.80,1.,.94,.012,True)
        lib['Overbuilt']=overbuilt
        rows.append(['Overbuilt',SPAN/2,0,2.65,0,'Remnant',1.,1.,1.])
    return roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
def mid(atlas,city):
    v=np.memmap(atlas/'city1.bin',mode='r',dtype='<f4').reshape(-1,8)
    out=[]
    for k,x,y,z,a,g,*scale in city['layout']:
        T=(np.diag(scale)@frame(a).T).astype('f');p=np.array([x,y,z],'f')
        for m,i,n in city['pieces'][k]['1']:out.append((v[i//32:i//32+n,:3]@T+p).reshape(-1,3,3))
    return np.concatenate(out)
def check(root,city):
    a=root/'atlas'
    return {label:proof(mid(a,city) if label=='mid' else roomcheck.geometry(a,city,label))
            for label in ('render','mid','collision')}
def joinedcheck(atlas,city):
    from test_barsaebic import cast
    def stream(mode,pref):
        q={**city,'layout':[r for r in city['layout'] if r[0].startswith(pref)]}
        return mid(atlas,q) if mode=='mid' else roomcheck.geometry(atlas,q,mode)
    def down(x,y,z):return np.column_stack((x.flatten(),y.flatten(),np.full(x.size,z)))
    test={}
    x,y=np.meshgrid(np.linspace(-3.18,9.58,87),np.linspace(-.48,.48,11))
    for label in ('render','mid','collision'):
        low=2.9-cast(stream(label,'OldFoundation'),down(x,y,2.9),[0,0,-1])
        high=2.3+cast(stream(label,'Overbuilt'),down(x,y,2.3),[0,0,1])
        seat=low-high
        assert np.isfinite(seat).all() and seat.min()>.008 and seat.max()<.035,(label,seat.min(),seat.max())
        test[label]=dict(samples=len(seat),contactOverlap_mm=[float(seat.min()*1000),float(seat.max()*1000)])
    return test

def main(out,root):
    out.mkdir(parents=True,exist_ok=True);root.mkdir(exist_ok=False)
    d=dict(source=digest(Path(__import__('barsaebic').__file__)),cases={},views={})
    stock=root/'drain';stock.mkdir()
    city,counts=build(stock);d['cases']['stock']=dict(counts=counts,atlas={p.name:digest(p) for p in (stock/'atlas').iterdir()},measurements=check(stock,city))
    for k,views in [('court',VIEWS),('joined',JOIN)]:
        r=root/k;r.mkdir();city,counts=build(r,k=='joined',context=True);atlas=r/'atlas'
        d['cases'][k]=dict(counts=counts,atlas={p.name:digest(p) for p in atlas.iterdir()},sockets=city['pieces']['OldFoundationDrain']['sockets'])
        if k=='joined':d['cases'][k]['bearing']=joinedcheck(atlas,city)
        # Physically authored grade slab and optional overbuilt course are
        # separate context geometry; stock check runs independent of these.
        for name,v in views.items():
            for lev,grey in [(0,False),(0,True),(1,False),(1,True)]:
                if name in ('far','joined','rear') and grey:continue
                n=name+('-mid' if lev else '')+('-grey' if grey else '')+'.jpg'
                p,m=thorn_lens.render(atlas,v,1120,lev,grey,MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
                p.save(out/n,quality=92,optimize=True);d['views'][n]=dict(m,image=digest(out/n))
                print(n,m['covered'],m['reverse'],m['missing'],flush=True)
    (out/'receipt.json').write_text(json.dumps(d,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.out,a.root)
