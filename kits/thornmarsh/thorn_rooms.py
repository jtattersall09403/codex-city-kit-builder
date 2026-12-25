"""Bake the same measured Thorn plots as individual cells.

From a staged site run python src/thorn_rooms.py [--only ID ...] [--walk].
A selection is an isolated trial. Only a successful complete run publishes
atlas/rooms/index.json. A service is a programme, not an installed game actor.
"""
from pathlib import Path
from functools import partial
import argparse
import math
import tempfile

import numpy as np

import clearance
import homestead
import housing
import roomcheck
import roomkit
from fabric import frame
from roomkit import check, read, write

# Paired to the wall stock in house. Each occupied service needs both
# an object volume and a separate reachable use or inspection point.
USES = {
    'home': ('household chest', 'resident'),
    'inn': ('cooking pot', 'cook'),
    'apothecary': ('alchemy laboratory station', 'alchemist'),
    'smithy': ('stock chest', 'smith'),
    'palace': ('audience seat', 'petitioner'),
    'vicecanons': ('council stolen goods chest', 'clerk'),
    'riana': ('reading desk', 'reader'),
    'one': ('arcane enchanter', 'enchanter'),
    'temple': ('Saint Roris shrine', 'devotee'),
    'nine': ('Nine shrine', 'devotee'),
    'store': ('saltrice sacks', 'porter'),
    'factor': ('ledger desk', 'factor'),
    'trader': ('vendor inventory container', 'merchant'),
    'safehouse': ('member chest', 'keeper'),
    'chainbreakers': ('member chest', 'keeper'),
    'cardruhn': ('shipping strongbox', 'factor'),
    'ulvarys': ('letter chest', 'factor'),
    'guard': ('arms chest', 'guard'),
}
FORT = {'barracks','captain','quartermaster','bond'}
MATERIALS = {'reed':'wicker', 'dres':'ochre', 'imperial':'plaster',
             'palace':'oldstone', 'temple':'plaster'}
COUNTERS = {'inn','apothecary','one','trader','factor','ulvarys','cardruhn','smithy','vicecanons'}
BEDS = {'inn','home','guard','safehouse','chainbreakers'}


def survey(b,source,*,expected=None):
    w,d,n = b['w'],b['d'],b['levels']
    check(all(type(v) is int for v in (w,d,n)) and w in (3,5)
          and d in (2,3) and n in (1,2), b['id'], 'unsupported spans')
    style,service = b['style'],b.get('service','home')
    check(style in MATERIALS and service in USES.keys() | FORT, b['id'], style, service)
    # Verify all four actual courses, including the two side returns.
    # Reuse housing's checks for bay pitch, handedness, duplications and level.
    family = 'palace' if style=='temple' else style
    prefix = 'Tm'+family.title()
    parts = {prefix+'Entry':'plasterentry', prefix+'Light':'plasterlight'}
    if expected is not None:
        parts[prefix+'Solid']='plastersolid'
    rows = []
    for key,*pose in source['layout']:
        if pose[4]!=b['id']:
            continue
        if key in parts or key in ('Leaf','Casement'):
            rows.append([parts.get(key,key), *pose])
    actual = housing.recover(rows,b['id'],dict(bays=[w,d],levels=n,service=service,
                             centre=[b['x'],b['y'],b['z']],yawDegrees=math.degrees(b['a'])))
    walls = [['W'*k for k in (w,d,w,d)] for _ in range(n)]
    walls[0][0] = 'W'*(w//2)+'D'+'W'*(w//2)
    if expected is not None:
        check(sum(row[0] in parts.values() for row in rows)==2*(w+d)*n,
              b['id'],'missing physical panel')
        walls = expected
    check(actual['walls']==walls, b['id'], 'window or door mismatch')
    return dict(walls=actual['walls'], style=[MATERIALS[style]]*n, tradition=style, trade=service,
                flue=None, rank=2 if style in ('temple','palace') else 1,
                paving='clay' if style in ('temple','dres') else 'flags',
                leaves=[['Leaf',0,-d*1.6+.103,0,math.pi]])


class Cell(housing.Dwelling):
    """Keep the homestead structure, return stair, deck cuts and load leaf."""
    open_guard = True

    @property
    def wooden_sill_brackets(self):
        # Only the Dres lining supplies its own bonded stone corbels.
        return self.spec['tradition'] != 'dres'

    @property
    def stable_paving_mid(self):
        # Keep the clay floor's fired/reclaimed pattern in the reduced cut.
        return self.spec['tradition'] == 'dres'

    def programme(self):
        W,D = self.W,self.D
        self.trade = service = self.spec['trade']
        self.hearthY = None
        if service in FORT:
            self.fort(service)
            self.spec['services']=[dict(service=service,reserves=[r['role'] for r in self.reserves])]
            return
        obj,user = USES[service]
        X = W - 1.6
        # Keep the west bay accessible beside the stair foot. The service
        # station faces into the room, across the opposite public counter.
        def actor(label,x,y,z=.017,a=0.):
            self.station(label+' access',x,y,z,a)
        self.checks['centre'] = [0,0,.018]
        lab = service in ('apothecary','one')
        self.reserve(obj,-X,-D+1.,.017,2.06 if lab else 1.56,1.1,2.04 if lab else 1.53,math.pi)
        actor(user,-X,-D+2.21,a=math.pi)
        self.views['Service'] = [[-.38,-D+2.7,1.55],[-X,-D+1.,1.09],20]
        if service in COUNTERS:
            actor('seller',X,-D+.91)
            actor('buyer',X,-D+2.73,a=math.pi)
            self.reserve('till',X+.58,-D+1.778,1.069,.417,.338,.4)
        if service in BEDS:
            loft = (self.levels-1)*homestead.H
            y = -D+.84 if loft else D-.84
            self.reserve({'inn':'rented bed','safehouse':'member bed','chainbreakers':'member bed'}.get(service,'single bed'),X,y,loft+.009,2.05,.87,1.25)
            self.station('wake',X,y+(1.055 if loft else -1.04),loft+.009)
        elif service not in COUNTERS:
            self.reserve('offerings' if service in ('temple','nine') else 'records chest',
                         X,-D+.94,.017,1.49,.89,1.14)
            actor('visitor',X,-D+2.03,a=math.pi)
        if self.levels>1:
            self.checks['loft'] = [0,-D+1.41,homestead.H]
            if service not in BEDS:
                self.reserve('private container',-X,-D+.825,homestead.H+.009,1.33,.74,1.06)
                actor('archive',-X,-D+1.92,homestead.H+.009,math.pi)
        if service=='inn':
            check(self.levels==2 and self.d==3,self.name,'dock inn needs a separate loft and social bay')
            actor('purse-cutter',-X,.42)
            actor('trainee',-X+1.18,.42)
            self.views['Guest']=[[X,.57,homestead.H+1.47],[X,-D+.82,homestead.H+1.10],20]
        if service=='vicecanons':
            actor('log handover',1.83,-1.31)
            actor('Vicecanon',1.83,-2.62, a=math.pi)
        if service=='ulvarys':
            check((self.n,self.d,self.levels)==(5,3,2),self.name,'stack aisles require five by three bays and a loft')
            self.reserve('factor strongbox',-4.54,-3.8,.017,.83,.58,.68,math.pi)
            actor('strongbox',-4.54,-2.71,a=math.pi)
            actor('watch west',-1.85,.62)
            actor('watch east',2.05,.62)
            # A hiding place on the screened side of the winnowing bins.
            hide=[-2.27,-3.22,.017]
            self.checks['wait until close']=hide
            self.checks['factor room']=[-5.42,-2.58,.017]
            hidden=[self.arrival[:3],hide,[-3.92,-2.89,.017],self.checks['factor room'],self.checks['factor access']]
            self.routes.update(quiet=hidden,escape=hidden[::-1],
                               exposed=[hidden[0],[2.39,-3.33,.017],[2.39,-.21,.017],[-1.91,-.21,.017]],
                               westPatrol=[[-2.48,.62,.017],[-1.85,.62,.017],[-.9,.62,.017]],
                               eastPatrol=[[1.18,.62,.017],[2.05,.62,.017],[2.49,.62,.017]])
            self.views["Service"]=[[-5.43,-.18,1.49],[-6.21,-3.51,1.22],21]
            self.views["Stacks"]=[[2.76,-3.55,1.48],[-3.09,-1.66,1.44],19]
            self.views['Factor']=[[-4.32,-.04,1.51],[-6.41,-3.68,1.13],20]
        self.spec['services']=[dict(service=service,reserves=[r['role'] for r in self.reserves])]

    def fort(self,service):
        check((self.n,self.d,self.levels)==(3,2,2),self.name,'expected three by two, two storeys')
        H=homestead.H
        def bed(role,x,y,z,step):
            self.reserve(role,x,y,z,2.04,.79,1.17)
            self.station(role+' access',x,y+step,z)
        self.checks['loft']=[0,-.35,H+.01]
        if service=='barracks':
            # Two rows have their wake aisle between them. Keep the stair
            # approach clear on the lower level and the landing clear above.
            for floor,z in enumerate((.017,H+.009)):
                for sign in (-1,1):
                    i=4*floor+(2 if sign>0 else 0)
                    # Leave another 200 mm on each side of the lower
                    # aisle for the turn past the projecting bottom newel.
                    # Set the rear pair 80 mm away from the stair foot.
                    # Centre lower access stations in the 1.03 m wake aisle.
                    x = sign*(3.15 if floor else 3.35)
                    offset = 0 if floor else .08
                    bed('watch bunk '+str(i+1),x,-2.45-.02*floor,z,.956 if floor else .91)
                    bed('watch bunk '+str(i+2),x,-.55-offset,z,-.93 if floor else -.91)
            bed('guest bunk',0,-2.39,H+.009,1.03)
            self.spec['condition']={'guest bunk':'free if captain trusts player or (MN13 Reel-Ka and no local bounty)'}
            self.views['Bunks']=[[-.43,-.13,1.52],[3.21,-1.31,.87],18]
        if service in ('captain','quartermaster'):
            bed(service+' bed',-3.17,-2.39,H+.009,1.03)
            self.reserve('pay chest' if service=='captain' else 'armour chest',3.17,-2.375,H+.009,1.41,.73,.93)
            self.station('inventory access',3.17,-1.29,H+.009)
            if service=='captain':
                self.station('Block trainer marker',-2.45,-1.37)
                self.station('trainee access',-.94,-1.37)
                self.reserve('dispatch desk',3.14,-2.2,.017,1.94,1.03,1.22)
                self.station('dispatch access',3.14,-.98)
            else:
                self.station('quartermaster marker',3.2,-2.29)
                self.station('buyer',3.2,-.47)
                self.reserve('vendor inventory container',-3.14,-2.34,.017,1.52,.82,1.04)
                self.station('armour access',-3.14,-1.3)
                self.views['Counter']=[[.42,-.22,1.53],[3.24,-1.56,1.11],19]
        if service=='bond':
            self.checks['loft']=[3.28,.41,H+.018]
            # Argonia's draft jail.find_jail currently skips rooms without copy_of.
            # Explicitly bind the placed game references when importing this cell.
            self.spec['law']=dict(kind='foreign',places=['fort-thornmoth','Marshgate Watch','Thornway Watch'],
                integration='explicit game references required',doorBaseEDID='jail|gaol|prison',
                bed='west prison bed',marker='prisoner',door='west gate',
                stolen='evidence STOL',inventory='evidence PLCN',exterior='exterior door arrival')
            self.spec['locks']={}
            def gate(role,x,y,z,a,target):
                self.reserve(role,x,y,z,1.32,.092,2.29,a)
                self.reserves[-1]['sillLift']=.031
                self.spec['locks'][role]=target
            for sign,side in ((-1,'west'),(1,'east')):
                target='prisoner' if sign<0 else 'sentence'
                self.reserve(side+' prison bed',sign*3.94,-1.79,.017,1.94,.739,.88,math.pi/2)
                self.station(target,sign*(3.94-128/70),-1.79)
                gate(side+' gate',sign*1.34,-1.78,.014,math.pi/2,target)
            self.station('guard',.012,-.43)
            self.station('intake access',.02,-2.29)
            gate('bond gate',3.18,-.40,H+.004,0,'moon sugar access')
            for i,role in enumerate(('evidence STOL','evidence PLCN','moon sugar','smugglers purses')):
                x=-3.53+1.89*i
                self.reserve(role,x,-2.432,H+.009,1.29,.705,.941)
                self.station(role+' access',x,-1.388,H+.009)
            self.views['Rise']=[[-3.781,.42,1.67],[-1.471,1.93,1.016],18]
            self.views['Guard']=[[.03,-.043,1.60],[-1.49,-1.83,1.15],17]
            self.views['Store']=[[3.49,-1.11,H+1.56],[-2.97,-2.16,H+.831],18]

    def fitting(self,f):
        W,D = self.W,self.D
        if self.trade=='bond':
            bond(f)
        if self.trade in ('captain','quartermaster'):
            with f.at(1.6,0,homestead.H):
                homestead.screen(f,D,.63)
        if self.trade in COUNTERS or self.trade=='quartermaster':
            with f.at(W-1.6,-D+1.778,0,math.pi):
                homestead.counter(f,[(-.563,1.126,1.061),(.563,1.126,1.061)],True,single_bud=True)
        if self.trade=='ulvarys':
            counting_house(f)
        if self.trade=='vicecanons':
            with f.at(-W+3.2,0):
                homestead.screen(f,D,.43)
        if self.trade=='inn' and self.levels==2:
            with f.at(W-3.2,0,homestead.H):
                homestead.screen(f,D,.57)
        for r in self.reserves:
            f.socket('reserve-'+r['role'].replace(' ','-'),*r['position'])
        for j,masks in enumerate(self.spec['walls']):
            for side,mask in enumerate(masks):
                for i,c in enumerate(mask):
                    with f.at(a=side*math.pi/2), f.at((i-(len(mask)-1)/2)*3.2,
                                                       -W if side%2 else -D,j*homestead.H):
                        self.trim(f,c)

    def trim(self,f,c):
        style = self.spec['tradition']
        if style=='reed':
            import reedrooms
            with f.at(y=.122):
                reedrooms.border(f,2.93,2.819,.272,'straw',mounted=True)
        elif style=='dres':
            dres_reveal(f,c)
        elif style!='imperial':
            # Matching curved inner relieving arch against the plaster return.
            door = c=='D'
            radius = .861 if door else .704
            f.arch('ivory' if style=='palace' else 'patina',0,.151,
                   2.49 if door else 2.655,radius,.123,.134,11,.321)
            for sign in (-1,1):
                f.box('bronze',sign*(radius+.056),.152,2.463 if door else 2.627,.19,.154,.059,.008)


def dres_reveal(f,c):
    """Measured Dres bay lining. Preserve the leaf, glazing, stairs and sockets.

    Inner frame and arch sit on engaged jambs backed by the shell wall.
    The maximum rigid projection is 0.288 m, 24 mm beyond the original sill.
    The engaged piers lie outside the opening. Their geometric envelope
    and simplified collision remain stable in both cuts.
    """
    door = c == 'D'
    if c not in ('D','W'):
        return
    radius = .861 if door else .704
    spring = 2.49 if door else 2.655
    centre = radius + .095
    B = f.box
    def inlay(material,x,y,z,w,h):
        # A flat inlay has no projecting silhouette. Keep just the
        # exposed inset face on the measured underlying stone front.
        f.face(material,[(x-w/2,y,z-h/2),(x-w/2,y,z+h/2),
                         (x+w/2,y,z+h/2),(x+w/2,y,z-h/2)])
    for sign in (-1,1):
        x = sign*centre
        # Founded on paving and seated 39 mm into the masonry lining.
        B('patina',x,.187,.143,.344,.184,.286,.009,True,as_course=False)
        B('patina',x,.184,.315,.318,.166,.059,.007,True,as_course=False)
        B('freestone',x,.163,.364,.288,.154,.050,.006,True,as_course=False)
        # One continuous collision pier. Stone courses share a 3 mm joint.
        bottom,top=.386,spring-.220
        f.hit(x,.166,(bottom+top)/2,.278,.148,top-bottom)
        n=math.ceil((top-bottom)/.46)
        for j in range(n):
            z0=bottom+j*(top-bottom)/n
            z1=bottom+(j+1)*(top-bottom)/n
            B('freestone',x,.166,(z0+z1)/2,.278,.148,z1-z0-.003,.006,as_course=False)
        # Muted green stone square and stepped bronze/ochre geometric
        # inlay; moulded geometry is kept in the mid cut as shallow relief.
        z=(bottom+top)/2
        B('glaze',x,.243,z,.087,.015,.092,.003,as_course=False)
        inlay('bronze',x,.251,z+.046,.104,.007)
        inlay('bronze',x,.251,z-.046,.104,.007)
        for edge in (-1,1):
            inlay('patina',x+edge*.115,.2412,(bottom+top)/2,.012,top-bottom-.042)
        for direction in (-1,1):
            # An explicitly partitioned stepped band avoids a concave fan.
            for x0,x1,z0,z1 in ((-.063,-.031,.105,.28),(-.063,.033,.28,.311),
                                (.002,.033,.311,.444),(.002,.067,.444,.475)):
                u=x+sign*direction*(x0+x1)/2
                v=z+direction*(z0+z1)/2
                inlay('patina',u,.242,v,x1-x0,z1-z0)
            if not f.lod:
                for x0,x1,z0,z1 in ((-.055,-.047,.114,.289),(-.055,.025,.289,.297),
                                    (.017,.025,.297,.451),(.017,.059,.451,.459)):
                    u=x+sign*direction*(x0+x1)/2
                    v=z+direction*(z0+z1)/2
                    inlay('bronze',u,.2428,v,x1-x0,z1-z0)
        # Three stepped bearing courses, plus a small flush green inset.
        for z0,z1,w,d,mat in ((spring-.222,spring-.169,.317,.156,'freestone'),
                              (spring-.169,spring-.076,.289,.166,'freestone'),
                              (spring-.076,spring+.006,.349,.189,'freestone')):
            B(mat,x,.179,(z0+z1)/2,w,d,z1-z0,.006,True,as_course=False)
        B('glaze',x,.265,spring-.123,.118,.021,.056,.003,as_course=False)
        if not f.lod:
            inlay('bronze',x,.277,spring-.15,.123,.009)
    f.arch('patina',0,.157,spring,radius,.123,.171,11,.321)
    # Stone footing band, continuous between bay ends and doorway stops.
    if door:
        for sign in (-1,1):
            B('patina',sign*1.155,.176,.075,.670,.118,.15,.005,True,as_course=False)
    else:
        B('patina',0,.176,.075,2.98,.118,.15,.005,True,as_course=False)
        # Square stepped ledge corbels replace the optional wooden brackets.
        for sign in (-1,1):
            x=sign*.457
            B('freestone',x,.190,.878,.205,.196,.172,.006,True,as_course=False)
            B('freestone',x,.172,.736,.166,.165,.129,.005,True,as_course=False)
            B('patina',x,.145,.655,.142,.116,.069,.005,True,as_course=False)
            inlay('glaze',x,.2555,.735,.077,.061)


def bond(f):
    # Fixed rails and lintels remain in both states. Three active locks
    # are separate game references, tested as closed and open proxies.
    # The 3 x 2 bay cell has a 134 mm wall lining. Sink the returns
    # 16 mm beyond that face and head them into the continuous deck
    # backing at H - .1295, including the clear spaces between joists.
    end_x, end_y = 4.8-.134+.016, 3.2-.134+.016
    head = homestead.H-.1295+.016
    def bars(length,base=0.):
        height = 3.1-base
        # Keep the open slots between bars clear of the rigid body. A solid
        # backing across the whole bay also stops rays through empty air.
        for sign in (-1,1):
            f.box('oak',sign*(length*.5-.059),0,base+height*.5,.118,.169,height,.009,True)
        for t in (.075,.51,.93):
            f.box('iron',0,0,base+t*height,length,.127,.078,.008,True)
        count=math.ceil(length/.184)
        for j in range(1,count):
            x=length*(j/count-.5)
            f.box('iron',x,0,base+.5*height,.042,.048,height,.005,True)
            if not f.lod and height>1:
                for z in (.075,.51,.93):
                    f.beam('bronze',(x,-.074,z*height),(x,.074,z*height),.031,rounds=7)
    for s in (-1,1):
        with f.at(s*(end_x+1.333)/2,-.494):bars(end_x-1.333)
        with f.at(s*1.34,-1.78,0,math.pi/2):
            with f.at(x=-(end_y-1.78+.694)/2):bars(end_y-1.78-.694)
            with f.at(x=.968):bars(.548)
            bars(2*.694,2.38)
    # One continuous plate across each grille and over each gate.
    # The end of the short plate butts against the long one's cheek.
    foot = 3.1-.014
    cheek = .494+.183/2
    for s in (-1,1):
        f.box('oak',s*(end_x+1.24)/2,-.494,(foot+head)/2,end_x-1.24,.183,head-foot,.009,True)
        with f.at(s*1.34,-(end_y+cheek)/2,0,math.pi/2):
            f.box('oak',0,0,(foot+head)/2,end_y-cheek,.183,head-foot,.009,True)
    # Preserve the two gate jambs, sharing the header end planes.
    for left,right,base in ((-end_x,2.47,0),(3.88,end_x,0),(2.47,3.88,2.38)):
        x,length,h = (left+right)/2,right-left,head-base
        with f.at(x,-.40,homestead.H+base):
            f.box('plaster',0,0,h/2,length,.123,h,.008,True)
            for z in (.11,h-.19):
                f.box('oak',0,0,z,length,.179,.153,.009)
            for side in (-1,1):
                f.box('cedar',side*(length/2-.071),0,h/2,.131,.181,h,.008)


def counting_house(f):
    # West office has an open 2.3 m passage to the front aisle.
    def partition(length):
        f.box('plaster',0,0,1.56,length,.133,3.12,.01,True)
        for z in (.18,1.01,2.38,2.99):
            f.box('oak',0,0,z,length,.158,.107,.008)
        for x in (-length/2,0,length/2):
            f.box('cedar',x,0,1.56,.152,.176,3.117,.011)
    with f.at(-3.2,-.41,0,math.pi/2): partition(3.64)
    with f.at(-5.56,1.41): partition(4.72)
    # Tall, iron-strapped storage bins. The contents are separate game objects.
    f.box("drift",-.82,-1.628,1.047,4.597,.109,2.074,.009,True)
    for x in (-2.34,-.82,.70):
        f.box('wicker',x,-2.02,1.045,1.47,.827,2.07,.012,True)
        for z in (.09,.99,1.96):
            f.box('drift',x,-2.02,z,1.51,.91,.139,.012)
        for sign in (-1,1):
            f.box('iron',x+sign*.37,-2.02,1.05,.058,.88,2.084,.006)
            f.box('oak',x+sign*.697,-2.02,1.053,.098,.884,2.1,.007)


def visibility(folder,model,record):
    # Test a moving guard at 125 mm increments on each of the two patrols.
    import watchproof
    report={}
    for mode in ('collision','render'):
        scene=watchproof.scene(roomcheck.geometry(folder/'atlas',model,mode))
        rows=report[mode]={}
        for patrol in ('westPatrol','eastPatrol'):
            samples=roomcheck.samples(record['routes'][patrol])
            hits={'quiet':0,'exposed':0}
            for point in samples:
                probe=dict(record,checks={'sentry marker':point})
                for route in hits:
                    hits[route]+=watchproof.sight(scene,probe,route)['visible']
            rows[patrol]=dict(guardSamples=len(samples),**hits)
            check(not hits['quiet'] and hits['exposed'],mode,patrol,hits)
    return report


def bind(b,source,*,expected=None,cell_type=None):
    host = roomkit.valid(b['id'])
    cell = (cell_type or Cell)(host,survey(b,source,expected=expected))
    cell.shell = roomkit.valid('HomeThorn_'+host)
    record = cell.room()
    record.update(roomkit.exterior(source,record),name=host,operator='homestead')
    x,y,z,a = record['exteriorPose']
    local = (np.array([x,y,z])-[b['x'],b['y'],b['z']])@frame(b['a'])
    scale = source['layout'][record['exteriorOrdinal']][6:]
    check(np.allclose(local,cell.entry[:3],atol=.0001,rtol=0)
          and np.allclose(scale,[1,1,1]) and abs(math.cos(a-b['a'])-1)<1e-8,
          host,'exterior door does not match the cell')
    return record,cell.build


def bake_one(output,b,source,meta,*,expected=None,cell_type=None):
    record,build = bind(b,source,expected=expected,cell_type=cell_type)
    key = record['shell']
    folder = output/key
    layout = [[key,0,0,0,0,b['id'],1,1,1],['Leaf',*record['transform'],b['id'],1,1,1]]
    model,counts = roomkit.bake(folder,{key:build,'Leaf':partial(roomkit.leaf,detailed=True)},layout,meta)
    roomkit.seat(folder,model,record)
    sockets = model['pieces'][key]['sockets']
    for role,field in [('load','transform'),('arrival','arrival')]:
        rows = [p for tag,*p in sockets if tag==role]
        check(len(rows)==1 and np.allclose(rows[0],record[field],rtol=0,atol=.0001),key,role)
    windows = (sum(run.count('W') for course in expected for run in course)
               if expected is not None else 2*(b['w']+b['d'])*b['levels']-1)
    check(sum(tag=='daylight' for tag,*_ in sockets)==windows,key,'window count')
    record.update(lights=roomkit.lights('homestead',model),triangles=counts,
                  boxes=sum(len(model['pieces'][row[0]]['hulls']) for row in layout),
                  enclosure=roomkit.enclosure(folder,record,model),
                  revision=roomcheck.digest([folder/'atlas'/p for p in ('city.json','city0.bin','city1.bin')]))
    if b.get('service')=='ulvarys':
        record['visibility']=visibility(folder,model,record)
    write(folder/'room.json',record)
    write(folder/'atlas/views.json',record['views'])
    result = clearance.inspect(output,record,.003)
    write(folder/'clearance.json',result)
    check(result['status']=='clear' and not record['bearing']['review'],key,'inspect clearance and bearing',result['blocked'])
    print(key,counts,'triangles,',len(record['reserves']),'clear volumes',flush=True)
    return record


def occupied(output,jobs):
    """Include boat cargo claims in the same occupied Recast trial as buildings."""
    cases = {}
    for host,record in jobs.items():
        slots = clearance.reservations(record)
        opened=record.get('programme',{}).get('locks',{})
        objects = [row for row in slots if row['kind']=='object' and row['role'] not in opened]
        check(not any(row['role'] in record.get('checks',{}) for row in objects),
              host,'station has an object role')
        cases[host] = dict(record,reserves=objects,checks=record.get('checks',{}))
    housing.occupied(output,cases)
    locked={key:v for key,v in jobs.items() if v.get('programme',{}).get('locks')}
    if locked:
        lock_trial(output,locked)


def lock_trial(output,jobs):
    # A gate proxy in a closed state must actually separate its protected
    # destination. The open scenario already has to pass occupied travel.
    import room_occupancy
    from tempfile import TemporaryDirectory
    report={}
    with TemporaryDirectory() as tmp:
        _,driver=roomcheck.recast(Path(tmp))
        for record in jobs.values():
            key=record['shell']
            atlas=output/key/'atlas'
            model=read(atlas/'city.json')
            data=room_occupancy.claims(record,model)
            for mode in ('collision','render'):
                tri=roomcheck.geometry(atlas,model,mode)
                locked=np.concatenate((tri,data['solids']))
                targets=record['programme']['locks']
                required=['arrival',*targets.values()]
                scan=roomcheck.validate(locked,driver,4,
                    {k:data['markers'][k] for k in required},{},key)
                links={gate:scan['routes'][target]['connected'] for gate,target in targets.items()}
                report.setdefault(key,{})[mode]=dict(closedPaths=links,revision=record['revision'])
                check(not any(links.values()),key,mode,'gate leak',links)
    roomcheck.save(output/'Review/locks.json',report)


def entrances(output,atlas):
    """Sweep visible doors, then repeat exterior approaches against collision."""
    import door_pairs
    jobs = read(output/'index.json')
    exterior = read(atlas/'city.json')
    for r in jobs.values():
        entry = roomkit.exterior(exterior,r)
        check(all(entry[key]==r[key] for key in ('slot','exteriorOrdinal','exteriorPose')),
              r['name'],'stale exterior binding')
    report = door_pairs.run(output,atlas)
    # Keep all collision triangles, including long spans crossing the approach.
    tri = roomcheck.geometry(atlas,exterior,'collision')
    check(len(tri),'empty collision atlas')
    lines = {r['slot']+'|'+side:path for r in jobs.values()
             for side,path in door_pairs.outside(r['door'],r['exteriorPose']).items()}
    probes = roomcheck.direct(tri,lines)
    blocked=[]
    for slot,row in report['doors'].items():
        approaches = {k.split('|',1)[1]:v for k,v in probes.items() if k.startswith(slot+'|')}
        limit = .24 if row['kind']=='Hatch' else door_pairs.STEP
        row['collisionApproach'] = approaches
        if not any(r['clear'] and r['floorError'] is not None
                   and abs(r['floorError'])<=limit for r in approaches.values()):
            blocked.append(slot)
    report['collisionBlocked']=blocked
    report['scope']+=' A separate exterior sweep uses the full collision stream with the same paths.'
    roomcheck.save(output/'Review/entrances.json',report)
    check(not blocked and report['totals']['clear']==len(jobs),
          'blocked entrance, inspect Review/entrances.json',blocked)
    return report


def generate(buildings,root,*,only=None,walk=False,workers=1):
    root=Path(root).resolve()
    source,meta=read(root/'atlas/city.json'),read(root/'materials/index.json')
    ids={b['id'] for b in buildings}
    check(ids and len(ids)==len(buildings) and not set(only or [])-ids,'duplicate, missing or unknown room')
    target=root/('Review/room-trial' if only else 'atlas/rooms')
    target.parent.mkdir(exist_ok=True,parents=True)
    output=Path(tempfile.mkdtemp(dir=target.parent,prefix='.room-build-'))
    print('Baking into',output,flush=True)
    chosen=[b for b in buildings if not only or b['id'] in only]
    if workers>1:
        from concurrent.futures import ProcessPoolExecutor
        import multiprocessing
        # Keep cells independent. Spawning avoids inherited Embree thread pools.
        with ProcessPoolExecutor(workers,mp_context=multiprocessing.get_context('spawn')) as pool:
            tasks={b['id']:pool.submit(bake_one,output,b,{'layout':source['layout']},meta) for b in chosen}
            jobs={name:job.result() for name,job in tasks.items()}
    else:
        jobs={b['id']:bake_one(output,b,source,meta) for b in chosen}
    if not only:
        if any(row[0]=='Hatch' for row in source['layout']):
            import thorn_water
            ships=thorn_water.ship_rooms(root,output)
            check(not jobs.keys() & ships.keys(), 'boat and house names collide')
            for room in ships.values():
                result=clearance.inspect(output,room,.003)
                write(output/room['shell']/'clearance.json',result)
                check(result['status']=='clear',room['shell'],'inspect hold clearance',result['status'])
            jobs.update(ships)
        expected={i for i,row in enumerate(source['layout']) if row[0] in ('Leaf','Hatch','Casement')}
        paired={r['exteriorOrdinal'] for r in jobs.values()}
        check(expected==paired and len(paired)==len(jobs),'unpaired or duplicate entrances',expected^paired)
    write(output/'index.json',jobs)
    if walk:
        report=roomcheck.run(output,output/'Review'/'roomcheck')
        check(report['clear']==len(jobs),'check room walks',output)
        occupied(output,jobs)
        if not only:entrances(output,root/'atlas')
    if target.exists():
        backup=output.with_suffix('.old')
        target.rename(backup)
        try:output.rename(target)
        except Exception:
            backup.rename(target)
            raise
        print('Earlier rooms and review evidence retained at',backup)
    else:output.rename(target)
    return jobs


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--only',nargs='+')
    cli.add_argument('--walk',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    args=cli.parse_args()
    generate(read(Path('survey/plan.json'))['buildings'],Path.cwd(),only=args.only,walk=args.walk,workers=args.workers)
