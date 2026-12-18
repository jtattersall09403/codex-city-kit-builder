"""Plot real chamber connectivity at north up and the two stair levels."""
from PIL import Image,ImageDraw,ImageFont
import json
from gaol import plan,validate,directions,P,drop
rooms=validate(plan)
im=Image.new('RGB',(2280,1600),'#121e24')
d=ImageDraw.Draw(im)
def label(x,y,t,c='#e1dfce',size=15,face='Sans',a='mm'):
 d.text((x*2,y*2),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+face+'.ttf',size*2),anchor=a,fill=c)
def rect(x,y,w,h,col):
 d.rounded_rectangle((2*x-w,2*y-h,2*x+w,2*y+h),7,col)
def pos(i,j):return 366+202*i,534-155*j
amber='#e5ad61';blue='#75bcca'
label(59,48,'GIOVESSE   /   FORMER IMPERIAL GAOL',amber,15,'Sans-Bold','lm')
label(57,92,'Two routes beneath the hatch',size=34,face='Serif',a='lm')
label(1082,67,'N  ↑',size=22,a='rm')
label(1082,97,'28 × 16.8 m   ·   5.6 m bays',size=14,a='rm')
for k,r in rooms.items():
 x,y=pos(*k)
 for v in r['exits']:
  a,b=directions[v]
  if a+b<0:continue
  nx,ny=pos(k[0]+a,k[1]+b)
  c='#7b8282' if min(len(r['exits']),len(rooms[k[0]+a,k[1]+b]['exits']))<2 else blue if k[1]==2 or b and k[0]==0 else amber
  d.line((2*x,2*y,2*nx,2*ny),c,12)
for k,r in rooms.items():
 x,y=pos(*k);end=len(r['exits'])==1
 c=amber if k==(0,0) else '#324f56' if k[1]==2 or k==(0,1) else '#534538'
 rect(x,y,179,101,'#6b4426' if r['kind']=='state' else '#27343a' if end else c)
 ink='#152931' if k==(0,0) else '#f3ede2'
 label(x,y-10,r['name'],ink,17,'Sans-Bold')
 label(x,y+17,dict(shaft='Entry and return',flight='16 steps',bridge='Crossing over tank',guard='Vacant',hall='Barred window',gallery='Cell threshold',release='Drain outlet',state='Rusted door and chest').get(r['kind'],'Optional spur'),ink,13)
label(65,389,'NORTH FLIGHT',blue,14,'Sans-Bold','lm')
label(65,415,'Cistern circuit',a='lm')
label(65,467,'EAST FLIGHT',amber,14,'Sans-Bold','lm')
label(65,493,'Direct to cells',a='lm')
rect(570,625,1016,1,'#41535a')
for i,(a,b) in enumerate([('Court hatch','17.959 m'),('Ladder landing','14.159 m'),('Prison floor','11.279 m'),('Tank water','10.576 m')]):
 x=66+i*266
 label(x,663,a,blue,15,'Sans-Bold','lm');label(x,697,b,size=25,face='Serif',a='lm')
label(65,756,'Elevations above estuary water    /    3.80 m ladder + 2.88 m stair descent    /    Tavia’s cell lies east of the inspection hall.',size=15,a='lm')
im.resize((1140,800),Image.Resampling.LANCZOS).save('Review/Giovesse-plan.png')
