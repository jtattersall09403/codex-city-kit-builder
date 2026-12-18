"""Named construction calls bypassing Fabric primitives.

A composite owns one complete helper invocation. A panel owns only its
direct face calls. Partition keys distinguish repeated cuts within one
invocation and never enter the persistent identity. Structural parts and
fixings built by other helpers keep their own stock families.
"""
import math
import re
import sys


def composites(mm,shape):
    def turning(a):
        rows=a['profile']
        return dict(stations=[[mm(z-rows[0][0]),mm(r)] for z,r in rows],sides=int(a['n'])),None
    def size(*names):
        return lambda a: ({n:mm(a[n]) for n in names},None)
    return {
        "substructure.found": ("immersed footing","stepped bearing","wall",
            lambda a:(dict(kind=a["kind"],immersion=mm(a["immersion"]),
                           water=mm(a["water"]),cover=mm(a["cover"])),None)),
        'curtain_panel.infill': ('arched infill','staggered beds','wall',size('width','depth','base','top','opening','spring','lift')),
        'quoin._cut': ('keyed upright','dressed bed','wall',size('w','d','h','b')),
        'loftboards.lining': ('hip ceiling','mitred boarding','roof',size('width','slope','top','rise','thickness','bay')),
        'roofing._weatherbed': ('hip soffit','tapered lap','roof',size('width','slope','top','bed','thickness')),
        'tower_masonry.pier': ('tower pier','bonded lifts','wall',
            lambda a:(dict(width=mm(a['w']),depth=mm(a['d']),bevel=mm(a['b']),
                           core=bool(a['core']),landing=mm(a['landing'])),mm(a['h']))),
        'bedcap.fill': ('settled bed fill','continuous top chart','growth',
            lambda a:(dict(rings=[shape(r) for r in a['rings']],period=mm(a['period']) if a['period'] else None),None)),
        'leafcards.sprig': ('creased leaf sprig','stem seat','growth',
            lambda a:(dict(width=mm(a['width']),paired=bool(a['pair']),
                           bow=round(float(a['bow']),6),knee=a['knee'] is not None,
                           tile=None if a['tile'] is None else int(a['tile'])),
                      mm(math.dist(a['root'],a['tip'])))),
        'polish.turned': ('turned insert','lathe shoulders','fitting',turning),
        'fracture.battered': ('battered turning','broken edge','weather',turning),
        'fracture.archivolt': ('riven archivolt','radial joint','arch',
            lambda a:(dict(radius=mm(a['r']),depth=mm(a['depth']),thickness=mm(a['t']),
                           broken=int(a['free']),trim=bool(a['trim'])),mm(a['length']))),
        'twyllbek.folded_leaf': ('folded blade','double hub','growth',
            lambda a:(dict(shape(a['outline']),depth=mm(a['depth'])),None)),
        'polish.voussoir': ('cut voussoir','radial joint','arch',
            lambda a:(dict(radius=mm(a['r']),rise=mm(a['rise']),depth=mm(a['depth']),
                            thickness=mm(a['t']),bevel=mm(a['bev'])),mm(a['travel'][-1]))),
        'southwatch.wedge': ('raked ashlar','radial bond','tower',
            lambda a:(dict(inner=mm(a['r']),outer=mm(a['R']),height=mm(a['h']),
                      lip=mm(a['lip']) if not a['f'].lod else 0,bond=bool(a['bond'])),
                      mm(abs(a['b']-a['a'])*a['r']))),
        'undercroft.annulus': ('annular floor bay','radial cut','floor',
            lambda a:(dict(shape(a['base']),height=mm(a['height']),inner=bool(a['inner']),
                      outer=bool(a['outer'])),None)),
        'votive.mount': ('votive relief','recessed ground','tablet',
            lambda a:(dict(design=a['design'].__qualname__,depth=mm(a['depth']),
                      metric=bool(a['metric'])),None)),
        'fittings.plume': ('embossed reed fan','raised spine','trim',size('w','h')),
        'heraldry.emblem': ('cast sign emblem','chased outline','sign',
            lambda a:(dict(design=a['name']),None)),
        'records.leaf': ('embossed leaf','raised vein','trim',size('dx','dz','width')),
        'smithy.rosette': ('smithing rosette','raised petal','trim',size('r')),
        'chapel.lily': ('chased lily','folded petal','trim',size('w','h')),
        'sanctuary.flower': ('folded lily','raised keel','trim',size('w','h')),
        'reedrooms.rhomb': ('inlaid rhombus','layered field','trim',size('w','h')),
        'breach.rosette': ('stonecrop rosette','rooted tuft','growth',
            lambda a:(dict(size=mm(a['size']),leaves=int(a['count'])),None)),
        'breach.seep': ('trailing shoot','wet joint','growth',size('depth')),
        'breach.spoil': ('coping moss','buried foot','growth',size('w','rise')),
        'southwatch.sedge': ('sedge tuft','rooted blades','growth',size('size')),
        'homestead.sprig': ('moss sprig','anchored stem','growth',size('size')),
        'weathering.silt_line': ('sediment bank','rolled toe','damp',
            lambda a:(dict(rows=4),mm(2*a['half_width']))),
        'fibre_stock.woven_drop': ('woven drop','crossbar','wind',
            lambda a:(dict(columns=2*a['half_count'],stations=[mm(v) for v in a['steps']],
                           bands=[[mm(at),m] for at,m in a['bands']],depth=mm(a['depth']),
                           section=shape([a['point'](v,t) for t in (0,1) for v in (-1.,0.,1.)])),None)),
        'fibre_stock.skin': ('sewn reed skin','returned selvage','canopy',
            lambda a:(dict(rows=len(a['rows']),columns=len(a['rows'][0]),
                           section=shape([p[0] for p in a['rows'][0]])),None)),
    }


def combine(a):
    return ()


# A partition is local to a single call frame. Named surfaces are counted
# independently of their tessellation. Blank dimensions mean a fixed pattern
# in the named generator. The family also carries material and LOD.
PANELS={
    # site, operator, attachment, exposure, measured fields, partition
    'streets.fluted_order': ('fluted shaft','turned collars','portico','length',combine),
    'streets.gallery_order': ('capital tongue','necking','gallery','',lambda a:a['j']),
    'landmarks.fronton': ('pediment petal','carved disk','portico','',lambda a:a['j']),
    'roofing._apron': ('apron sheet','standing lock','roof','w lip pitch station',lambda a:a['i']),
    'roofing.flashing': ('flashing sheet','folded lap','roof','rise drop width gauge',lambda a:a['i']),
    'backing.runoff': ('metal gutter','folded heel','runoff','W H',combine),
    'truss.suspended': ('soffit underlay','hip mitre','roof','run rise a h',lambda a:a['side']),
    'returns.saddle': ('saddle skin','valley seam','roof','',lambda a:a['i']),
    'fittings.blade_arm': ('bracket end faces','rolled plate','sign','',combine),
    'rings.pennon': ('edged pennon','crossbar','wind','',combine),
    'rings.valance': ('scalloped valance','hanging hem','arena','',lambda a:a['j']),
    'rings.footway': ('dished runoff','curb seat','arena','',combine),
    'tribunal.seal': ('judicial cloth','crossbar','hall','',combine),
    'reedrooms.banner': ('woven banner','lashed rail','room','w h',combine),
    'reedrooms.mat': ('mat border weave','bound edge','floor','r',combine),
    'reedrooms.mount': ('screen panel','tensioned edges','rack','w d',lambda a:a['j']),
    'hold.woven': ('woven lining','returned rim','hold','w L',combine),
    'sanctuary.standard': ('notched cloth','hung edge','sanctuary','w h notch',combine),
    'sanctuary.wing': ('paired apron leaves','inlay','floor','',lambda a:(a['sgn'],a['i'])),
    'sanctuary.mosaic': ('mosaic petal and rim','inlay','floor','r',lambda a:a['j']),
    'residence.relief': ('heron hanging','batten','hall','',lambda a:a['s']),
    'residence.soffit': ('soffit leaf','coffer bed','ceiling','',lambda a:(a['q'],a['r'],a['i'])),
    'tribunal.ceiling': ('coffer leaf','recess','ceiling','',lambda a:(a['x'],a['y'],a['j'])),
    'tribunal.rosette': ('tribunal rosette','inlay','floor','',combine),
    'residence.rose': ('council rose','radial border','hall','',combine),
    'chapel.rose': ('chapel rose','radial border','sanctuary','',combine),
    'civic.compass.<locals>.tile': ('compass tessera','radial cut','walk','r R',combine),
    'civic.compass': ('compass point','inlay','walk','',lambda a:(a['j'],a['s'])),
    'promenade.knuckle': ('mitre tessera','inlay','walk','',lambda a:(a['sign'],a['i'])),
    'streetcraft.shoe': ('drain bore','socket stop','runoff','',combine),
    'streetcraft.waterwork.<locals>.pipe': ('pipe bore','socket stop','runoff','',combine),
    'streetcraft.waterwork.<locals>.course': ('cistern lid','top course','water','',combine),
    'streetcraft.waterwork': ('outlet recess','bored opening','water','',combine),
    'fittings.wallfont': ('basin water','bowl rim','fountain','',combine),
    'tidal.walk': ('plank end check','spike seat','pier','',lambda a:(a['j'],a['s'])),
    'castle.hacked_arms': ('defaced escutcheon','struck bed','gate','',combine),
    'castle.spoiled_base': ('spoiled plinth face','quarried edge','gate','',combine),
    'keep_parts.hacked_arms': ('defaced escutcheon','struck bed','gate','',combine),
    'keep_parts.spoiled_base': ('spoiled plinth face','quarried edge','gate','',combine),
    'records.writs': ('writ fragment','clinched corner','notice board','',lambda a:(a['x'],a['z'])),
    'southcellar.vault': ('watch vault web','haunch','cellar','h rise',combine),
    'gaol.vault': ('gaol vault web','haunch','cellar','',combine),
    'twyllbek.crownstone': ('fractured crown faces','riven crest','weather','w d h',combine),
    'reedcourt._batten': ('timber','lashed rail','frontage','w h',combine),
    'reedcourt.lintel': ('edged pennon','lashed rail','frontage','w',lambda a:(a['row'],a['i'])),
    'thatching.hem': ('reed fringe strip','eave return','roof','',lambda a:(a['j'],a['i'])),
    'marshboats.dugout': ('dugout shell','closed stems','hull','l b',combine),
    'marshboats._boards': ('floorboard bay','bevelled edges','boat','',lambda a:a['j']),
    'portcraft.ferry': ('ferry hood','arched cover','boat','',combine),
}


def panel(site,a,m,points,lod,key,mm,shape):
    """Return a role and the cut within this invocation. Unknown calls stay open."""
    if site=='twyllbek.flag_shell':
        loops=a['loops']
        p=dict(depth=mm(a['top']-a['base']),rings=[len(r) for r in loops],
               plan=shape([xy for r in loops for xy in r]))
        return 'scribed flag','continuous perimeter','walk',p,()
    if site in PANELS:
        op,joint,exposure,dimensions,partition=PANELS[site]
        p={k:mm(a[k]) for k in dimensions.split()}
        part=partition(a)
        if site=='streets.fluted_order':p.update(flutes=int(a['flutes']))
        if site=='streets.gallery_order':p.update(short=bool(a['short']))
        if site=='roofing._apron':p.update(slope=float(a['g']),span=mm(a['hi']-a['lo']))
        if site=='roofing.flashing':
            p.update(span=mm(a['end']-a['start']),first=bool(a['i']==0),
                     last=bool(a['i']==a['n']-1),fall=mm(a['b'][2]))
        if site=='returns.saddle':p.update(plan=shape(a['r']),levels=int(a['levels']))
        if site=='reedrooms.mount':p.update(service=a['kind'])
        if site=='marshboats._boards':p.update(boards=int(a['count']),cut=shape([a['a'][5],a['c'][5]]))
        if site=='records.writs':p.update(scale=float(a['k']))
        if site=='southcellar.vault':p.update(batter=float(a['batter']))
        if site=='streetcraft.waterwork':p.update(oval=bool(a['oval']))
        if site=='streetcraft.waterwork.<locals>.course':p.update(section=shape(a['profile']))
        if site=='streetcraft.waterwork.<locals>.pipe':p.update(section=shape(a['segments']))
        if site=='rings.footway':p.update(cellar=bool(a['cellar']))
        return op,joint,exposure,p,part
    if site=='backing.tilefield' and m in ('fired','smoked'):
        # The course is a single scribed skin with a returned drip. The
        # parallel cap rolls and their terminal details are independent.
        p=dict(cut=shape(a['xy']),slope=float(a['pitch']),course=mm(a['rise']))
        return 'scribed pan course','overlapped drip','roof',p,a['i']
    if site=='lanes.install.<locals>.build':
        label={'setts':'carriageway bed','wash':'walking shoulder','basalt':'paving skirt'}.get(m)
        if label:
            return label,'continuous grade','road',dict(surface=m),m
    if site=='district.build.<locals>.<lambda>' and key=='Water' and m=='glaze':
        return 'water plane','tidal datum','landscape',shape(points),()
    if site=='thatching._straight':
        if lod:
            return 'rush course','head lap','roof',dict(width=mm(a['width']),step=mm(a['step'])),a['j']
        return 'eave splint','folded end','roof',dict(width=mm(2*a['w'])),a['i']
    if site=='promenade.walk':
        if 'v' not in a:
            return 'border lozenge','inlay','walk',{},(a['side'],a['i'])
        role='star ray' if len(points)==3 else 'ring tessera'
        return role,'inlay','walk',{},a['j']
    if site=='baths.tesserae':
        role='bath border chip' if len(points)==3 else 'bath lozenge'
        return role,'inlay','floor',shape(points),(
            (a['i'],a['u'],a['t']) if len(points)==3 else (a['s'],a['j'],a['k']))
    if site=='baths.enrich':
        if m=='bronze':
            return 'spout fan blade','raised rib','bath',{},(a['u'],a['v'],a['j'])
        return 'drain quatrefoil','inlay','bath',{},a['j']
    if site=='boats.deck_planks':
        p=dict(planks=4 if lod else a['count'],beam=mm(2*max(a['Y'])),length=mm(a['X'][-1]-a['X'][0]))
        return 'deck plank','laid seam' if lod else 'bevelled seam','hull',p,a['i']
    if site=='boats.hull':
        p={k:mm(a[k]) for k in ('L','B','draft','deck')}
        if m=='oak' and points[0][1]*points[2][1]<0:
            if all(v[2]<0 for v in points):return 'garboard floor','keel closure','hull',p,()
            return 'deck underside','returned lining','hull',p,()
        if m=='drift' and isinstance(a['t'],int):
            return 'stem closure','end grain','hull',p,a['t']
        if any(v is a['q'] for v in points):
            p['courses']=4 if lod else 10
            return 'side strake','returned lip','hull',p,(a['s'],a['j'])
        return 'bulwark band','parallel skins','hull',p,(a['s'],m)
    return None


class RawGroups(dict):
    """Record the actual writer of each direct vertex buffer. Unknown writers
    remain visible in rawTriangles, with no claimed role or component count."""
    def __init__(self,key):
        super().__init__()
        self.key=key
        self.writers={}

    def __setitem__(self,m,values):
        frame=sys._getframe(1)
        origin=frame.f_globals['__name__'].split('.')[-1]+'.'+frame.f_code.co_qualname
        super().__setitem__(m,values)
        self.writers[m]=(origin,frame.f_lineno,values)

    def sources(self):
        result={}
        for material,values in self.items():
            name,line,v=self.writers.get(material,('',0,None))
            if v is not values:continue
            op=None
            if name=='land.terrain' and self.key=='Land' and material=='silt':
                op='triangulated land height field'
            if (name=='public_space.install.<locals>.make' and
                re.fullmatch(r'Yard[EW]\d+[NS]\d+',self.key)):
                op={'wash':'yard wash paving','flags':'yard flag paving','damp':'damp paving',
                    'setts':'yard setts','patina':'steep yard margin'}.get(material)
            if op:
                result[material]=dict(operator=op,generator=name,caller=name+':'+str(line),
                                      triangles=len(values)//3)
        return result
