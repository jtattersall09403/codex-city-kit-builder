import sys,json
from pathlib import Path as P
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/workspace/Gideon/src')
import finish
dst=P('/workspace/scratch/results163')
native=P('/workspace/scratch/scan153/native')
W,H=370,200
canvas=Image.new('RGB',(2*W+45,3*(H+38)+20),(20,27,29))
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
def unit(v):return v/np.maximum(1.e-7,np.linalg.norm(v,axis=-1,keepdims=True))
def field(path):
 with Image.open(path)as im:
  return np.array(im.convert('RGBA').crop((1077,941,1077+W,941+H)),dtype='f')/255
errors={}
for i,key in enumerate(('greycross','iron','oak')):
 d=P(key)/'Data/textures/Argonia/Gideon'
 k=finish.profiles[key].normal
 sides=[]
 for j in range(2):
  rgb=field((d/(key+'.dds')) if j else (native/(key+'.png')))[...,:3]**2.2
  normal=field((d/(key+'_n.dds')) if j else (native/(key+'_n.png')))
  n=normal[...,:3]*2-1
  n=unit(n if j else n*[k,-k,1])
  light=unit(np.array([.92,-.35,.29]))
  v=np.maximum(n@light,0)
  radiance=rgb*(.25+1.85*v[:,:,None])
  sides.append(radiance)
  y=i*(H+38)
  x=15+j*(W+15)
  draw.text((x,y+9),key+'   /   '+('SSE compression' if j else 'Native source'),font=font,fill=(225,218,192))
  canvas.paste(Image.fromarray(np.uint8(255*np.clip(radiance,0,1)**(1/2.2)+.5)),(x,y+37))
 errors[key]=float(np.mean((sides[0]-sides[1])**2)**.5)
canvas.save(dst/'Light.jpg',quality=92,subsampling=0)
print(errors)
