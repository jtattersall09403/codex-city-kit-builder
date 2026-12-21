"""Replay the Two Lanterns edge on the packed survey and decoded export.

Run from the prepared Thorn folder. Requires EGL surfaceless and GLES 2.
Use an isolated process. The raster is a coverage trial without game shaders.
"""
import argparse
import ctypes as ct
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

W,H=448,336
PIXEL=139839
Y,X=divmod(PIXEL,W)
LAMP=240
P=ct.c_void_p
I=ct.c_int


def array(*items):
    return (I*len(items))(*items)


class Raster:
    """Draw opaque triangles with camera depth (0.25 mm steps) and a lamp tag."""
    def __init__(self):
        e=self.egl=ct.CDLL('libEGL.so.1')
        gl=self.gl=ct.CDLL('libGLESv2.so.2')
        for f in [e.eglGetPlatformDisplay,e.eglCreatePbufferSurface,e.eglCreateContext]:
            f.restype=P
        self.display=d=P(e.eglGetPlatformDisplay(0x31DD,None,None))
        if not e.eglInitialize(d,None,None):
            raise RuntimeError('EGL surfaceless unavailable')
        # Single-sample RGBA8, depth >=24, ES2 pbuffer.
        attrs=array(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3025,24,0x3038)
        configs=(P*128)()
        n=I()
        if not e.eglChooseConfig(d,attrs,configs,len(configs),ct.byref(n)):
            raise RuntimeError('EGL config error')
        for k in range(n.value):
            cfg=P(configs[k])
            samples=I()
            if e.eglGetConfigAttrib(d,cfg,0x3031,ct.byref(samples)) and not samples.value:
                break
        else:raise RuntimeError('No single-sample config')
        self.surface=s=P(e.eglCreatePbufferSurface(d,cfg,array(0x3057,W,0x3056,H,0x3038)))
        self.context=c=P(e.eglCreateContext(d,cfg,None,array(0x3098,2,0x3038)))
        if not (s and c and e.eglMakeCurrent(d,s,s,c)):
            raise RuntimeError('Cannot create ES2 pbuffer')
        gl.glGetString.restype=ct.c_char_p
        self.info=dict(renderer=gl.glGetString(0x1F01).decode(),version=gl.glGetString(0x1F02).decode())
        for key,name in [(0x0D50,'subpixelBits'),(0x0D56,'depthBits'),(0x80A9,'samples')]:
            v=I()
            gl.glGetIntegerv(key,ct.byref(v))
            self.info[name]=v.value
        program=gl.glCreateProgram()
        for kind,source in [
            (0x8B31,b"""attribute vec4 clip;
            attribute float label;
            varying highp float id,metres;
            void main(){gl_Position=clip; id=label; metres=clip.w;}"""),
            (0x8B30,b"""precision highp float;
            varying highp float id,metres;
            void main(){
                float z=floor(4000.0*metres+0.5);
                gl_FragColor=vec4(floor(z/256.0),mod(z,256.0),id,255.0)/255.0;
            }""")]:
            shader=gl.glCreateShader(kind)
            gl.glShaderSource(shader,1,ct.byref(ct.c_char_p(source)),None)
            gl.glCompileShader(shader)
            gl.glAttachShader(program,shader)
        gl.glBindAttribLocation(program,0,b'clip')
        gl.glBindAttribLocation(program,1,b'label')
        gl.glLinkProgram(program)
        ok=I()
        gl.glGetProgramiv(program,0x8B82,ct.byref(ok))
        if not ok.value:raise RuntimeError('GLES shader link failed')
        gl.glUseProgram(program)
        gl.glEnable(0x0B71) # depth
        gl.glDisable(0x0BD0) # dithering
        gl.glViewport(0,0,W,H)

    def close(self):
        e,d=self.egl,self.display
        e.eglMakeCurrent(d,None,None,None)
        e.eglDestroyContext(d,self.context)
        e.eglDestroySurface(d,self.surface)
        e.eglTerminate(d)

    def draw(self,vertices,culling=True):
        data=np.ascontiguousarray(vertices.reshape(-1,5),'f')
        gl=self.gl
        (gl.glEnable if culling else gl.glDisable)(0x0B44)
        gl.glClear(0x4100)
        for i,n in enumerate([4,1]):
            gl.glEnableVertexAttribArray(i)
            gl.glVertexAttribPointer(i,n,0x1406,0,20,P(data.ctypes.data+i*16))
        gl.glDrawArrays(4,0,len(data))
        image=np.empty((H,W,4),np.uint8)
        gl.glReadPixels(0,0,W,H,0x1908,0x1401,P(image.ctypes.data))
        err=gl.glGetError()
        if err:raise RuntimeError(('GLES draw error',hex(err)))
        rgb=image[::-1,:,:3]
        return rgb[:,:,2],(rgb[:,:,0].astype(int)*256+rgb[:,:,1])/4


def basis(eye,aim):
    from stock_lens import unit
    look=unit(aim-eye)
    right=unit(np.cross(look,[0.,0.,1.]))
    up=np.cross(right,look)
    return np.stack([right,up,look])


def project(tris,tags,eye,aim,focal):
    view=(tris.astype(float)-eye)@basis(eye,aim).T
    x,y,z=np.moveaxis(view,2,0)
    # Full-frame 36x27 mm gate, 0.1 m near, 16 m far.
    return np.stack([x*focal/18,y*focal/13.5,(16.1*z-3.2)/15.9,z,
                     np.broadcast_to(tags[:,None],z.shape)],axis=2)


def trace64(tris,tags,eye,ray):
    """Double precision intersection and signed barycentric margin of closest lamp edge."""
    a,b,c=tris.astype(float).transpose(1,0,2)
    ab,ac=b-a,c-a
    t=eye-a
    p=np.cross(ray.astype(float),ac)
    q=np.cross(t,ab)
    dot=lambda a,b:np.sum(a*b,axis=1)
    det=dot(ab,p)
    with np.errstate(invalid='ignore',divide='ignore'):
        u,v,d=dot(t,p)/det,dot(q,ray)/det,dot(ac,q)/det
        margin=np.minimum.reduce([u,v,1-u-v])
    inside=(margin>=0)&(d>0)&(det!=0)
    out={}
    for key,mask in [('both',inside),('front',inside&(det>0))]:
        if not mask.any():raise ValueError('Sky ray')
        i=np.argmin(np.where(mask,d,np.inf))
        out[key]=dict(metres=float(d[i]),tag=int(tags[i]),margin=float(margin[i]))
    near=(tags==LAMP)&(d>0)&(d<out['front']['metres']+.001)&(det!=0)
    if near.any():
        i=np.argmax(np.where(near,margin,-np.inf))
        out['lamp']=dict(metres=float(d[i]),margin=float(margin[i]),front=bool(det[i]>0))
    return out


def geometry(folder,stock,host,level,receipt):
    from fabric import frame
    from mesh_audit import packcheck
    from thorn_lens import digest
    model=json.loads((folder/'city.json').read_bytes())
    stream=np.memmap(folder/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    refs=[r for r in json.loads((stock/'survey/placements.json').read_bytes())
          if r['section']==host['id']]
    suffix='_lod_0.nif' if level else '.nif'
    atlas,nif,tags=[],[],[]
    loaded={}
    for i,(row,ref) in enumerate(zip(model['layout'],refs,strict=True)):
        key,x,y,z,a,_,sx,sy,sz=row
        if ref['mesh']!='ARGGid'+key or host['a'] or (sx,sy,sz)!=(1,1,1):
            raise ValueError('Check host frame')
        if key not in loaded:
            path=stock/'Data/meshes/Argonia/Gideon'/(ref['mesh']+suffix)
            loaded[key]=packcheck.decode(path)[0]
            receipt[path.name]=digest(path)
        origin=np.array([host[k] for k in 'xyz'])
        pos=np.array(ref['position'])/70.-origin
        for mat,start,count in model['pieces'][key][str(level)]:
            v=stream[start//32:start//32+count,:3].reshape(-1,3,3)
            t=loaded[key][mat]['xyz'].astype(float).reshape(-1,3,3)
            atlas.append(v@frame(a).astype('f').T+np.array([x,y,z],'f'))
            nif.append(t@frame(-ref['yaw']).T*(ref['scale']/70.)+pos)
            tags.append(np.full(len(v),LAMP if key=='PairLamp' else i+1))
    packed,decoded=np.concatenate(atlas),np.concatenate(nif)
    error=float(np.linalg.norm(packed-decoded,axis=2).max()*1000)
    if error>.05:raise ValueError(('Check transform',error))
    return packed,decoded,np.concatenate(tags),error


def examine(raster,tris,tags,eye,aim,focal,ray):
    clip=project(tris,tags,eye,aim,focal)
    front,fz=raster.draw(clip)
    both,bz=raster.draw(clip,False)
    bothHit=(front!=0)&(both!=0)
    lost=(front==0)&(both!=0)
    deeper=(fz-bz>1)&bothHit
    # Move the sampling point itself on the screen in quarter-pixel steps.
    samples=[]
    for dy in [-.25,0,.25]:
        line=[]
        for dx in [-.25,0,.25]:
            offset=clip.copy()
            offset[:,:,0]-=dx*2/W*offset[:,:,3]
            offset[:,:,1]+=dy*2/H*offset[:,:,3]
            line.append(int(raster.draw(offset)[0][Y,X]))
        samples.append(line)
    result=dict(triangles=len(tris),ray64=trace64(tris,tags,eye,ray),
                samples=samples,frontTag=int(front[Y,X]),bothTag=int(both[Y,X]),
                frontDepthMM=float(fz[Y,X]),bothDepthMM=float(bz[Y,X]),
                lampPixels=int((front==LAMP).sum()),lost=int(lost.sum()),
                deeper1mm=int(deeper.sum()),lampLost=int((lost&(both==LAMP)).sum()),
                lampDeeper1mm=int((deeper&(both==LAMP)).sum()))
    return result,front,fz


def drift(a,b,labels):
    """Record coordinates and depth changes separately from silhouette changes."""
    delta=np.abs(a-b)
    return [dict(x=int(x),y=int(y),tag=int(labels[y,x]),mm=float(delta[y,x]))
            for y,x in zip(*np.where(delta>1))]


def run(stock,out):
    import joint_study as joint
    import thorn_lens as lens
    import mesh_audit, stock_lens
    from thorn_lens import digest
    out.mkdir(exist_ok=True,parents=True)
    atlas=Path('atlas')
    target,*view=joint.VIEWS['returns'][7]
    if target!='TwoLanterns':raise ValueError('Camera changed')
    plan=Path('survey/plan.json')
    buildings={b['id']:b for b in json.loads(plan.read_bytes())['buildings']}
    eye,aim=[np.array(k,'f') for k in view[:2]]
    ray=lens.camera(eye,aim,view[2],W,H)[PIXEL]
    raster=Raster()
    result=dict(script=digest(Path(__file__)),camera=view,pixel=[X,Y],lampTag=LAMP,
                size=[W,H],raster=raster.info,layout=digest(stock/'survey/placements.json'),
                plan=digest(plan),atlas=digest(atlas/'city.json'),files={},cuts={},
                helpers={m.__name__:digest(Path(m.__file__)) for m in [joint,lens,stock_lens,mesh_audit,mesh_audit.packcheck]})
    if digest(stock/'atlas/city.json')!=result['atlas']:raise ValueError('Stale export')
    sheet=Image.new('RGB',(4*W,2*(H+24)),(20,29,32))
    draw=ImageDraw.Draw(sheet)
    try:
        with TemporaryDirectory() as temp:
            folder=Path(temp)
            joint.isolate(atlas,folder,target,buildings)
            for level,name in enumerate(['near','far']):
                y=level*(H+24)
                a,b,tags,error=geometry(folder,stock,buildings[target],level,result['files'])
                d=result['cuts'][name]=dict(maxVertexMM=error)
                d['tags']={str(i+1):r[0] for i,r in enumerate(json.loads(
                    (folder/'city.json').read_bytes())['layout']) if r[0]!='PairLamp'}
                d['tags'][str(LAMP)]='PairLamp'
                scene,meshes,groups,_=lens.scene_at(folder,level,eye,aim,view[2],8.)
                rays=lens.camera(eye,aim,view[2],W,H)
                hit=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
                d['floatTrace']=dict(metres=float(hit['tfar'][PIXEL]),
                                     material=groups[hit['geomID'][PIXEL]][0],
                                     back=bool(hit['Ng'][PIXEL]@ray>0))
                d['packed'],p,pz=examine(raster,a,tags,eye,aim,view[2],ray)
                d['decoded'],q,qz=examine(raster,b,tags,eye,aim,view[2],ray)
                d['changedLampPixels']=int(((p==LAMP)^(q==LAMP)).sum())
                d['changedTags']=int((p!=q).sum())
                d['depthOutliers']=drift(pz,qz,p)
                d['changedDepth1mm']=len(d['depthOutliers'])
                d['changedLampDepth1mm']=sum(x['tag']==LAMP for x in d['depthOutliers'])
                d['maxLampDriftMM']=float(np.max(np.abs(pz-qz)[p==LAMP]))
                for j,mode in enumerate(['colour','clay']):
                    pic,d[mode]=lens.render(folder,view,W,level,bool(j),Path('materials'),4,8.)
                    sheet.paste(pic,(j*W,y+24))
                    # Mark the exact raster magnification area outside its boundary.
                    ax=j*W+X
                    ay=y+24+Y
                    draw.rectangle((ax-29,ay-24,ax+28,ay+19),outline='white')
                for j,r in enumerate([p,q],2):
                    crop=r[Y-23:Y+19,X-28:X+28]
                    pic=np.where((crop==LAMP)[:,:,None],[239,174,62],
                                 np.where((crop>0)[:,:,None],[89,115,129],[15,20,24]))
                    tile=Image.fromarray(pic.astype('u1')).resize((W,H),Image.Resampling.NEAREST)
                    ImageDraw.Draw(tile).rectangle((224,184,231,191),outline='white')
                    sheet.paste(tile,(j*W,y+24))
                for j,title in enumerate(['Packed colour','Packed clay','Atlas raster / lamp in gold',
                                          'NIF raster / lamp in gold']):
                    draw.text((j*W+6,y+4),name+' / '+title,fill='white')
                print(name,{k:v for k,v in d.items() if k in ['changedTags','depthOutliers','maxLampDriftMM','changedLampPixels']},flush=True)
    finally:raster.close()
    image=out/'lamp.png'
    sheet.save(image)
    result['images']={image.name:digest(image)}
    (out/'lamp.json').write_text(json.dumps(result,indent=1,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exterior',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    run(args.exterior,args.out)
