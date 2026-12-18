"""Bind interpretations to actual carriers. Dossiers stay in the owning project."""
import argparse, json, math, re
from collections import Counter
from pathlib import Path
from fabric import site_plan

def bind(data,city,rooms=None,project=None):
 if data.get('schema')!=1 or not re.fullmatch('[0-9a-f]{40}',data['revision']):
  raise ValueError('Pin the dossier revision')
 ids=set();bound={};links={};hooks={}
 for row in data['records']:
  key=row['id']
  if not re.fullmatch('[a-z0-9-]+',key) or key in ids:raise ValueError('Duplicate or invalid motif '+key)
  ids.add(key)
  if not all(row[k].strip() for k in ('patron','period','record','interpretation','condition')) or not row['sources']:
   raise ValueError('Missing history for '+key)
  for ref in row['sources']:
   a,b=ref['lines'];p=Path(ref['path'])
   if a<1 or b<a or not ref['anchor'].strip() or p.is_absolute() or '..' in p.parts:raise ValueError(ref)
   if project:
    root=Path(project).resolve()
    file=(root/p).resolve()
    if not file.is_relative_to(root):raise ValueError(p)
    text=file.read_text().splitlines()
    if b>len(text) or ref['anchor'].casefold() not in ' '.join(text[a-1:b]).casefold():raise ValueError(ref)
  if not row['exterior'] and not row['interiors']:raise ValueError('Unbound motif '+key)
  for part,hosts in row['exterior'].items():
   if not hosts or any(type(v)!=int or v<=0 for v in hosts.values()):raise ValueError(hosts)
   counts=Counter()
   for i,(name,x,y,z,a,g,*scale) in enumerate(city['layout']):
    if name==part or (part.endswith('*') and name.startswith(part[:-1])):
     if i in bound:raise ValueError('Ambiguous mark '+name)
     bound[i]=key;counts[g]+=1
   if counts!=hosts:raise ValueError((key,part,counts,hosts))
  links[key]=row['interiors']
  if rooms is not None:
   for shell in links[key]:
    if shell not in rooms:raise ValueError(('Unknown interior',shell))
  if 'attachment' in row:
   hook=row['attachment']
   q=[(i,r) for i,r in enumerate(city['layout']) if r[0]==hook['piece'] and r[5]==hook['section']]
   if len(q)!=1 or hook['status']!='candidate' or hook['host']!=hook['section']:raise ValueError(hook)
   i,(_,x,y,z,a,_,sx,sy,sz)=q[0]
   u,v,w,b=hook['local'];c,s=math.cos(a),math.sin(a)
   if min(sx,sy,sz)<=0 or not all(math.isfinite(v) for v in (x,y,z,a,sx,sy,sz,u,v,w,b)):raise ValueError(hook)
   bearing=a+math.atan2(sy*math.sin(b),sx*math.cos(b))
   hooks[key]=(i,[x+c*u*sx-s*v*sy,y+s*u*sx+c*v*sy,z+w*sz,bearing])
 for i,r in enumerate(city['layout']):
  if i not in bound and (r[0].startswith('Mark') or r[0] in data.get('protected',())):raise ValueError(('Missing attribution',i,r[0]))
 return bound,links,hooks

def index(db,city,positions,rooms=None,*,data=None,project=None):
 if data is None:data=site_plan('motifs.json')
 if len(positions)!=len(city['layout']) or len(set(positions))!=len(positions):raise ValueError('Motif placement index mismatch')
 bound,links,hooks=bind(data,city,rooms,project)
 db.executescript("""
 CREATE TABLE motif(id TEXT PRIMARY KEY, patron, period, record, interpretation, condition, sources_json);
 CREATE TABLE motif_placement(placement PRIMARY KEY REFERENCES placement,motif REFERENCES motif);
 CREATE TABLE motif_room(shell,motif REFERENCES motif,PRIMARY KEY(shell,motif));
 CREATE TABLE motif_attachment(motif PRIMARY KEY REFERENCES motif,placement REFERENCES placement,x,y,z,yaw,details_json);
 """)
 for row in data['records']:
  refs=dict(repository=data['repository'],revision=data['revision'],sources=row['sources'])
  db.execute('insert into motif values(?,?,?,?,?,?,?)',tuple(row[k] for k in ('id','patron','period','record','interpretation','condition'))+(json.dumps(refs),))
  if row['id'] in hooks:
   i,pose=hooks[row['id']]
   db.execute('insert into motif_attachment values(?,?,?,?,?,?,?)',(row['id'],positions[i],*pose,json.dumps(row['attachment'])))
 db.executemany('insert into motif_placement values(?,?)',[(positions[i],key) for i,key in bound.items()])
 db.executemany('insert into motif_room values(?,?)',[(shell,k)for k,names in links.items()for shell in names])

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--project',type=Path)
 parser.add_argument('--atlas',type=Path,default=Path('atlas'))
 args=parser.parse_args()
 data=site_plan('motifs.json')
 city=json.loads((args.atlas/'city.json').read_text())
 rooms=json.loads((args.atlas/'rooms/index.json').read_text())
 bound,links,hooks=bind(data,city,{r['shell']for r in rooms.values()},args.project)
 print(len(links),'decisions',len(bound),'placements',sum(map(len,links.values())),'room associations',hooks)
