"""Isolated physical stair profile, material and route proof; writes requested local output."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import argparse,json, numpy as np, importlib.util
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import frame
from headroom import test as sweep
import roomkit, roomcheck, thorn_lens
MATS=Path('work/Thorn/materials').resolve()
VIEWS={'foot':[[.25,-5.4,1.65],[0,5.5,2.22],16.0],
       'far':[[.25,-36.,1.65],[0,5.3,2.22],24.0],
       'oblique':[[-4.8,-4.6,1.65],[1.1,4.8,2.65],20.0],
       'down':[[2.2,8.35,5.85],[.2,1.1,1.32],20.0]}
def digest(p): return sha256(Path(p).read_bytes()).hexdigest()
def load(p):
    spec=importlib.util.spec_from_file_location('candidate_stair',p); src=importlib.util.module_from_spec(spec); spec.loader.exec_module(src);return src

def mid(atlas,city):
    v=np.memmap(atlas/'city1.bin',mode='r',dtype='<f4').reshape(-1,8)
    out=[]
    for key,x,y,z,a,g,u,t,w in city['layout']:
        transform=(np.diag([u,t,w])@frame(a).T).astype('f'); p=np.array([x,y,z],'f')
        for m,i,n in city['pieces'][key]['1']: out.append((v[i//32:i//32+n,:3]@transform+p).reshape(-1,3,3))
    return np.concatenate(out)
def drops(tri,p,d):
    scene=EmbreeScene();mesh=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    q=np.ascontiguousarray(p,'f')
    return scene.run(q,np.ascontiguousarray(np.broadcast_to(d,q.shape),'f'),output=1)

def setup(src,root):
    def box(f,x,y,z,w,d,h):f.box('flags',x,y,z,w,d,h,0,True)
    def base(f):box(f,0,-4.25,-.2,11,8.5,.4)
    lib={'Flight':src.flight,'Landing':src.landing,'Apron':base}
    def place(k,x,y,z,a=0):return [k,x,y,z,a,'Stair',1.,1.,1.]
    rows=[place('Apron',0,0,0),place('Flight',0,0,0),place('Landing',0,7.8,4.2),
          place('Flight',0,9.4,4.2),place('Landing',0,17.2,8.4)]
    # Separate alt specimen, rotated 27 deg and translated to negative
    # elevation, checked by focused regression test to avoid blocking views.
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    return city,counts

def measures(atlas,city,root):
    trans=[(0,0),(9.4,4.2)]; p=[]; expected=[]
    for yy,zz in trans:
        for i in range(24):
            for x in np.linspace(-3.94,3.94,29):
                for yoff in (.05,.1625,.28):
                    z=zz+(i+1)*.175; p.append([x,yy+i*.325+yoff,z+.5]); expected.append(z)
        for i in range(4):
            for x in np.linspace(-3.94,3.94,29):
                y=yy+7.8+i*.4+.2; p.append([x,y,zz+4.7]);expected.append(zz+4.2)
    p=np.asarray(p,'f'); expected=np.asarray(expected)
    out={}
    for mode,tri in [('render',roomcheck.geometry(atlas,city,'render')),
                     ('mid',mid(atlas,city)),('collision',roomcheck.geometry(atlas,city,'collision'))]:
        hit=drops(tri,p,(0,0,-1))
        assert (hit['geomID']>=0).all(),mode
        height=p[:,2]-hit['tfar'];error=float(np.max(abs(height-expected)))
        assert error<.016,(mode,error)
        n=0
        for x in [-3.45,0.,3.45]:
            for a,b in [((0,0),(7.8,4.2)),((7.8,4.2),(9.4,4.2)),((9.4,4.2),(17.2,8.4)),((17.2,8.4),(18.77,8.4))]:
                hit=sweep(tri,np.array([x,*a]),np.array([x,*b]));assert not hit,(mode,x,a,b,hit);n+=1
        out[mode]=dict(triangles=len(tri),downRays=len(p),maxError_mm=1000*error,sweeps=n,
                       triHash=sha256(np.ascontiguousarray(tri,'f').tobytes()).hexdigest())
        ids={'arrival':[0,-1,0],'firstRest':[0,8.5,4.2],'lastRest':[0,18.,8.4]}
        token,driver=roomcheck.recast(root)
        route=roomcheck.validate(tri,driver,4,ids,{},'CivicStairTrial')
        out[mode]['route']={k:route[k] for k in ('ok','issues','spans','direct','corridors','routes') if k in route}
        print(mode,out[mode]['maxError_mm'],route['issues'],flush=True)
    return out

def stock_proof(atlas,city):
    out={}
    for lev in (0,1):
        m=city['pieces']['Flight'];v=np.memmap(atlas/f'city{lev}.bin',mode='r',dtype='<f4').reshape(-1,8)
        out[str(lev)]={}
        for name,offset,n in m[str(lev)]:
            q=np.ascontiguousarray(v[offset//32:offset//32+n])
            out[str(lev)].setdefault(name,0);out[str(lev)][name]+=n//3
    return out

def main(src_path,out,views):
    out.mkdir(parents=True,exist_ok=True)
    src=load(src_path)
    with TemporaryDirectory() as temp:
        root=Path(temp); city,counts=setup(src,root); atlas=root/'atlas'
        result=dict(source=digest(src_path),counts=counts,mesh={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')},
                    hulls={k:v['hulls'] for k,v in city['pieces'].items()},sockets={k:v['sockets'] for k,v in city['pieces'].items()},
                    materials=stock_proof(atlas,city),measure=measures(atlas,city,root))
        print('counts',counts,flush=True)
        for k in views:
            view=VIEWS[k]
            for lev,grey in [(0,False),(0,True),(1,False),(1,True)]:
                if k=='far' and grey:continue
                name=k+('-mid' if lev else '')+('-grey' if grey else '')+'.jpg'
                pic,meta=thorn_lens.render(atlas,view,1120,lev,grey,MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
                pic.save(out/name,quality=89,optimize=True)
                result[name]=dict(meta,image=digest(out/name))
                print(name,meta['covered'],meta['reverse'],meta['missing'],flush=True)
        (out/'receipt.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--src',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--views',nargs='+',default=list(VIEWS));a=p.parse_args();main(a.src,a.out,a.views)
