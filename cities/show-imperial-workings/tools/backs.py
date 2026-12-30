"""which pieces show an eye their backs, scene by scene"""
import sys, pickle, glob, collections; sys.path[:0]=['cities/show-imperial-workings','kits/imperial-workings','kits/core']
import numpy as np, looks
from lite.faces import _scene, world, clear, _dirs
from lite.mesh import Mesh
g=np.random.default_rng(1)
for f in sorted(glob.glob('work/imperial-workings/scenes/*.pkl')):
    s=pickle.load(open(f,'rb')); P=s['pieces']
    for q in (s['out'],*s['rooms']):
        refs=[(r['key'],np.asarray(r['at'],float),r['yaw'],r['scale']) for r in q['refs'] if 'Tree' not in r['key']]
        T,who=world(P,refs,looks.CUT+('iwglass','water')); S=_scene(T); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
        c=T.mean(1); up=N[:,2]>.8*np.linalg.norm(N,axis=1); k=g.choice(np.flatnonzero(up&(np.linalg.norm(N,axis=1)>.01)),240); E=c[k]+[0,0,1.6]; E=clear(S,T,E)
        if not len(E): print(q['name'],'no eyes'); continue
        n=3000; O=np.repeat(E,n,0).astype('f4'); D=np.tile(_dirs(n),(len(E),1)).astype('f4'); h=S.run(O,D); ok=h>=0; b=(N[h[ok]]*D[ok]).sum(1)>0; cnt=collections.Counter(); every=collections.Counter()
        for t,back in zip(h[ok],b): w=who[t]; w=(refs[w[0]][0][:44],w[1]); every[w]+=1; cnt[w]+=back
        print(q['name'],len(E),f'{b.mean():.3%}',[(w,int(v),f'{v/every[w]:.0%}') for w,v in cnt.most_common(9) if v>40])
