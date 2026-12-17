"""Make a separate project-space variant with road and terrain matching moved sites."""
import json,os
from pathlib import Path
def offset(site):
 if site=='Giovesse' and os.getenv('TEST_SHIFT'):return tuple(map(float,os.environ['TEST_SHIFT'].split(',')))
 if site=='Giovesse':return (0.,0.) if os.getenv('MAP_PIN') else (21.,45.38)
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
 # The external road is solved from the gate and the moved landing.
 roads['Giovesse']=[[x+dx,y+dy,z] for x,y,z in roads['Giovesse']]
