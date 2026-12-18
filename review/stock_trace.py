"""Optional accounting for authored construction stock, before relief and burial.

Use TracedFabric instead of Fabric when running a diagnostic build. Call
finish() on each piece before relabelling room faces or packing. Pass those
reports to inventory(). This module never modifies Fabric or the generators.
Units in profiles are nominal millimetres, rounded to 1 micrometre. A family
identifies a design, not a geometry fingerprint, visibility or approval.
"""
from collections import Counter
from functools import wraps
import hashlib
import inspect
import json
import math
import sys

import numpy as np
from fabric import Fabric
from relief import WOOD
import stock_surfaces
from dressed_stock import eligible

ROOM_ALIASES = {'clay':'fired', 'umber':'smoked'}


def mm(value):
    return round(float(value)*1000, 3) or 0.


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def identity(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()[:24]


def shape(vertices):
    # Keep complete section changes in the signature, excluding translation.
    p = np.asarray(vertices, dtype=float)
    shifted = np.rint((p-p[0])*1e6).astype('<i8')
    return dict(points=len(p), size=list(map(mm,np.ptp(p,axis=0))),
                contour=hashlib.sha256(shifted.tobytes()).hexdigest()[:24])


def reed_section(a):
    # _reed has appended its closing point before the first side of a loop.
    # Open runs emit an end cap before any sides.
    path = a['path']
    radii = np.atleast_1d(a['r'])
    return (dict(radii=list(map(mm,radii)),sides=int(a['n']),loop=bool(a['loop'])),
            mm(sum(math.dist(p,q) for p,q in zip(path,path[1:]))))


def kerb_section(a):
    (x,_,u),(y,_,v) = a['cuts']
    # Datum lengths run along the carriageway centreline of each stone.
    return (dict(detail=bool(a['detail'] and not a['f'].lod),
                 terminal=hasattr(a['f'],'terms'),stations=len(a['rings']),
                 section=len(a['rings'][0])),mm(y-x-u-v))


# Each entry declares one physical operation per helper invocation. Only
# the outermost declared operation owns geometry. Profiles use construction
# arguments rather than absolute position or the phase of the weathering.
# Each callback returns the nominal profile and an optional cutting length.
RULES = {
    'lining._course': (
        'barrel lining','continuous masonry','soffit',
        lambda a:(dict(shape(a['outline']),depth=mm(a['depth']),
                       start=a['start'],finish=a['finish']),mm(a['depth']))),
    'footway.flag': (
        'worn flag','mortar joint','foot and wheel traffic',
        lambda a: (dict(depth=mm(a['depth']),breadth=mm(a['d']),
                        track=float(a['track'])),mm(a['w']))),
    'footway.stone': (
        'sill step','wall bed','entry',
        lambda a: (dict(depth=mm(a['d']),height=mm(a['h']),
                        traffic=bool(a['traffic'])),mm(a['w']))),
    'footway.shoe': (
        'rain shoe','flared socket','splash',
        lambda a: (dict(section='fired elbow'),None)),
    'tidal.riser': (
        'tidal nosing','buried heel','wet traffic',
        lambda a: (dict(depth=mm(a['d']),height=mm(a['h'])),mm(a['w']))),
    'tidal.tide': (
        'salt band','accreted shoulder','tidal',
        lambda a: (dict(height=mm(a['height']),includesColonies=True),mm(a['width']))),
    'tidal.sleeve': (
        'pile crust','circumferential seat','tidal',
        lambda a: (dict(radius=mm(a['radius']),includesColonies=True),None)),
    'tidal.colony': (
        'shell colony','embedded foot','tidal',
        lambda a: (dict(size=mm(a['size'])),None)),
    'kerbs.cope': (
        'kerb stone','coped joint','wheel edge',kerb_section),
    'kerbs.runnel': (
        'gutter sett','staggered joint','runoff',kerb_section),
    'roofing._rivet': (
        'roof rivet','embedded shank','rafter end',
        lambda a: (dict(radius=mm(a['r'])),None)),
    'carving.carved_stem': (
        'carved stroke','buried perimeter','tablet',
        lambda a: (dict(shape(a['p'][:,:2]),radii=list(map(mm,a['p'][:,2])),
                        reed=bool(a['reed'])),mm(a['t'][-1]))),
    'fibre_stock.blade': (
        'folded leaf','petiole','growth',
        lambda a: (dict(broad=bool(a['broad']),side=int(a['side']),
                        stations=len(a['rows']),section=len(a['rows'][0])),mm(a['size']))),
    'thatching._round_bed': (
        'rush roof bed','returned soffit','smoke opening',
        lambda a: (dict(sectors=int(a['count']),section=len(a['p'])),None)),
    'thatching._bundle': (
        'reed sheaf','lapped head','roof',
        lambda a: (dict(width=mm(a['width']*a['scale']),depth=mm(a['depth']),
                        conical=bool(a['scale']!=1),edge=bool(a['edge'])),
                   mm(abs(a['front']-a['back'])))),
    'thatching._reed': (
        'reed and binding stock','bent run','thatch',reed_section),
    'thatching.post_binding': (
        'wound lashing','returned tie','post',
        lambda a: (dict(radius=mm(a['r']),turns=int(a['n'])),None)),
    'thatching.purlin': (
        'thatch purlin','pared shoulder','roof',
        lambda a: (dict(radius=mm(a['r']),sides=9 if a['f'].lod else int(a['n'])),
                   mm(math.dist(a['a'],a['b'])))),
    'carpenter.newel': (
        'gallery newel','pegged rail seat','external guard',
        lambda a: (dict(crown=bool(a['crown'])),None)),
    'carpenter.stock': (
        'gallery rail','buried end cuts','external guard',
        lambda a: (shape(a['section']),mm(a['L']))),
    'carpenter.tracery': (
        'pierced web','rail infill','external guard',
        lambda a: (dict(width=mm(a['w']),height=mm(2*a['h']),lobes=3),None)),
    'carpenter.knee': (
        'gallery knee','joist to upright','external support',
        lambda a: (dict(stations=int(a['n'])+1,ribs=not a['f'].lod),None)),
    'fibre_stock.striped': (
        'striped awning','sewn hem','street frontage',
        lambda a: (dict(width=mm(a['width']),strips=int(a['count']),
                        run=mm(a['wall'][0]-a['bar'][0]),drop=mm(a['wall'][1]-a['bar'][1])),None)),
    'polish.scroll': (
        'bent bar','open end seats','hardware',
        lambda a: (dict(shape(a['P']),width=mm(a['width']),rounds=int(a['rounds'])),
                   mm(sum(math.dist(p,q) for p,q in zip(a.get('path',a['P']),
                                                       a.get('path',a['P'])[1:]))))),
    'twyllbek.wedge': (
        'radial course','radial bed','weather',
        lambda a: (dict(radius=mm(a['r']),width=mm(a['t']),height=mm(a['th']),
                        bevel=0. if a['f'].lod else mm(a['b']),segments=int(a['n'])),
                   mm(abs(a['stop']-a['start'])*a['r']))),
    'twyllbek.seam': (
        'rooted tuft','mortar joint','growth',
        lambda a: (dict(spread=mm(a['spread'])),mm(a['along']))),
    'streetcraft.tread': (
        'worn door step','returned nose','foot traffic',
        lambda a: (dict(depth=mm(a['back']-a['front']),height=mm(a['z']+.407),
                        radius=mm(a['radius']),ends=list(map(bool,a['ends']))),mm(a['d']))),
    'heraldry.panel': (
        'sign substrate','rolled lip','street frontage',
        lambda a: (dict(shape(a['profile']),roundel=bool(a['roundel'])),None)),
    'breach.stone': (
        'pitched fragment','buried sole','fracture',
        lambda a: (dict(depth=mm(a['d']),height=mm(a['h']),bite=float(a['bite'])),mm(a['w']))),
    'weathering.block': (
        'battered course','exposed corner','weather',
        lambda a: (dict(depth=mm(a['depth']),height=mm(a['height']),bevel=mm(a['bevel']),
                        sides=list(map(int,a['front'])),batter=list(map(mm,a['batter'])),
                        pitch=mm(a['pitch'])),mm(a['width']))),
    'settled_flags._stone': (
        'settled flag','pitched lip','foot traffic',
        lambda a: (dict(depth=mm(a['depth']),projected=a['project'] is not None),mm(a['width']))),
    'cranelift.lead': (
        'lifting lead','continuous run','sheave',
        lambda a: (dict(diameter=mm(a['diameter']),sides=int(a['n']),caps=bool(a['caps'])),
                   mm(sum(math.dist(p,q) for p,q in zip(a['path'],a['path'][1:]))))),
    'boats._wave': (
        'rolled bulwark trim','bed on strake','hull',
        lambda a: (dict(section=[31,29],stations=len(a['rings'])),
                   mm(sum(math.dist(p[0],q[0]) for p,q in zip(a['rings'],a['rings'][1:]))))),
    'portcraft.cord': (
        'rigging line','eye to eye','harbour',
        lambda a: (dict(diameter=mm(a['d']),sag=mm(a['sag']),sides=int(a['count'])),
                   mm(sum(math.dist(p[0],q[0]) for p,q in zip(a['rows'],a['rows'][1:]))))),
    'twyllbek.foliage': (
        'trailing cluster','rooted leaders','growth',
        lambda a: (dict(fall=mm(a['fall']),width=mm(a['w']),
                        leaders=4 if a['f'].lod else 7),None)),
    'twyllbek.underleaf': (
        'rosette','rooted cluster','growth',
        lambda a: (dict(height=mm(a['height']),radius=mm(a['radius']),
                        blades=5 if a['f'].lod else 11),None)),
    'twyllbek.brake': (
        'fern clump','rooted cluster','growth',lambda a: (dict(fronds=6),None)),
    'carving.banner': (
        'banner cloth','hanging hem','wind',
        lambda a: (dict(columns=int(a['nx']),rows=int(a['ny'])),None)),
    'fittings.hood': (
        'awning cloth','turned hem','street frontage',
        lambda a: (dict(strips=11),None)),
    'fired_stock.fold': (
        'splayed pan','lapped heel','roof',
        lambda a: (dict(starter=bool(a['starter'])),mm(a['width']))),
    'fired_stock.underlap': (
        'bedded cover','lapped heel','roof',
        lambda a: (dict(radius=mm(a['r']),spans=a['count']),mm(a['end']-a['start']))),
    'fired_stock.vessel': (
        'open fired sleeve','rolled socket','rainwater and smoke',
        lambda a: (dict(stations=[[mm(z-a['profile'][0][0]),mm(r)] for z,r in a['profile']],
                        boreRadius=mm(a['bore'])),mm(a['profile'][-1][0]-a['profile'][0][0]))),
    'roofing._roll': (
        'barrel tile','head lap','roof',
        lambda a: (dict(radius=mm(a['r']),tail=mm(a['end']),starter=bool(a['starter']),
                        crest=bool(a['crest']),stop=bool(a['terminal'])),mm(a['b']-a['a']))),
    'roofing._flat': (
        'flat tile','head lap','roof',
        lambda a: (dict(width=mm(a['right']-a['left']),starter=bool(a['starter'])),
                   mm((a['lb']+a['rb'])*.5-a['y']))),
    'metalstock.cast': (
        'turned casting','rolled shoulder','hardware',
        lambda a: (dict(stations=[[mm(z-a['profile'][0][0]),mm(r)] for z,r in a['profile']],
                        wall=None if a['wall'] is None else mm(a['wall'])),None)),
    'metalstock.pin': (
        'through pin','two returned ends','hardware',
        lambda a: (dict(diameter=mm(a['w'])),mm(math.dist(a['a'],a['b'])))),
    'quarries.pane': (
        'leaded quarry','rebated jamb','window',
        lambda a: (dict(width=mm(a['w']),height=mm(a['h']),depth=mm(a['d']),
                        pitch=mm(a['period']),side=int(a['visible'])),None)),
    'pavers.paver': (
        'settled paver','buried skirt','foot traffic',
        lambda a: (dict(width=mm(a['width']),height=mm(a['height']),depth=mm(a['depth']),
                        lip=mm(a['lip']),traffic=float(a['traffic'])),None)),
    'light_stock.lantern': (
        'hanging lantern','forged eye','street and interior',
        lambda a: (dict(wall=bool(a['wall']),eye=mm(a['eye'])),None)),
    'light_stock.four_light': (
        'beacon','plinth','street',lambda a: (dict(panes=4),None)),
    'reed_stock.sheaf': (
        'bound rush sheaf','broken lip','roof',
        lambda a: (dict(width=mm(a['width'])),mm(math.dist(a['a'],a['b'])))),
    'reed_stock.splint': (
        'split rush','drip edge','roof',
        lambda a: (dict(width=mm(a['width'])),mm(math.dist(a['a'],a['b'])))),
    'fibre_stock.seizing': (
        'compression wrap','round core','cordage',
        lambda a: (dict(radius=mm(a['r']),seat=mm(a['seat']),turns=int(a['n']),sides=int(a['sides'])),None)),
    'fibre_stock.strand': (
        'laid fibre','bound end','cordage',
        lambda a: (dict(radius=mm(a['radius']),sides=int(a['sides'])),None)),
    'fibre_stock.vine': (
        'creeper','rooted','growth',lambda a: (dict(diameter=mm(a['diameter'])),None)),
    'fracture.drum': (
        'riven drum','shaft bed','weather',
        lambda a: (dict(r0=mm(a['r0']),r1=mm(a['r1'])),mm(abs(a['z1']-a['z0'])))),
    'fracture.head': (
        'riven capital','shaft neck','weather',
        lambda a: (dict(width=mm(a['width']),depth=mm(a['depth']),height=mm(a['height'])),None)),
    'polish.stud': (
        'struck stud','embedded round shank','hardware',
        lambda a: (dict(diameter=mm(a['w']),sides=int(a['rounds'])),mm(math.dist(a['a'],a['b'])))),
    'heraldry.boss': (
        'pressed rose','peened shank','hardware',
        lambda a: (dict(radius=mm(a['r'])),None)),
    'ground_fittings._peen': (
        'peened pin','square shank over washer','traffic face',
        lambda a: (dict(radius=mm(a['r'])), None)),
    'ground_fittings._bed': (
        'inlet bed','splayed shoulder and joint','paving edge',
        lambda a: (dict(plan='round' if a['round_plan'] else 'rectangular',
                        width=mm(2*a['a']),depth=mm(2*a['b']),limit=mm(a['limit']),
                        stone=a['stone']), None)),
    'homestead.knee': (
        'quadrant knee','post to binding joist','room',
        lambda a: (dict(section='continuous sweep',ornament=bool(a['rank']>0)), None)),
    'worked.mooring_post': (
        'mooring post','flared stop','quay',
        lambda a: (dict(shaft=mm(a['shaft']),head=mm(a['head']),height=mm(a['height']),embed=mm(a['embed'])),None)),
    'worked.newel': (
        'newel','blind tenon and cross pin','guard',
        lambda a: (dict(stock=mm(a['stock']),bands=len(a['bands']),cap=a['cap']),
                   mm(a['shoulder']-a['base']))),
    'worked.ferrule': (
        'rolled ferrule','transverse pin','post face',
        lambda a: (dict(stock=mm(a['stock']),height=mm(a['height'])),None)),
    'worked.spindle': (
        'spindle','rail seat','guard',
        lambda a: (dict(stock=mm(a['stock']),beads=2),mm(a['top']-a['base']))),
    'worked.handrail': (
        'handrail','plumb end cuts','hand contact',
        lambda a: (dict(section='ploughed grip',raked=bool(a['z0']!=a['z1'])),
                   mm(math.hypot(a['x1']-a['x0'],a['z1']-a['z0'])))),
    'polish.loop': (
        'forged loop','drop ring','hardware',
        lambda a: (dict(radius=mm(a['r']),wire=mm(a['wire'])), None)),
    'polish.diamond': (
        'diamond head','peened shank','hardware',
        lambda a: (dict(stations=[[mm(w),mm(h)] for w,h in a['profile']]),None)),
    'shopfloor.bloom': (
        'bloom','applied relief','trim',
        lambda a: (dict(width=mm(a['w']),height=mm(a['h'])),None)),
}
RULES.update(stock_surfaces.composites(mm,shape))

# Context is distinct from a surveyed visibility or physical contact test.
JOINS = {
    'homestead.bay': 'wall bay', 'homestead.bay.<locals>.wall':'wall infill',
    'homestead.hearth':'hearth', 'homestead.paving':'floor bed',
    'homestead.stair':'stair flight', 'shopfloor.rail':'guard',
    'ground_fittings._frame':'rebated frame', 'ground_fittings.slot':'inlet',
    'joinery.casing':'window casing', 'joinery.course':'base course',
    'streets.bay':'wall bay'
}


def operation(method, a, lod, site, environment):
    """Describe the top-level Fabric method. Length stays out of section IDs."""
    m = a['m']
    op, joint, exposure = method, JOINS.get(site,'unspecified'), environment
    length = None
    if method == 'box':
        w,d,h = dims = a['w'],a['d'],a['h']
        if a.get('as_course',True) and eligible(m,w,d,h):
            op = 'drip cap' if a['drip'] else 'stone course'
            if a['drip']:
                joint,exposure = 'weather lip','rain edge'
            p = dict(breadth=mm(min(w,d)),height=mm(h),bevel=mm(a['b']),
                     undercut=bool(a['drip'] and not lod))
            length = mm(max(w,d))
        else:
            axis = dims.index(max(dims))
            section = [mm(dims[(axis+i)%3]) for i in (1,2)]
            p = dict(section=section,axis='xyz'[axis],bevel=mm(a['b']))
            length = mm(dims[axis])
            if m in WOOD:
                op = 'timber'
            if site=='streets.bay' and m=='iron':
                op,joint,exposure = 'grille bar','window rail','window'
    elif method == 'beam':
        length = mm(math.dist(a['a'],a['b']))
        if a['rounds']:
            op = 'round bar'
            p = dict(diameter=mm(a['w']),sides=int(a['rounds']))
        else:
            p = dict(section=[mm(a['w']),mm(a['d'] or a['w'])],bevel=mm(a['bevel']))
        if site=='ground_fittings.slot':
            op,joint,exposure = 'scupper tooth','spine to frame','traffic face'
    elif method == 'turn':
        rows = a['profile']
        p = dict(stations=[[mm(z-rows[0][0]),mm(r)] for z,r in rows],sides=int(a['n']))
        if not lod and a.get('game_error') is not None and a['self'].profile=='game':
            from fabric import turn_sides
            p.update(sides=turn_sides(rows,a['game_error']),radialError=mm(a['game_error']))
        if site=='homestead.stair' and m=='iron':
            op,joint,exposure = 'tread pin','tread to stair','foot contact'
    elif method == 'loft':
        p = shape([v for ring in a['rings'] for v in ring])
        p.update(rings=len(a['rings']),cap=bool(a['cap']))
        if a.get('wrap') is not None:
            p['wrap'] = bool(a['wrap'])
        if site=='thatching.hem':
            op,joint,exposure = 'reed fringe strip','eave return','roof'
    elif method == 'slab':
        p = dict(shape(a['outline']),depth=mm(a['d']))
    elif method == 'bedding':
        p = {k:mm(a[k]) for k in ('clear','head','base','height','seat')}
        if a.get('flush_ends'):p['flushEnds']=True
        joint,exposure = 'behind jamb','recess'
    elif method == 'arch':
        p = dict(radius=mm(a['r']),thickness=mm(a['t']),depth=mm(a['d']),
                 rise=mm(a['rise'] or a['r']),segments=int(a['n']),key=bool(a['key']))
    else:
        raise ValueError(method)
    if lod:
        # Fabric drops box and beam bevels, halves the side count of
        # turnings (including round beams), and uses seven arch segments.
        if method in ('box','beam') and 'bevel' in p:
            p['bevel'] = 0.
        if method in ('turn','beam') and 'sides' in p:
            p['sides'] = max(5,p['sides']//2)
        if method=='arch':
            p['segments'] = 7
    if method in ('beam','box') and a.get('exposed')=='crosscut':p['crosscut']=True
    return (op,p,joint,exposure,length)


def symbol(frame):
    return frame.f_globals['__name__'].split('.')[-1]+'.'+frame.f_code.co_qualname


def caller(frame):
    return symbol(frame)+':'+str(frame.f_lineno)


def _wrap(fn):
    name, signature = fn.__name__, inspect.signature(fn)
    @wraps(fn)
    def traced(self,*args,**kwargs):
        if self._inside:
            return fn(self,*args,**kwargs)
        if self._closed:
            raise RuntimeError('fabric already inventoried')
        # Snapshot by material to include vectorized loft extensions as well
        # as calls to face(). Do not keep references to any mesh arrays.
        before = self._sizes()
        self._inside = True
        try:
            result = fn(self,*args,**kwargs)
        finally:
            self._inside = False
        delta = self._sizes()-before
        if delta:
            frame = sys._getframe(1)
            # A two-sided sheet belongs to the caller's panel, like face().
            self._capture(frame, 'face' if name=='sheet' else name, signature, args, kwargs, delta)
        return result
    return traced


class TracedFabric(Fabric):
    def __init__(self,key,lod=0,*,environment='unspecified',aliases=None,rules=None):
        super().__init__(key,lod)
        self._inside = self._closed = False
        self._environment = environment
        self._aliases = dict(aliases or {})
        self._rules = RULES if rules is None else rules
        self._last = None
        self._events = []
        self.raw = stock_surfaces.RawGroups(key)
        self._panels = {}

    def _sizes(self):
        return Counter({m:len(rows) for m,rows in self.faces.items() if rows})

    def _capture(self,frame,method,signature,args,kwargs,delta):
        active, rule = None, None
        walk = frame
        while walk:
            name = symbol(walk)
            candidate = self._rules.get(name)
            # Both generators also emit separately countable frame stock.
            # Only the direct, contiguous cloth faces belong to this panel.
            if name in ('carving.banner','fittings.hood') and (method!='face' or walk is not frame):
                candidate = None
            if candidate:
                active,rule = walk,candidate
            walk = walk.f_back
        if rule:
            # Identity is safe even when a loop calls the same helper from
            # one line. Keep only one live frame, never write IDs to disk.
            if self._last is active:
                self._events[-1][-1].update(delta)
                return
            op,joint,exposure,profile = rule
            p,length = profile(active.f_locals)
            if self.lod:
                # Distant geometry preserves the fitting's role but can omit
                # fine cuts, pegs, bands, applied ornament and turned profiles.
                if op=='quadrant knee':
                    p['ornament'] = False
                elif op=='newel':
                    p['bands'],joint = 0,'simplified cap'
                elif op=='spindle':
                    p['beads'] = 0
                elif op=='handrail':
                    p['section'] = 'rectangular grip'
                elif op=='inlet bed':
                    joint = 'simplified shoulder'
            origin = symbol(active)
            source = caller(active.f_back) if active.f_back else origin
            kind = 'composite'
        elif method=='face':
            origin = symbol(frame)
            panel = None
            if self._rules is RULES:
                panel = stock_surfaces.panel(origin,frame.f_locals,next(iter(delta)),
                    args[1] if len(args)>1 else kwargs['p'],self.lod,self.key,mm,shape)
            if panel is not None:
                op,joint,exposure,p,part = panel
                # Direct faces can be interspersed with other stock. Keep
                # one frame per registered site and count each cut once.
                if origin not in self._panels or self._panels[origin][0] is not frame:
                    self._panels[origin] = (frame,{})
                units = self._panels[origin][1]
                token = (op,part)
                self._last = None
                if token in units:
                    units[token].update(delta)
                    return
                units[token] = delta
                definition = dict(kind='surface',operator=op,profile=p,join=joint,
                                  exposure=exposure,lod=self.lod)
                self._events.append([definition,origin,caller(frame),None,delta])
                return
            # Unclassified facets are accounted for, never treated as pins,
            # blocks, etc. Their count is reported independently.
            op,p,joint,exposure,length = 'facet',{},'unclassified',self._environment,None
            origin,source,kind = symbol(frame),caller(frame),'facet'
            p['generator'] = origin
        else:
            bound = signature.bind(self,*args,**kwargs)
            bound.apply_defaults()
            op,p,joint,exposure,length = operation(method,bound.arguments,self.lod,
                                                   symbol(frame),self._environment)
            origin,source,kind = 'Fabric.'+method,caller(frame),'stock'
        self._last = active
        self._events.append([dict(kind=kind,operator=op,profile=p,join=joint,exposure=exposure,
                                  lod=self.lod),origin,source,length,delta])

    face = _wrap(Fabric.face)
    sheet = _wrap(Fabric.sheet)
    box = _wrap(Fabric.box)
    beam = _wrap(Fabric.beam)
    loft = _wrap(Fabric.loft)
    turn = _wrap(Fabric.turn)
    slab = _wrap(Fabric.slab)
    arch = _wrap(Fabric.arch)
    bedding = _wrap(Fabric.bedding)

    def finish(self):
        """Seal emission. Resolve stock and check coverage before any remaps."""
        self._last = None
        self._panels.clear()
        self._closed = True
        recorded,groups = Counter(),{}
        for fields,origin,source,length,delta in self._events:
            recorded.update(delta)
            polygons = Counter()
            for m,count in delta.items():
                polygons[self._aliases.get(m,m)] += count
            definition = dict(fields,materials=sorted(polygons))
            token = identity(definition)
            row = groups.setdefault(token,dict(definition,id=token,occurrences=0,
                 polygons=Counter(),generators=Counter(),callers=Counter(),cuts=Counter()))
            row['polygons'].update(polygons)
            row['occurrences'] += 1
            row['generators'][origin] += 1
            row['callers'][source] += 1
            if length is not None:
                row['cuts'][str(length)] += 1
        actual = self._sizes()
        if actual!=recorded:
            raise ValueError(f'unaccounted emission {self.key} added {actual-recorded} removed {recorded-actual}')
        return dict(piece=self.key,lod=self.lod,polygons=sum(actual.values()),
                    rawSources=self.raw.sources() if isinstance(self.raw,stock_surfaces.RawGroups) else {},
                    rawTriangles={k:len(v)//3 for k,v in self.raw.items()},
                    rows=[groups[token] for token in sorted(groups)])


def inventory(reports):
    """Combine unique piece/LOD reports. No placement weighting."""
    groups,seen = {},set()
    pieces = []
    for report in reports:
        key,lod = report['piece'],report['lod']
        if (key,lod) in seen:
            raise ValueError('duplicate source '+str((key,lod)))
        seen.add((key,lod))
        pieces.append({k:v for k,v in report.items() if k!='rows'})
        for row in report['rows']:
            token = row['id']
            counters = ('polygons','cuts','generators','callers')
            if token not in groups:
                groups[token] = dict(row,occurrences=0,pieces={},**{k:Counter() for k in counters})
            merged = groups[token]
            merged['pieces'][key] = row['occurrences']
            merged['occurrences'] += row['occurrences']
            for k in counters:
                merged[k].update(row[k])
    stocks,facets = [],[]
    for token in sorted(groups):
        row = groups[token]
        (facets if row['kind']=='facet' else stocks).append(row)
    return dict(schema=1,stage='before relief and burial',units='mm',
                pieces=sorted(pieces,key=lambda p:(p['piece'],p['lod'])),
                families=stocks,occurrences=sum(r['occurrences'] for r in stocks),
                unclassifiedFacets=facets)
