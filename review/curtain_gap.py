"""Difference each curtain band against structures and named open spaces. Read-only.

python src/curtain_gap.py . --out ../scratch/curtain-gap [--wallhomes survey/wallhomes.json]

plans/curtain.json names the wall segment prefix, the band depth and any round
structure taken as solid about a centre in another plan. survey/wallhomes.json is read
when present. A band runs from the inner face of one straight curtain run to
the depth in metres inside the wall. Every point must lie in a building, defence or wall home, or
in a named zone or road. The residual is unassigned plan area. A slit is open
ground that a 0.457 m body radius cannot enter. Lengths in metres. Plan cover
is not mesh closure, so probe the listed masks on the packed scene as well.
"""
from pathlib import Path
import argparse,json,numpy as np,shapely as sh
from host_audit import Site,read,save,rnd
R=32/70
def parts(g,least=.02):
 return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>least]
def widest(p):
 # Diameter of the largest inscribed circle by bisection on the erosion.
 lo,hi=0.,max(p.bounds[2]-p.bounds[0],p.bounds[3]-p.bounds[1])
 while hi-lo>.004:
  mid=(lo+hi)/2
  if p.buffer(-mid).is_empty:hi=mid
  else:lo=mid
 return 2*lo
def rules(root):
 return read(Path(root)/'plans/curtain.json')['audit']
def bands(s,depth,prefix='C'):
 runs={}
 for k,l,r,a,j in s.segments:
  if k.startswith(prefix):runs.setdefault(k,[]).append((l,r))
 wall=sh.Polygon(read(s.root/'survey/plan.json')['wall'])
 for k,v in runs.items():
  l,r=v[0][0],v[-1][1];u=(r-l)/np.linalg.norm(r-l);n=np.array([-u[1],u[0]])
  if not wall.contains(sh.Point(*((l+r)/2+n*2))):n=-n
  yield k,sh.Polygon([l,r,r+n*depth,l+n*depth]),sh.LineString([l,r])
def audit(s,depth,rule):
 # A round drum is one structure. Its radial rooms have their own survey.
 drums=[sh.Point(*read(s.root/'plans'/q['plan'])[q['key']][:2]).buffer(q['radius'],64) for q in rule.get('solids',[])]
 # Occupied rim stalls and their joins to houses are structures too.
 rim=[*getattr(s,'stalls',{}).values(),*(p for p,_ in getattr(s,'links',{}).values())]
 solid=sh.union_all([*s.obstacles.values(),*drums,*rim])
 named=sh.union_all([*s.zones.values(),*s.roads.values()])
 walk=s.root/'survey/curtain-walk.json'
 roofs=sh.union_all([sh.Polygon(r['footprint']) for r in read(walk)]) if walk.is_file() else sh.Polygon()
 rows={};masks={}
 for k,band,face in bands(s,depth,rule['prefix']):
  free=band.difference(solid)
  residual=parts(free.difference(named))
  slit=parts(free.difference(free.buffer(-R).buffer(R*1.02)),.05)
  # Only a sliver that touches the host is a wall gap. Others belong to the street survey.
  slit=[p for p in slit if p.distance(face)<.05]
  hosts=sorted(n for n,p in s.plots.items() if p.distance(face)<.06)
  zones=sorted(n for n,p in s.zones.items() if p.intersection(band).area>.5)
  rows[k]=dict(length=rnd(face.length),band=rnd(band.area),built=rnd(band.intersection(solid).area),
   named=rnd(free.intersection(named).area),
   roofed=rnd(free.intersection(roofs).area),residual=rnd(sum(p.area for p in residual)),
   residualWidest=rnd(max([widest(p) for p in residual],default=0)),
   residualAt=[[rnd(v) for v in p.representative_point().coords[0]]+[rnd(p.area)] for p in residual],
   slits=rnd(sum(p.area for p in slit)),slitAt=[[rnd(v) for v in p.representative_point().coords[0]]+[rnd(p.area)] for p in slit],
   builtAgainst=hosts,spaces=zones)
  masks[k]=json.loads(sh.to_geojson(free))
 return rows,masks,solid,named
def draw(s,rows,masks,solid,named,out,K=9):
 from PIL import Image,ImageDraw
 wall=sh.Polygon(read(s.root/'survey/plan.json')['wall']).buffer(6)
 l,b,r,t=wall.bounds
 im=Image.new('RGB',(int((r-l)*K),int((t-b)*K)),'#f5f2ec');d=ImageDraw.Draw(im)
 def xy(g):return [((x-l)*K,(t-y)*K) for x,y in g.exterior.coords]
 def fill(g,c):
  for p in parts(g,0):
   d.polygon(xy(p),fill=c)
   for hole in p.interiors:d.polygon([((x-l)*K,(t-y)*K) for x,y in hole.coords],fill='#f5f2ec')
 band=sh.union_all([sh.geometry.shape(m) for m in masks.values()])
 fill(band.intersection(named),'#cfe3d6')
 fill(band.difference(named),'#e0452f')
 walk=s.root/'survey/curtain-walk.json'
 if walk.is_file():
  for r in read(walk):d.polygon(xy(sh.Polygon(r['footprint'])),fill='#8a6f4d')
 fill(solid,'#56666e')
 for k,r_ in rows.items():
  for x,y,a in r_['slitAt']:d.ellipse(((x-l)*K-6,(t-y)*K-6,(x-l)*K+6,(t-y)*K+6),outline='#e0452f',width=2)
  c=sh.geometry.shape(masks[k]).centroid;d.text(((c.x-l)*K,(t-c.y)*K),k,fill='#14262e')
 im.save(out/'bands.png')
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('site',type=Path);ap.add_argument('--wallhomes',type=Path)
 ap.add_argument('--depth',type=float);ap.add_argument('--out',type=Path,default=Path('curtain-gap'))
 ap.add_argument('--strict',action='store_true')
 a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 homes=a.wallhomes or a.site/'survey/wallhomes.json'
 site=Site(a.site,homes if homes.is_file() else None)
 rule=rules(a.site);depth=a.depth or rule['depth']
 rows,masks,solid,named=audit(site,depth,rule)
 draw(site,rows,masks,solid,named,a.out)
 total={k:rnd(sum(r[k] for r in rows.values())) for k in ('band','built','named','roofed','residual','slits')}
 save(a.out/'bands.json',dict(depth=depth,bodyRadius=rnd(R),total=total,runs=rows))
 for k,m in masks.items():save(a.out/f'{k}.geojson',m)
 for k,r in rows.items():print(k,*[f'{n} {r[n]}' for n in ('band','built','named','roofed','residual','residualWidest','slits')],'|',','.join(r['builtAgainst']) or '-')
 print('total',total)
 if a.strict and (total['residual']>.05 or total['slits']>.05):raise SystemExit('Unassigned curtain band')
if __name__=='__main__':main()
