"""Compile user-authored surface intent against the actual world's LTEX catalogue.
There is no fake FormID fallback. Symbolic rows are for local paint arithmetic only.
"""
import argparse,json,math,re
from pathlib import Path
from tools.places import paint
from tools.newworld.world.roadpatch import GRASS_REACH_M
from tools.newworld.world.texture import material_rows
import numpy as np
import shapely as sh
def intent(directory,origin):
 from land import width,wall
 site=json.load(open('survey/district.json'))
 materials={m['id']:m for m in material_rows()}
 rows=[]
 def world(coords):
  return (np.array(coords)[:,:2]*70+np.array(origin)[:2]).round(2).tolist()
 def stroke(role,why,**kw):
  m=materials[role]
  if m['grass'] or not m['road']:raise ValueError('grassless road base needed')
  rows.append(dict(id=f'paint.{len(rows)+1:04}',edid='ANW_Ground_'+role,brush='soft',strength=1.,why=why,by='agent',**kw))
 # Buffer to protect the entire wall including grass lean and interpolation at a diagonal.
 margin=GRASS_REACH_M+math.sqrt(2)*128/70
 p=sh.Polygon(wall).buffer(margin,quad_segs=4)
 stroke('gravel_track','Grassless foundation for all surfaces within the curtain',polygon=world(list(p.exterior.coords)[:-1]),size=136,softness=1.)
 for name,line in site['roads'].items():
  pts=np.array(line)
  # Leave tidal water under the two bridges unpainted. Split strokes at the abutments.
  parts=[pts]
  if name=='east':parts=[pts[:-1]]
  if name=='Blackwood Way':parts=[pts[1:]]
  for part in parts:
   if len(part)<2:continue
   radius=(width(name)*.5+1.38+margin)*70
   stroke('earth_track' if name in ['Giovesse','Castle Road','east','south'] else 'gravel_track',name,points=[[*xy,1.] for xy in world(part)],size=round(radius+210,2),softness=round(210/(radius+210),6))
 stroke('sand_track','Fighting ring. Keep sand free of grass.',points=[[*world([[-43,-40]])[0],1.]],size=635,softness=.16)
 result=dict(origin=origin.tolist(),unitsPerMetre=70,grassReachM=GRASS_REACH_M,marginM=margin,wall=world(wall),rows=rows,
             status='Unresolved symbolic paint. Resolve using the target world LTEX catalogue and verify the resulting plugin.')
 (directory/'ground-intent.json').write_text(json.dumps(result,indent=1))
 check(result,rows_for(result),directory/'ground-check.json')
def rows_for(plan,catalog=None):
 names={}
 if catalog is not None:
  for m in catalog:
   if m.get('edid') in names:raise ValueError('duplicate LTEX '+m['edid'])
   names[m['edid']]=m
 rows=[]
 for src in plan['rows']:
  r=src.copy();name=r.pop('edid')
  if catalog is None:r['texture']='intent:'+name
  else:
   if name not in names:raise ValueError('missing LTEX '+name)
   record=names[name]
   if record.get('grass',True) or not re.fullmatch(r'[^:]+:[\da-fA-F]{6,8}',record.get('fk','')):raise ValueError('missing key or grass present '+name)
   r['texture']=record['fk']
  paint.check_row(r)
  rows.append(r)
 return rows
def check(plan,rows,dst):
 cells=paint.cells_of(rows)
 zone=sh.Polygon(plan['wall'])
 maximum=miss=n=count=0
 for cx,cy in sorted(cells):
  info=paint.cell_paint(rows,(cx,cy))
  if info is None:continue
  count+=1
  P,W=info
  x,y=np.meshgrid(4096*cx+128*np.arange(33),4096*cy+128*np.arange(33))
  inside=sh.intersects_xy(zone,x,y)
  n+=int(inside.sum());miss+=int(np.count_nonzero(inside&(P<.999)))
  for i in [0,16]:
   for j in [0,16]:
    maximum=max(maximum,sum(int(np.any(a[i:i+17,j:j+17]>0)) for a in W.values()))
 if not n or miss or maximum>6:raise ValueError((n,miss,maximum))
 dst.write_text(json.dumps(dict(cells=count,wallSamplesIncludingSharedEdges=n,missed=miss,addedTexturesPerQuadrant=maximum,gameVerified=False,scope='Stroke coverage only. Check actual composite, no grassy base, seams, grass reach, shader limit and in-engine visibility.'),indent=2))
def main():
 p=argparse.ArgumentParser()
 p.add_argument('intent',type=Path);p.add_argument('facts',type=Path);p.add_argument('output',type=Path)
 args=p.parse_args()
 if args.output.exists():raise FileExistsError(args.output)
 spec=json.loads(args.intent.read_text());catalog=json.loads(args.facts.read_text())
 resolved=rows_for(spec,catalog['ltex'] if isinstance(catalog,dict) else catalog)
 check(spec,resolved,args.output.with_suffix('.check.json'))
 with args.output.open('x') as f:
  for r in resolved:f.write(json.dumps(r)+'\n')
if __name__=='__main__':main()
