"""Camera evidence for independent sites and rooms. No image quality decisions.

Conservative frustum bounds include whole contributing material groups, nearby
supports and likely light blockers. Recalculate on the current scene so that an
object moving into the frame also invalidates a receipt. The broad phase cannot
prove absence of every indirect reflection.
"""
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import struct

import dependencies

METHOD='camera-groups-v1'


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


class Inputs:
    """One cache for a single render batch or register refresh."""
    def __init__(self,source,materials):
        self.source=Path(source)
        self.materials=Path(materials)
        self.cache={}
        self.finish,self.profiles=dependencies.finish_inputs(self.source/'finish.py',stable=True)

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

    def surface(self,name):
        if not re.fullmatch(r'[\w-]+',name):raise ValueError('Invalid material name')
        if self.finish is None:raise FileNotFoundError(self.source/'finish.py')
        files=[self.file(self.materials/(name+s+'.png'),s!='_r') for s in ('','_n','_r')]
        if name=='silt':files.append(self.file(self.materials/'earth.png'))
        return digest([self.profiles.get(name),files])

    def renderer(self,room,settings):
        result=[self.file(self.source/('roomview.py' if room else 'render.py'))]
        if not settings.get('grey'):result.append(self.finish)
        if not settings.get('raw'):
            result.extend(self.file(self.source/script) for script in ('film.py','filter.py'))
        if not room:
            result.append(self.file(self.source/'light.py'))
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

    def groups(self,level):
        if level not in (0,1):raise ValueError('Unknown mesh level')
        if level not in self.levels:
            ranges={};groups=[]
            with (self.atlas/f'city{level}.bin').open('rb') as stream:
                for name,x,y,z,angle,_,sx,sy,sz in self.city['layout']:
                    transform=[x,y,z,angle,sx,sy,sz]
                    for mat,offset,n in self.city['pieces'][name][str(level)]:
                        if offset<0 or offset%32 or n<=0 or n%3:raise ValueError('Invalid triangle range')
                        if (offset,n) not in ranges:
                            stream.seek(offset)
                            raw=stream.read(n*32)
                            if len(raw)!=n*32:raise ValueError('Incomplete triangle range')
                            ranges[offset,n]=extent(raw),hashlib.sha256(raw).hexdigest()
                        box,sha=ranges[offset,n]
                        # Offsets and labels are storage details. Hash the selected
                        # bytes, material assignment and placement in world space.
                        groups.append((transformed(box,transform),name,mat,digest([name,transform,mat,n,sha])))
            self.levels[level]=groups
        return self.levels[level]

    def selected(self,pose,settings):
        groups=self.groups(settings.get('level',0))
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
            lamps.append(digest(light))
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

    def receipt(self,pose,settings):
        chosen,lamps=self.selected(pose,settings)
        materials={} if settings.get('grey') else {m:self.inputs.surface(m) for m in sorted({g[2] for g in chosen})}
        lights=[lamps]
        if self.room:
            lights.extend([self.room['exposure'],self.room['operator']])
        return dict(method=METHOD,pose=digest(pose),settings=settings,
                    geometry=digest(sorted(g[3] for g in chosen)),groups=len(chosen),
                    pieces=sorted({g[1] for g in chosen}),materials=materials,lighting=digest(lights),
                    renderer=self.inputs.renderer(self.room,settings))


def compare(scene,pose,old):
    if not isinstance(old,dict) or old.get('method')!=METHOD:return 'unverified','No comparable source receipt'
    try:
        current=scene.receipt(pose,old['settings'])
    except (KeyError,TypeError,ValueError,OSError,ZeroDivisionError,OverflowError):
        return 'unverified','Source inputs missing or unreadable'
    for field,reason in [('pose','Camera pose'),('geometry','Mesh ranges, placement or shadow blockers'),
                          ('materials','Surface inputs'),('lighting','Lighting'),('renderer','Renderer or sky')]:
        if field not in old:return 'unverified','Incomplete source receipt'
        if old[field]!=current[field]:return 'changed',reason+' changed'
    return 'captured','Camera, mesh ranges, surfaces and lighting match'
