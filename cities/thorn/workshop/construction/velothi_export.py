"""Detached Skyrim SE NIF proof for the aged gilt crown variants.
Run with the staged material/source directory and compiled writer.
No deployed meshes or runtime claim.
"""
from pathlib import Path
from functools import partial
from tempfile import TemporaryDirectory
import hashlib,json,struct,argparse
import numpy as np
import roomkit,finish,export,packcheck
from tools.navmesh.nif import Nif
from velothi_crown import pavilion
from test_velothi_crown import EXAMPLES
from uvpack import area2

def read_shader(path):
    raw=path.read_bytes();n=Nif(raw);rows=[]
    for i,kind in enumerate(n.types):
        if kind!='BSTriShape':continue
        o=n.offsets[i];label=n.strings[n.i32(o)]
        mat=label.rstrip('0123456789')
        shader=n.i32(o+92);offset=n.offsets[shader]
        flags=struct.unpack_from('<II',raw,offset+16)
        gloss,*spec,strength=struct.unpack_from('<5f',raw,offset+72)
        expected=finish.game(mat)
        if abs(gloss-expected[0])>1e-6 or abs(strength-expected[1])>1e-6:
            raise ValueError((mat,gloss,strength,expected))
        if mat=='gilt' and not np.allclose(spec,[1.,.82,.52],rtol=0,atol=1.e-6):
            raise ValueError((mat,spec))
        rows.append({'material':mat,'flags':list(flags),'gloss':gloss,
                     'specularColor':spec,'specularStrength':strength})
    return rows

def proof(materials,writer,output):
    output.mkdir(parents=True,exist_ok=True)
    library={k:partial(pavilion,radius=r,shaft=h,cap=c,steps=True) for k,(r,h,c) in EXAMPLES.items()}
    refs=[[k,i*8,0,0,0,'Velothi',1,1,1] for i,k in enumerate(library)]
    result={}
    with TemporaryDirectory() as temp:
        d=Path(temp);roomkit.bake(d,library,refs,roomkit.read(materials/'index.json'),interior=False)
        model=roomkit.read(d/'atlas/city.json')
        buffers=[np.memmap(d/'atlas'/f'city{lev}.bin','<f4','r').reshape(-1,8) for lev in (0,1)]
        bundle=(model,lambda lev:buffers[lev],output,writer)
        for k in library:
            levels={}
            for lev in (0,1):
                rec=export.bake(k,np.ones(3),lev,bundle=bundle)
                path=output/(rec[0]+'.nif')
                parts,hulls,ids=packcheck.decode(path)
                maxpos=maxnormal=maxrepeat=0.
                for m,off,n in model['pieces'][k][str(lev)]:
                    q=buffers[lev][off//32:off//32+n]
                    v=parts[m];assert len(v)==len(q)
                    delta=np.linalg.norm(q[:,:3]*70-v['xyz'],axis=1)
                    maxpos=max(maxpos,float(delta.max()))
                    assert delta.max()<.002
                    a=q[:,6:].copy();a[:,1]=1-a[:,1];b=v['uv'].astype('f')
                    assert (area2(a.reshape(-1,3,2))*area2(b.reshape(-1,3,2))>0).all()
                    d0=a-b;maxrepeat=max(maxrepeat,float(abs(d0-np.rint(d0)).max()))
                    normal=q[:,3:6];normal=normal/np.linalg.norm(normal,axis=1,keepdims=True)
                    err=abs(normal-(v['normal']/127.5-1)).max();maxnormal=max(maxnormal,float(err))
                    assert err<.009
                assert len(hulls)==12*(0 if lev else len(model['pieces'][k]['hulls']))
                levels[str(lev)]={'file':path.name,'bytes':path.stat().st_size,
                    'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                    'renderTris':rec[3],'shapes':rec[1],'verts':rec[2],'collisionTris':rec[4],
                    'positionErrorGameUnits':maxpos,'normalComponentError':maxnormal,
                    'uvRepeatError':maxrepeat,'layers':sorted(set(map(int,ids))),
                    'shaderReadback':read_shader(path)}
            result[k]=levels
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--materials',type=Path,required=True);p.add_argument('--writer',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    data=proof(a.materials,a.writer,a.out/'meshes')
    (a.out/'readback.json').write_text(json.dumps(data,indent=1)+'\n')
    print({k:{lev:[v['renderTris'],v['shapes'],v['bytes']] for lev,v in levels.items()} for k,levels in data.items()})
