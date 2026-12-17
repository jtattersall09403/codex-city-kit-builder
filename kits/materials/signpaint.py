"""Paint on split oak. Atlas columns are designs, rows are faces.
Dimensions in metres. The drawing supplied by the patron is in centimetres.
"""
import numpy as np
from math import pi
HALF=.43
MATERIAL='signpaint'
COLOUR={'ochre':(177,123,58),'ivory':(215,196,162),'glaze':(44,64,90),'madder':(120,41,30)}
# The long grain runs upward. Edges belong to boards, never to pigments.
BOUNDS=(-.328,-.219,-.097,.047,.188,.328)

def facing(f,column):
 if column not in (0,1):raise ValueError(column)
 with f.at(0,-.692,-.604,pi/2):
  for row in range(2):
   with f.at(a=row*pi):
    for i,(l,r) in enumerate(zip(BOUNDS,BOUNDS[1:])):
     # Slightly different widths, crown and drift from the plane at each seam.
     # Size each painted chamfer in metres. The board width can vary
     # without pinching the registered mark across a steep shoulder.
     q=np.array([0.,.5,1.]) if f.lod else np.array([
        0.,.00415/(r-l),.249,.491,.743,1-.0038/(r-l),1.])
     z=np.linspace(-.405,.366,3 if f.lod else 26)
     x=l+(r-l)*q
     if not f.lod:x[0]+=.00038;x[-1]-=.00038
     xy=np.stack(np.meshgrid(x,z),axis=-1)
     s=xy[:,:,1]
     if not f.lod:xy[:,:,0]+=.00097*np.sin(17*s+.9*xy[:,:,0])+.00031*np.cos(93*s+.48)
     depth=.074+.00125*np.sin(3.5*q+.8*i)+.00039*np.sin(s*38+2.7*q+i)
     if not f.lod:depth+=np.array([-.003,-.00088,0,0,0,-.00069,-.00254])
     xyz=np.stack((xy[:,:,0],-depth,s),axis=2)
     uv=(xy/(2*HALF)+.5+[column,1-row])*.5
     for j in range(len(z)-1):
      for k in range(len(q)-1):
       ii=([j,j,j+1,j+1],[k,k+1,k+1,k])
       f.face(MATERIAL,xyz[ii],uv=uv[ii])
     if not f.lod:
      for border in (xyz[:,0],xyz[::-1,-1],xyz[0,::-1],xyz[-1]):
       for a,b in zip(border,border[1:]):
        # Bed the exposed edges in the retained backing. Sample the
        # matching strip of end paint, displaced inward in the atlas.
        face=np.array([a,b,[b[0],-.056,b[2]],[a[0],-.056,a[2]]])
        t=face[:,[0,2]]
        e=t[1]-t[0]
        # Roll just the return out by its true depth. Preserve the registered
        # front edge, both motif columns, and the inset around each atlas tile.
        depth=np.abs(face[2:,1]-face[1::-1,1])
        t[2:]+=depth[:,None]*np.array([-e[1],e[0]])/np.linalg.norm(e)
        if np.any(abs(t[2:])>=HALF):raise ValueError("Return exceeds its paint cell")
        f.face(MATERIAL,face,uv=(t/(2*HALF)+.5+[column,1-row])*.5)

def mask(region,n):
 import shapely as sh
 from PIL import Image,ImageDraw
 m=Image.new('L',(n,n))
 pen=ImageDraw.Draw(m)
 def trace(loop,c):
  pen.polygon([(float(x),float(y)) for x,y in (np.array(loop.coords)*[1,-1]/(200*HALF)+.5)*n],c)
 for pg in sh.get_parts(region):
  trace(pg.exterior,255)
  for hole in pg.interiors:trace(hole,0)
 return np.asarray(m,dtype='f')/255

def fields(drawings,n=2048):
 from heartwood import Field,side,soft
 from scipy.ndimage import gaussian_filter,map_coordinates
 if n not in (2048,4096) or len(drawings)!=2:raise ValueError('Supply two marks and native 2K or 4K stock')
 p=Field('oak',n)
 oak,height,rub=side(p)
 # Mineral ground sinks into torn springwood. Combine open checks with damp
 # breakup, exposed shoulders, brush drag and a sparse set of detached flakes.
 y,x=np.indices((n,n),dtype='f')
 v=y/(n/2)%1;u=x/(n/2)%1
 seam=np.min([abs((u-.5)*(2*HALF)-d) for d in BOUNDS],axis=0)
 value=oak[:,:,1]/68
 open_grain=soft((.79-value)*2.6)
 local=p.noise(37,23)*.36+p.noise(159,104)*.29+p.noise(440,239)*.27
 checks=p.noise(510,59)
 fleck=p.noise(974,653)
 ridge=height-gaussian_filter(height,3,mode='wrap')
 erosion=.48*open_grain+.51*local+.22*checks+.151*fleck-.34*ridge+.39*np.exp(-seam/.004)
 colour=oak*.82+np.array([0,4,6],dtype='f')
 wear=1+.26*(value-1)+.077*local+.044*checks+.042*fleck+.118*ridge
 pitch=4000*HALF/n
 shift_y=(.52*p.noise(120,94)+.29*fleck+.59*p.noise(49,33))/pitch
 shift_x=(.41*p.noise(93,84)+.20*checks+.16*fleck+.69*p.noise(57,43))/pitch
 for col,(trim,ground,marks) in enumerate(drawings):
  for layer,(name,shape) in enumerate([('ochre',trim),('ivory',ground),*marks]):
   coverage=np.zeros_like(height)
   stamp=mask(shape,n//2)
   for j in range(2):coverage[j*n//2:(j+1)*n//2,col*n//2:(col+1)*n//2]=stamp
   paint=map_coordinates(coverage,[y+shift_y,x+shift_x],order=1,mode='wrap')
   fade=soft((.89-.039*layer-erosion)*4.15)
   amount=paint*fade
   colour+=(np.asarray(COLOUR[name],dtype='f')*wear[:,:,None]-colour)*amount[:,:,None]
   height+=amount*(.164 if not layer else .071)
   rub+=(80+26*local-rub)*amount
 shade=1-.54*np.exp(-seam/.00168)
 colour*=shade[:,:,None]
 height=gaussian_filter(height,.46,mode='wrap')
 dx,dy=[(np.roll(height,1,axis=i)-np.roll(height,-1,axis=i))/(2*pitch) for i in (1,0)]
 normal=np.stack([dx,-dy,np.ones_like(dx)],2)
 normal/=np.linalg.norm(normal,axis=2,keepdims=True)
 return colour,127.5+127.49*normal,rub,np.std(height)

def bake():
 from pathlib import Path
 from PIL import Image
 import heraldry,json
 colour,normal,rub,deviation=fields([heraldry.factor_design(),heraldry.inn_design()])
 for suffix,values in [('',colour),('_n',normal),('_s',rub)]:
  im=Image.fromarray(np.rint(values.clip(0,255)).astype('uint8'))
  im.save('materials/'+MATERIAL+suffix+'.png',compress_level=3)
  if suffix!='_s':im.save('atlas/'+MATERIAL+suffix+'.webp',**(dict(lossless=True,method=1) if suffix else dict(quality=97,method=2)))
 p=Path('materials/index.json')
 meta=json.loads(p.read_text())
 meta[MATERIAL]=[4*HALF,35,round(float(deviation),3)]
 p.write_text(json.dumps(meta,indent=1))
if __name__=='__main__':bake()
