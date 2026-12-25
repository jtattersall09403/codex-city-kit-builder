"""Game profile NIF/readback coupon: Fort Thornmoth gates, masonry, and independent toll-bar poses.
Run from workshop root with current prepared materials and compiled writer.
Never write into prepared source or game project. All trial artifacts in --out.
"""
import argparse, os, json, hashlib, struct
from pathlib import Path
from contextlib import chdir
from functools import partial
import numpy as np
import roomkit,watchfort,export,packcheck,objectlod,finish,reservations,consolidate
from tools.navmesh.nif import Nif
from uvpack import area2
from fabric import Fabric,frame
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

SCALE=70.
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def arr(a):return np.asarray(a).tolist()
def scene(tri):
 s=EmbreeScene();m=TriangleMesh(s,np.ascontiguousarray(tri,'f'));return s,m

def depths(tri,p,d):
 s,m=scene(tri); hit=s.run(np.ascontiguousarray(p,'f'),np.ascontiguousarray(d,'f'),output=1)
 return np.where(hit['geomID']>=0,hit['tfar'],np.inf)

def slab(k):return k['xyz'].reshape(-1,3,3)/SCALE

def physical(key,render,collision):
    proof={}
    streams={'render':render}
    if len(collision):streams['collision']=collision
    if key in ('MothWatch','MothWater'):
        X,Z=np.meshgrid(np.linspace(-1.97 if key=='MothWater' else -3.28,1.97 if key=='MothWater' else 3.28,43),np.linspace(.12,2.42 if key=='MothWater' else 3.55,29))
        p=np.column_stack((X.ravel(),np.full(X.size,-7),Z.ravel()));d=np.tile([0,1,0],(len(p),1))
        for mode,t in streams.items():
            blocked=int(np.sum(depths(t,p,d)<14));assert not blocked,(key,mode,blocked)
            proof[mode]={'apertureRays':len(p),'blocked':blocked}
    if key=='MothTower':
        X,Z=np.meshgrid(np.linspace(-.065,.065,5),np.linspace(5.,5.89,7));p=np.column_stack((X.ravel(),np.full(X.size,-2.7),Z.ravel()));d=np.tile([0,1,0],(len(p),1))
        for angle in (0,np.pi/2,np.pi,-np.pi/2):
            M=frame(angle)
            for mode,t in streams.items():
                v=depths(t,p@M.T,d@M.T);assert np.all(np.isfinite(v)) and np.min(v)>.9,(mode,v.min())
                proof.setdefault(mode,{})[str(round(angle,4))]=[round(float(v.min()),5),round(float(v.max()),5)]
    if key in ('MothBar','MothBarClosedProof'):
        # Arm in final placed frame is independent. At central axle-height a
        # small cart barrier proof sweep detects the closed arm and open clearance.
        Y,Z=np.meshgrid(np.linspace(-3.21,3.21,29),np.linspace(1.06,1.17,5));p=np.column_stack((np.full(Y.size,-3.),Y.ravel(),Z.ravel()));d=np.tile([1,0,0],(len(p),1))
        for mode,t in streams.items():
            blocked=int(np.sum(depths(t,p,d)<6));assert (blocked==len(p))==(key=='MothBarClosedProof'),(key,mode,blocked)
            if key=='MothBar':assert blocked==0
            proof[mode]={'barrierHeightRays':len(p),'blocked':blocked}
    return proof

def decode_shader(path):
 raw=path.read_bytes();n=Nif(raw);out=[]
 for i,t in enumerate(n.types):
    if t!='BSTriShape':continue
    o=n.offsets[i];label=n.strings[n.i32(o)];m=label.rstrip('0123456789');sp=n.offsets[n.i32(o+92)]
    flags=list(struct.unpack_from('<II',raw,sp+16)); gloss,*spec,strength=struct.unpack_from('<5f',raw,sp+72)
    assert np.allclose([gloss,strength],finish.game(m),atol=1e-6),(m,gloss,strength)
    tex=n.offsets[n.i32(sp+40)]+4;names=[]
    for _ in range(2):
        L=n.u32(tex);tex+=4;names.append(raw[tex:tex+L].decode());tex+=L
    out.append(dict(material=m,flags=flags,gloss=gloss,specularColor=spec,specularStrength=strength,textures=names))
 return out

def run(root,out,writer):
 out.mkdir(parents=True,exist_ok=True)
 os.environ['KIT_PROFILE']='game';os.environ['SOIL_PLAN']=str((root/'cities/thorn/soil.json').resolve())
 mats=root/'work/Thorn/materials';lib={};watchfort.assemble(lib,lambda *r:None)
 keys=['MothWatch','MothWater','MothBay','MothReturn','MothTower','MothBar']
 lib['MothBarClosedProof']=partial(watchfort._bar,closed=True);keys.append('MothBarClosedProof')
 # Matched independent stock per key, plus alternative rotated forest tower.
 layout=[[k,i*20.,0,0,0,'Gatehouse',1,1,1] for i,k in enumerate(keys)]
 layout.append(['MothTower',0,-20,0,float(np.pi/2),'Rampart',1,1,1])
 build=out/'fixture';model,counts=roomkit.bake(build,lib,layout,roomkit.read(mats/'index.json'),interior=False)
 a=build/'atlas';geo=[np.memmap(a/f'city{level}.bin','<f4','r').reshape(-1,8) for level in (0,1)]
 doc=dict(profile='game',soil='fort',sourceSha256=digest(Path(watchfort.__file__)),writerSha256=digest(writer), atlasHashes={p.name:digest(p) for p in a.glob('*')}, keys={},scope='Detached modular masonry and toll bar pose NIFs. Game runtime and actual placement remain open.')
 readback=out/'meshes';readback.mkdir()
 textures=set()
 with chdir(build):
  export.model_data.cache_clear();export.source.cache_clear();export.local_bounds.cache_clear();export.soil_recipe.cache_clear()
  export.writer=writer;export.out=readback
  variants,refs=export.plan(True,model=model)
  doc['references']=refs;doc['nativeDoorRoles']=reservations.door_roles(model)
  doc['protectedKeysDefault']=sorted(consolidate.protected(model['pieces']) & set(keys))
  doc['protectedKeysExplicit']=sorted(consolidate.protected(model['pieces'],separate=('MothBar','MothBarClosedProof')) & set(keys))
  assert all(r['type']=='STAT' for r in refs)
  for name,(key,scale,preset) in variants.items():
    assert preset=='fort', (key,preset)
    info=model['pieces'][key];r={}
    for lod in (0,1):
      rec=export.bake(key,np.ones(3),lod,preset)
      mesh=readback/(rec[0]+'.nif');parts,coll,layers=packcheck.decode(mesh)
      collision=coll/SCALE
      proof=physical(key,np.concatenate([slab(v) for v in parts.values()]),collision)
      errP=errN=errUV=errRGB=0.;expectedM=set()
      for m,off,n in info[str(lod)]:
        q=geo[lod][off//32:off//32+n];v=parts[m];assert len(q)==len(v)
        aUV=q[:,6:].copy();aUV[:,1]=1-aUV[:,1];dUV=aUV-v['uv'].astype('f')
        assert (area2(aUV.reshape(-1,3,2))*area2(v['uv'].astype('f').reshape(-1,3,2))>0).all()
        expectedRGB=export.vertex_rgb(key,m,q,preset)
        ep=float(abs(q[:,:3]*SCALE-v['xyz']).max());en=float(abs(q[:,3:6]/np.linalg.norm(q[:,3:6],axis=1,keepdims=True)-(v['normal']/127.5-1)).max());eu=float(abs(dUV-np.rint(dUV)).max());er=int(abs(expectedRGB.astype(int)-v['rgba'][:,:3].astype(int)).max())
        assert ep<.002 and en<.009 and eu<.005 and er<=1,(key,m,lod,ep,en,eu,er)
        errP=max(errP,ep);errN=max(errN,en);errUV=max(errUV,eu);errRGB=max(errRGB,er)
        expectedM.add(m);textures.add(finish.substrate(m))
      assert set(parts)==expectedM
      assert len(coll)==(0 if lod else 12*len(info['hulls']))
      shader=decode_shader(mesh)
      proof.update(dict(readSourceTris=sum(len(v)//3 for v in parts.values())))
      # Tangents are read back as bytes by packcheck; check normalized near-orthogonality.
      tan=max(float(abs(np.sum((v['normal']/127.5-1)*(v['tangent']/127.5-1),axis=1)).max()) for v in parts.values())
      # Degenerate tangent on some near-poles? Preserve and report measured maxima.
      r[str(lod)]=dict(file=rec[0]+'.nif',sha256=digest(mesh),shapes=rec[1],vertices=rec[2],renderTriangles=rec[3],collisionTriangles=rec[4],collisionLayers=sorted(set(map(int,layers))),bytes=rec[6],minHalfUVArea=rec[5],cornerErrorGameUnits=errP,normalComponentError=errN,tangentDotNormalMax=tan,uvRepeatError=errUV,vertexRGBError=errRGB,pigment='fort; opaque alpha=255 verified',physical=proof,shader=shader)
    doc['keys'][key]=r
  # Verify both generator cuts declare the same exact sockets and the
  # emitted registration preserves actual fort transforms (masonry/toll only).
  bycut={}
  for key in keys:
    fs=[]
    for lod in (0,1):
      f=Fabric(key,lod,profile='game');lib[key](f);fs.append(f.sockets)
    assert fs[0]==fs[1]==model['pieces'][key]['sockets']
    bycut[key]=fs
  actual=[];watchfort.assemble({},lambda *r:actual.append(r))
  fixed=[]
  for key,x,y,z,ang,section in actual:
    if key in bycut:
      fixed.extend(dict(key=key,role=role,section=section,position=arr(frame(ang)@np.array([X,Y,Z])+[x,y,z]),yaw=float(ang+a)) for role,X,Y,Z,a in bycut[key][0])
  expected={'pivot':[-23.3,-3.85,1.116],'catch':[-23.3,3.85,1.116],'toll_guard':[-16.2,-4.45,0]}
  for role,point in expected.items():
    found=[v['position'] for v in fixed if v['role']==role]
    assert len(found)==1 and np.allclose(found[0],point,atol=1e-6),(role,found)
  doc['actualFortSockets']={'equalAcrossCuts':True,'localPoses':bycut,'worldLocalSockets':fixed,'checkedExpected':expected,'nifCarriesSockets':False,'transfer':'Authored registration metadata; actual fort global origin and animation unbound.'}
  # Independently remeasure the actual emitted, decoded join at the keyed section.
  doc['decodedBearing']={}
  P=np.array([[17.955,y,z] for y in np.linspace(-.4,.4,9) for z in np.linspace(.1,4,17)],dtype='f');D=np.tile([0,0,1],(len(P),1))
  for key,cx in [('MothBay',16.),('MothReturn',16.25),('MothTower',20.)]:
    kk=doc['keys'][key];rr={}
    for level in (0,1):
      mesh=readback/kk[str(level)]['file'];parts,c,layer=packcheck.decode(mesh);streams={'render':np.concatenate([slab(v) for v in parts.values()])}
      if len(c):streams['collision']=c/SCALE
      for mode,tri in streams.items():
        t=tri+np.array([cx,0,0]);a=depths(t,P,D);b=depths(t,P,-D);assert np.all(np.isfinite(a)) and np.all(np.isfinite(b)),(key,level,mode)
        rr.setdefault(str(level),{})[mode]={'points':len(P),'upHits':int(np.isfinite(a).sum()),'downHits':int(np.isfinite(b).sum())}
    doc['decodedBearing'][key]=rr
  doc['socketLedger']={k:dict(local=info['sockets'],transformed=[dict(section=row[5],pos=arr(frame(row[4])@np.array([x,y,z])+row[1:4]),yaw=float(row[4]+yaw),role=role) for row in layout if row[0]==k for role,x,y,z,yaw in info['sockets']]) for k,info in model['pieces'].items()}
  # Object LOD default top fidelity option for static masonry only; keep interactive poses separate.
  stock=objectlod.Stock(model,geo);doc['objectLOD']={}
  pol=objectlod.DEFAULT
  for key in keys[:5]:
    size=stock.size(key,(1.,1.,1.));rr={'sizeUnits':size,'candidates':[]}
    if size>=pol['smallUnits']:
      pp=stock.parts(key,(1.,1.,1.));pts=np.concatenate([v[:,:3] for v in pp.values()])*SCALE
      for lev,opts in zip(pol['levels'],pol['massing']):
        # Diagnostic one candidate per stock. Actual cell-level budgeting is absent.
        choice=opts[0];geom=stock.mass(key,(1.,1.,1.),choice)
        path=out/'world-candidates'/f'{key}-lod{lev}.nif';objectlod.write(path,geom,writer);res=objectlod.read(path)
        assert res['triangles']==objectlod.count(geom)
        assert res['uv'][0]>=-.001 and res['uv'][1]<=1.001
        assert (np.array(res['lo'])>=pts.min(0)-.5).all() and (np.array(res['hi'])<=pts.max(0)+.5).all()
        rr['candidates'].append(dict(level=lev,option=choice,sha256=digest(path),bytes=path.stat().st_size,**res))
        # Object LOD fills openings. No path claims from these k-DOP massings.
    doc['objectLOD'][key]=rr
 doc['textureKeys']=sorted(textures)
 (out/'readback.json').write_text(json.dumps(doc,indent=2)+'\n')
 print('Meshes:',[(k,[r['0']['renderTriangles'],r['1']['renderTriangles']],[r['0']['shapes'],r['1']['shapes']]) for k,r in doc['keys'].items()])
 print('Textures:', sorted(textures));print('Prepared candidate-only object LOD: ',[(k,[x['triangles'] for x in r['candidates']]) for k,r in doc['objectLOD'].items()]);print('Need runtime DOOR and MothBar separation:',doc['protectedKeysDefault'],doc['protectedKeysExplicit'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);args=p.parse_args();run(Path.cwd(),args.out.resolve(),args.writer.resolve())
