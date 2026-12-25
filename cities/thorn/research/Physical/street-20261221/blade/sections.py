"""Survey front section and corner normal separation in real packed triangles."""
import json,numpy as np
from pathlib import Path

def station(tri,z):
    points=[]
    for face in tri:
        p=[]
        for a,b in zip(face,face[[1,2,0]]):
            if min(a[2],b[2])<=z<max(a[2],b[2]):
                p.append(a+(b-a)*(z-a[2])/(b[2]-a[2]))
        if len(p)==2:points+=p
    return np.array(points)

def scan(stock,half):
    tri=stock['fired'].reshape(-1,3,8)
    tri=tri[tri[:,:,0].min(axis=1)>0].astype(float)
    profiles=[]
    for z in (.715,1.66,2.88,3.68):
        s=station(tri,z)
        other=station(stock['fired'].reshape(-1,3,8),z)
        xmin=s[:,0].min()
        xmax=s[:,0].max()
        apex=s[s[:,1].argmin()]
        seam=s[np.abs(s[:,0]-apex[0])<.00001,3:6]
        seam/=np.linalg.norm(seam,axis=1,keepdims=True)
        profiles.append({'z':z,'xProw':apex[0],'projection':-apex[1],'width':xmax-xmin,
                         'frontBreakDeg':np.degrees(np.arccos(np.clip((seam@seam.T).min(),-1,1))),
                         'gapAtRepeat':2*half+float(other[:,0].min())-xmax})
    base=station(stock['basalt'].reshape(-1,3,8),.16)
    high=station(stock['basalt'].reshape(-1,3,8),.485)
    base=base[base[:,1]<-.30]
    high=high[high[:,1]<-.30]
    return dict(sections=profiles,bootGapLow=2*half-float(np.ptp(base[:,0])),bootGapHigh=2*half-float(np.ptp(high[:,0])),
                upperCant=profiles[0]['xProw']-profiles[-1]['xProw'],triangles=sum(len(v)//3 for v in stock.values()),
                maxProjection=-min(float(v[:,1].min()) for v in stock.values()))

if __name__=='__main__':
    import sys
    batch=Path(sys.argv[1])
    for name,width in [('Narrow34',3.2),('Standard',4.)]:
        root=batch/name/'atlas'
        table=json.loads((root/'city.json').read_bytes())['pieces']
        key=next(k for k in table if k.startswith('Blade'))
        for level in '01':
            data=(root/('city'+level+'.bin')).read_bytes()
            stock={m:np.frombuffer(data,np.float32,n*8,offset).reshape(-1,8) for m,offset,n in table[key][level]}
            print(json.dumps(dict(key=key,level=int(level),**scan(stock,width/2))))
