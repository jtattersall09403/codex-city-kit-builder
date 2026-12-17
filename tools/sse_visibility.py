"""Opaque depth sample for named survey cameras, using actual near NIF shapes.

    PYTHONPATH=/path/to/argonia python tools/sse_visibility.py work/Gideon survey/views.json Street West
    python tools/sse_visibility.py Game92/Shopfloor Game92/Shopfloor/room.json Sales Stair

Camera coordinates are in metres, 70 SE units/m. Positive focal lengths on a
36 mm horizontal sensor. Omitted terrain, actors, translucency, alpha cutouts,
far clipping, shadow passes, and doors beyond the placement manifest. All
surfaces are double-sided opaque. A nearest sample demonstrates line of sight
in this model. No samples cannot prove invisibility, especially for tiny parts.
No estimate of actual engine occlusion culling, portals or frame times.
"""
import argparse,ctypes,json,math,subprocess,tempfile
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from sse_readback import read,shapes,source_key


def renderer():
    with tempfile.TemporaryDirectory() as tmp:
        library=Path(tmp)/'raster.so'
        subprocess.run(['g++','-O3','-std=c++17','-shared','-fPIC',
                        str(Path(__file__).with_suffix('.cpp')),'-o',str(library)],check=True)
        paint=ctypes.CDLL(str(library)).paint
    p,i=ctypes.c_void_p,ctypes.c_int
    paint.argtypes=[p,p,i,i,i,ctypes.c_double,p,p,i]
    paint.restype=i
    return paint


class Camera:
    def __init__(self,params,w,h):
        self.params=params
        eye,aim,lens=params
        self.eye=np.array(eye)*70.
        front=np.asarray(aim,float)-eye
        side=np.cross(front,[0.,0.,1.])
        if lens<=0 or not np.linalg.norm(side) or min(w,h)<1 or w*h>2**31-1:
            raise ValueError('Need perspective camera, finite area and non-vertical aim')
        front/=np.linalg.norm(front)
        side/=np.linalg.norm(side)
        down=np.cross(front,side)
        k=lens*w/36
        self.matrix=np.column_stack((side*k+front*w/2,down*k+front*h/2,front))
        self.depth=np.zeros((h,w),'<f8')
        self.owners=np.zeros((h,w),'<i4')
        self.covered=Counter()
        self.tiles={}

    def add(self,key,points,part,paint):
        q=np.ascontiguousarray(points@self.matrix-self.eye@self.matrix)
        h,w=self.depth.shape
        count=paint(q.ctypes.data,part['indices'].ctypes.data,part['tris'],w,h,
                    3.5,self.depth.ctypes.data,self.owners.ctypes.data,key)
        if count:self.covered[key]=count

    def report(self,index):
        visible=set(np.unique(self.owners).tolist())-{0}
        projected=set(self.covered)
        def cost(keys):
            by_group=Counter()
            for i in keys:by_group[index[i][0]]+=index[i][1]
            return dict(shapes=len(keys),submittedIfWholeShapeTris=sum(by_group.values()),
                        stock=dict(by_group.most_common()))
        return dict(camera=self.params,image=list(self.depth.shape[::-1]),nearMetres=.05,
                    projected=cost(projected),nearest=cost(visible),hidden=cost(projected-visible),
                    occupiedPixels=int((self.owners>0).sum()),
                    projectedTriangles=sum(self.covered.values()))


def measure(root,poses,w,h):
    paint=renderer()
    cameras={k:Camera(v,w,h) for k,v in poses.items()}
    models=defaultdict(list)
    manifest=root/'survey/placements.json'
    for r in read(manifest if manifest.exists() else root/'placements.json'):
        models[r['mesh']].append(r)
    index={}
    for mesh,refs in models.items():
        if '/' in mesh or chr(92) in mesh:
            raise ValueError('Need mesh stem')
        data=(root/'Data/meshes/Argonia/Gideon'/(mesh+'.nif')).read_bytes()
        for part in shapes(data):
            for r in refs:
                c,s=math.cos(r['yaw']),math.sin(r['yaw'])
                rot=np.array([[c,s,0],[-s,c,0],[0,0,1]])
                p=part['verticesLocal']@(rot.T*r['scale'])+r['position']
                key=len(index)+1
                index[key]=(source_key(mesh),part['tris'])
                for view in cameras.values():view.add(key,p,part,paint)
    return dict(scope=str(root.resolve()),notes=__doc__,shapeBatches=len(index),
                cameras={k:v.report(index) for k,v in cameras.items()})


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('views',type=Path)
    ap.add_argument('names',nargs='+')
    ap.add_argument('--resolution',type=int,nargs=2,default=[960,540])
    args=ap.parse_args()
    source=read(args.views)
    views=source.get('views',source)
    print(json.dumps(measure(args.root,{k:views[k] for k in args.names},*args.resolution),indent=1))
