"""Native triangle adjacency and actual intersections between disconnected shells."""
import sys,json
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import packcheck


def crosses(a,b):
    # Test each edge of a against b with inclusive barycentric coordinates.
    e,f=b[:,1]-b[:,0],b[:,2]-b[:,0]
    dot=lambda x,y:np.sum(x*y,axis=1)
    for k in range(3):
        o=a[:,k]
        d=a[:,k-2]-o
        p=np.cross(d,f)
        det=dot(e,p)
        keep=abs(det)>1e-15
        inverse=np.divide(1.,det,out=np.zeros_like(det),where=keep)
        r=o-b[:,0]
        u=dot(r,p)*inverse
        q=np.cross(r,e)
        v=dot(d,q)*inverse
        t=dot(f,q)*inverse
        hit=keep&(u>=0.)&(v>=0.)&(u+v<=1.)&(t>=0.)&(t<=1.)
        if np.any(hit):return True
    return False


def clusters(t):
    n=len(t)
    p,i=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    ids=i.reshape(-1,3)
    graph=coo_matrix((np.ones(ids.size),(ids.ravel(),np.roll(ids,1,axis=1).ravel())),shape=(len(p),len(p)))
    count,labels=connected_components(graph,directed=False)
    return [np.flatnonzero(labels[ids[:,0]]==k) for k in range(count)]


def verify(path):
    mats,collision,_=packcheck.decode(path)
    assert len(collision)==0
    t=np.concatenate([v['xyz'].astype(float).reshape(-1,3,3)/70 for v in mats.values()])
    lo=t.min(1);hi=t.max(1)
    cells=clusters(t)
    links=[]
    for i,c in enumerate(cells):
        for j,b in enumerate(cells[:i]):
            if np.any(lo[c].min(0)>hi[b].max(0)) or np.any(hi[c].max(0)<lo[b].min(0)):
                continue
            u,v=np.nonzero(np.all((lo[c,None]<=hi[b])&(hi[c,None]>=lo[b]),axis=2))
            if len(u) and (crosses(t[c[u]],t[b[v]]) or crosses(t[b[v]],t[c[u]])):
                links.append((i,j))
    graph=coo_matrix((np.ones(len(links)),np.array(links).T),shape=(len(cells),len(cells)))
    n,g=connected_components(graph,directed=False)
    return dict(groups=n,triangles=len(t),links=links,components=[dict(group=int(j),triangles=len(i),bounds=[lo[i].min(0).tolist(),hi[i].max(0).tolist()]) for j,i in zip(g,cells)])


if __name__=='__main__':
    base=Path(sys.argv[1])
    result={}
    for lod,row in json.loads((base/'native.json').read_text()).items():
        path=base/'meshes'/row['mesh']
        assert sha256(path.read_bytes()).hexdigest()==row['sha256']
        result[lod]=verify(path)
        print(lod,result[lod]['groups'],len(result[lod]['components']),len(result[lod]['links']),flush=True)
    (base/'connections.json').write_text(json.dumps(result,indent=1)+'\n')
