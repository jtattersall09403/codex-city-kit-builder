"""Join street runs to surveyed street axes and compile the resulting site from source."""
from pathlib import Path
import argparse, hashlib, json, math, tempfile, os
import numpy as np
import shapely as sh
import compose, footway, lanes, finish_choice
from roomkit import bake, check, valid, write

def design(spec):
 """Author in metres east/north. A positive flank is left facing down the street."""
 valid(spec['name'])
 axes={};houses={};polys={};views={};stations={};routes={};site=list(spec.get('site',[]))
 z=float(spec.get('datum',0));check(math.isfinite(z),'invalid datum')
 for street in spec['streets']:
  key=valid(street['id']);check(key not in axes,'repeated axis',key)
  a,b=np.array(street['axis'],float)
  width=street['width'];length=math.dist(a,b)
  check(a.shape==b.shape==(2,) and np.isfinite([*a,*b,width]).all() and width>=2.1 and length>3,'bad axis',key)
  u=(b-a)/length;v=np.array([-u[1],u[0]])
  axes[key]=dict(axis=[[*a,z],[*b,z]],width=width)
  stations.setdefault('arrival',[*(a+u),z]);stations[key+'Start']=[*(a+u),z];stations[key+'End']=[*(b-u),z]
  routes[key]=[stations[key+'Start'],stations[key+'End']]
  views[key]=[[*(a+u*.7+v*.24),z+1.63],[*(a+u*min(11,length)),z+2.95],22]
  views[key+'Return']=[[*b,z+1.65],[*(b-u*min(11,length)),z+2.82],22]
  for run in street.get('runs',[]):
   name=valid(run['id']);side=run['side'];d=run['depth']
   check(side in (-1,1) and type(side)==int,'flank must be +1 or -1')
   plots=run['plots'];w=sum(p['width'] for p in plots)*3.2
   start=run.get('offset',(length-w)/2)
   if start< -1e-6 or start+w>length+1e-6:
    import street_turn
    street_turn.extension(spec,run,start,start+w-length)
   inner=width/2+1.38
   center=a+u*(start+w/2)+v*side*(inner+d*1.6)
   angle=math.degrees(math.atan2(side*u[1],side*u[0]))
   floor=z+footway.RISE
   params=dict(depth=d,plots=[dict(p,raised=True) for p in plots])
   site.append(dict(id=name,recipe='row',parameters=params,pose=[*center,floor,angle]))
   t=-w/2
   for p in plots:
    host=name+'/'+valid(p['name']);half=p['width']*1.6
    check(host not in houses,'duplicate site address',host)
    c=center+(t+half)*u*side;t+=2*half
    outline=[list(c+side*(i*half*u+j*1.6*d*v)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    polys[host]=sh.Polygon(outline)
    slot=p.get('entry',p['width']//2)
    edge=c-side*v*d*1.6+u*side*((slot+.5)*3.2-half)
    threshold=[*edge,floor]
    outward=-side*v
    front=host.replace('/','__')
    station=[*(edge+outward*.81),floor-.134]
    road=[*(edge+outward*inner),z]
    stations[host]=station
    routes[host]=[road,[*(edge+outward*1.14),z+.105],station]
    views[front]=[[*(edge+outward*(width+.48)),z+1.61],[*edge,z+2.87],22]
    views[front+'Sill']=[[*(edge+outward*2.76+u*side*1.04),z+1.61],[*edge,z+1.29],30]
    houses[host]=dict(street=key,bounds=outline,centre=[*c,floor],yawDegrees=angle,
        door=threshold,approach=station,outward=outward.tolist(),service=p.get('shop',{}).get('service','home'),
        bays=[p['width'],d],levels=p['levels'],loadSlot=host+'/entry.1')
 check(axes,'expected at least one street')
 for key,poly in polys.items():
  for other,q in polys.items():
   if other<key:check(poly.intersection(q).area<1e-5,'overlapping plots',key,other)
  for name,street in axes.items():
   check(poly.distance(sh.LineString(street['axis']))>=street['width']/2+1.38-1e-6,'cross street impinges',key,name)
 turns={}
 if spec.get('turns'):
  import street_turn
  turns=street_turn.connect(spec['turns'],houses,axes,site,polys,views,stations,routes)
 plan=dict(site=site,definitions=spec.get('definitions',{}))
 import roadway
 roadway.laid.clear()
 rows=compose.compile_plan(plan)
 # Every laid route brings its stations, both flanks in both directions and its landings.
 routed={}
 for name,report in roadway.laid.items():
  key=name.replace('/','__')
  for flank,points in roadway.walks(report['stations'],report['width'],report['crossings']).items():
   routes[f'{key}__{flank}']=points;routes[f'{key}__{flank}Return']=points[::-1]
  stations[key+'Start'],stations[key+'End']=routes[key+'__centre'][0],routes[key+'__centre'][-1]
  routed[key]=report
 if 'finishes' in spec:
  plan['finishes']=finish_choice.validate(spec['finishes'],{r[0] for r in rows})
 for host,h in houses.items():
  doors=[p for p in rows if p[5]==host and p[0]=='Leaf']
  check(len(doors)==1,'door count',host)
  k,x,y,e,r,*_=doors[0]
  check(math.dist([x+.103*math.sin(r),y-.103*math.cos(r),e],h['door'])<.0001,'sill fit',host)
  h['leaf']=[x,y,e,r]
  check(math.dist([math.sin(r),-math.cos(r)],h['outward'])<1e-6,'reversed leaf',host)
 for name,pose in spec.get('views',{}).items():
  check(valid(name) not in views,'duplicate camera',name)
  views[name]=pose
 return rows,plan,dict(name=spec['name'],datum=z,streets=axes,houses=houses,stations=stations,paths=routes,**({'turns':turns} if turns else {}),**({'routes':routed} if routed else {})),views

def registry(rows):
 import base_stock, blocks, landmarks, streetcraft, fittings, hamlet, chapel, port, civic, boats, marshboats, paving
 import promenade, outpost_parts, keep_parts, reedcourt, terrace_parts, returns, quaywork
 import records,heraldry
 lib=base_stock.lib.copy()
 records.register(lib)
 lib['MarkTopal']=heraldry.topal_factor
 for fn in (promenade.register,landmarks.install,blocks.register,footway.register,streetcraft.register,fittings.fit,hamlet.register_parts,chapel.register,civic.register_parts,port.register_parts,boats.register_parts,marshboats.register_parts,terrace_parts.register,returns.register,outpost_parts.register_parts,keep_parts.register_parts,reedcourt.register_parts,quaywork.register_parts):fn(lib)
 for k in ('Belvedere','Throat','Bastion','Curtain'):
  def fit(f,k=k,model=lib[k]):model(f);base_stock.fit_defences(k,f)
  lib[k]=fit
 import re,roofing
 depths=[int(m[1]) for key,*_ in rows if (m:=re.fullmatch('Dormer(?:Pan|Pitch|Hip|End)([1-9][0-9]?)',key))]
 if depths:roofing.register_dormers(lib,max(depths))
 lib.update(compose.variants(rows,lib))
 return lib

def pavement(lib,rows,data):
 roads={k:v['axis'] for k,v in data['streets'].items()}
 def width(k):return data['streets'][k]['width']
 def grade(x,y):
  d=np.minimum.reduce([sh.distance(sh.points(x,y),sh.LineString(path))-width(k)/2 for k,path in roads.items()])
  return d,np.full_like(x,data['datum'])
 def put(*a):rows.append([*a,1,1,1])
 extensions=[sh.Polygon(t['apron']).buffer(.012,join_style='mitre') for t in data.get('turns',{}).values()]
 lanes.install(lib,put,roads,width,grade,sh.Polygon(),extensions=extensions,flat=(),detailed=lambda x,y:True)

def distant_roofs(spec,rows,*,fired_roofs=False):
 import roofing
 requested=spec.get('firedRoofs',False)
 check(type(requested) is bool and type(fired_roofs) is bool,'firedRoofs must be boolean')
 if not (requested or fired_roofs):return None
 check(os.getenv('KIT_PROFILE')=='game','firedRoofs requires KIT_PROFILE=game')
 return sorted(roofing.fired_roof_keys(rows))

def outbound(data):
 """The laid routes as survey/outbound.json, the record review/route_walk.py sweeps."""
 routes=data.get('routes',{})
 return dict(routes={k:dict(stations=r['stations'],width=r['width']) for k,r in routes.items()},
             crossings={k:r['crossings'] for k,r in routes.items()},piers={},walls={})

# Moored hulls a site plan can place through the berth, slip and landing recipes, as the Gideon fleet records them.
HULLS={'Coaster':('coaster',17.6,4.8,.95),'Lighter':('lighter',12.89,3.66,1.53),'TwinDeck':('visiting twin canoe',10.25,4.782,.337)}

def fleet(rows):
 """survey/fleet.json for every moored hull in the rows, in the shape boats.launch and portcraft.install write."""
 from portcraft import CRAFT
 groups={}
 for r in rows:groups.setdefault(r[5],[]).append(r)
 out=[]
 for name,own in groups.items():
  keys={r[0]:r for r in own}
  hull=next((r for r in own if r[0] in HULLS or r[0] in CRAFT),None)
  if hull is None:continue
  k,x,y,z,a=hull[:5]
  if k in HULLS:
   kind,L,B,draft=HULLS[k];boat=dict(name=name,type=kind,centre=[x,y,z],length=L,beam=B,draft=draft)
   if 'Leaf' in keys:boat['door']=keys['Leaf'][1:5]
  else:
   L,B,draft=CRAFT[k];boat=dict(name=name,type=k,centre=[x,y,z],yaw=a,length=L,beam=B,draft=draft)
   if 'LowStage' in keys:
    # portcraft.landing: the stage origin is the group origin, its last tread 1.48 m out at 0.468 m.
    s=keys['LowStage'];boat['stage']=[s[1]-1.48*math.sin(s[4]),s[2]+1.48*math.cos(s[4]),s[3]-1.02+.468]
   elif 'Slip' in keys:
    # waterside.reedberth: the slip head lies on the hull's local +Y, the landing 5.78 m back from it.
    s=keys['Slip'];reach=math.dist(s[1:3],(x,y));t=(reach-5.78)/reach
    boat['landing']=[x+(s[1]-x)*t,y+(s[2]-y)*t,z+.462]
   else:continue
  out.append(boat)
 return out

def arena(spec,rows):
 """plans/arena.json for the one ring a site plan places, with its centre and authored runs."""
 rings=[r for r in rows if r[0]=='Arena']
 if len(rings)!=1:return None
 name=rings[0][5];node=None
 def walk(items,prefix=''):
  nonlocal node
  for item in items:
   path=(prefix+'/'+item['id']).strip('/')
   if path==name:node=item
   if 'use' in item:walk(spec.get('definitions',{}).get(item['use'],[]),path)
   walk(item.get('children',[]),path)
 walk(spec.get('site',[]))
 params=(node or {}).get('parameters',{})
 return dict(centre=rings[0][1:4],walks={},**{k:params[k] for k in ('runs','seating') if k in params},source=name)

def records(spec,rows,data):
 """The site-data files a compiled site holds, by path in the site folder, in the Gideon survey shape.

 survey/district.json carries every address and street; survey/fleet.json and plans/arena.json
 appear only when the plan places a moored hull or a ring. A plan's own `plans` entries are
 written verbatim as plans/NAME.json, the way a city folder's JSON reaches its work folder."""
 homes=[dict(name=k,centre=h['centre'],yaw=math.radians(h['yawDegrees']),bays=h['bays'],levels=h['levels'],doors=[h['leaf']])
        for k,h in data['houses'].items()]
 roads={k:s['axis'] for k,s in data['streets'].items()}
 roads.update({k:r['stations'] for k,r in data.get('routes',{}).items()})
 out={'survey/district.json':dict(homes=homes,roads=roads,pads=[])}
 boats=fleet(rows)
 if boats:out['survey/fleet.json']=boats
 for name,obj in spec.get('plans',{}).items():out[f'plans/{valid(name)}.json']=obj
 ring=arena(spec,rows)
 if ring and 'plans/arena.json' not in out:out['plans/arena.json']=ring
 return out

def compile_site(source,output,walk=False,reference=None,interiors=False,*,fired_roofs=False):
 raw=source.read_bytes();spec=json.loads(raw)
 rows,plan,data,views=design(spec)
 lib=registry(rows);pavement(lib,rows,data)
 import outfalls;outfalls.drain(lib,rows) # a drain under every gutter shoe that lacks one
 selected=distant_roofs(spec,rows,fired_roofs=fired_roofs)
 if selected:
  import roofing
  lib=roofing.fired_distant(lib,selected)
 meta=json.loads(Path('materials/index.json').read_text())
 options=finish_choice.validate(plan.get('finishes',{}),lib,meta)
 output.mkdir(parents=True,exist_ok=False)
 survey=output/'survey';survey.mkdir();review=output/'Review';review.mkdir()
 model,cost=bake(output,lib,rows,meta,interior=False)
 if options:
  finish_choice.apply_index(model,meta,options)
  write(output/'atlas/city.json',model)
  data['finishes']=options
 from signfit import measure
 bearing={k:measure(output/'atlas',i) for i,k in enumerate(('near','far'))}
 write(review/'signfit.json',bearing)
 data['signs']={'count':len(bearing['near']),'reviewRequired':sorted({r['ordinal'] for rows0 in bearing.values() for r in rows0 if not r['ok']})}
 if data['signs']['reviewRequired']:print('Unresolved sign supports',data['signs']['reviewRequired'],flush=True)
 data['sourceSHA256']=hashlib.sha256(raw).hexdigest()
 if reference:
  ref=json.loads((reference/'summary.json').read_text())
  data['reference']=dict(name=ref['name'],source=ref['input'],totals=ref['totals'],
       archiveSHA256=hashlib.sha256((reference/'files.sha256').read_bytes()).hexdigest())
  write(survey/'reference.json',ref)
 data['profile']=os.getenv('SURFACE_DETAIL','assembly')
 # Keep profile as the legacy surface setting. Record the actual mesh options too.
 import leaf_transfer
 data['fabrication']=dict(profile=os.getenv('KIT_PROFILE','source'),surfaceDetail=data['profile'],
                          leafcardsRequested=leaf_transfer.requested(),exteriorLeafcards=leaf_transfer.enabled(model),
                          materialIndexSHA256=hashlib.sha256(Path('materials/index.json').read_bytes()).hexdigest())
 if 'ricecards' in leaf_transfer.requested_keys() or 'ricecards' in leaf_transfer.active(model):
  data['fabrication']['cutoutMaterials']=sorted(leaf_transfer.active(model))
 if selected is not None:data['fabrication']['firedRoofKeys']=selected
 data['geometrySHA256']={name:hashlib.file_digest((output/'atlas'/name).open('rb'),'sha256').hexdigest() for name in ('city0.bin','city1.bin','city.json')}
 data['triangles']=dict(near=cost[0],far=cost[1])
 data['placements']=len(rows)
 for key,obj in [('site',data),('plan',plan),('views',views),('input',spec)]:write(survey/(key+'.json'),obj)
 if data.get('routes'):write(survey/'outbound.json',outbound(data))
 if 'turns' in data:
  write(survey/'blocks.json',dict(wings=[dict(name=k,**v) for k,v in data['turns'].items()]))
 # The generic checks of review/site_checks.py read these, as they read the Gideon survey.
 for name,obj in records(spec,rows,data).items():
  (output/name).parent.mkdir(exist_ok=True);write(output/name,obj)
 import contextlib
 with contextlib.chdir(output):compose.catalogue()
 review_rows=[dict(kind=kind,id=k,accepted=False) for kind,keys in [('street',data['streets']),('building',data['houses']),('turn',data.get('turns',{})),('view',views),('piece',model['pieces']),('material',model['surfaces']),('placement',[str(i) for i in range(len(rows))])] for k in keys]
 write(review/'pending.json',review_rows)
 print(len(data['houses']),'addresses,',len(rows),'placements,',len(views),'views, near/far triangles',cost,flush=True)
 if walk:
  import roomcheck
  passed=True
  with tempfile.TemporaryDirectory() as work:
   driver=roomcheck.recast(Path(work))[1]
   for mode in ('collision','render'):
    tri=roomcheck.geometry(output/'atlas',model,mode)
    result=roomcheck.validate(tri,driver,3,data['stations'],data['paths'],'Settlement')
    write(review/(mode+'.json'),result)
    print(mode,result['issues'],flush=True);passed&=result['ok']
  check(passed,'access check failed, see Review')
 if interiors:
  import housing,clearance
  roomroot=output/'rooms'
  jobs=housing.compile_rooms(rows,data,roomroot,walk=walk)
  import daylight
  daylight.save(survey/'daylight.json',daylight.generate(output/'atlas',roomroot))
  for host,room in jobs.items():
   data['houses'][host]['interior']=dict(shell=room['shell'],slot=room['slot'],revision=room['revision'])
   review_rows.append(dict(kind='interior',id=host,accepted=False))
   for v in room['views']:review_rows.append(dict(kind='interior-camera',id=host+'/'+v,accepted=False))
  write(survey/'site.json',data);write(review/'pending.json',review_rows)
  checks={r['shell']:clearance.inspect(roomroot,r,.003) for r in jobs.values()}
  # This report travels with the site. Resolve its room root relative to the site.
  for row in checks.values():row['root']=roomroot.relative_to(output).as_posix()
  write(review/'clearance.json',checks)
  check(all(row['status']!='blocked' for row in checks.values()),'occupied volume, see Review/clearance.json')
 check(not data['signs']['reviewRequired'],'unresolved sign supports, see Review/signfit.json')
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('source',type=Path);cli.add_argument('output',type=Path)
 cli.add_argument('--walk',action='store_true')
 cli.add_argument('--reference',type=Path)
 cli.add_argument('--interiors',action='store_true')
 cli.add_argument('--fired-roofs',action='store_true',help='Game only. Use fired ceramic on supported distant roofs.')
 args=cli.parse_args()
 compile_site(args.source,args.output,args.walk,args.reference,args.interiors,fired_roofs=args.fired_roofs)
