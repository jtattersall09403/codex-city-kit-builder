"""Thornmarsh external fabric. Metres, origin at centre, entry on local -Y.

Gideon's 3.2 m wall grid and 3.4 m lifts allow a common interior survey.
The folded ridge and everted verge are local reconstructions. Repeating
runs, gable stops, porch, hearth and moving leaves are separate solids.
"""
from functools import partial
from math import cos, sin, pi
from random import Random

import numpy as np
import streets
import thatching
import roofing
import swept_tile
from quarries import pane

BAY, RISE = 3.2, 3.4
STYLES = ('dres', 'reed', 'imperial', 'temple', 'palace')


def _window(f, reed, *, compact=False, west_rim=False):
    b = f.box
    f.socket('light', 0, 0, 1.01)
    if reed:
        b('shadow', 0, .24, 1.73, 1.17, .056, 1.45)
        for k in range(6):
            x = (k - 2.5) * .184
            f.beam('drift', (x, .064, .967), (x+.012, .064, 2.46), .055, rounds=6)
        for k in range(4):
            b('wicker', 0, .115, 1.171+k*.35, 1.173, .066, .117, .008)
        return
    if west_rim:
        from dres_section import light
        light(f, domestic=True, exterior=True)
    else:
        pane(f, 0, .184, 1.73, 1.16, .046, 1.44, shift=(.11, .34), bed=.029)
        for x in (-.29, 0, .29):
            b('oak', x, .111, 1.73, .053, .114, 1.44, .006)
        for h in (1.42, 1.99):
            b('oak', 0, .067, h, 1.18, .091, .071, .006)
    # The shutters fold back past both jambs. The pintles register on
    # their outer edges and the braces bear towards the lower pintle.
    for s in (-1, 1):
        x = s * 1.02
        if f.lod:
            b('cedar', x, -.081, 1.73, .565, .114, 1.425)
            continue
        for dx in (-.19, 0, .19):
            b('cedar', x+dx, -.081, 1.73, .186, .114, 1.425, .007)
        for h in (1.176, 2.284):
            if compact:
                from metalstock import strap
                strap(f,'iron',x-.068*s,-.151,h,.613,.043,.056,.006)
            else:
                b('iron', x-.068*s, -.151, h, .613, .043, .056, .006)
            f.turn('bronze', .684*s, -.153, [(h-.067,.033),(h+.068,.033)], 8,
                   game_error=.0008 if compact else None)
        f.beam('oak', (x-.21*s, -.151, 1.19), (x+.21*s, -.151, 2.264), .071, .056, .008)


def _bay(f, family, door, *, west_rim=False):
    _wall(f, family, door, west_rim=west_rim)
    # A recessed bed under the next lift. The two shell faces and lintel
    # are independently worked and can retreat several mm at a course end.
    # Carry the bearing slightly past the bay ends. Keep all openings clear.
    stone = dict(reed='wicker',dres='ochre',imperial='brick',palace='plaster')[family]
    f.box(stone,0,.192,RISE,BAY,.137,.078)
    f.box(stone,BAY/2,.192,RISE,.092,.091,.056)
    f.hit(0,.192,RISE,BAY,.137,.078)


def _reed_bed(x,y,z):
    # In the opaque side panel, well behind the weather face. The panel
    # triangle and winding checks in test_thorn_bays guard both stations.
    return abs(abs(x)-1.47)<.12 and .035<y<.17 and 2.80<z<3.01


def _wall(f, family, door, *, west_rim=False):
    if west_rim and (door or family != 'dres'):
        raise ValueError('WestRim requires a Dres light')
    compact = not door and not f.lod and f.profile=='game'
    if not door and not west_rim:
        # Fixed windows. A shot cannot penetrate the grille into an empty shell.
        f.hit(0, .227 if family == 'reed' else .173, 1.73, 1.16, .087, 1.44)
    if family == 'imperial':
        streets.bay(f, 'brick', 'entry' if door else 'light',compact=compact,fanlight=door)
        if f.lod and not door:
            # Preserve the depth break at the open leaves, cleats and sill
            # corbels. The iron and individual edge cuts resolve only up close.
            for side in (-1,1):
                x = side*1.048
                f.box('oak',x,-.129,1.73,.424,.103,1.418)
                for z in (1.23,2.23):
                    f.box('oak',x,-.182,z,.428,.067,.105)
                f.box('freestone',side*.486,-.128,.826,.142,.244,.26)
        return
    reed = family == 'reed'
    b = f.box
    m = {'reed': 'wicker', 'dres': 'ochre', 'palace': 'plaster'}[family]
    timber = 'drift' if reed else 'oak'
    half, low, top = (.75, 0., 2.29) if door else (.58, 1.01, 2.45)
    for s in (-1, 1):
        b(m, s*(1.6+half)/2, .19, 1.7, 1.6-half, .38, RISE, hit=True)
        b(timber, s*(half+.071), .074, (top+low)/2, .144, .354, top-low, .016)
        # Slightly battered plaster shoulders protect the jamb from splash.
        if not reed:
            toe = 1.452*s
            f.turn(m, toe, .047, [(0,.211),(.461,.203),(2.71,.143),(3.25,.176)], 12)
        else:
            f.beam('drift', (s*1.47, .018, 0), (s*1.47, .018, RISE), .224, rounds=9)
            thatching.post_binding(f, s*1.47, .018, 2.82, .118, 4,
                                   buried=_reed_bed if compact else None)
            for k in range(3):
                x = s*(half+.281+k*.188)
                f.beam('drift', (x, .013, .085), (x+.02*s, .013, 3.2), .067, rounds=6)
        # Split the plinth at the threshold so there is a real door bore.
        length = 1.6 - half if door else 1.6
        m0 = 'drift' if reed else 'oldstone' if family == 'palace' else 'splash'
        n = 1 if reed or f.lod else 2
        for k in range(n):
            x = s*(1.6-(k+.5)*length/n)
            b(m0, x, .102, .155, length/n-.005, .566, .31, .015)
        b(timber if reed else 'patina', s*(1.6-length/2), .06, .341, length-.005, .501, .081, .009)
    b(m, 0, .19, (RISE+top)/2, 2*half, .38, RISE-top, hit=True)
    if door:
        f.socket('load', 0, .103, 0)
        b('freestone', 0, -.035, .001, 1.747, .696, .071, .012)
    else:
        b(m, 0, .19, low/2, 2*half, .38, low, hit=True)
        b(timber, 0, -.025, .943, 1.614, .469, .136, .018)
        _window(f, reed, compact=compact and family=='dres', west_rim=west_rim)
    b(timber, 0, .031, top+.048, 2*half+.381, .387, .113, .012)
    if not reed:
        rise = .624 if door else .443
        arch = 'ivory' if family == 'palace' else 'oak'
        f.arch(arch, 0, -.053, top+.057, half, .148, .216, 13, rise=rise)
        outline = [(half*cos(pi*i/12), top+.057+rise*sin(pi*i/12)) for i in range(13)]
        f.slab('shadow', outline, -.012, .057)
        for x in (-half*.54, 0, half*.54):
            h = rise*(1-(x/half)**2)**.5
            b('bronze', x, -.066, top+.057+h*.5, .047, .061, h, .004)
    else:
        for side in (-1,1):
            f.beam(timber, (side*1.47,-.037,2.39), (side*.658,-.053,3.226), .144, rounds=8)
    b(timber, 0, .016, 3.274, 3.2, .459, .252, .021)
    f.socket('left', -1.6, 0, 0)
    f.socket('right', 1.6, 0, 0)


def _rise(run, reed):
    return run * (.847 if reed else .686)


def _roof(f, depth, reed, end, *, mid_roll=False):
    """One width of a gable. If end, the +X verge rises into a pair of horns.

    Opposite end is this same component rotated by pi. Front and back meet
    exactly on the cap. Contact heights stay invariant along interior seams.
    """
    run = 1.6*depth + .591
    height = _rise(run, reed)
    right = 2.104 if end else 1.6
    material = 'rush' if reed else 'smoked'
    wood = 'drift' if reed else 'oak'

    def z(x, v):
        t = v/run
        return (.094 + height*(1-t)*(1 if reed else 1-.406*t)
                + (.054 if reed else .501)*max(0., x-.88)**2*(1-.34*t)*end)

    # Individual strips of solid weatherboard. Winding is upwards on the
    # outside. The folds have a closed soffit where the rake projects.
    width = right+1.6
    spans = [-1.6,.88,1.26,1.63,right] if end else [-1.6,right]
    stages = 1 if reed else depth*2
    # Hold the eave on a continuous wall plate. At the verge the last
    # shoulders are lifted, so split the stop and bury it in the rake.
    cuts = [-1.6, .91, 1.27, 1.6] if end else [-1.6,1.6]
    for x,X in zip(cuts,cuts[1:]):
        for side in (-1,1):
            h = z(x, run-.591)-.088
            f.box(wood,(x+X)*.5,side*(run-.791),h/2-.029,X-x,.41,h+.058,.014)
            if not f.lod or (reed and f.profile=="game"):
                n=max(1,round((X-x)/.52))
                for j in range(n):
                    u=x+(j+.5)*(X-x)/n
                    f.beam(wood,(u,side*(run-.694),z(u,run-.694)-.218),
                           (u,side*(run-.025),z(u,run-.025)-.237),.119,.119,.011)
    for side in (-1,1):
        # The roof uses positive v toward -Y. Feed the backing panels in
        # decreasing signed order so the upper ring winds counterclockwise.
        for i in range(stages):
            v = run*i/stages
            V = run*(i+1)/stages
            for x,X in zip(spans, spans[1:]):
                corners = [(x,V),(X,V),(X,v),(x,v)][::-side]
                f.loft(material, [[(u,side*p,z(u,p)+dz) for u,p in corners]
                                  for dz in (-.216,0.)])
            if end:
                # Pargeted gable behind the flaring verge.
                a = 1.471
                p = [(side*v,-.064),(side*V,-.064),(side*V,z(a,V)-.106),(side*v,z(a,v)-.106)]
                with f.at(x=a,a=pi/2):
                    f.slab('wicker' if reed else 'ochre', p[::side], 0, .216)
                if not f.lod:
                    n=max(2, round((V-v)/.192))
                    for j in range(n):
                        t=v+(V-v)*(j+.5)/n
                        h=z(1.56,t)-.093
                        f.box(wood,1.591,side*t,h*.5,.091,.055,h,.008)
                elif not reed:
                    # Keep the weatherboards at the same centres and
                    # projection as the near gable. Three flat faces carry
                    # the correct vertical grain and read as timber across
                    # the distance switch without dense worked edges.
                    n=max(2,round((V-v)/.192))
                    for j in range(n):
                        y=side*(v+(V-v)*(j+.5)/n)
                        h=z(1.56,abs(y))-.093
                        lo,hi=y-.0275,y+.0275
                        inner,outer=1.571,1.6365
                        front=[(outer,lo,0),(outer,hi,0),(outer,hi,h),(outer,lo,h)]
                        f.face(wood,front,uv=[(-.0275,0),(.0275,0),(.0275,h),(-.0275,h)])
                        for q,u in ((lo,1),(hi,-1)):
                            f.face(wood,[(inner,q,0),(outer,q,0),(outer,q,h),(inner,q,h)][::u],
                                   uv=[(0,0),(outer-inner,0),(outer-inner,h),(0,h)][::u])

                f.beam(wood,(1.603,side*v,-.023),(1.603,side*V,-.023),.13,.166,.012)
                f.beam(wood,(1.618,side*v,z(1.618,v)-.247),
                       (1.618,side*V,z(1.618,V)-.247),.132,.171,.012)
                f.hit(1.46,side*(v+V)/2,.5*(z(a,V)-.082),.2,V-v,z(a,V)-.082)
                f.beam(wood if reed else 'patina', (right,side*v,z(right,v)+.011),
                       (right,side*V,z(right,V)+.011), .257, .292, .018)
            for x,X in zip(spans,spans[1:]):
                if i == stages-1:
                    f.beam(wood,(x,side*run,z(x,run)-.145),(X,side*run,z(X,run)-.145),
                           .208,.205,.015)
            # Roof collision in pitched sections. One slab per longitudinal
            # span keeps a raised verge from flattening the central field.
            for x,X in zip(spans,spans[1:]):
                u=(x+X)*.5
                t=np.array((0.,side*(V-v),z(u,V)-z(u,v)))
                length=float(np.linalg.norm(t))
                t/=length
                across=np.array((float(side),0.,0.))
                with f.at(u,side*(v+V)*.5,(z(u,v)+z(u,V))*.5-.056,
                          axes=np.column_stack((across,t,np.cross(across,t)))):
                    f.hit(0,0,0,X-x,length,.191)
        if reed:
            def sheaf(u,v,lift):
                x = (right-1.6)*.5-side*u
                return x,side*v,z(x,v)+lift
            thatching._straight(f,sheaf,width,0.,run,depth*2+1,Random(f.key+str(side)),outshut=True,returned=True)
        else:
            # Courses overlap along the pitch. Round barge rolls turn up at
            # the outer verge. Their lower beds follow the same curved stations.
            steps=stages if f.lod and not (mid_roll and f.profile=='game') else 2*stages
            for j in range(steps):
                v,V=run*j/steps,run*(j+1)/steps
                for x,X in zip(spans,spans[1:]):
                    corners=[(x,V,.071),(X,V,.071),(X,v,.009),(x,v,.009)][::-side]
                    f.loft('smoked', [[(u,side*p,z(u,p)+dz+r) for u,p,r in corners]
                                      for dz in (-.079,.0)])
            if not f.lod:
                for j in range(round(width/.32)):
                    x=-1.6+width*(j+.5)/round(width/.32)
                    for k in range(stages):
                        v,V=run*k/stages,run*(k+1)/stages
                        f.beam('smoked',(x,side*v,z(x,v)+.072),
                               (x,side*V,z(x,V)+.072),.109,rounds=6)
            elif mid_roll and f.profile=='game':
                # Keep the actual roll pitch and lifted eave in the game
                # middle cut. Lower tabs seat in unchanged ceramic pans;
                # ten exposed triangles per span instead of round tubes.
                for j in range(round(width/.32)):
                    x=-1.6+width*(j+.5)/round(width/.32)
                    stations=[(x,side*v,z(x,v)+.072)
                              for v in np.linspace(0,run,stages+1)]
                    swept_tile.roll(f,stations,.109,foot=.116,crest=.047)
        if end and not reed:
            f.beam('patina', (right,side*.91,z(right,.91)), (right+.129,-side*.439,z(right,0)+.853), .176,.194,.019)
            f.beam('bronze', (right+.108,-side*.261,z(right,0)+.652),
                   (right+.146,-side*.598,z(right,0)+1.055), .102,.121,.012)
    for x,X in zip(spans,spans[1:]):
        f.beam(wood if reed else 'patina',(x,0,z(x,0)+.112),(X,0,z(X,0)+.112),
               .298,rounds=9)
    if not end:
        # Tongue the running boards into their neighbours below the tile
        # bed. Use two depths so adjacent runs never share exposed faces.
        for edge in (-1,1):
            for side in (-1,1):
                for i in range(stages):
                    v, V = run*i/stages, run*(i+1)/stages
                    def tongue(t):
                        return z(0,t)-.112+edge*.043
                    a, b = tongue(v), tongue(V)
                    with f.at(x=edge*BAY/2,a=pi/2):
                        f.slab(material,[(side*v,a-.032),(side*V,b-.032),
                                         (side*V,b+.032),(side*v,a+.032)][::side],0,.105)
    f.socket('ridge', 0, 0, z(0,0))


def _walk(f, entry):
    """Single segment of a covered walk. Supports flank the central load path."""
    b=f.box
    for s in (-1,1):
        x=s*1.281
        b('splash',x,-1.721,.198,.408,.417,.396,.024,True)
        f.turn('oak',x,-1.721,[(.348,.171),(.491,.166),(.636,.109),
                               (2.213,.104),(2.347,.172),(2.478,.167)],12)
        f.hit(x,-1.721,1.401,.257,.257,2.098)
        b('bronze',x,-1.721,2.303,.318,.316,.081,.007)
        f.beam('oak',(x,-1.721,1.981),(x,-1.041,2.661),.133,.127,.012)
        f.beam('oak',(x,-2.124,2.461),(x,.033,2.928),.179,.184,.013)
    b('oak',0,-1.727,2.475,3.2,.208,.171,.014)
    if entry:
        for s in (-1, 1):
            f.hit_beam((s*1.596,-.978,2.567),(0,-.978,4.011),.174,2.259)
        f.slab('ochre',[(-1.589,2.468),(1.589,2.468),(0,3.894)],-1.711,.191)
        for s in (-1,1):
            f.beam('ivory',(s*1.536,-1.827,2.411),(-s*.223,-1.827,4.12),.176,.205,.013)
            f.beam('patina',(s*.173,-1.859,3.953),(s*.487,-1.859,4.456),.098,.121,.012)
            f.beam('oak',(s*.476,-1.829,2.493),(0,-1.829,3.469),.109,.124,.012)
            f.beam('smoked',(s*1.601,-2.11,2.497),(0,-2.11,3.958),.176,.202,.012)
            p=[(0,3.933),(s*1.596,2.474),(s*1.596,2.679),(0,4.112)]
            f.slab('smoked',p[::s],-.978,2.259)
            # The porch eave is level. The flanking walk climbs 448 mm
            # to the wall. Return the tiles up its cheek and dress a rolled
            # cover over both edges. Keep the soffit above the tie.
            with f.at(x=s*BAY/2,a=pi/2):
                f.slab('smoked',[(-2.125,2.561),(.016,2.561),
                                 (.016,3.141),(-2.125,2.706)],0,.123)
            f.beam('smoked',(s*BAY/2,-2.144,2.712),
                   (s*BAY/2,.017,3.15),.144,rounds=8)
        f.slab('quarry',[(-.41,2.521),(.41,2.521),(0,3.393)],-1.819,.071)
        b('bronze',0,-1.865,2.933,.053,.063,.813,.009)
        # The adjoining ties weather independently at the porch. A recessed
        # tongue bridges each end without forcing the arrises to coincide.
        for s in (-1,1):
            b('oak',s*BAY/2,-1.727,2.475,.216,.157,.144,.006)
    else:
        # Define the transverse axis explicitly. The generic beam basis
        # switches axes on a shallow rake and would drop a 3.2 m slab
        # across the player's head when approaching the threshold.
        run=np.array([0., 2.202, .472])
        pitch=run/np.linalg.norm(run)
        across=np.array([1.,0.,0.])
        axes=np.column_stack((across,pitch,np.cross(across,pitch)))
        with f.at(0,-1.05,2.817,axes=axes):
            f.hit(0,0,0,3.2,np.linalg.norm(run),.172)
        with f.at(a=pi/2):
            f.slab('smoked',[(-2.151,2.494),(.051,2.969),(.051,3.132),(-2.151,2.684)],0,3.2)
        for j in range(10):
            x=(j-4.5)*.32
            f.beam('smoked',(x,-2.163,2.677),(x,.024,3.128),.113,rounds=7)


def _lantern(f):
    """Temple ridge vent. Two saddles straddle the ridge, cross bars carry the hood."""
    b=f.box
    for s in (-1,1):
        b('patina',0,s*.418,-.299,1.598,.229,.887,.022)
        b('ivory',0,s*.441,.129,1.863,.257,.135,.016)
        for x in (-.655,.655):
            b('oak',x,s*.418,.886,.159,.172,1.421,.012)
            b('bronze',x,s*.418,1.446,.231,.226,.108,.008)
        f.arch('patina',0,s*.423,1.032,.586,.176,.176,11,rise=.432)
        b('oak',0,s*.438,1.573,1.726,.189,.134,.01)
        for j in (-1,0,1):
            b('bronze',.247*j,s*.441,.782,.063,.061,1.185,.007)
        f.beam('patina',(s*1.052,0,1.485),(-s*.209,0,2.809),.149,.179,.016)
        f.slab('smoked',[(0,2.427),(s*1.011,1.422),(s*1.011,1.641),(0,2.65)][::s],0,1.239)
        f.beam('bronze',(s*.041,0,2.612),(-s*.33,0,3.177),.092,.116,.011)
        b('oak',0,s*.506,.226,1.81,.199,.128,.012)
    f.turn('bronze',0,0,[(.431,.345),(.486,.363),(.574,.242),(1.114,.149),(1.328,.092),(1.567,.092)],14)
    f.hit(0,0,1.04,1.51,1.03,2.514)


def _hip(f,w,d):
    W,D=w*BAY+1.26,d*BAY+1.26
    H,R=1.174*d+.412,max(1.6,(w-d)*BAY+.824)
    roofing.hip(f,W,D,-.039,H,R,return_second=True,projecting=True)
    # The hip's rake reduces the projected width toward the ridge.
    for j in range(4):
        with f.at(z=-.039,a=j*pi/2):
            width,span=(W,D) if j%2==0 else (D,W-R)
            ridge=R if j%2==0 else 0.
            base=(D if j%2==0 else W)/2
            up=np.array([0.,span/2,H])
            length=np.linalg.norm(up)
            up/=length
            axes=np.column_stack(([1.,0.,0.],up,[0.,-up[2],up[1]]))
            # Cover the triangular void between two tapered stair-step
            # hulls with a raking hip rib under the existing tile roll.
            # At the centre of each of the eight bands the two plates
            # meet. The maximum transverse gap is half a band at its foot.
            start=np.array([-width/2,-base,0.])
            vector=np.array([(width-ridge)/2,span/2,H])
            length_hip=np.linalg.norm(vector)
            along=vector/length_hip
            cross=np.array([-along[1],along[0],0.])
            cross/=np.linalg.norm(cross)
            half=abs(cross[0])*vector[0]/16 + .015
            with f.at(*(start+vector*.5-[0,0,.075]),
                      axes=np.column_stack((cross,np.cross(along,cross),along))):
                f.hit(0,0,0,half*2,.168,length_hip+.024)
            with f.at(0,-base,0,axes=axes):
                for i in range(8):
                    t=(i+.5)/8
                    f.hit(0,t*length,0,width*(1-t)+ridge*t,length/8,.167)


def assemble(lib, put, style, w, d, levels):
    """Add exactly the stock used and emit its poses into a caller-owned scene."""
    if any(type(k) is not int for k in (w,d,levels)) or style not in STYLES or w not in (3,5) or d not in (2,3) or levels not in (1,2):
        raise ValueError('Expected a Thornmarsh style, 3 or 5 bays, depth 2 or 3, 1 or 2 lifts')
    family = 'palace' if style=='temple' else style
    front=-1.6*d
    for level in range(levels):
        for j in range(4):
            n, span = (w,d) if j%2==0 else (d,w)
            a = j*pi/2
            for i in range(n):
                door = (level==j==0 and i==w//2)
                u, v = (i-(n-1)*.5)*BAY,-span*1.6
                key = 'Tm'+family.title()+('Entry' if door else 'Light')
                lib.setdefault(key,partial(_bay,family=family,door=door))
                put(key,u*cos(a)-v*sin(a),v*cos(a)+u*sin(a),level*RISE,a)
    lib.setdefault('Leaf',partial(streets.leaf,detailed=True))
    put('Leaf',0,front+.103,0,0)
    roof=levels*RISE
    if style == 'imperial':
        key='TmHip'+str(w)+str(d)
        if key not in lib:
            # Request the common Hip recipe's fired game-distance pans before
            # assigning our site key. The clay sheet had a bright orange cast.
            stock=f'Hip{w}x{d}'
            catalogue={stock:partial(_hip,w=w,d=d)}
            catalogue=roofing.compact_hips(catalogue,[stock])
            lib[key]=roofing.fired_distant(catalogue,[stock])[stock]
        put(key,0,0,roof,0)
        return
    if style=='temple':
        lib.setdefault('TmSanctum',_lantern)
        put('TmSanctum',0,0,roof+.094+_rise(d*1.6+.591,False),0)
    reed=family=='reed'
    for i in range(w):
        x=(i-w//2)*BAY
        end=i in (0,w-1)
        key='Tm'+('Sheaf' if reed else 'Fold')+str(d)+('Stop' if end else 'Run')
        lib.setdefault(key,partial(_roof,depth=d,reed=reed,end=end))
        put(key,x,0,roof,pi if i==0 else 0.)
        if not reed:
            gable=i==w//2 and style in ('temple','palace')
            key='TmPorch' if gable else 'TmWalk'
            lib.setdefault(key,partial(_walk,entry=gable))
            put(key,x,front,0,0)


def warehouse(lib, put, w, d, levels):
    """Apply the working end to an existing two-storey folded roof shell."""
    from drying import platform, grille, hood
    if w not in (3,5) or d not in (2,3) or levels != 2:
        raise ValueError('The loading hood needs a clear upper storey')
    lib.setdefault('TmDrying', platform)
    lib.setdefault('TmHood', hood)
    lib.setdefault('TmGrille', grille)
    # Rear delivery. The original front walk, door and load datum remain untouched.
    put('TmDrying',0,d*BAY/2,0,pi)
    put('TmHood',0,d*BAY/2,0,pi)
    for sign in (-1,1):
        put('TmGrille',sign*w*BAY/2,0,levels*RISE,sign*pi/2)
