"""Portable city survey. All positions are survey metres, +X east +Y north +Z up."""
import json,math,sqlite3,hashlib,gzip,re,csv,os
from collections import Counter
from pathlib import Path
import numpy as np
from scrutiny import build_hash
def load(path):return json.loads(Path(path+'.json').read_text())
def dump(o):return json.dumps(o,separators=(',',':'),allow_nan=False)
def ident(key):return hashlib.sha256(key.encode()).hexdigest()[:16]
def slug(name):return re.sub('[^a-z0-9]+','-',name.lower().replace(' -1',' west')).strip('-')
def index_daylight(db,source=Path('survey/daylight.json'),atlas=Path('atlas')):
 """Bind local opening coordinates to stable room slots without changing review status."""
 source,atlas=Path(source),Path(atlas)
 if not source.exists() and not source.is_symlink():return
 from room_review import revision
 def checked_pairs(pairs):
  values=dict(pairs)
  if len(values)!=len(pairs):raise ValueError('Duplicate daylight or room field')
  return values
 def read(path):
  return json.loads(path.read_text(),object_pairs_hook=checked_pairs)
 data=read(source)
 if (not isinstance(data,dict) or type(data.get('schema')) is not int or data['schema']!=1
     or not isinstance(data.get('rooms'),dict) or not isinstance(data.get('pieces',{}),dict)):
  raise ValueError('Unknown daylight survey format')
 if 'exteriorSignature' in data:
  from daylight import exterior_signature
  if data['exteriorSignature']!=exterior_signature(atlas):
   raise ValueError('Stale daylight exterior signature')
 trials={shell:(slot,brief) for shell,slot,brief in db.execute('SELECT shell,slot,brief FROM interior_trial')}
 index=read(atlas/'rooms/index.json')
 active={r['shell']:r for r in index.values()}
 if (not active or len(active)!=len(index) or set(active)!=set(data['rooms']) or set(active)!=set(trials)
     or len(trials)!=db.execute('SELECT count(*) FROM interior_trial').fetchone()[0]):
  raise ValueError('Daylight survey must cover the current room set')
 rooms=[];openings=[]
 for shell,room in data['rooms'].items():
  r=active[shell]
  if (not re.fullmatch('[A-Za-z0-9_-]+',shell) or not isinstance(room,dict)
      or room.get('shell')!=shell or (r['slot'],r['brief'])!=trials[shell]
      or room.get('slot')!=r['slot'] or room.get('revision')!=r['revision']
      or r['revision']!=revision(atlas/'rooms'/shell)):
   raise ValueError('Stale daylight room, slot or revision for '+shell)
  if not isinstance(room.get('openings'),list):raise ValueError('Missing daylight openings for '+shell)
  rooms.append((shell,r['slot'],r['revision'],dump({k:v for k,v in room.items() if k!='openings'})))
  seen=set()
  for seq,item in enumerate(room['openings']):
   point=item.get('position') if isinstance(item,dict) else None
   if (not isinstance(point,list) or len(point)!=3 or not all(type(x) in (int,float) and math.isfinite(x) for x in point)
       or type(item.get('id')) not in (int,str) or item['id']=='' or item['id'] in seen
       or not all(isinstance(item.get(k),str) and item[k] for k in ('role','state'))):
    raise ValueError('Invalid or duplicate daylight opening in '+shell)
   seen.add(item['id'])
   openings.append((shell,seq,item['id'],item['role'],item['state'],*point,dump(item)))
 totals=data.get('totals',{})
 counts=dict(rooms=len(rooms),openings=len(openings),states=dict(Counter(o[4] for o in openings)))
 if not isinstance(totals,dict) or any(k in totals and totals[k]!=v for k,v in counts.items()):
  raise ValueError('Stale daylight survey totals')
 header={k:v for k,v in data.items() if k!='rooms'}
 if 'pieces' in header:header['pieces']={}
 db.execute('INSERT INTO meta VALUES (?,?)',('daylight',dump(header)))
 db.execute('CREATE TABLE daylight_room(shell TEXT PRIMARY KEY,slot UNIQUE REFERENCES interior_trial(slot),revision,details_json)')
 db.execute('CREATE TABLE daylight_opening(shell REFERENCES daylight_room,seq,id,role,state,x,y,z,details_json,PRIMARY KEY(shell,id),UNIQUE(shell,seq))')
 db.execute('CREATE TABLE daylight_piece(piece TEXT PRIMARY KEY,details_json)')
 db.executemany('INSERT INTO daylight_room VALUES (?,?,?,?)',rooms)
 db.executemany('INSERT INTO daylight_opening VALUES (?,?,?,?,?,?,?,?,?)',openings)
 db.executemany('INSERT INTO daylight_piece VALUES (?,?)',((k,dump(v)) for k,v in data.get('pieces',{}).items()))

def index_ground(db,source=Path('survey/ground-dressing.json')):
 """Bind fixed paving stock to its surveyed space and actual, pre-fitting beds.

 Bed samples can lie on a different grade from the zone's designated arrival.
 They do not promote hidden foundations to the paving survey's exposed layer.
 """
 source=Path(source)
 expected={i for i, in db.execute("SELECT ordinal FROM placement WHERE section LIKE 'Ground %'")}
 if not source.exists() and not source.is_symlink():
  if expected:raise ValueError('Missing ground-dressing survey for fitted spaces')
  return
 from ground_fittings import KIT
 import shapely as sh
 ledger=json.loads(source.read_text())
 if not isinstance(ledger,dict) or not isinstance(ledger.get('placements'),list):
  raise ValueError('Invalid ground-dressing survey')
 hosts={label:(key,kind) for label,key,kind in db.execute('SELECT label,id,kind FROM host')}
 spaces={key:json.loads(desc) for key,desc in db.execute("SELECT id,description_json FROM host WHERE kind='space'")}
 shapes={k:sh.geometry.shape(v['geometry']).buffer(0) for k,v in spaces.items()}
 seen=set();fittings=[];beds=[]
 def number(x):return type(x) in (int,float) and math.isfinite(x)
 for item in ledger['placements']:
  if not isinstance(item,dict):raise ValueError('Invalid ground fitting')
  i=item.get('placement');slot=item.get('slot');k=item.get('key');zone=item.get('zone')
  if (type(i)!=int or i not in expected or not isinstance(slot,str) or slot in seen
      or not isinstance(k,str) or k not in KIT or not isinstance(zone,str)):
   raise ValueError(('Stale or duplicate ground fitting',slot,i))
  expected.remove(i);seen.add(slot)
  pid,host,section,piece,x,y,z,a,u,v,w=db.execute(
      'SELECT id,host,section,piece,x,y,z,yaw,sx,sy,sz FROM placement WHERE ordinal=?',(i,)).fetchone()
  pose=item.get('pose')
  if (section!='Ground '+zone or hosts.get(section)!=(host,'space') or piece!=k or (u,v,w)!=(1,1,1)
      or not isinstance(pose,list) or len(pose)!=4 or not all(map(number,pose)) or pose!=[x,y,z,a]):
   raise ValueError(('Wrong ground fitting pose or space',slot))
  radius,delta,margin=(item.get(name) for name in ('radius','delta','margin'))
  mesh=KIT[k];role=mesh['kind'];context=item.get('context')
  if (not all(map(number,(radius,delta,margin))) or radius!=mesh['radius']
      or not 0<=delta<=mesh['max_delta'] or margin<0):
   raise ValueError(('Invalid ground fitting clearance',slot))
  # The planner's margin is spare room *after* its 35 mm bedding allowance.
  reach=radius+.035
  point=sh.Point(x,y);shape=shapes[host]
  if not shape.covers(point) or shape.boundary.distance(point)+1.e-6<reach+margin:
   raise ValueError(('Ground fitting outside surveyed space',slot))
  match=re.fullmatch(r'(kerb|wall|edge)/(.+?)/([0-9]+)(?:/(-?1))?/([0-9]+)',slot)
  if not match:raise ValueError(('Invalid ground fitting address',slot))
  source_kind,label,step,side,_=match.groups()
  corner=role=='guard'
  if ((side is not None)!=(source_kind=='kerb') or (corner and source_kind!='wall')
      or context!=('corner' if corner else source_kind)):
   raise ValueError(('Wrong ground fitting context',slot))
  if source_kind=='kerb':
   label='Route '+label
   anchor=hosts.get(label)
   if not anchor or anchor[1]!='road' or not db.execute(
       'SELECT 1 FROM segment WHERE route=? AND step=?',(anchor[0],int(step))).fetchone():
    raise ValueError(('Unknown fitted road segment',slot))
   location=f"along {label[6:]} segment {int(step)+1}"
  elif source_kind=='wall':
   anchor=hosts.get(label)
   if not anchor or anchor[1]!='building' or int(step)>3:raise ValueError(('Unknown fitted wall',slot))
   location=f"at the {('front','right','rear','left')[int(step)]} wall of {label}"
  else:
   if label!=zone:raise ValueError(('Wrong yard edge',slot))
   anchor=hosts[section];location='on the edge of '+zone
  purpose={'guard':'Protect the masonry corner from passing wheels',
           'drain':'Collect surface runoff','cover':'Mark a covered inspection point'}[role]
  reason=item.get('reason',purpose+' '+location)
  if not isinstance(reason,str) or not reason.strip():raise ValueError(('Missing fitting purpose',slot))
  support=item.get('support')
  if (not isinstance(support,list) or not support or any(type(j)!=int or not 0<=j<i for j in support)
      or len(support)!=len(set(support))):
   raise ValueError(('Invalid bedding references',slot))
  links=[]
  for j in support:
   bed=db.execute('''SELECT id,piece FROM placement WHERE ordinal=?
       AND lo_x<=? AND hi_x>=? AND lo_y<=? AND hi_y>=? AND lo_z<=? AND hi_z>=?''',
       (j,x+reach,x-reach,y+reach,y-reach,z+.001,z-delta-.001)).fetchone()
   if not bed or not (bed[1].startswith(('Lane','Yard')) or bed[1]=='Apron'):
    raise ValueError(('Wrong fitting bed',slot,j))
   links.append(bed[0]);beds.append((slot,bed[0]))
  record=dict(item,id=pid,anchor=anchor[0],reason=reason,role=role,beds=links)
  spaces[host].setdefault('groundFittings',[]).append(record)
  fittings.append((slot,pid,host,anchor[0],role,context,reason,x,y,z,a,radius,delta,margin,dump(record)))
 if expected:raise ValueError(('Ground-dressing ledger incomplete',sorted(expected)))
 db.execute('''CREATE TABLE ground_fitting(slot TEXT PRIMARY KEY,placement UNIQUE REFERENCES placement,
   host REFERENCES host,anchor REFERENCES host,role,context,reason,x,y,z,yaw,radius,delta,margin,details_json)''')
 db.execute('''CREATE TABLE ground_support(slot REFERENCES ground_fitting,bed REFERENCES placement,
   PRIMARY KEY(slot,bed))''')
 db.executemany('INSERT INTO ground_fitting VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',fittings)
 db.executemany('INSERT INTO ground_support VALUES (?,?)',beds)
 db.executemany('UPDATE host SET description_json=? WHERE id=?',
     ((dump(desc),key) for key,desc in spaces.items() if 'groundFittings' in desc))
 header={k:v for k,v in ledger.items() if k!='placements'}
 header.update(count=len(fittings),units='metres, yaw radians',margin='surplus beyond radius plus 0.035 m',
               delta='highest minus lowest sampled bed elevation')
 db.execute('INSERT INTO meta VALUES (?,?)',('ground-dressing',dump(header)))

def make():
 city=load('atlas/city');site=load('survey/district');blocks=load('survey/blocks')
 review=load('Review/scrutiny');register=load('Review/register')
 revision=build_hash()
 if review['totals']['revision']!=revision or any(row['revision']!=revision for row in register.values()):raise ValueError('Rebuild scrutiny and register before indexing')
 db=sqlite3.connect(':memory:')
 db.executescript("""
 PRAGMA foreign_keys=ON;
 PRAGMA user_version=2;
 CREATE TABLE meta(k TEXT PRIMARY KEY,v);
 CREATE TABLE host(id TEXT PRIMARY KEY,label UNIQUE,kind,x,y,z,yaw,levels,description_json);
 CREATE TABLE joinery(a REFERENCES host,b REFERENCES host,relation,via,PRIMARY KEY(a,b,via));
 CREATE TABLE piece(name TEXT PRIMARY KEY,triangles,lod_triangles,materials_json,collision_json);
 CREATE TABLE placement(id TEXT PRIMARY KEY,ordinal UNIQUE,host REFERENCES host,section,piece REFERENCES piece,x,y,z,yaw,sx,sy,sz,lo_x,lo_y,lo_z,hi_x,hi_y,hi_z);
 CREATE TABLE socket(placement REFERENCES placement,ordinal,role,x,y,z,yaw,PRIMARY KEY(placement,ordinal));
 CREATE TABLE reservation(slot TEXT PRIMARY KEY,ref_key UNIQUE,placement REFERENCES placement,signature,role,proxy,object_json,actor_json,details_json);
 CREATE TABLE interaction(slot TEXT PRIMARY KEY,ref_key UNIQUE,placement UNIQUE REFERENCES placement,signature,role,host REFERENCES host,owner,stock_id,target,allocation);
 CREATE TABLE service(seq INTEGER PRIMARY KEY,service,category,policy,host REFERENCES host,emblem);
 CREATE TABLE sign(placement PRIMARY KEY REFERENCES placement,host REFERENCES host,emblem REFERENCES piece);
 CREATE TABLE segment(route REFERENCES host,step,ax,ay,az,bx,by,bz,length,grade,PRIMARY KEY(route,step));
 CREATE TABLE destination(name TEXT,mode TEXT,origin,walkable,x,y,z,error,metres,path_json,PRIMARY KEY(name,mode));
 CREATE TABLE corridor(name,mode,continuous,worst_offset,details_json,PRIMARY KEY(name,mode));
 CREATE TABLE paving(space REFERENCES host,placement REFERENCES placement,layer,hits,low,high,x,y,z,arrival,PRIMARY KEY(space,placement,layer));
 CREATE TABLE candidate(host REFERENCES host,purpose,basis,x,y,z,yaw,status);
 CREATE TABLE subject(id TEXT PRIMARY KEY,name,kind,x,y,z,approved);
 CREATE TABLE membership(subject REFERENCES subject,placement REFERENCES placement,PRIMARY KEY(subject,placement));
 CREATE TABLE inspection(subject REFERENCES subject,view,status,captures,inspections,retests,grid,issues_json,findings,pose_json,PRIMARY KEY(subject,view));
 CREATE TABLE cost(view TEXT PRIMARY KEY,near_triangles,near_shapes,lod_triangles,lod_source_shapes);
 CREATE TABLE interior(id TEXT PRIMARY KEY,host REFERENCES host,entry REFERENCES interaction,mode,registration_json,status);
 CREATE TABLE room(id TEXT PRIMARY KEY,interior REFERENCES interior,floor,purpose,boundary_json,ceiling,subject REFERENCES subject);
 CREATE TABLE passage(id TEXT PRIMARY KEY,from_room REFERENCES room,to_room REFERENCES room,door REFERENCES interaction,return_id REFERENCES passage,landing_json,clearance_json);
 CREATE TABLE marker(id TEXT PRIMARY KEY,host REFERENCES host,room REFERENCES room,role,x,y,z,yaw,owner,usage_json);
 CREATE INDEX by_host ON placement(host);
 CREATE INDEX by_piece ON placement(piece);
 CREATE INDEX by_role ON socket(role);
 CREATE VIEW fixture AS SELECT p.host,p.piece,s.* FROM socket s JOIN placement p ON p.id=s.placement WHERE s.role IN ('lamp','window','storage','activate','boarding','trap','cabin','through','pull','sound','notice1','notice2','notice3','notice4','notice5','notice6');
 CREATE VIEW access AS SELECT i.*,p.x,p.y,p.z,p.yaw FROM interaction i JOIN placement p ON p.id=i.placement;
 CREATE VIEW unresolved AS SELECT subject,view,status,inspections,issues_json FROM inspection WHERE status!='pass';
 CREATE VIEW neighbourhood AS SELECT a AS host,b AS neighbour,relation,via FROM joinery UNION ALL SELECT b,a,relation,via FROM joinery;
 """)
 def put(table,*values):
  db.execute('insert into '+table+' values ('+','.join('?'*len(values))+')',values)
 for k,v in dict(schema=2,build=revision,coordinates='metres from Gideon. X east, Y north, Z above water. Positive yaw CCW radians, front local -Y. Export 70 units/m, reverse yaw.',pins=dump(load('survey/plan')['pins']),source='Exterior design and simulation. No allocated game records. Candidates need authoring and path verification.',services='project' if Path('Review/services.json').exists() else 'unavailable').items():put('meta',k,v)
 ids={}
 def host(label,kind,point,desc,a=None,n=None):
  key=kind+'/'+slug(label);ids[label]=key
  put('host',key,label,kind,*point,a,n,dump(desc))
  return key
 def suggest(key,role,source,p):
  put('candidate',key,role,source,*p[:3],p[3] if len(p)>3 else None,'proposal only')
 homes=site['homes'];lodges=[]
 for h in homes:
  name=h['name'];key=host(name,'building',h['centre'],h,h['yaw'],h['levels'])
  if name.startswith('Reed lodge'):lodges.append(h)
  for x,y,z,a in h['doors']:suggest(key,'approach','door outward offset 0.97 m',[x+.97*math.sin(a),y-.97*math.cos(a),z,a])
 for b in load('survey/fleet'):
  key=host(b['name'],'vessel',b['centre'],b)
  for k in ['landing','boarding']:
   if k in b:suggest(key,k,'moored vessel',b[k])
 for w in blocks['wings']:
  pg=w['footprint'];key=host(w['name'],'wing',[sum(v[i] for v in pg)/len(pg) for i in [0,1]]+[w['z']],w,None,w['levels'])
  for label in w['hosts']:put('joinery',ids[label],key,'adjoins',w['name'])
 numbered={i+(i>=42):h['name'] for i,h in enumerate(homes)}
 for a,b in set(map(tuple,blocks['links'])):
  if not any(w['ends']==[a,b] for w in blocks['wings']):put('joinery',ids[numbered[a]],ids[numbered[b]],'party wall','direct')
 layers=load('survey/zone-surfaces')
 if layers['revision']!=revision:raise ValueError('Rebuild named paving survey before indexing')
 surfaces={v['name']:v for v in layers['zones']}
 for z in load('survey/spaces')['zones']:
  z['surface']=surfaces[z['name']]
  z['authoredCentre']=z['centre']
  z['centre']=z['surface']['arrival']
  key=host('Ground '+z['name'],'space',z['centre'],z)
  suggest(key,'scene survey',z['purpose'],z['centre'])
 for typ,lines in [('road',site['roads']),('boardwalk',load('survey/walks'))]:
  for name,path in lines.items():
   # A road can share its name with the fort. Keep both namespaces.
   key=host('Route '+name,typ,path[0],dict(name=name,points=path))
   for i,(a,b) in enumerate(zip(path,path[1:])):
    put('segment',key,i,*a,*b,math.dist(a,b),(b[2]-a[2])/math.dist(a[:2],b[:2]))
    suggest(key,'approach waypoint' if 'Giovesse' in name else 'patrol waypoint',name+' turn '+str(i),a)
   suggest(key,'approach waypoint' if 'Giovesse' in name else 'patrol waypoint',name+' end',path[-1])
 boxes={}
 geo=np.memmap('atlas/city0.bin',dtype='<f4',mode='r').reshape(-1,8)
 for k,p in city['pieces'].items():
  put('piece',k,*[sum(n//3 for _,_,n in p[l]) for l in ['0','1']],dump([m for m,i,n in p['0']]),dump(p['hulls']))
  parts=[]
  for _,i,n in p['0']:
   v=geo[i//32:i//32+n,:3]
   if n:parts.extend([v.min(0),v.max(0)])
  if not parts:parts=[[0.,0.,0.]]
  boxes[k]=(np.min(parts,axis=0),np.max(parts,axis=0))
 positions=[];seq=Counter();slots=Counter()
 for i,(k,x,y,z,a,g,u,v,w) in enumerate(city['layout']):
  if g not in ids:host(g,'assembly',[x,y,z],{'datum':'first instance'})
  owner=ids[g]
  if g=='Saxhleel' and k in ('Trestle','Leaf','Saxhleel','Ivy','EndTie'):
   h=min(lodges,key=lambda r:math.dist([x,y],r['centre'][:2]))
   if math.dist([x,y],h['centre'][:2])<5:owner=ids[h['name']]
  seq[owner,k]+=1;key=owner+'/'+k+'/'+str(seq[owner,k]);positions.append(key)
  c=math.cos(a);s=math.sin(a);R=np.array([[c*u,-s*v,0],[s*u,c*v,0],[0,0,w]])
  def world(pt):return (R@pt+[x,y,z]).tolist()
  lo,hi=boxes[k];center=world((lo+hi)*.5);radius=np.abs(R)@((hi-lo)*.5)
  put('placement',key,i,owner,g,k,x,y,z,a,u,v,w,*(center-radius).tolist(),*(center+radius).tolist())
  for j,(role,X,Y,Z,b) in enumerate(city['pieces'][k]['sockets']):
   if role=='light':role='lamp' if k.startswith(('Saddle','LeanTo','WallLoft')) or k in ('WallLamp','RimArch','ProcessionLamp') else 'window'
   direction=R@[math.sin(b),-math.cos(b),0]
   put('socket',key,j,role,*world([X,Y,Z]),math.atan2(direction[0],-direction[1]))
  if k.startswith('Mark'):put('sign',key,owner,k)
  if k=='Throat' and g!='Giovesse':suggest(owner,'guard survey','gate centre, keep passage clear',[x,y,z,a])
  if k in ('Leaf','Casement','Hatch','WicketLeafL','WicketLeafR'):
   # A swing leaf is a same-cell door with no interior.
   role={'Leaf':'entry','Casement':'gallery','Hatch':'trap','WicketLeafL':'swing','WicketLeafR':'swing'}[k]
   stub=g+'/'+role;slots[stub]+=1;slot=stub+'.'+str(slots[stub])
   sig='DOOR'
   put('interaction',slot,'gideon/'+ident(slot),key,sig,role,owner,None,None,None,'unallocated')
   if sig=='DOOR' and k not in ('Casement','WicketLeafL','WicketLeafR'):
    mode='dungeon' if g=='Giovesse' else 'undercroft' if g in ('West arena yard','Watch') else 'ship' if owner.startswith('vessel/') else 'building'
    put('interior','reservation/'+slot,owner,slot,mode,None,'reserved connection only')
 if Path('Review/services.json').exists():
  report=load('Review/services')
  for r in report['gideon']:
   put('service',r['seq'],r['service'],report['canonical'][r['service']],r['policy'],ids.get(r['publicHost']),r['option'])
 for mode in ['collision','render']:
  for k,r in load('Review/nav-'+mode).items():put('destination',k,mode,r['group'],r['passable'],*r['aim'],r['error'],r['distance'],dump(r['path']))
  for k,r in load('Review/direct-'+mode).items():put('corridor',k,mode,r['continuous'],r['worstOffset'],dump(r))
 views=load('survey/checks')
 for key,r in register.items():
  item=review['items'][key]
  put('subject',key,r['label'],r['kind'],*r['point'],item['approved'])
  for idx in set(r['placements']):put('membership',key,positions[idx])
  for t in item['views']:put('inspection',key,t['view'],t['status'],t['renders'],t['inspections'],t['retests'],t['grid'],dump(t['issues']),t['findings'],dump(views[t['view']]))
 for r in csv.DictReader(open('Review/views-cost.csv')):put('cost',r['view'],*[int(r[k]) for k in ['nearTris','nearShapes','distantSourceTris','distantSourceShapes']])
 for name,zone in surfaces.items():
  for layer in ('top','foundations'):
   for measure in zone[layer]:
    i=measure['placement']
    if city['layout'][i][0]!=measure['key']:raise ValueError(('Wrong pavement owner',name,i))
    put('paving',ids['Ground '+name],positions[i],layer,measure['hits'],measure['low'],measure['high'],*measure['nearest'],int(layer=='top' and i==zone['arrivalPlacement']))
 index_ground(db)
 import interiors,reservations
 interiors.index(db)
 index_daylight(db)
 from motifs import index as index_motifs
 shell_index=Path("atlas/rooms/index.json")
 shells={r["shell"] for r in json.loads(shell_index.read_text()).values()} if shell_index.is_file() else None
 index_motifs(db,city,positions,shells)
 import banner_register
 banner_register.index(db,city,positions,shells)
 from signfit import index as index_sign_fit
 index_sign_fit(db,positions)
 for r in reservations.write(city):
  put('reservation',r['slot'],r['id'],positions[r['placement']],r['sig'],r['role'],r['proxy'],dump(r['position']),dump(r['actor']),dump(r))
 for item in load('survey/backing'):
  put('joinery',ids[item['house']],ids['Upper terraces'],'retaining gallery',item['key'])
 for item in load('survey/arena')['joins']:
  for house in item['hosts']:put('joinery',ids[house],ids['Arena'],'rim bearing',item['key'])
 put('joinery',ids['Giovesse hut 1'],ids['Giovesse hut 2'],'party wall','Giovesse scarp')
 for j in range(1,4):put('joinery',ids['Giovesse hut '+str(j)],ids['Ground Giovesse common'],'opens onto','court steps')
 db.commit()
 assert db.execute('pragma integrity_check').fetchone()==('ok',) and not db.execute('pragma foreign_key_check').fetchall()
 assert db.execute('select count(distinct placement) from membership').fetchone()[0]==len(positions)
 assert not db.execute("select * from service where policy='hidden' and (host is not null or emblem is not null)").fetchall()
 assert db.execute('select count(*) from inspection left join cost using(view) where cost.view is null').fetchone()[0]==0
 out=Path('survey/index');out.mkdir(exist_ok=True)
 stats={n:db.execute('select count(*) from '+n).fetchone()[0] for n, in db.execute("select name from sqlite_master where type='table'")}
 blob=gzip.compress(db.serialize(),compresslevel=7,mtime=0)
 (out/'city.sqlite.gz').write_bytes(blob)
 (out/'summary.json').write_text(json.dumps(dict(revision=revision,sha256=hashlib.sha256(blob).hexdigest(),tables=stats,review=review['totals']),indent=2)+'\n')
 with (out/'hosts.tsv').open('w') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  w.writerow('key label east north up levels pieces interactions'.split())
  w.writerows(db.execute('select h.id,label,round(h.x,2),round(h.y,2),round(h.z,2),coalesce(levels,0),count(p.id),count(i.slot) from host h left join placement p on p.host=h.id left join interaction i on i.placement=p.id group by h.id order by h.id'))
 print(stats,len(blob))
if __name__=='__main__':make()
