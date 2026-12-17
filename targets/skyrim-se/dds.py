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
  b=io.BytesIO();image.save(b,'DDS',pixel_format='DXT5' if normal else 'DXT1')
  if header is None:header=bytearray(b.getvalue()[:128])
  encoded=b.getvalue()[128:]
  levels.append(refine(image,encoded) if normal else encoded)
  if size==1:break
  field=reduce2(field)
  if normal:mask=reduce2(mask)
  size//=2
 for off,value in [(8,0xa1007),(20,len(levels[0])),(28,len(levels)),(108,0x401008)]:
  struct.pack_into('<I',header,off,value)
 path=out/(name+'.dds')
 path.write_bytes(header+b''.join(levels))
 assert Image.open(path).size==im.size and len(levels)==im.width.bit_length()
 for i,x in enumerate(levels):assert len(x)==max(1,(im.width>>i)//4)**2*(16 if normal else 8)
 print(name,path.stat().st_size,flush=True)
if __name__=='__main__':
 for key in json.load(open('materials/index.json')):
  if key!='silt':
   for normal in [False,True]:emit(key,normal)
