"""Review a packed exterior, room or isolated test assembly with the kit's camera.

Run from a staged site with --atlas atlas --view KEY [--grey | --pair] [--level 1].
Views come from survey/views.json. Override --views for an independent study.
Material receipts distinguish sampled maps from diagnostic fallback colours.
Opaque, double-sided, direct and ambient diffuse lighting. No game post effects.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

import finish
from fabric import frame
from stock_lens import camera, sample, unit

FALLBACK = {
    'smoked': (74,72,77), 'fired': (158,87,58), 'drift': (108,83,57),
    'rush': (162,137,82), 'quarry': (142,171,157), 'cord': (149,113,81),
    'silt': (109,122,72), 'setts': (145,136,117), 'lozenge': (125,85,63),
    'endgrain': (104,77,53), 'worn': (139,134,124), 'wash': (146,135,120),
    'wet': (92,89,78), 'umber': (99,87,74), 'greyoak': (113,101,87),
    'leafcards': (87,113,55), 'greycross': (112,97,82),
}


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def scene_at(atlas, level, eye, aim, lens, margin, *, coats=None):
    """Let Embree store world XYZ. Keep UVs and normals mapped once per prototype."""
    index = atlas/'city.json'
    model = json.loads(index.read_bytes())
    mesh_path = atlas/f'city{level}.bin'
    mesh = np.memmap(mesh_path, mode='r', dtype='<f4').reshape(-1,8)
    scene, tags, objects, cache = EmbreeScene(), [], [], {}
    axis = unit(aim-eye)
    spread = math.atan(22.5/lens)  # circumscribed circle for 36 x 27 mm
    report = dict(triangles=0, placed=0, culled=0, atlas=digest(index), mesh=digest(mesh_path))
    if coats is not None:
        report.update(coats.settings())
        near = mesh if level==0 else np.memmap(atlas/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
        bounds = {}
    for name,x,y,z,a,*rest in model['layout']:
        if name not in cache:
            batches = []
            radius = 0.
            for mat,offset,n in model['pieces'][name][str(level)]:
                if not n:
                    continue
                if offset % 32 or n%3 or (offset//32+n)>len(mesh):
                    raise ValueError((name,mat,'bad atlas range'))
                data = mesh[offset//32:offset//32+n].reshape(-1,3,8)
                batches.append((mat,data))
                radius = max(radius, float(np.linalg.norm(data[:,:,:3],axis=-1).max()))
            cache[name] = radius, batches
        radius,batches = cache[name]
        scale = np.array(rest[1:4] or [1.,1.,1.],dtype='f')
        if scale.shape!=(3,) or min(scale)<=0:
            raise ValueError((name,'invalid scale'))
        pos = np.array([x,y,z],dtype='f')
        delta = pos-eye
        ahead = delta @ axis
        lateral = np.linalg.norm(delta-ahead*axis)
        if lateral*math.cos(spread)-ahead*math.sin(spread)>radius*max(scale)+margin:
            report['culled']+=1
            continue
        rot = frame(a).astype('f')
        for mat,data in batches:
            xyz = data[:,:,:3] @ (rot*scale).T + pos
            objects.append(TriangleMesh(scene,np.ascontiguousarray(xyz)))
            tag = (mat,data,rot/scale,rot*scale)
            if coats is not None:
                if name not in bounds:
                    # Same local bounds as export.local_bounds at both LODs.
                    parts = [near[i//32:i//32+n,:3] for _,i,n in model['pieces'][name]['0'] if n]
                    if not parts:
                        parts = [b[:,:,:3].reshape(-1,3) for _,b in batches]
                    bounds[name] = (np.min([b.min(0) for b in parts],0),np.max([b.max(0) for b in parts],0))
                tag += (name,bounds[name],coats.by_place[name,rest[0]])
            tags.append(tag)
            report['triangles']+=len(data)
        report['placed']+=1
    if not tags:
        raise ValueError('Empty view')
    return scene,objects,tags,report


def corner_rgb(coats, name, bounds, preset, mat, rows):
    # Reproduce SSE's byte quantisation before barycentric interpolation.
    rgb = coats.shader.rgb(mat,rows[:,:3],rows[:,3:6],bounds,preset,coats.strength,key=name)
    if mat in finish.STAINS:
        rgb = rgb * finish.pigment(mat,rows[:,6:8])
    if not np.isfinite(rgb).all() or np.any(rgb<0) or np.any(rgb>1):
        raise ValueError((name,mat,preset,'invalid vertex colours'))
    return np.rint(rgb*255).astype('u1')


def pixels(tags,hits,keep,rays,*,coats=None,multipliers=None):
    """Interpolate just the visible pixels. No full-city tangent buffer."""
    ids = hits['geomID'][keep]
    prim = hits['primID'][keep]
    weights = np.column_stack((hits['u'][keep],hits['v'][keep]))
    ray_directions = rays[keep]
    face = unit(hits['Ng'][keep])
    sign = np.where(np.sum(face*rays[keep],axis=1)>0,-1.,1.).astype('f')[:,None]
    N,T,B = [np.empty_like(face) for _ in range(3)]
    uv = np.empty_like(weights)
    density = np.empty(len(ids),dtype='f')
    groups = defaultdict(list)
    order = np.argsort(ids)
    for ix in np.split(order,np.flatnonzero(np.diff(ids[order]))+1):
        mat,data,normal,world,*extra = tags[ids[ix[0]]]
        if coats is not None:
            unique,back = np.unique(prim[ix],return_inverse=True)
            corners = corner_rgb(coats,*extra,mat,data[unique].reshape(-1,8))
            rgb = corners.reshape(-1,3,3).astype('f')[back]/255
            multipliers[ix] = rgb[:,0]+np.einsum('ij,ijk->ik',weights[ix],rgb[:,1:]-rgb[:,:1])
        groups[mat].append(ix)
        q = data[prim[ix]]
        d = q[:,1:]-q[:,:1]
        p = q[:,0]+np.einsum('ij,ijk->ik',weights[ix],d)
        uv[ix]=p[:,6:]
        N[ix]=unit(p[:,3:6]@normal.T)*sign[ix]
        uv_area = d[:,0,6]*d[:,1,7]-d[:,0,7]*d[:,1,6]
        handed = np.sign(uv_area)[:,None]
        e = d[:,:,:3] @ world.T
        area = np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)
        incidence = np.maximum(.08,np.abs(np.sum(face[ix]*ray_directions[ix],axis=1)))
        density[ix]=np.sqrt(np.abs(uv_area)/np.maximum(1e-12,area*incidence))
        tangent = (d[:,0,:3]*d[:,1,7:8]-d[:,1,:3]*d[:,0,7:8])@world.T*handed
        T[ix]=unit(tangent-N[ix]*np.sum(tangent*N[ix],axis=1,keepdims=True))
        B[ix]=np.cross(N[ix],T[ix])*handed
    return groups,uv,density,face*sign,N,T,B,int((sign<0).sum())


def filtered(image, uv, footprint):
    # Choose a box-filtered scale from projected area so texel density
    # survives distant city views without high-frequency normal aliasing.
    size = min(image.size)
    scale = np.clip(np.log2(np.maximum(1.,footprint*size)),0,int(math.log2(size)))
    low = scale.astype(int)
    mix = (scale-low)[:,None]
    out = np.zeros((len(uv),3),dtype='f')
    for k in range(int(low.min()),int(low.max())+2):
        i = np.flatnonzero((k==low)|((k==low+1)&(mix[:,0]>0)))
        if not len(i):
            continue
        level = image.reduce(1<<k) if k else image
        weight = np.where(k==low[i,None],1-mix[i],mix[i])
        out[i] += sample(np.asarray(level),uv[i])*weight
    return out


def surface(root,groups,uv,footprint,N,T,B,report,*,pigment=True):
    colour=np.empty_like(N)
    for mat,runs in groups.items():
        key=finish.substrate(mat)
        i=np.concatenate(runs)
        entry=report['materials'][mat]={'pixels':int(len(i))}
        for kind,suffix in (('colour',''),('normal','_n')):
            path=root/(key+suffix+'.png')
            if not path.exists():
                report['missing'].append(path.name)
                if kind=='colour':
                    rgb=FALLBACK.get(key,(144,133,116))
                    colour[i]=(np.array(rgb)/255.)**2.2
                    entry['fallback']=rgb
                continue
            with Image.open(path) as im:
                rep=245 if key=='silt' and suffix else 1
                field=filtered(im.convert('RGB'),uv[i]*rep,footprint[i]*rep)
            entry[kind]=digest(path)
            if kind=='colour':
                colour[i]=(field/255.)**2.2
            else:
                slope=field/127.5-1.
                profile=finish.profiles.get(key)
                if profile:
                    slope[:,:2]*=profile.normal
                N[i]=unit(T[i]*slope[:,:1]+B[i]*slope[:,1:2]+N[i]*slope[:,2:3])
        if pigment and mat in finish.STAINS:
            colour[i]*=finish.pigment(mat,uv[i])
    return colour


def render(atlas,view,width,level,grey,root,ao,margin,sea=None,*,pair=False,soiled=False,sun_direction=(.47,-.65,.73)):
    """With pair=True return (grey, finish) results from one set of rays."""
    if pair and (soiled or grey):
        raise ValueError('Use pair with an ordinary textured view')
    eye,aim,focal=view
    eye,aim=np.asarray(eye,'f'),np.asarray(aim,'f')
    coats=None
    if soiled and not grey:
        from soil_render import Coats
        coats=Coats(json.loads((atlas/'city.json').read_bytes()))
        if coats.force=='clean' or not coats.settings():
            raise ValueError('Requested weathering without active soil profiles')
    scene,objects,tags,report=scene_at(atlas,level,eye,aim,focal,margin,coats=coats)
    height=width*3//4
    rays=camera(eye,aim,focal,width,height)
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    keep=hits['geomID']>=0
    if not np.any(keep):
        raise ValueError('No visible triangles')
    rgb=np.empty((int(keep.sum()),3),'f') if coats else None
    groups,uv,density,face,N,T,B,reverse=pixels(tags,hits,keep,rays,coats=coats,multipliers=rgb)
    report.update(view=view,width=width,height=height,level=level,grey=grey,
                  covered=int(keep.sum()),reverse=reverse,materials={},missing=[],
                  opaque=True,ambientSamples=ao,frustumPaddingMetres=margin,
                  renderer=digest(Path(__file__)))
    origin=np.ascontiguousarray(eye+rays[keep]*hits['tfar'][keep,None]+face*.00029)
    sun=np.asarray(sun_direction,dtype='f')
    if sun.shape!=(3,) or not np.isfinite(sun).all() or sun[2]<=0:
        raise ValueError('Expected a finite sun direction above the horizon')
    sun=unit(sun)
    report['sunDirection']=sun.tolist()
    lit=scene.run(origin,np.tile(sun,(len(origin),1)))<0
    angle=np.random.default_rng(109).uniform(0,2*np.pi,(len(N),1)).astype('f')
    ambient=np.zeros(len(N),dtype='f')
    for j in range(ao):
        u=(j+.5)/ao
        r=N*math.sqrt(1-u)+(T*np.cos(angle)+B*np.sin(angle))*math.sqrt(u)
        hit=scene.run(origin,np.ascontiguousarray(r,'f'),output=1)
        ambient+=np.where(hit['geomID']<0,1.,np.clip(hit['tfar']/1.1,0,1))
        angle+=2.399963
    footprint = hits['tfar'][keep]*density*36/(focal*width)
    # Compute common water visibility once, before perturbing any normals.
    water=None
    if sea is not None:
        # An analytic review plane at game water height. Never bake into navigation.
        report['diagnosticSeaLevel']=sea
        depth=np.where(keep,hits['tfar'],np.inf)
        t=(sea-eye[2])/np.minimum(rays[:,2],-1e-8)
        wet=(rays[:,2]<0)&(t>0)&(t<depth)
        sea_origin=eye+rays[wet]*t[wet,None]
        if len(sea_origin):
            sunlit=scene.run(np.ascontiguousarray(sea_origin,'f'),np.tile(sun,(len(sea_origin),1)))<0
            x,y=sea_origin[:,:2].T
            ripple=np.sin(3*x+1.6*y+.6*np.cos(4*y))*.024+np.sin(4.5*y+.2*x)*.014
            fresnel=np.clip((1+rays[wet,2])**4+ripple,0,.95)[:,None]
            ref=np.array([.058,.171,.184])*(.57+.43*sunlit[:,None])
            water=ref*(1-fresnel)+np.array([.49,.621,.706])*fresnel

    def shade(plain):
        colour=.43 if plain else surface(root,groups,uv,footprint,N,T,B,report,pigment=coats is None)
        if coats:
            colour*=rgb
        sky=(.5+.5*N[:,2:3])*[.26,.31,.37]+[.146,.132,.117]
        direct=(np.maximum(0,N@sun)*lit)[:,None]*[1.36,1.195,.988]
        field=colour*(sky*(.25+.75*ambient[:,None]/ao)+direct)
        out=np.empty((len(rays),3),'f')
        out[:]=[.49,.621,.706]
        out[keep]=field
        if water is not None:
            out[wet]=water
        image=(np.clip(out.reshape(height,width,3),0,1)**(1/2.2)*255+.5).astype('u1')
        return Image.fromarray(image),dict(report,grey=True,materials={},missing=[]) if plain else report

    # surface() modifies N in place, so grey must go first.
    return (shade(True),shade(False)) if pair else shade(grey)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--atlas',type=Path,default=Path('atlas'))
    p.add_argument('--views',type=Path,default=Path('survey/views.json'))
    p.add_argument('--materials',type=Path,default=Path('materials'))
    p.add_argument('--output',type=Path,default=Path('Review'))
    p.add_argument('--view',required=True)
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--level',type=int,choices=(0,1),default=1)
    p.add_argument('--sea',type=float,help='Review plane Z in the surveyed frame')
    p.add_argument('--soiled',action='store_true',help='Apply the current SOIL_PLAN at packed vertices')
    p.add_argument('--grey',action='store_true')
    p.add_argument('--pair',action='store_true',help='Share rays for grey and ordinary finish')
    p.add_argument('--ao',type=int,default=5)
    p.add_argument('--margin',type=float,default=20.,help='Shadow caster margin in metres')
    a=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+',a.view) or not 32<=a.width<=2048 or not 1<=a.ao<=64 or a.margin<0:
        p.error('Expected safe view name, width 32..2048, AO 1..64 and nonnegative margin')
    view=json.loads(a.views.read_text())[a.view]
    if a.pair and (a.grey or a.soiled):
        p.error('--pair cannot be combined with --grey or --soiled')
    result=render(a.atlas,view,a.width,a.level,a.grey,a.materials,a.ao,a.margin,a.sea,pair=a.pair,soiled=a.soiled)
    for image,report in (result if a.pair else [result]):
        dest=a.output/(a.view+'-'+str(a.level)+('-grey' if report['grey'] else '-soil' if a.soiled else ''))
        a.output.mkdir(parents=True,exist_ok=True)
        image.save(dest.with_suffix('.jpg'),quality=95,subsampling=0)
        report['image']=digest(dest.with_suffix('.jpg'))
        dest.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
        print(dest,report['triangles'],'triangles,',report['covered'],'pixels. Missing maps:',report['missing'])


if __name__=='__main__':
    main()
