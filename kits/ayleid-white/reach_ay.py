"""Screen light reach in metres against each placed shape's local box."""
import math
import numpy as np
from lite import fire


def reaching(p, outdoor=False):
    sources = p.lights + fire.lights(p.fires, outside=outdoor)
    if not sources:
        return
    pos = np.array([s['at'] for s in sources])
    cache = {}
    for key,x,y,z,yaw in p.refs:
        c,s = math.cos(yaw),math.sin(yaw)
        local = (pos-[x,y,z]) @ np.array([[c,-s,0],[s,c,0],[0,0,1]])
        if key not in cache:
            cache[key] = [(k,a.min((0,1)),a.max((0,1))) for k,(a,*_) in p.PIECES[key].merged().items()]
        for k,lo,hi in cache[key]:
            d = np.linalg.norm(local-np.clip(local,lo,hi),axis=1)
            hits = [(i,float(q)) for i,q in enumerate(d) if q < sources[i]['radius']]
            if len(hits)>4:
                yield key,k,(x,y,z),hits


def crowd(sources):
    """Any seven lights at one point must have seven mutually intersecting spheres."""
    if len(sources)<7:
        return None
    r = np.array([s["radius"] for s in sources])
    at = np.array([s["at"] for s in sources])
    edges = np.linalg.norm(at[:,None]-at[None,:],axis=2) < r[:,None]+r[None,:]

    def find(group, choices):
        if len(group)==7:
            return group
        while len(choices)+len(group)>=7:
            i,*choices = choices
            hit = find(group+[i], [j for j in choices if edges[i,j]])
            if hit:
                return hit
    return find([],list(range(len(r))))


def fit(p, outdoor=False):
    """Trim spill at the far edges, keeping all fixtures, fire reaches and intensities."""
    sources = p.lights + fire.lights(p.fires, outside=outdoor)
    for key,mat,at,hits in reaching(p,outdoor):
        for _ in range(len(hits)-4):
            options = [(d/sources[i]["radius"],i,d) for i,d in hits if i<len(p.lights) and d>1.]
            if not options:
                raise ValueError(f"{key} needs fewer lamps at {at}")
            _,i,d = max(options)
            sources[i]["radius"] = math.floor(d*100-1)/100
            hits.remove((i,d))
    while group := crowd(sources):
        options = [(math.dist(sources[i]["at"],sources[j]["at"])/(sources[i]["radius"]+sources[j]["radius"]),i,j)
                   for i in group for j in group if i<len(p.lights) and i!=j and sources[i]["radius"]>1.]
        if not options:
            raise ValueError("Move the clustered lamps")
        _,i,j = max(options)
        s = sources[i]
        s["radius"] = max(1.,math.floor(100*(math.dist(s["at"],sources[j]["at"])-sources[j]["radius"])-1)/100)
    return p


if __name__ == '__main__':
    import importlib, sys
    for scene in sys.argv[1:]:
        m = importlib.import_module(scene)
        for make in (m.outside,m.inside):
            p = make()
            bad = list(reaching(p,make==m.outside))
            print(p.name, len(bad), 'boxes with more than four lights')
            for k,mat,at,hits in sorted(bad,key=lambda x:-len(x[-1]))[:2]:
                print(k, at, [(i,round(d,2)) for i,d in hits])
