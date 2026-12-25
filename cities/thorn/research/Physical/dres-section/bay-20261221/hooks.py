"""Check every turn at the plaster face in packed Canal25 rooms."""
from pathlib import Path
from hashlib import sha256
import sys, json
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh


def check(root, level):
    folder=root/'rooms/HomeThorn_Canal25/atlas'
    atlas=json.loads((folder/'city.json').read_bytes())
    path=folder/f'city{level}.bin'
    data=np.memmap(path,mode='r',dtype='<f4').reshape(-1,8)
    shapes={}
    for m,o,n in atlas['pieces']['HomeThorn_Canal25'][level]:
        if m in ('ochre','madder','dresochre'):
            scene=EmbreeScene()
            vertices=np.ascontiguousarray(data[o//32:o//32+n,:3].reshape(-1,3,3))
            shapes['ochre' if m=='dresochre' else m]=scene,TriangleMesh(scene,vertices)
    origins=[]
    directions=[]
    # 5 stations along each of 5 runs. Miter vertices and the
    # junction to the vertical stripe are excluded from the sample.
    line=np.array([[.016,1.115],[.083,1.115],[.083,1.161],
                   [.139,1.161],[.139,1.089],[.099,1.089]])
    for side,count in enumerate((3,2,3,2)):
        inside=np.array(((0,1),(-1,0),(0,-1),(1,0))[side])
        along=inside[::-1]*[1,-1]
        for centre in 3.2*(np.arange(count)-(count-1)/2):
            for sign in (-1,1):
                for a,b in zip(line,line[1:]):
                    for u,z in np.linspace(a,b,7)[1:-1]:
                        xy=along*(centre+sign*(1.354-u))-inside*(3.2 if count==3 else 4.8)
                        origins.append([*xy,z])
                        directions.append([*inside,0])
    O,D=np.array(origins,'f'),np.array(directions,'f')
    def ray(m,o,d):
        result=shapes[m][0].run(o,d,output=1)
        values=result['tfar']
        if not (values<.2).all():
            raise ValueError((level,m,int((values>=.2).sum())))
        return values
    # The lime has a second face at the outer datum. Approach from
    # the interior to avoid taking the first hit on the rear.
    lime=.2-ray('ochre',O+.2*D,-D)
    back=ray('madder',O,D)
    front=.2-ray('madder',O+.2*D,-D)
    def describe(values):
        return np.percentile(1000*values,[0,50,100]).round(4).tolist()
    return dict(mesh=sha256(path.read_bytes()).hexdigest(),count=len(lime),
                embedMm=describe(lime-back),revealMm=describe(front-lime),
                poorlySeated=int((lime-back<.00025).sum()),buried=int((front<=lime).sum()))


if __name__=='__main__':
    print(json.dumps({i:check(Path(sys.argv[1]),i) for i in '01'},indent=1))
