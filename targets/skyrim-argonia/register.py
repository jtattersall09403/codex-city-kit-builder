"""Make a separate project-space variant with road and terrain matching moved sites."""
import json,os
from pathlib import Path
def offset(site):
 if not os.getenv('PROJECT_SITE'):return 0.,0.
 from stage import anchor
 key,point={'Watch':('imperial-ruin-m25-m85',(139.21875,-171.5647)),'Giovesse':('giovesse',(104,34))}[site]
 p=(anchor(key)-anchor('gideon'))/70
 return float(p[0]-point[0]),float(p[1]-point[1])
def place(x,y,site):
 dx,dy=offset(site);return x+dx,y+dy
def align(roads):
 dx,dy=offset('Giovesse')
 if abs(dx)+abs(dy)<.0001:return
 # preserve the north gate axis until the last common street junction
 for k,weights in [('Castle Road',[0,0,0,0,0,0,0,0,1]),('north',[0,.35,.71,.87,.94,1]),('Giovesse',[1]*6)]:
  if len(weights)!=len(roads[k]):raise ValueError((k,roads[k]))
  roads[k]=[[x+t*dx,y+t*dy,z] for (x,y,z),t in zip(roads[k],weights)]
