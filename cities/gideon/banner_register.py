"""Survey cloth at the centre of its hanging rail, in metres and radians.

Exterior points use survey axes. Each interior uses its own cell axes. Local
front is -Y. Width and drop are nominal cloth dimensions before weathering.
Count distinct placements when ordering separate references. Swatches share
one valance and all the embedded panels belong to their respective shells.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from fabric import Fabric

# Kind, local rail, width, nominal drop, source, motif and fabric.
EXTERIOR = {
    'Standard': ('civic standard', (0,0,.08,0), 1.77,6.49,'carving.banner','council-fronds','brocade'),
    'Lily': ('lily pennon', (0,-.293,0,0), .478,1.756,'chapel.pennon','martius-lily','madder'),
    'RimBanner': ('arena pennon', (0,-13.624,6.005,0), .854,.918,'rings.pennon','arena-colours','madder'),
    'Shade': ('striped awning', (0,-.085,.013,0), 2.398,.769,'fittings.hood',None,'madder'),
}
OPERATORS = {'tribunal','reedrooms','sanctuary','undercroft'}


def pose(row, anchor):
    """Compose local offsets with the actual placed scale before the yaw."""
    _,x,y,z,a,_,sx,sy,sz = row
    u,v,w,b = anchor
    if min(sx,sy,sz)<=0 or not all(map(math.isfinite,(x,y,z,a,sx,sy,sz,u,v,w,b))):
        raise ValueError('Invalid banner scale')
    c,s = math.cos(a),math.sin(a)
    yaw = a + math.atan2(sy*math.sin(b),sx*math.cos(b))
    return (x+c*sx*u-s*sy*v, y+s*sx*u+c*sy*v, z+sz*w, math.remainder(yaw,math.tau))


class Rails(Fabric):
    """Replay a room operator with the normal transform stack and no mesh output.

    The four cloth recipes emit their own face strips. Capture the first corner
    as a witness for the packed atlas. Code identity excludes painted timber,
    wall bands, door panels and every unrelated use of a cloth material.
    """
    def __init__(self,key):
        import sanctuary,tribunal,reedrooms,rings
        super().__init__(key,1)
        self.recipes = {fn.__code__:fn for fn in
                        (sanctuary.standard,tribunal.seal,reedrooms.banner,rings.pennon)}
        from fibre_stock import woven_drop
        self.woven_drop = woven_drop.__code__
        self.panels = {}

    def skip(self,*args,**kwargs):
        pass

    box=turn=loft=slab=arch=beam=socket=hit=bedding=skip

    def face(self,material,points,*args,**kwargs):
        caller = sys._getframe(1)
        witness = points[0]
        if caller.f_code is self.woven_drop:
            # The rail end is stable across every cloth tessellation.
            witness = caller.f_locals['point'](-1.,0.)
            caller = caller.f_back
        fn = self.recipes.get(caller.f_code)
        if not fn:
            return
        p = caller.f_locals
        a = math.atan2(self.R[1,0],self.R[0,0])
        if fn.__name__=='standard':
            kind,local,w,h,motif = 'sanctuary hanging',(0,0,0),p['w'],p['h'],'martius-lily'
        elif fn.__name__=='seal':
            # The first point is at 1/4 drop far, 1/9 near. The last point
            # is the common upper-left corner at the rail in both cuts.
            witness=points[3]
            kind,local,w,h,motif = 'judicial seal',(0,0,.071),.959,2.79,'council-fronds'
        elif fn.__name__=='banner':
            kind,local,w,h,motif = 'woven hanging',(p['x'],p['y'],p['top']),p['w'],p['h'],'marsh-weave'
            a += math.pi  # reedroom cloth faces the inside of the liner, +Y
        else:
            kind,rail,w,h,_,motif,_ = EXTERIOR['RimBanner']
            local=rail[:3]
        key=(*map(float,self.org+self.R@local),a)
        if key not in self.panels:
            self.panels[key]=(kind,key,w,h,fn.__module__+'.'+fn.__name__,motif,material,
                              (self.org+self.R@witness).tolist())

    # A sheet has the same rail witness as its first fan. Collect only
    # that face and retain the original constructor as the calling frame.
    sheet=face

def embedded(shell,operator):
    """Return kind, rail pose, width, drop, source, motif, material and witness."""
    import tribunal,reedrooms,sanctuary,undercroft
    lib={}
    module={m.__name__:m for m in (tribunal,reedrooms,sanctuary,undercroft)}[operator]
    module.register(lib)
    collector=Rails(shell)
    lib[shell](collector)
    return list(collector.panels.values())


def verify(path,piece,panels):
    """Check every replayed corner against both available cuts after relief."""
    for level in ('0','1'):
        if level=='1' and level not in piece:
            continue
        stream=np.memmap(path/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
        verify_cut(stream,piece[level],panels,path)

def verify_cut(stream,groups,panels,path):
    for *_,material,witness in panels:
        for mat,offset,n in groups:
            if material!=mat:
                continue
            vertices=stream[offset//32:offset//32+n,:3]
            if len(vertices) and np.linalg.norm(vertices-witness,axis=1).min()<.012:
                break
        else:
            raise ValueError(('Unverified banner corner',str(path),material,witness))


def index(db,city,positions,rooms=None,*,atlas=Path('atlas'),exterior=None,interiors=None):
    """Called after motifs.index. Alternate stock passes its own rail table.
    Use a separate operator -> collector dict for custom interior cloth.
    A collector takes a shell and returns tuples as documented in embedded.
    No implicit heraldry or swatches when supplying a replacement table.
    """
    defaults=exterior is None
    rails=EXTERIOR if defaults else exterior
    operators=OPERATORS if interiors is None and defaults else (interiors or {})
    if len(positions)!=len(city['layout']) or len(set(positions))!=len(positions):
        raise ValueError('Banner placement index mismatch')
    db.execute("""CREATE TABLE banner(
        id TEXT PRIMARY KEY,state TEXT CHECK(state IN ('installed','reserved','candidate')),
        kind TEXT,attachment TEXT,placement REFERENCES placement(id),ordinal INTEGER,
        section TEXT,shell TEXT,slot TEXT,piece TEXT,x REAL,y REAL,z REAL,yaw REAL,
        sx REAL,sy REAL,sz REAL,width REAL,height REAL,source TEXT,instruction TEXT,
        details_json TEXT,motif TEXT,
        CHECK((shell IS NULL)=(placement IS NOT NULL)))""")
    # Standalone mounting probes may have no dossier. Once indexed, the
    # cloth must belong to the actual historical placement or room.
    attributed=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='motif'").fetchone()
    def add(identity,state,kind,attachment,pid,ordinal,row,point,source,action,details,
            motif=None,w=None,h=None,shell=None,slot=None):
        if attributed and state=='installed' and motif is not None:
            query=('SELECT 1 FROM motif_room WHERE shell=? AND motif=?' if shell is not None
                   else 'SELECT 1 FROM motif_placement WHERE placement=? AND motif=?')
            if not db.execute(query,(shell if shell is not None else pid,motif)).fetchone():
                raise ValueError(('Unattributed cloth',identity,motif))
        scales=row[6:] if state!='candidate' else (None,)*3
        details=dict(details,frame='shell' if shell else 'survey',carrierPose=row[1:5])
        if w is not None:
            # Stretch the LOCAL rail direction. The world yaw already
            # includes one anisotropic scaling and must not be reused.
            if not (0<w<math.inf and 0<h<math.inf):raise ValueError(('Invalid cloth dimensions',identity))
            heading=details['local'][3]
            w*=math.hypot(row[6]*math.cos(heading),row[7]*math.sin(heading))
            h*=row[8]
        db.execute('INSERT INTO banner VALUES ('+','.join('?'*23)+')',
                   (identity,state,kind,attachment,pid,ordinal,row[5],shell,slot,row[0],*point,
                    *scales,w,h,source,action,json.dumps(details,allow_nan=False),motif))

    used=[]
    sockets=[]
    for i,row in enumerate(city['layout']):
        key=row[0]
        pid=positions[i]
        piece=city['pieces'][key]
        for j,(role,*local) in enumerate(piece.get('sockets',[])):
            if role=='banner':
                sockets.append((i,j,pose(row,local)))
        if key not in rails and not (defaults and key=='RimValance'):
            continue
        swatches=defaults and key=='RimValance'
        for n in range(7 if swatches else 1):
            if swatches:
                kind,local,w,h='draper swatch',((n-3)*.232,-.282,3.015,0),.23,.547+.051*math.cos(1.96*n)
                source,motif,mat='rings.valance',None,'straw' if n%2 else 'madder'
            else:
                kind,local,w,h,source,motif,mat=rails[key]
            cuts=('0','1') if '1' in piece else ('0',)
            if not all(any(m==mat and count for m,_,count in piece.get(level,())) for level in cuts):
                raise ValueError(('Missing cloth',pid,mat))
            point=pose(row,local)
            used.append(point)
            action=('Replace the entire valance reference or rebuild its seven swatches together.'
                    if swatches else 'Swap this separate reference at its carrier pose and preserve the mounting offset.')
            add(pid+'/cloth/'+str(n+1),'installed',kind,'assembly' if swatches else 'separate',
                pid,i,row,point,source,action,dict(local=local,material=mat,panel=n+1),
                motif,w,h)

    # Inward-facing pennons have different rails from the outward sockets.
    for i,j,point in sockets:
        if any(math.dist(point[:3],p[:3])<.02 and abs(math.remainder(point[3]-p[3],math.tau))<.005 for p in used):
            continue
        row=city['layout'][i]
        add(positions[i]+'/socket/'+str(j),'reserved','banner socket','socket',positions[i],i,row,
            point,'socket.banner','Empty socket. Check support and clearance before adding a reference.',
            dict(socketOrdinal=j,scaleOf='carrier'))
    lookup={pid:i for i,pid in enumerate(positions)}
    for motif,pid,x,y,z,a,payload in db.execute('SELECT * FROM motif_attachment ORDER BY motif'):
        hook=json.loads(payload)
        if hook.get('status')!='candidate':
            raise ValueError(('Unexpected attachment',motif))
        i=lookup[pid]
        add('candidate/'+motif,'candidate',hook['role'],'proposal',pid,i,city['layout'][i],
            (x,y,z,a),'motif_attachment',hook['test'],hook,motif)
    if rooms is None:
        return
    root=Path(atlas)/'rooms'
    entries=json.loads((root/'index.json').read_text())
    if {r['shell'] for r in entries.values()}!=set(rooms):
        raise ValueError('Banner shell index mismatch')
    for r in entries.values():
        if r['operator'] not in operators:
            continue
        shell=r['shell']
        panels=(embedded(shell,r['operator']) if interiors is None else interiors[r['operator']](shell))
        if not panels:
            continue
        path=root/shell/'atlas'
        scene=json.loads((path/'city.json').read_text())
        [(i,row)]=[(i,row) for i,row in enumerate(scene['layout']) if row[0]==shell]
        verify(path,scene['pieces'][shell],panels)
        for n,(kind,local,w,h,source,motif,material,witness) in enumerate(panels,1):
            add(shell+'/cloth/'+str(n),'installed',kind,'embedded',None,i,row,pose(row,local),
                source,'Edit the panel in the named constructor and rebuild this shell. There is no independent reference.',
                dict(local=local,material=material,panel=n,witness=witness,revision=r['revision']),
                motif,w,h,shell,r['slot'])
