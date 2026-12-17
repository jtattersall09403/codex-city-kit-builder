"""Draw directly from surveyed plots and tested section footprints."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import shapely as sh,numpy as np
from math import *
from pathlib import Path
@lru_cache(None)
def font(sz,b=False):
 try:return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
 except OSError:return ImageFont.load_default(size=sz)
def draw(s,R,out):
 w,H=2410,1650
 pale='#f4f2eb';ink='#162e33';blue='#153e68';dim='#55686a'
 z={'curtain':'#9b4230','hill':'#006355','arena':'#3e5197','hold':'#677577','review':'#b48a35','unscreened':'#6a7373'}
 scene=Image.new('RGB',(w,H),pale);d=ImageDraw.Draw(scene)
 def t(x,y,v,size=18,b=False,c=ink,a='lt',stroke=0,fill=pale):d.text((x,y),v,font=font(size,b),fill=c,anchor=a,stroke_width=stroke,stroke_fill=fill)
 d.rectangle((0,0,w,132),fill=ink)
 t(42,29,'Where a house can share its back wall',44,True,'white')
 t(44,90,'GIDEON     /     HOUSEHOLD SECTION STUDY     /     Proposed room conversions and retained street fronts     /     North up',21,False,'#ccdfdc')
 d.rectangle((1740,132,w,H),fill='#fffefb')
 walls=sh.union_all(list(s.family.values()));x1,y1,x2,y2=walls.bounds
 K=min(1552/(x2-x1),1244/(y2-y1));mid=np.array([(x1+x2)/2,(y1+y2)/2])
 def xy(p):return np.rint((np.array(p)-mid)*[K,-K]+[875,846]).astype(int).tolist()
 def poly(g,c,b=None,w=1):
  if g.is_empty:return
  if hasattr(g,'geoms'):
   for q in g.geoms:poly(q,c,b,w)
  elif isinstance(g,sh.Polygon):d.polygon([tuple(xy(p)) for p in g.exterior.coords],fill=c,outline=b,width=w)
  elif isinstance(g,sh.LineString):d.line([tuple(xy(p)) for p in g.coords],fill=c,width=w)
 def label(q,v,sz=16,b=True,c=ink,stroke=2,fill=pale):t(*xy(q),v,sz,b,c,'mm',stroke,fill)
 cage=sh.box(x1-6,y1-5,x2+6,y2+5)
 for k,l in s.roads.items():poly(l.intersection(cage),'#dedbd1')
 for r in s.plots.values():poly(r.intersection(cage),'#c5cccc','#8b989a')
 for k,p in s.defences.items():poly(p,'#4f6267')
 for k,p in s.special.items():poly(p.intersection(cage),'#d7d0be','#9e9683')
 poly(sh.Point(*s.centre).buffer(13.51),pale)
 for n,q in s.links.values():poly(n,'#d4dac1')
 for n in s.stalls.values():poly(n,'#b0b4c5')
 for r in s.trade.values():poly(sh.Polygon(r['footprint']),'#d6dfd3','#b1bbb4')
 C={}
 for k,l,r,a,j in s.segments:
  c={'H':z['hill'],'A':z['arena'],'C':'#364b51'}[k[0]]
  poly(sh.LineString([l,r]),c,w=9 if k.startswith('C') else 7)
  if k.startswith('C'):
   if not k in C:C[k]=[l,r,a]
   C[k][1]=r
 for k,(l,r,a) in C.items():
  uv=(l+r)/2+np.array([sin(a),-cos(a)])*2.2;label(uv,k,18,True,dim)
 for name,info in R.items():
  mode=info['mode'];c=z[mode];house=s.plots[name]
  poly(house,c if mode!='review' else '#dcb76c',ink,2)
  if mode=='hold':continue
  for selected in info['selected']:
   g=sh.Polygon(info['options'][selected]['footprint'])
   poly(g,{'curtain':'#f1a091','hill':'#78beb0','arena':'#9caeef','review':'#ebdfbf'}[mode],c,3 if mode!='review' else 1)
   if mode!='review':
    u,v=list(g.exterior.coords)[2:4];poly(sh.LineString([u,v]),c,w=7)
 for name,info in R.items():
  point=s.plots[name].centroid.coords[0];x,y=xy(point)
  if name.startswith('Tenement '):t(x,y,name.split()[-1],19,True,'white' if info['mode']!='review' else ink,'mm')
  else:
   short={'Bathhouse':'Baths','Company':'Co.','General store':'Store','Herbalist':'Herbs','Weaver':'Wev.','Dyer':'Dye','Smithy':'Forge','Jail':'Jail'}[name]
   t(x,y,short,15,True,'white' if info['mode']!='review' else ink,'mm')
  h=s.homes[name]
  for x,y,_,a in h['doors']:
   u,v=xy([x,y]);sx,sy=xy([x+sin(a)*.95,y-cos(a)*.95]);d.line((u,v,sx,sy),fill=ink,width=4);d.ellipse((u-4,v-4,u+4,v+4),fill='white',outline=ink)
 if 'Castle bank factors' in s.plots:
  for n in ('Castle bank factors','Castle bank tally house'):
   g=s.plots[n];poly(g,'#ffe4c7',z['curtain'],2);label(g.centroid.coords[0],'†',20,True,z['curtain'],0)
 for p,n in [((-6,5),'Civic hill'),((-43,-40),'Arena'),((20,-52),'Twyllbek'),((-64,-7),'Temple'),((56,-26),'East gate'),((0,-65.5),'South gate')]:label(p,n,18,True,dim)
 for p,n in [((-75,-11),'Quay'),((-13,-42),'Forge approach'),((37,37),'Castle Road'),((-49,11),'Quayside'),((-19,43),'Quayside'),((31,-33.4),'Blackwood Way'),((58,15),'Castle Road')]:label(p,n,15,False,dim)
 px,py=65,1480
 d.line((px,py,px+10*K,py),fill=ink,width=5)
 for i in [0,5,10]:d.line((px+i*K,py-7,px+i*K,py+7),fill=ink,width=3)
 t(px+10*K+13,py,'10 m',18,True,ink,'lm')
 t(52,170,'Existing building numbers   /   Dark body and pale bay show a proposed replacement section',21,True)
 for j,(key,label_) in enumerate([('curtain','Curtain'),('hill','Hill'),('arena','Arena'),('review','Needs study'),('hold','Retain')]):
  X=57+j*330;d.rectangle((X,1550,X+28,1578),fill=z[key]);t(X+44,1564,label_,22,True,ink,'lm')
 t(57,1604,'A white point marks the entrance. Fine grey-green outlines show existing service roofs. † Separate C09 draft houses.',20)
 left=1774
 t(left,175,'Proposed sections',32,True)
 t(left,232,'Plot',19,True,dim);t(left+75,232,'Bay',19,True,dim);t(left+145,232,'Host',19,True,dim);t(left+265,232,'Added depth',19,True,dim);t(left+465,232,'Skew',19,True,dim)
 y=270
 for category,title in [('curtain','Curtain  /  Upper room on return'),('hill','Hill  /  Cross vault below a room'),('arena','Arena  /  Room follows the drum')]:
  t(left,y,title,23,True,z[category]);y+=43
  for n,row in R.items():
   if row['mode']!=category:continue
   for j,k in enumerate(row['selected']):
    part=row['options'][k]
    u,v=part['run'];e,g=part['diff'];p,q=part['corner']
    t(left,y,n.split()[-1] if not j else '',21,True)
    t(left+79,y,str(part['bay']),21)
    t(left+145,y,p if p==q else p+'–'+q[-2:],19,True)
    t(left+265,y,f'{u:.2f} / {v:.2f} m',19)
    t(left+465,y,f'{e:+.1f}°' if e==g else f'{e:+.0f} / {g:+.0f}°',19)
    y+=34
   y+=14
  y+=19
 d.line((left,y,2360,y),fill=dim,width=2);y+=34
 t(left,y,'Reading the cuts',25,True);y+=44
 for line in ['Count rear bays from local left, starting at 0.','Depth is measured straight back from the old','rear corners to the continuous upper seat.','Skew compares that seat with the frontage.', '', 'A conversion changes the house roof,','floor and usable interior. Existing shelters and','enclosed residual wedges are excluded.', '', 'Keep the patrol, utility lanes and entrances','clear. Arena work must avoid the A24 door.', '', 'Draft only. Test new shells and routes in 3D.']:
  t(left,y,line,21,False,ink);y+=30
 scene.save(out/'plan.png')
