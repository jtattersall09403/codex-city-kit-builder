"""Inspect clean room exports from NIF indices, vertex colours and diffuse DDS."""
import argparse
import json
from pathlib import Path

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from PIL import Image,ImageDraw

import finish
import packcheck
from fabric import frame
from mesh_audit import placed
from stock_lens import camera,unit
from thorn_lens import digest,filtered

VIEWS=[('HomeThorn_ThornPalace','Entry'),('HomeThorn_TwoLanterns','Work'),
       ('HomeThorn_Canal05','Rise'),('QueenHold','Coast'),
       ('HomeThorn_MothBond','Guard'),('HomeThorn_MothArms','Counter')]
W,H=384,288


def shoot(t,eye,rays):
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(t,'f'))
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    mask=hits['geomID']>=0
    depth=np.where(mask,hits['tfar'],np.inf)
    ids=hits['primID'][mask]
    normal=unit(hits['Ng'][mask])
    light=unit(np.array([-.41,-.38,.76]))
    shade=np.abs(normal@light)*.58+.42
    shade*=.55+.45*np.abs((normal*rays[mask]).sum(1))
    rgb=np.zeros((len(rays),3),'u1')
    rgb[mask]=np.rint(shade[:,None]*[232,222,203])
    return rgb,depth,mask,ids,hits


def render(site,pose,texture_root):
    eye,aim,focal=pose
    rays=camera(eye,aim,focal,W,H)
    eye=np.asarray(eye,'f')
    xyz,uv,colour,keys=[],[],[],[]
    paths=[]
    for ref in site.refs.values():
        path=site.root/(ref['mesh']+'.nif')
        paths.append(digest(path))
        parts,_,_=packcheck.decode(path)
        for k,v in parts.items():
            xyz.append(((v['xyz']@frame(-ref['yaw']).T)*ref['scale']+ref['position'])/70)
            uv.append(v['uv'].astype('f')*[1,-1])
            rgb=v['rgba'][:,:3]/255. if 'rgba' in v.dtype.names else np.ones((len(v),3))
            colour.append(rgb)
            keys.extend([finish.substrate(k)]*(len(v)//3))
    t=np.concatenate(xyz).reshape(-1,3,3)
    grey,d,mask,ids,h=shoot(t,eye,rays)
    u,v=h['u'][mask],h['v'][mask]
    weight=np.column_stack((1-u-v,u,v))
    def mix(p):
        return np.einsum('ij,ijk->ik',weight,np.concatenate(p).reshape(len(t),3,-1)[ids])
    coords=mix(uv)
    tint=mix(colour)
    q=np.concatenate(uv).reshape(-1,3,2)[ids]
    edges=q[:,1:]-q[:,:1]
    area=np.abs(np.linalg.det(edges))
    normal=h['Ng'][mask]
    projected=np.abs(np.sum(normal*rays[mask],axis=1))
    footprint=d[mask]*36/(focal*W)*np.sqrt(area/np.maximum(1.e-10,projected))
    materials=np.asarray(keys)[ids]
    rgb=np.empty((len(ids),3))
    hashes={}
    for k in np.unique(materials):
        file=texture_root/(k+'.dds')
        hashes[str(k)]=digest(file)
        take=np.flatnonzero(materials==k)
        with Image.open(file) as image:
            rgb[take]=filtered(image.convert('RGB'),coords[take],footprint[take])
    textured=grey.copy()
    textured[mask]=np.clip(rgb*tint**(1/2.2)*grey[mask,:1]/200,0,255)
    solid,body,hit,_,_=shoot(placed(site,'collision'),eye,rays)
    both=mask&hit
    delta=grey//3
    delta[mask&~hit]=[255,183,57]
    delta[hit&~mask]=[56,196,225]
    diff=d[both]-body[both]
    front=diff>.10
    back=diff<-.10
    delta[both]=np.where(front[:,None],[56,196,225],np.where(back[:,None],[255,183,57],grey[both]//2))
    return [textured,grey,solid,delta],dict(pose=pose,files=paths,dds=hashes,common=int(both.sum()),
        visualOnly=int((mask&~hit).sum()),solidOnly=int((hit&~mask).sum()),
        visualAhead=int(back.sum()),solidAhead=int(front.sum()))


def run(root,data,out):
    sheet=Image.new('RGB',(W*4,(H+22)*len(VIEWS)),'#171e20')
    pen=ImageDraw.Draw(sheet)
    receipt={}
    for i,(shell,key) in enumerate(VIEWS):
        d=root/shell
        pose=json.loads((d/'atlas/views.json').read_bytes())[key]
        frames,receipt[shell]=render(packcheck.Site(d),pose,data/'textures/Argonia/Gideon')
        for j,(buf,label) in enumerate(zip(frames,['Diffuse','NIF','Havok','Depth difference'],strict=True)):
            x,y=j*W,i*(H+22)
            pen.text((x+5,y+4),shell+' / '+key+' / '+label)
            sheet.paste(Image.fromarray(buf.reshape(H,W,3)),(x,y+22))
    path=out/'rooms.jpg'
    sheet.save(path,quality=92,subsampling=0)
    (out/'rooms.json').write_text(json.dumps(dict(views=receipt,image=digest(path),
        script=digest(Path(__file__))),indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('root','data','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    run(args.root,args.data,args.out)
