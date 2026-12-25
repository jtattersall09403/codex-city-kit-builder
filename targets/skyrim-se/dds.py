"""BC1 sRGB colour and BC3 linear tangent normal + Skyrim specular amplitude."""
import numpy as np,struct,json,io
from pathlib import Path
from PIL import Image
import finish
from functools import lru_cache
import ctypes
@lru_cache(None)
def compressor():
 # A private temporary build, like the vertex sampler. No game runtime dependency.
 import subprocess,tempfile,sys
 if sys.byteorder!='little':raise RuntimeError("BC3 refinement requires a little-endian build host")
 src=Path(__file__).with_name('normalblocks.cpp')
 with tempfile.TemporaryDirectory() as td:
  lib=Path(td)/'normalblocks.so'
  subprocess.run(['g++','-shared','-fPIC','-std=c++17','-O3',str(src),'-o',str(lib)],check=True)
  fn=ctypes.CDLL(str(lib)).refine
  fn.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
  fn.restype=None
  return fn
def refine(image,encoded):
 size=image.width
 if size<4:return encoded
 pixels=np.ascontiguousarray(image,dtype='uint8')
 blocks=bytearray(encoded)
 assert size%4==0 and pixels.shape==(size,size,4) and len(blocks)==size*size
 compressor()(size,pixels.ctypes.data,ctypes.addressof(ctypes.c_char.from_buffer(blocks)))
 return blocks

out=Path('Data/textures/Argonia/Gideon');out.mkdir(parents=True,exist_ok=True)
s=np.arange(256,dtype='f')/255
linear=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def reduce2(a):
 y,x=a.shape[:2]
 return a.reshape(y//2,2,x//2,2,*a.shape[2:]).mean(axis=(1,3))
def rgba(a):
 return Image.fromarray(np.rint(a.clip(0,255)).astype('uint8')).convert('RGBA')
def opaque_fit(image,encoded):
 # Reuse the RGB565 endpoint and index search on opaque BC1 colour.
 # Process bounded tiles, leaving alpha-tested surfaces and partial tails alone.
 width=image.width
 if width<4:return encoded
 edge=min(width,256)
 packed=np.frombuffer(bytearray(encoded),'u1').reshape(width//4,width//4,8)
 def score(payload):
  actual=np.asarray(Image.frombytes('RGBA',tile.size,payload,'bcn',(1,'DXT1')))[:,:,:3]
  shape=(edge//4,4,edge//4,4,3)
  diff=np.abs(actual.astype('i2')-target).reshape(shape)
  linear_delta=(linear[actual]-linear[target]).reshape(shape)
  return ((diff.astype('i4')**2).sum(axis=(1,3,4)),
          (linear_delta**2).sum(axis=(1,3,4)),diff.max(axis=(1,3,4)))
 for y in range(0,width,edge):
  for x in range(0,width,edge):
   tile=image.crop((x,y,x+edge,y+edge))
   target=np.asarray(tile)[:,:,:3]
   region=packed[y//4:(y+edge)//4,x//4:(x+edge)//4]
   rgba=np.zeros((*region.shape[:2],16),'u1')
   rgba[:,:,8:]=region
   candidate=np.frombuffer(refine(tile,rgba.tobytes()),'u1').reshape(rgba.shape)[:,:,8:]
   a,b=region.view('<u2'),candidate.view('<u2')
   select=(a[:,:,0]>a[:,:,1])&(b[:,:,0]>b[:,:,1])
   before,energy,peak=score(region.tobytes())
   after,adjusted,worst=score(candidate.tobytes())
   select&=(after<before)&(adjusted<=energy)&(worst<=peak)
   region[select]=candidate[select]
 return packed.tobytes()

def clip_indices(image,encoded):
 # Keep GREATER 127 classifications under integer and nearest BC3 decoders.
 # Work only on cutout alpha. The following eight RGB bytes stay unchanged.
 w=image.width
 pixels=np.asarray(image.getchannel('A'))
 if w<4:
  pixels=np.pad(pixels,(0,4-w),mode='edge')
  w=4
 src=pixels.reshape(w//4,4,w//4,4).transpose(0,2,1,3).reshape(-1,16)
 data=bytearray(encoded)
 alpha=np.frombuffer(data,'<u8').reshape(-1,2)[:,0]
 shifts=16+3*np.arange(16,dtype='uint64')
 def palette(blocks):
  a=(blocks&255).astype('i2')[:,None]
  b=((blocks>>8)&255).astype('i2')[:,None]
  n=np.where(a>b,7,5).astype('i2')
  j=np.arange(1,7,dtype='i2')
  nums=np.concatenate((n*a,n*b,(n-j)*a+j*b),axis=1)
  nums[n[:,0]==5,6:]=[0,1275]
  lo=nums//n
  hi=(nums+n//2)//n
  return lo,hi
 for start in range(0,len(alpha),8192):
  row=alpha[start:start+8192]
  ref=src[start:start+8192]
  lo,hi=palette(row)
  index=(row[:,None]>>shifts)&7
  a=np.arange(len(row))[:,None]
  wrong=np.where(ref>=128,lo[a,index]<128,hi[a,index]>=128)
  ids=np.flatnonzero(wrong.any(axis=1))
  if not len(ids):continue
  wanted=ref[ids].astype('i2')
  codes=row[ids]&65535
  # If refinement lost one side of the threshold, recover the authored range.
  missing=((wanted.max(1)>=128)&(lo[ids].max(1)<128))|((wanted.min(1)<128)&(hi[ids].min(1)>=128))
  values=wanted[missing].astype('uint64')
  codes[missing]=values.max(1)+(values.min(1)<<8)
  lo,hi=palette(codes)
  x=wanted[:,:,None]
  allowed=np.where(x>=128,lo[:,None,:]>=128,hi[:,None,:]<128)
  err=np.maximum(np.abs(x-lo[:,None,:]),np.abs(x-hi[:,None,:]))
  best=np.where(allowed,err,256).argmin(2).astype('uint64')
  chosen=np.where(wrong[ids]|missing[:,None],best,index[ids])
  row[ids]=codes|np.bitwise_or.reduce(chosen<<shifts,axis=1)
 return data

def filtered_coverage(a,want):
 # Small alpha-tested sprites can lose projected area between texel
 # centres. Measure bilinear coverage inside this atlas quarter only.
 # Raise the surviving texels towards opaque without changing which
 # texels pass the point test. Never brighten the discarded background.
 n=len(a)
 if not 4<=n<=16:return
 grid=(np.arange(12*n)+.5)/12+.5
 i=grid.astype(int)
 t=(grid-i).astype('f')
 def sample(v):
  p=np.pad(v,1)
  rows=p[:,i]*(1-t)+p[:,i+1]*t
  return rows[i]*(1-t[:,None])+rows[i+1]*t[:,None]
 area=sample(a)
 if (area>127).mean()>=want-.01:return
 rise=np.where(a>=127.5,255-a,0.)
 needed=(127.5-area)/np.maximum(sample(rise),.00001)
 target=min(needed.size-1,round(want*needed.size))
 # Stop short of full compensation. Coarser trilinear neighbours also
 # contribute and the 4x4 quarters share their outer filter samples.
 gain=np.partition(needed.ravel(),target)[target].clip(0.,.85)
 a+=rise*(.70*gain)

def stalk_paths(mask,tiles=(0,1,3)):
 # At 128 texels per sprig the authored veins are still traceable.
 # Follow the high-opacity routes from each major blade to the root.
 # The lance pair in tile 2 has no branching and two separate origins.
 from scipy.ndimage import label,maximum_position,distance_transform_edt
 from scipy.sparse import csr_matrix
 from scipy.sparse.csgraph import dijkstra
 n=len(mask)//2
 nodes=np.arange(n*n).reshape(n,n)
 src,dst=np.hstack([(a.ravel(),b.ravel()) for a,b in (
  (nodes[:-1],nodes[1:]),(nodes[:,:-1],nodes[:,1:]),
  (nodes[:-1,:-1],nodes[1:,1:]),(nodes[1:,:-1],nodes[:-1,1:]))])
 step=np.where(np.isin(dst-src,[1,n]),1.,2**.5)
 paths={}
 for tile in tiles:
  y,x=divmod(tile,2)
  a=mask[n*y:n*y+n,n*x:n*x+n]
  tag,_=label(a>201)
  ids=np.flatnonzero(np.bincount(tag.ravel())[1:]>n//4)+1
  if not len(ids):continue
  points=maximum_position(distance_transform_edt(tag>0),tag,ids)
  weight=1+5*(1-a.ravel()/255)**2
  weight[a.ravel()<1]=np.inf
  edges=csr_matrix((step*(weight[dst]+weight[src]),(src,dst)),shape=(a.size,a.size))
  origin=nodes[int(.98*n),n//2]
  cost,parent=dijkstra(edges,directed=False,indices=origin,return_predecessors=True)
  route=set()
  for node in nodes[tuple(np.asarray(points).reshape(-1,2).T)]:
   if not np.isfinite(cost[node]):continue
   while node>=0 and node not in route:
    route.add(node)
    node=parent[node]
  if not route:continue
  xy=(np.array(np.unravel_index(sorted(route),a.shape))+.5)/n
  paths[tile]=np.column_stack((xy,[.98,.5]))
 return paths

def retain_stalks(a,path,want):
 # Project the path into each mip. Distribute its alpha shortfall
 # over the four bilinear neighbours in proportion to their weights.
 n=len(a)
 uv=(path*n-.5).clip(0,n-1.001)
 y,x=uv.astype(int)
 j=np.array([y,y,y+1,y+1]);i=np.array([x,x+1,x,x+1])
 dy,dx=uv-[y,x]
 w=np.array([(1-dx)*(1-dy),dx*(1-dy),(1-dx)*dy,dx*dy])
 level=180 if n==8 else 170
 for _ in range(2):
  need=np.maximum(0.,level-(w*a[j,i]).sum(0))/np.square(w).sum(0)
  np.maximum.at(a,(j,i),np.minimum(255,a[j,i]+need*w))
 # Keep the root opaque with a fully transparent adjacent quarter.
 # Then recover projected area by scaling all other texels together.
 protected=np.zeros_like(a)
 root=(-1,slice(n//2-1,n//2+1))
 protected[root]=np.maximum(a[root],144/min(.5+.02*n,1.))
 a[root]=protected[root]
 t=(np.arange(8*n)+.5)/8+.5
 p=t.astype(int)
 r=(t-p).astype('f')
 def interp(v):
  q=np.pad(v,1)
  h=q[:,p]*(1-r)+q[:,p+1]*r
  return h[p]*(1-r[:,None])+h[p+1]*r[:,None]
 base=interp(protected)
 delta=interp(a-protected)
 loss=(base+delta-127.5)/np.maximum(delta,.01)
 rank=-round(want*loss.size)
 gain=np.partition(loss.ravel(),rank)[rank]
 a[:]=np.maximum(protected,a*(1-np.clip(gain,0,.6)))

def cutout_mip(mask,coverage,paths=None):
 # Keep the proportion passing GREATER 127 in each sprig independently.
 # Always filter from physical coverage, never from a prior adjusted mask.
 if mask.shape[0]<4:return mask
 side=mask.shape[0]//2
 result=mask.copy()
 for tile,want in enumerate(coverage):
  j,i=divmod(tile,2)
  a=result[j*side:(j+1)*side,i*side:(i+1)*side]
  target=round(want*a.size)
  if not 0<target<a.size:continue
  lo,hi=np.partition(a.ravel(),[a.size-target-1,a.size-target])[a.size-target-1:a.size-target+1]
  pivot=float(np.clip((lo+hi)*.5,12,235))
  a[:]=np.clip((a-pivot)*1.35+127.5,0,255)
  # Avoid raising a whole background block in the smallest mips.
  a[a<1]=0
  filtered_coverage(a,want)
  if 8<=side<=64 and paths and tile in paths:retain_stalks(a,paths[tile],want)
 return result

def emit(key,normal,spec=None):
 name=key+('_n' if normal else '')
 im=Image.open('materials/'+name+'.png').convert('RGB')
 size=im.width
 assert size==im.height and size in (2048,4096)
 p=finish.profiles[key]
 if normal:
  # Sources and Blender use +V up. SSE models have flipped V, so negate green once.
  field=np.asarray(im,dtype='f')/127.5-1
  field[:,:,:2]*=[p.normal,-p.normal]
  field/=np.maximum(.0001,np.linalg.norm(field,axis=2,keepdims=True))
  mask=np.asarray(finish.game_mask(key),dtype='f')
  assert mask.shape==im.size
 else:field=linear[np.asarray(im)]
 cutout=not normal and key in finish.CUTOUTS
 if cutout:
  paths=None
  alpha=np.asarray(Image.open('materials/'+key+'_a.png').convert('L'),dtype='f')
  if alpha.shape!=(size,size):raise ValueError('Mismatched cutout dimensions')
  coverage=(alpha.reshape(2,size//2,2,size//2)>=128).mean(axis=(1,3)).ravel()
 header=None;levels=[]
 while True:
  if normal:
   # Mips average the original unit vectors, preserving lost slope variance.
   # Reduce highlights where subpixel normals are no longer coherent.
   length=np.linalg.norm(field,axis=2).clip(.0001,1)
   image=rgba((field/length[:,:,None]+1)*127.5)
   filtered=mask*length/(length+(1-length)*p.gloss)
   image.putalpha(Image.fromarray(np.rint(filtered).astype('uint8')))
  elif size==im.width:image=im.convert('RGBA')
  else:
   image=rgba(255*np.where(field<=.0031308,field*12.92,1.055*field**(1/2.4)-.055))
  if cutout:
   if size==256:paths=stalk_paths(alpha) if key=='leafcards' else stalk_paths(alpha,tiles=(0,1,2,3))
   adjusted=alpha if size==im.width else cutout_mip(alpha,coverage,paths)
   image.putalpha(Image.fromarray(np.rint(adjusted).astype('uint8')))
  b=io.BytesIO();image.save(b,'DDS',pixel_format='DXT5' if normal or cutout else 'DXT1')
  if header is None:header=bytearray(b.getvalue()[:128])
  encoded=b.getvalue()[128:]
  block=refine(image,encoded) if normal or cutout else opaque_fit(image,encoded)
  levels.append(clip_indices(image,block) if cutout else block)
  if size==1:break
  field=reduce2(field)
  if normal:mask=reduce2(mask)
  if cutout:alpha=reduce2(alpha)
  size//=2
 for off,value in [(8,0xa1007),(20,len(levels[0])),(28,len(levels)),(108,0x401008)]:
  struct.pack_into('<I',header,off,value)
 path=out/(name+'.dds')
 path.write_bytes(header+b''.join(levels))
 assert Image.open(path).size==im.size and len(levels)==im.width.bit_length()
 for i,x in enumerate(levels):assert len(x)==max(1,(im.width>>i)//4)**2*(16 if normal or cutout else 8)
 print(name,path.stat().st_size,flush=True)
if __name__=='__main__':
 import leaf_transfer,surface_bake
 keys=set(json.loads(Path('materials/index.json').read_bytes()))
 keys.update(leaf_transfer.installed_keys())
 surface_bake.ensure(keys)
