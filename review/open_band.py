"""Ownership of the open band in front of a retaining wall.

Run from the build directory after a survey when plans/open-yards.json exists.
Its "band" names the wall stock keys, the wall top level, the band reach, the
setback of the wall face and the module that gives each road's width. Homes,
wings, service roofs and roads are subtracted as plan polygons. Every open
piece left must lie in a public-space zone and hold exactly one point of an
approved yard. Pieces under the margin area are plinth margins and stay with
their zone. Exits non-zero on any unnamed ground.
"""
import sys,json,importlib
sys.path.insert(0,'src')
import numpy as np,shapely as sh
from pathlib import Path
def strip(p,q,a,lo,hi):
 n=np.array([np.sin(a),-np.cos(a)]);return sh.Polygon([np.add(p,n*lo),np.add(q,n*lo),np.add(q,n*hi),np.add(p,n*hi)])
def footprint(h):
 # A house is 3.2 m a bay each way about its centre.
 x,y,_=h['centre'];w,d=h['bays'];c,s=np.cos(h['yaw']),np.sin(h['yaw'])
 return sh.Polygon([(x+u*c-v*s,y+u*s+v*c) for u,v in [(-1.6*w,-1.6*d),(1.6*w,-1.6*d),(1.6*w,1.6*d),(-1.6*w,1.6*d)]])
def measure(band,yards,layout,homes,wings,roofs,roads,zones,width):
 """band: wall keys, top, reach, face, margin. roads: name -> polyline. zones: name -> shape."""
 keys=set(band['wall']);reach=band['reach'];face=band['face'];least=band['margin']
 segs=[]
 for k,x,y,z,a,g,sx,*_ in layout:
  if k in keys and abs(z-band['top'])<.01:
   d=np.array([np.cos(a),np.sin(a)])*1.6*sx;segs.append(((x-d[0],y-d[1]),(x+d[0],y+d[1]),a))
 if not segs:raise ValueError('no wall stock at the band top')
 area=sh.union_all([strip(p,q,a,face,reach) for p,q,a in segs]).difference(sh.union_all([strip(p,q,a,-30,face).buffer(.01) for p,q,a in segs]))
 built=sh.union_all([footprint(h) for h in homes if 'bays' in h]+[sh.Polygon(w) for w in wings])
 roofs=sh.union_all([sh.Polygon(r) for r in roofs])
 lanes=sh.union_all([sh.LineString(np.array(v)[:,:2]).buffer(width(k)/2) for k,v in roads.items()])
 names=[y['name'] for y in yards]
 if len(set(names))!=len(names) or set(names)&set(zones):raise ValueError('yard names must be new and unique')
 for y in yards:
  if y['zone'] not in zones or not y.get('purpose') or not y.get('kind'):raise ValueError((y['name'],'needs a zone, kind and purpose'))
 spare=area.difference(sh.union_all([built,roofs,lanes]))
 rows=[];margin=0.;unnamed=spare.difference(sh.union_all(list(zones.values()))).area;used={}
 for zone,shape in zones.items():
  part=spare.intersection(shape)
  for g in getattr(part,'geoms',[part]):
   if g.geom_type!='Polygon' or g.area<1e-6:continue
   if g.area<least:margin+=g.area;continue
   held=[(y,q) for y in yards if y['zone']==zone for q in y['points'] if g.contains(sh.Point(q))]
   if len(held)!=1:
    unnamed+=g.area;rows.append(dict(yard=None,zone=zone,areaM2=round(g.area,2),at=[round(v,2) for v in g.representative_point().coords[0]]));continue
   y,q=held[0];used.setdefault(y['name'],[]).append(q)
   rows.append(dict(yard=y['name'],kind=y['kind'],purpose=y['purpose'],zone=zone,areaM2=round(g.area,2),at=q))
 stray=[(y['name'],q) for y in yards for q in y['points'] if q not in used.get(y['name'],[])]
 if stray:raise ValueError(('yard points off open ground',stray))
 cut=lambda q:round(area.intersection(q).area,2)
 return dict(reachM=reach,bandM2=round(area.area,2),housesAndWingsM2=cut(built),serviceRoofsM2=cut(roofs.difference(built)),
  namedRoadsM2=cut(lanes.difference(sh.union_all([built,roofs]))),openM2=round(spare.area,2),namedYards=len(used),
  namedYardM2=round(sum(r['areaM2'] for r in rows if r['yard']),2),zoneMarginM2=round(margin,2),unnamedM2=round(unnamed,2),yards=rows)
def load(plans=Path('plans')):
 site=json.loads((plans/'open-yards.json').read_text());band=site['band']
 mod,fn=band['widths'].rsplit('.',1)
 read=lambda p:json.loads(Path(p).read_text())
 district=read('survey/district.json')
 return measure(band,site['yards'],read('atlas/city.json')['layout'],district['homes'],[w['footprint'] for w in read('survey/blocks.json')['wings']],
  [r['footprint'] for r in read('survey/backing.json')],district['roads'],{z['name']:sh.geometry.shape(z['geometry']) for z in read('survey/spaces.json')['zones']},
  getattr(importlib.import_module(mod),fn))
if __name__=='__main__':
 out=load()
 Path(sys.argv[1] if len(sys.argv)>1 else 'Review/open-band.json').write_text(json.dumps(out,indent=1))
 print({k:v for k,v in out.items() if k!='yards'})
 for r in out['yards']:
  if not r['yard']:print('unnamed',r)
 if out['unnamedM2']>.005:raise SystemExit('unnamed open ground in the band')
