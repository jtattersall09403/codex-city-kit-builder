"""Camera evidence for independent sites and rooms. No image quality decisions.

Conservative frustum bounds include whole contributing material groups, nearby
supports and likely light blockers. Recalculate on the current scene so that an
object moving into the frame also invalidates a receipt. The broad phase cannot
prove absence of every indirect reflection.
"""
import ast
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import struct

if __package__:
    from . import dependencies
else:
    import dependencies

METHOD='camera-groups-v1'
# New room receipts record only active render dependencies. Never infer
# missing hashes from an older capture or change its comparison method.
ROOM_METHOD='room-groups-v2'



def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


# Earlier receipts stored only the SHA-256 of the complete script. The sole
# rendering change between these two audited sources was an optional frozen
# grazing lamp. Pre-option captures have no frozen radius. Require an exact
# source match, and still recompute all shader, sky and postprocessing inputs.
_LOCK_OPTION='7c7d26ff0ec1c61bbd980fdc5bf67ad9536eb898c042445423d58193c2a86471'
_BEFORE_LOCK='5083b48e23903e59ee941dba20204b9707c39617508bfcbd70c13056ef641a4d'


def prior_renderer(script,settings):
    if script==_LOCK_OPTION and 'radius' not in (settings.get('inspection') or {}):
        return _BEFORE_LOCK
    return None


def room_program(path,graze,grey):
    """Hash the active Python program, excluding documentation and inactive helpers."""
    source=dependencies.render_bytes(path)
    try:
        tree=ast.parse(source)
    except SyntaxError:
        return hashlib.sha256(source).hexdigest()
    if not tree.body:return hashlib.sha256(source).hexdigest()
    class Active(ast.NodeTransformer):
        def visit_If(self,node):
            node=self.generic_visit(node)
            condition=node.test
            if (isinstance(condition,ast.Attribute) and isinstance(condition.value,ast.Name)
                and condition.value.id=='args' and condition.attr in ('graze','clay')):
                active=graze if condition.attr=='graze' else grey
                return node.body if active else node.orelse
            return node

        def visit_Call(self,node):
            if isinstance(node.func,ast.Attribute) and node.func.attr=='add_argument':
                node.keywords=[kw for kw in node.keywords if not (
                    kw.arg=='help' and isinstance(kw.value,ast.Constant))]
            return self.generic_visit(node)

    tree=Active().visit(tree)
    used={n.id for n in ast.walk(tree) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    for node in list(tree.body):
        if isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str):
            tree.body.remove(node)
        elif (isinstance(node,ast.FunctionDef) and node.name in ('graze','material') and node.name not in used
              and not node.decorator_list and not node.args.kw_defaults
              and all(isinstance(x,ast.Constant) for x in node.args.defaults)):
            tree.body.remove(node)
    return digest(ast.unparse(tree))


def script_path(source,name):
    """Resolve the checked-in split layout and the flat Blender workspace."""
    source=Path(source)
    if source.name=='review' and (source.parent/'viewer'/'roomview.py').is_file():
        return source.parent/('kits/materials' if name=='finish.py' else 'viewer')/name
    return source/name


class Inputs:
    """One cache for a single render batch or register refresh."""
    def __init__(self,source,materials):
        self.source=Path(source)
        self.materials=Path(materials)
        self.cache={}
        self.soil=self.room_soil=None
        self.room_finish=None
        self.finish,self.profiles=dependencies.finish_inputs(script_path(self.source,'finish.py'),stable=True)

    def file(self,path,required=True):
        if path not in self.cache:
            if not path.is_file():
                if required:raise FileNotFoundError(path)
                return None
            if path.name in ('render.py','roomview.py'):
                value=hashlib.sha256(dependencies.render_bytes(path)).hexdigest()
            else:value=file_hash(path)
            self.cache[path]=value
        return self.cache[path]

    def room_inputs(self):
        if self.room_finish is None:
            self.room_finish=dependencies.finish_inputs(script_path(self.source,'finish.py'),stable=True,room=True)
        return self.room_finish

    def surface(self,name,*,active=False):
        if not re.fullmatch(r'[\w-]+',name):raise ValueError('Invalid material name')
        if self.finish is None:raise FileNotFoundError(script_path(self.source,'finish.py'))
        stem=dependencies.source_name(name,self.profiles)
        files=[self.file(self.materials/(stem+s+'.png'),s!='_r') for s in ('','_n','_r')]
        if name in ('leafcards','ricecards'):files.append(self.file(self.materials/(name+'_a.png')))
        if name=='silt':files.append(self.file(self.materials/'earth.png'))
        return digest([(self.room_inputs()[1] if active else self.profiles).get(name),files])

    def renderer(self,room,settings,mode='full',*,active=False):
        path=script_path(self.source,'roomview.py' if room else 'render.py')
        script=self.file(path)
        if mode=='active':
            key=(path,bool(settings.get('graze')),bool(settings.get('grey')))
            if key not in self.cache:self.cache[key]=room_program(*key)
            script=self.cache[key]
        elif mode=='prior':
            script=prior_renderer(script,settings)
            if not script:return None
        result=[script]
        if not settings.get('grey'):result.append(self.room_inputs()[0] if active else self.finish)
        if not settings.get('raw'):
            result.extend(self.file(script_path(self.source,script)) for script in ('film.py','filter.py'))
        if not room:
            result.append(self.file(script_path(self.source,'light.py')))
            if not settings.get('neutral'):result.append(self.file(self.materials/'sky.hdr'))
        return digest(result)


def corners(bounds):
    return itertools.product(*zip(*bounds))


def bounds(points):
    axes=list(zip(*points))
    return tuple(map(min,axes)),tuple(map(max,axes))


def gap2(a,b):
    return sum(max(0,lo-hi2,lo2-hi)**2 for lo,hi,lo2,hi2 in zip(*a,*b))


def extent(raw):
    # The dependency CLI also works in a standard-library-only environment.
    try:
        import numpy as np
    except ImportError:
        coords=struct.iter_unpack('<3f20x',raw)
        first=next(coords)
        lo=list(first);hi=list(first)
        for point in coords:
            for i,v in enumerate(point):
                if v<lo[i]:lo[i]=v
                if v>hi[i]:hi[i]=v
        return lo,hi
    xyz=np.frombuffer(raw,dtype='<f4').reshape(-1,8)[:,:3]
    return xyz.min(axis=0).tolist(),xyz.max(axis=0).tolist()


def frustum(pose,aspect,far):
    eye,aim,lens=pose
    length=math.dist(eye,aim)
    forward=[(a-b)/length for a,b in zip(aim,eye)]
    x,y,z=forward
    lateral=math.hypot(x,y)
    right=[y/lateral,-x/lateral,0] if lateral>1e-7 else [1,0,0]
    up=[-right[1]*z,right[0]*z,right[1]*x-right[0]*y]
    half=18/lens if lens>0 else -lens*.5
    def sees(box):
        local=[]
        for point in corners(box):
            delta=[p-e for p,e in zip(point,eye)]
            local.append(tuple(sum(a*b for a,b in zip(delta,axis)) for axis in (right,up,forward)))
        if all(d<.025 for _,_,d in local) or all(d>far for _,_,d in local):return False
        for i,k in ((0,half),(1,half/aspect)):
            for sign in (-1,1):
                if all(sign*p[i]>k*(p[2] if lens>0 else 1)+.02 for p in local):return False
        return True
    return sees


def transformed(box,transform):
    x,y,z,a,sx,sy,sz=transform
    c,s=math.cos(a),math.sin(a)
    return bounds((x+sx*u*c-sy*v*s,y+sx*u*s+sy*v*c,z+sz*w) for u,v,w in corners(box))


def shadow_plane(box,direction):
    dx,dy,dz=direction
    return bounds((x+dx*z/dz,y+dy*z/dz) for x,y,z in corners(box))


class Scene:
    def __init__(self,atlas,inputs,room=None,city=None):
        self.atlas=Path(atlas)
        self.inputs=inputs
        self.room=room
        self.city=city if city is not None else json.loads((self.atlas/'city.json').read_text())
        self.levels={}
        self.minimum={}

    def groups(self,level,*,clay=False):
        if level not in (0,1):raise ValueError('Unknown mesh level')
        cache_key=level,clay
        if cache_key not in self.levels:
            ranges={};groups=[]
            with (self.atlas/f'city{level}.bin').open('rb') as stream:
                for name,x,y,z,angle,section,sx,sy,sz in self.city['layout']:
                    transform=[x,y,z,angle,sx,sy,sz]
                    for mat,offset,n in self.city['pieces'][name][str(level)]:
                        if offset<0 or offset%32 or n<=0 or n%3:raise ValueError('Invalid triangle range')
                        if (offset,n) not in ranges:
                            stream.seek(offset)
                            raw=stream.read(n*32)
                            if len(raw)!=n*32:raise ValueError('Incomplete triangle range')
                            if clay:
                                # The single clay BSDF reads position and normal only.
                                try:
                                    import numpy as np
                                except ImportError:
                                    physical=b''.join(raw[i:i+24] for i in range(0,len(raw),32))
                                else:
                                    physical=np.frombuffer(raw,dtype='u1').reshape(-1,32)[:,:24].tobytes()
                            else:physical=raw
                            ranges[offset,n]=extent(raw),hashlib.sha256(physical).hexdigest()
                        box,sha=ranges[offset,n]
                        self.minimum[level,name]=min(self.minimum.get((level,name),math.inf),box[0][2])
                        # Offsets and labels are storage details. Hash the selected
                        # bytes, material assignment and placement in world space.
                        groups.append((transformed(box,transform),name,mat,digest([name,transform,mat,n,sha]),section))
            self.levels[cache_key]=groups
        return self.levels[cache_key]

    def selected(self,pose,settings,*,active=False):
        clay=active and settings.get('grey',False)
        groups=self.groups(settings.get('level',0),clay=clay)
        grey=settings.get('grey',False)
        sees=frustum(pose,settings.get('aspect',4/3),300 if self.room else 4300)
        receivers=[box for box,*_ in groups if sees(box)]
        aim=pose[1]
        receivers.append((aim,aim))
        if self.room:
            lights=list(self.room['lights'])
            if settings.get('graze'):
                # The camera-relative inspection lamp is positioned by a ray
                # at capture. Include obstacles near its contact segment.
                inspection=settings['inspection']
                lights.append(dict(position=inspection['source'],watts=inspection['watts']))
                point=inspection['point']
                receivers.append((point,point))
        elif settings.get('neutral') or grey:
            lights=[]
        else:
            lights=[dict(position=pos,watts=power) for *pos,power in dependencies.lamps(self.city)]
        lamps=[];cones=[]
        for light in lights:
            point=light['position']
            reach=min(32,max(8,2*math.sqrt(light['watts'])))
            extent=[(a-reach,a+reach) for a in point]
            # An expansive floor may extend behind the camera. A lamp reaching
            # only that end of the floor cannot affect this view directly.
            if not sees(tuple(zip(*extent))):continue
            nearby=[box for box in receivers if gap2(box,(point,point))<=reach*reach]
            if not nearby:continue
            # In clay mode roomview uses white light, including windows.
            lamps.append(digest({**light,'color':[1,1,1]} if clay else light))
            size=max(light.get('size',.26),light.get('sizeY',0))
            cones.append((point,reach,size))
        direction=(-.81,.26,.658) if grey else (.58,.76,1.12)
        dx,dy,dz=direction
        floor=min(b[0][2] for b in receivers)
        sun=[] if self.room else [(shadow_plane(b,direction),b[0][2]) for b in receivers]
        def blocker(box):
            lo,hi=box
            if sun and hi[2]>=floor:
                t=(hi[2]-floor)/dz
                # A potential occluder must cast into the camera footprint.
                spread=.2+.18*t
                swept=((lo[0]+min(0,dx*t)-spread,lo[1]+min(0,dy*t)-spread,floor),
                       (hi[0]+max(0,dx*t)+spread,hi[1]+max(0,dy*t)+spread,hi[2]))
                if sees(swept):
                    cast=shadow_plane(box,direction)
                    if any(hi[2]>=z and gap2(cast,p)<=spread**2 for p,z in sun):return True
            for point,reach,size in cones:
                distance=math.sqrt(gap2(box,(point,point)))
                if distance>reach+size:continue
                # Bound the projected shadow at the lamp's influence radius.
                if distance<=size:return True
                t=reach/(distance-size)
                swept=tuple(tuple(x+sign*max(0,sign*(x-a)+size)*t for x,a in zip(edge,point))
                            for edge,sign in zip(box,(-1,1)))
                if sees(swept):return True
            return False
        def inspection_hit(box):
            if not settings.get('graze'):return False
            hit=settings['inspection']['point']
            return gap2(box,(hit,hit))<=1.5**2
        chosen=[g for g in groups if sees(g[0]) or gap2(g[0],(aim,aim))<=.5**2
                or inspection_hit(g[0]) or blocker(g[0])]
        return chosen,sorted(lamps)

    def deposits(self,chosen,settings,*,active=False):
        amount=dependencies.soil_strength(settings)
        if not amount:return {}
        force=(settings.get('soil') or {}).get('force')
        if settings.get('grey') or settings.get('clay') or force=='clean':return {}
        slot='room_soil' if active else 'soil'
        recipe=getattr(self.inputs,slot)
        if recipe is None:
            recipe=dependencies.Soil(self.inputs.source,room=active)
            setattr(self.inputs,slot,recipe)
        room=self.room.get('shell') if self.room else None
        level=settings.get('level',0)
        by_material={}
        for _,name,mat,group,section in chosen:
            preset=recipe.preset(name,section,room,force)
            if preset=='clean':continue
            response=recipe.response(name,[mat],self.minimum[level,name])
            # Preserve the association between colour and geometry even if
            # two identical stock meshes exchange locations in the plan.
            token=[group,recipe.profiles[preset],response]
            if amount!=1:token.append(amount)
            by_material.setdefault(mat,[]).append(token)
        return {m:digest(sorted(rows)) for m,rows in by_material.items()}

    def receipt(self,pose,settings,*,legacy=False):
        active=bool(self.room) and not legacy
        chosen,lamps=self.selected(pose,settings,active=active)
        materials={} if settings.get('grey') else {m:self.inputs.surface(m,active=active) for m in sorted({g[2] for g in chosen})}
        lights=[lamps]
        if self.room:
            lights.extend([self.room['exposure'],self.room['operator']])
        proof=dict(method=ROOM_METHOD if active else METHOD,pose=digest(pose),settings=settings,
                    geometry=digest(sorted(g[3] for g in chosen)),groups=len(chosen),
                    pieces=sorted({g[1] for g in chosen}),materials=materials,lighting=digest(lights),
                    renderer=self.inputs.renderer(self.room,settings,active=active))
        if self.room:proof['roomProgram']=self.inputs.renderer(self.room,settings,'active',active=active)
        soil=self.deposits(chosen,settings,active=active)
        if soil:proof['soil']=soil
        return proof


def compare(scene,pose,old):
    allowed=(METHOD,ROOM_METHOD) if scene.room else (METHOD,)
    if not isinstance(old,dict) or old.get('method') not in allowed:return 'unverified','No comparable source receipt'
    try:
        active=old['method']==ROOM_METHOD
        current=scene.receipt(pose,old['settings'],legacy=not active)
    except (KeyError,TypeError,ValueError,OSError,ZeroDivisionError,OverflowError):
        return 'unverified','Source inputs missing or unreadable'
    for field,reason in [('pose','Camera pose'),('geometry','Mesh ranges, placement or shadow blockers'),
                          ('materials','Surface inputs'),('soil','Deposited dirt'),('lighting','Lighting'),('renderer','Renderer or sky')]:
        if field=='soil':
            a,b=old.get('soil',{}),current.get('soil',{})
            if not isinstance(a,dict):return 'unverified','Invalid deposited dirt receipt'
            if a!=b:
                changed=sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k))
                return 'changed',reason+' changed · '+', '.join(changed)
            continue
        if field not in old:return 'unverified','Incomplete source receipt'
        if old[field]==current[field]:continue
        if field=='renderer' and scene.room and old.get('renderer'):
            if old.get('roomProgram')==current['roomProgram']:continue
            if old['renderer']==scene.inputs.renderer(scene.room,old['settings'],'prior',active=active):
                continue
        if field=='materials' and isinstance(old[field],dict):
            names=sorted(k for k in old[field].keys()|current[field].keys()
                         if old[field].get(k)!=current[field].get(k))
            return 'changed',reason+' changed · '+', '.join(names)
        return 'changed',reason+' changed'
    return 'captured','Camera, mesh ranges, surfaces and lighting match'
