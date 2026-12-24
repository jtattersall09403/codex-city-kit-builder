"""Which surfaces of the 61 rooms turn their back on somebody standing in them: python cities/gideon/interior/backcheck.py [ROOM...]

lite.faces.backs over each room's shell. The eyes are the room's views, its places of use, and every spot of its floors at 1.0 and 1.6 m where a head has 0.22 m
clear all round. Writes backs.json: {room: [eyes, triangles, faces found, their square metres, {material: [faces, square metres]}, the six largest]}.
"""
import sys,json,numpy as np,pathlib,time
from concurrent.futures import ProcessPoolExecutor
sys.path[:0]=['kits/core']
def job(n):
    from lite.faces import backs
    d=pathlib.Path('cities/gideon/interior/rooms')/n; T=np.load(d/'shell.npy'); r=json.loads((d/'room.json').read_text()); z=np.load(d/'shell.npz',allow_pickle=True); names=z['names'].tolist(); mat=z['m']
    from furnish.put import Drawn; import furnish.check as fc
    W=Drawn(T,fc.read_solids(d/'solids.json')); E=[v[0] for v in r['views'].values()]+[[*u['at'][:2],u['at'][2]+1.6] for u in r['uses']]
    a=r['arrival']; E.append([a[0],a[1],a[2]+1.6])
    for q in r['zones']:
        g=np.stack(np.meshgrid(np.arange(q['lo'][0]+.2,q['hi'][0],.35),np.arange(q['lo'][1]+.2,q['hi'][1],.35),indexing='ij'),-1).reshape(-1,2); fl=q['lo'][2]
        p=np.column_stack((g,np.full(len(g),fl+1.)))
        down=W.cast(p,[0,0,-1]); up=W.cast(p,[0,0,1]); ok=(abs(down-1)<.12)&(up>.75)
        for h in (.4,1.,1.6): ok[ok]=~W.inside(np.column_stack((g[ok],np.full(ok.sum(),fl+h))))
        for h in (1.0,1.6): E+=np.column_stack((g[ok],np.full(ok.sum(),fl+h))).tolist()
    E=np.array(E); ok=~W.inside(E)
    for k in range(12):
        a=k*np.pi/6; ok&=W.cast(E,[np.cos(a),np.sin(a),0])>.22          # a head, not a point in a corner
    ok&=(W.cast(E,[0,0,1])>.1); E=E[ok]; t=time.time(); f=backs(T,E)
    I=np.array(sorted(f),int); A=np.linalg.norm(np.cross(T[I][:,1]-T[I][:,0],T[I][:,2]-T[I][:,0]),axis=1)/2 if len(I) else np.zeros(0); o=np.argsort(-A)[:6]
    c={}
    for i,x in zip(I,A): k=names[mat[i]]; c.setdefault(k,[0,0]); c[k][0]+=1; c[k][1]+=float(x)
    return n,len(E),len(T),len(I),round(float(A.sum()),3),{k:[v[0],round(v[1],3)] for k,v in c.items()},[(names[mat[I[j]]],T[I[j]].mean(0).round(2).tolist(),round(float(A[j]),4),E[f[int(I[j])]].round(2).tolist()) for j in o]
if __name__=='__main__':
    R=sys.argv[1:] or [d.name for d in sorted(pathlib.Path('cities/gideon/interior/rooms').iterdir())]; f=pathlib.Path('cities/gideon/interior/backs.json'); out=json.loads(f.read_text()) if f.exists() else {}
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(job,R): out[r[0]]=r[1:]; print(*r,flush=True); f.write_text('{\n'+',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k,v in sorted(out.items()))+'\n}\n')
