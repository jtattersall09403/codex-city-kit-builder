from pathlib import Path
import numpy as np,struct,json,hashlib,argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from tools.navmesh.nif import Nif
from packcheck import VERTEX,decode
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from shapely.geometry import Polygon
from shapely.ops import unary_union
parser=argparse.ArgumentParser();parser.add_argument('--proof-root',type=Path,required=True);p=parser.parse_args().proof_root.resolve();d=json.loads((p/'readback.json').read_text());out={}
def hulls(a):
    pp=[Polygon(v).buffer(0) for v in a if abs(np.linalg.det(np.stack((v[1]-v[0],v[2]-v[0]))))>1e-9]
    return unary_union(pp)
def read(path):
    raw=path.read_bytes();n=Nif(raw);a=[]
    for i,t in enumerate(n.types):
        if t!='BSTriShape':continue
        o=n.offsets[i];nt,nv=struct.unpack_from('<HH',raw,o+108)
        v=np.frombuffer(raw,VERTEX,nv,o+116);indices=np.frombuffer(raw,'<u2',nt*3,o+116+VERTEX.itemsize*nv)
        a.append(v['xyz'][indices].reshape(-1,3,3)/70.)
    return np.concatenate(a)
fig,axes=plt.subplots(2,3,figsize=(11,7),layout='constrained'); fig.suptitle('Thornmoth — actual SSE orthographic front silhouettes (metres)',fontsize=15)
def polyfill(ax,geom,c):
    for g in (geom.geoms if hasattr(geom,'geoms') else (geom,)):
        if g.geom_type!='Polygon' or g.is_empty:continue
        x,y=g.exterior.xy;ax.fill(x,y,color=c,lw=0)
        for h in g.interiors:
            x,y=h.xy;ax.fill(x,y,color='#fbfaf7',lw=0)
for k in ['MothWatch','MothWater','MothBay','MothReturn','MothTower']:
    source=decode(p/'meshes'/d['keys'][k]['1']['file'])[0]
    ts=np.concatenate([x['xyz'].reshape(-1,3,3)/70. for x in source.values()]);ref=hulls(ts[:,:,[0,2]])
    rec={'frontMidProjected_m2':ref.area,'candidate':{}}
    for l in (4,8):
        path=p/'world-candidates'/f'{k}-lod{l}.nif';t=read(path);proxy=hulls(t[:,:,[0,2]])
        r={'projected_m2':proxy.area,'intersectionOverUnion':ref.intersection(proxy).area/ref.union(proxy).area,'missing_m2':ref.difference(proxy).area,'extra_m2':proxy.difference(ref).area}
        if k in ['MothWatch','MothWater']:
            X,Z=np.meshgrid(np.linspace(-1.97 if k=='MothWater' else -3.28,1.97 if k=='MothWater' else 3.28,43),np.linspace(.12,2.42 if k=='MothWater' else 3.55,29))
            P=np.column_stack((X.ravel(),np.full(X.size,-7),Z.ravel())).astype('f');D=np.tile([0.,1.,0.],(len(P),1)).astype('f');s=EmbreeScene();h=TriangleMesh(s,np.ascontiguousarray(t,'f'));hit=s.run(P,D,output=1);r.update(apertureRays=len(P),filled=int(((hit['geomID']>=0)&(hit['tfar']<14)).sum()))
        rec['candidate'][str(l)]=r
        if l==4 and k in ('MothWatch','MothWater'):
            row=0 if k=='MothWatch' else 1
            for i,geom,title in ((0,ref,'Decoded mid'),(1,proxy,'Decoded LOD4/LOD8'),(2,proxy.difference(ref),'Extra opaque area')):
                ax=axes[row,i]; ax.set_facecolor('#fbfaf7');polyfill(ax,geom,'#4e555b' if i<2 else '#bf651e');ax.set_title(f'{k} — {title}',fontsize=9);ax.set_aspect('equal');lo,bot,hi,top=proxy.bounds;ax.set_xlim(lo-.5,hi+.5);ax.set_ylim(bot-.5,top+.5);ax.set_xlabel('m');ax.set_ylabel('m');ax.tick_params(labelsize=7)
            axes[row,2].text(.02,.02,f"{r['extra_m2']:.1f} m² overfill • IoU {r['intersectionOverUnion']:.1%}",transform=axes[row,2].transAxes,fontsize=9,color='#7d3408')
    out[k]=rec
fig.savefig(p/'world-projection.jpg',dpi=140,facecolor='white');(p/'world-projection.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
