"""Standalone stock test. Run from workshop with site src on PYTHONPATH."""
import argparse
import hashlib
import os
from contextlib import chdir
from pathlib import Path
import numpy as np
import roomkit,thorn_lens,export,packcheck,dres_tally
from uvpack import area2
import connections


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('destination',type=Path)
    p.add_argument('maps',type=Path)
    p.add_argument('writer',type=Path)
    a=p.parse_args()
    assert os.environ.get('KIT_PROFILE')=='game'
    root=a.destination.resolve()
    key=dres_tally.KEY
    atlas=root/'atlas'
    model,counts=roomkit.bake(root,dres_tally.makers(),[[key,0,0,0,0,'test',1,1,1]],roomkit.read(Path('kits/materials/scales.json')))
    meshes=root/'meshes'
    meshes.mkdir(exist_ok=False)
    export.out=meshes
    export.writer=a.writer.resolve()
    record={}
    graphs={}
    frames={}
    for lod in (0,1):
        for grey in (True,False):
            im,rec=thorn_lens.render(atlas,[[.260,1.55,.44],[0,.05,.33],31],624,lod,grey,a.maps.resolve(),2,20.,soiled=False,sun_direction=(.42,.69,.90))
            assert not rec['missing']
            name=f'{lod}-{grey}.jpg'
            im.save(root/name,quality=95)
            frames[name]=dict(rec,image=digest(root/name))
        with chdir(root):
            b=export.bake(key,np.ones(3),lod,'interior')
        path=meshes/(b[0]+'.nif')
        parts,coll,layers=packcheck.decode(path)
        ep=en=eu=0.
        geo=np.memmap(atlas/f'city{lod}.bin','<f4','r').reshape(-1,8)
        for mat,i,n in model['pieces'][key][str(lod)]:
            q=geo[i//32:i//32+n]
            v=parts[mat]
            assert len(q)==len(v)
            u=q[:,6:].copy()
            u[:,1]=1-u[:,1]
            du=u-v['uv'].astype('f')
            P=float(abs(q[:,:3]*70-v['xyz']).max())
            N=float(abs(q[:,3:6]/np.linalg.norm(q[:,3:6],axis=1,keepdims=True)-(v['normal']/127.5-1)).max())
            U=float(abs(du-np.rint(du)).max())
            assert P<.002 and N<.009 and U<.008,(key,lod,mat,P,N,U)
            assert (area2(u.reshape(-1,3,2))*area2(v['uv'].astype('f').reshape(-1,3,2))>0).all()
            ep=max(ep,P)
            en=max(en,N)
            eu=max(eu,U)
        assert not len(coll)
        render=np.concatenate([v['xyz'].reshape(-1,3,3)/70 for v in parts.values()])
        record[str(lod)]=dict(mesh=path.name,sha256=digest(path),triangles=len(render),collisionTriangles=len(coll),shapes=b[1],bytes=path.stat().st_size,cornerErrorGameUnits=ep,normalComponentError=en,uvRepeatError=eu,boundsMetres=[render.min((0,1)).tolist(),render.max((0,1)).tolist()])
        graphs[str(lod)]=connections.verify(path)
        assert graphs[str(lod)]['groups']==1
    roomkit.write(root/'native.json',record)
    roomkit.write(root/'connections.json',graphs)
    roomkit.write(root/'camera.json',dict(source=digest(Path(dres_tally.__file__)),writer=digest(export.writer),frames=frames))


if __name__=='__main__':
    main()
