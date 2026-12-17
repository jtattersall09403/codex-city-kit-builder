"""Build BC1 diffuse and BC3 tangent normal + specular DDS chains."""
import numpy as np,struct,json,io
from pathlib import Path
from PIL import Image
out=Path('Data/textures/Argonia/Gideon');out.mkdir(parents=True,exist_ok=True)
def emit(key,normal,spec):
 name=key+('_n' if normal else '')
 im=Image.open('materials/'+name+'.png').convert('RGB')
 header=None;levels=[]
 while True:
  image=im.convert('RGBA')
  if normal:
   v=np.asarray(im,dtype='f')/127.5-1
   v/=np.maximum(.0001,np.linalg.norm(v,axis=-1,keepdims=True));v[:,:,1]*=-1
   image=Image.fromarray(np.clip((v+1)*127.5,0,255).astype('uint8')).convert('RGBA')
   mask=Path('materials/'+key+'_s.png')
   image.putalpha(Image.open(mask).resize(image.size,Image.Resampling.LANCZOS) if mask.exists() else spec)
  b=io.BytesIO();image.save(b,'DDS',pixel_format='DXT5' if normal else 'DXT1')
  if header is None:header=bytearray(b.getvalue()[:128])
  levels.append(b.getvalue()[128:])
  size=max(1,im.width//2)
  if im.width==1:break
  im=im.resize((size,size),Image.Resampling.LANCZOS)
 for off,value in [(8,0xa1007),(20,len(levels[0])),(28,len(levels)),(108,0x401008)]:
  struct.pack_into('<I',header,off,value)
 p=out/(name+'.dds')
 p.write_bytes(header+b''.join(levels))
 assert Image.open(p).size==(2048,2048)
 assert len(levels)==12
 for i,x in enumerate(levels):assert len(x)==max(1,(2048>>i)//4)**2*(16 if normal else 8)
 print(name,p.stat().st_size,flush=True)
for key,(period,spec,rms) in json.load(open('materials/index.json')).items():
 if key=='silt':continue
 for normal in [False,True]:emit(key,normal,spec)
