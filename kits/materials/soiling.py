"""Deposited dirt. Work in physical local metres on both LODs. No new texture sets.
RGB multiplies linear diffuse only. Geometric erosion, damp and moss stay independent.
"""
import json,os,re
from pathlib import Path
from functools import lru_cache
import numpy as np
import finish
# Absorption, warm/cool shift. Explicit coverage so newly authored materials fail closed.
MATERIALS={}
def register(keys,gain,tone):
 for k in keys.split():
  if k in MATERIALS:raise KeyError(k)
  MATERIALS[k]=(gain,tone)
register('oak cedar redcedar signpaint doorsheet',.72,.68)
register('drift greyoak',.86,-.28)
register('endgrain greycross',.98,.23)
register('iron bronze',.58,-.5)
register('gilt',.55,-.32)
register('freestone ivory ironred malachite',1,.05)
register('ashlar oldstone',1.13,-.4)
register('brick',1.08,.81)
register('basalt',.8,-.33)
register('ochre plaster dresochre dreslime',1.15,.46)
register('patina flags worn courtstone',.96,.2)
register('splash damp wash wet',.83,-.55)
register('setts',1,.62)
register('clay umber',.88,.82)
register('fired smoked rooftile',.84,.46)
register('leaf moss',.44,-.64)
register('earth silt',.56,.32)
register('thatch rush wicker straw lozenge cord',.88,.52)
register('madder brocade',.62,.04)
register('quarry glaze',.51,-.28)
register('amber shadow',.14,0.)
CLEAN=[0,0,0,0,1,1,1]
@lru_cache(maxsize=16)
def _load(path,mtime,field_stamp):
 doc=json.loads(Path(path).read_bytes()) if mtime is not None else {'default':'clean','profiles':{}}
 doc['profiles']['clean']=CLEAN.copy()
 if set(finish.profiles)-MATERIALS.keys():raise ValueError('Missing soil response')
 for k,v in doc['profiles'].items():
  if not re.fullmatch('[a-zA-Z0-9_-]+',k) or len(v)!=7 or not all(0<=n<=1 for n in v):raise ValueError((k,v))
 for key in ['rules','roomRules']:
  for pattern,preset in doc.get(key,[]):
   re.compile(pattern,re.I)
   if preset not in doc['profiles']:raise ValueError(preset)
 if doc['default'] not in doc['profiles']:raise KeyError(doc['default'])
 params=dict(MATERIALS)
 for key,v in doc.get('materials',{}).items():
  if key not in params or len(v)!=2 or not 0<=v[0]<=2 or not -1<=v[1]<=1:raise ValueError((key,v))
  params[key]=v
 doc['materials']=params
 fields=path.with_name('soil-fields.json')
 doc['marks']=json.loads(fields.read_bytes())['marks'] if field_stamp is not None else []
 for cx,cy,inner,outer,preset in doc['marks']:
  if not all(np.isfinite(t) for t in (cx,cy,inner,outer)) or not (0<=inner<outer) or preset not in doc['profiles']:
   raise ValueError(('Invalid dirt mark',cx,cy,inner,outer,preset))
 doc.setdefault('seams',{})
 for k,dist in doc['seams'].items():
  if not isinstance(k,str) or not (0<dist<1000):raise ValueError((k,dist))
 return doc

def strength():
 """An explicit study or export override. A missing value preserves the authored response."""
 value=float(os.environ.get('SOIL_STRENGTH','1'))
 if not 0<=value<=2:raise ValueError('SOIL_STRENGTH must be a finite number from 0 through 2')
 return value

def config():
 p=Path(os.environ.get('SOIL_PLAN','plans/soil.json')).resolve()
 fields=p.with_name('soil-fields.json')
 return _load(p,p.stat().st_mtime_ns if p.exists() else None,fields.stat().st_mtime_ns if p.is_file() and fields.is_file() else None)

def resolve(section,key,room=None):
 d=config()
 if key in d.get('skip',[]):return 'clean'
 for pattern,preset in d.get('roomRules' if room else 'rules',[]):
  if re.search(pattern,room or section or '',re.I):return preset
 return d['default']

def pavement(d,x,y):
 # Compute one continuous field over the town grid. Blend the parameters
 # before deposition so a high, wet plinth never creates a second dry layer.
 tile=np.zeros((len(x),7),'f')
 weight=np.zeros(len(x),'f')
 if len(x):
  x0,x1,y0,y1=x.min(),x.max(),y.min(),y.max()
  for cx,cy,inner,outer,preset in d['marks']:
   if cx+outer<x0 or cx-outer>x1 or cy+outer<y0 or cy-outer>y1:continue
   u=np.clip((outer-np.hypot(x-cx,y-cy))/(outer-inner),0.,1.)
   w=u*u*(3-2*u)
   tile+=w[:,None]*np.asarray(d['profiles'][preset],'f')
   weight+=w
 tile+=np.maximum(0.,1-weight)[:,None]*np.asarray(d['profiles']['paving'],'f')
 return tile/np.maximum(1.,weight)[:,None]

def rgb(material,xyz,normals,bounds,preset,strength=1.,*,key=None):
 d=config()
 if preset=='clean' or strength==0:return np.ones((len(xyz),3),'f')
 if not 0<=strength<=2:raise ValueError(strength)
 gain,warm=d['materials']['leaf' if material in ('leafcards','ricecards') else material]
 amount,base,spray,dust,*colour=d['profiles'][preset]
 x,y,z=np.asarray(xyz,'f').T
 nz=np.clip(np.asarray(normals,'f')[:,2],-1.,1.)
 half=d['seams'].get(key,0)
 if half:
  t=np.clip((half-np.abs(x))/.33,0.,1.)
  blend=t*t*(3-2*t)
 if key is not None:
  from soil_beds import origin
  dx,dy=origin(key)
  x=x+np.float32(dx)
  y=y+np.float32(dy)
  if (dx or dy) and preset=='paving' and d['marks']:
   fields=pavement(d,x,y)
   amount,base,spray,dust=fields[:,:4].T
   colour=fields[:,4:]
 a=np.sin(2.13*x+1.11*y+1.64*z)
 b=np.sin(6.72*y-4.59*x+2.06*z+1.6*a)
 c=np.sin(18.7*x+23.8*y+1.37*z+2.4*b)
 patch=.60+.19*a+.13*b+.08*c
 runoff=.5+.5*np.sin(13.7*x-11.5*y+.91*z+.86*a+.33*c)
 if half:
  patch=.60+(patch-.60)*blend
  runoff=.50+(runoff-.50)*blend
 floor=bounds[0][2]
 if key is not None:
  from soil_beds import bed
  floor=bed(key,floor)
 foot=np.exp(-np.maximum(0,z-np.float32(floor))*2.55)
 k=gain*(amount*patch+base*foot*(.57+.43*patch)+spray*runoff**2*(1-np.abs(nz))*(.19+.54*foot)+dust*np.maximum(0,nz)*patch)
 if key:
  from soil_sources import attenuation
  k*=attenuation(key,material,xyz)
 tint=np.clip(np.asarray(colour,'f')+warm*np.array([.07,0,-.055],'f'),0.,1.)
 return 1+.94*(1-np.exp(-1.32*k*strength))[:,None]*(tint-1)

def publish(path='atlas'):
 folder=Path(path)
 d=config()
 sections={row[5] for row in json.loads((folder/'city.json').read_bytes())['layout']}
 rooms=folder/'rooms/index.json'
 keys={v['shell'] for v in json.loads(rooms.read_bytes()).values()} if rooms.exists() else set()
 report={k:d[k] for k in ('profiles','materials','default')}
 for card in ('leafcards','ricecards'):
  if card in json.loads((folder/'city.json').read_bytes())['surfaces']:
   report['materials']={**report['materials'],card:d['materials']['leaf']}
 report.update(skip=d.get('skip',[]),sections={s:resolve(s,'') for s in sorted(sections)},rooms={r:resolve('','',r) for r in sorted(keys)})
 from soil_beds import bed,origin
 for shell in list(keys):
  shell_index=folder/'rooms'/shell/'atlas'/'city.json'
  if shell_index.is_file():keys.update(json.loads(shell_index.read_bytes())['pieces'])
 keys=set(json.loads((folder/'city.json').read_bytes())['pieces'])|keys
 report['beds']={k:bed(k,None) for k in sorted(keys) if bed(k,None) is not None}
 report['seams']=d['seams']
 report['marks']=d['marks']
 from soil_sources import sources
 report['sources']=sources()
 report['origins']={k:origin(k) for k in sorted(keys) if any(origin(k))}
 tmp=folder/'soil.tmp'
 tmp.write_text(json.dumps(report,indent=1)+'\n')
 tmp.replace(folder/'soil.json')
 print(len(report['materials']),'responses',len(sections),'sections',len(report['rooms']),'room shells')
if __name__=='__main__':publish()
