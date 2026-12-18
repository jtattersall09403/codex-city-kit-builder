"""Fitted two-storey return rooms. Order runs from left to right as viewed from the street.

Each axis follows the wall, opposite to house X. trim=[left,right] reserves
exposed host ends in metres. joinNext joins successive axes at a true corner.
guards are XY polygons of exclusion for towers, gates and movement. No I/O.
"""
from functools import partial
import re
from math import atan, atan2, ceil, cos, hypot, pi, sin, tan
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from fabric import around
import roofing, wallhomes, wardrooms, settled_flags

F=.374
def roof(f,s,d,a,b):
    # Pans share the established gauge and the same rear seat and eave datum.
    # Cut only at the mitre. A widening run starts extra lanes at the rake.
    lip=.446
    k=hypot(1,F); L=(d+lip)*k
    width=a+(a-b)*lip/d
    slope=(b-width)/L
    axes=np.array([[1,0,0],[0,1/k,-F/k],[0,F/k,1/k]])
    with f.at(0,-lip,6.39-F*lip,axes=axes):
        def extent(y):return width+slope*y
        outline=[(0,0),(s*width,0),(s*b,L),(0,L)][::s]
        f.loft('clay' if f.lod else 'smoked',[[(x,y,z) for x,y in outline] for z in (-.135,.031)])
        n=max(2,round(min(width,b)/.56))
        for i in range(n):
            t=(i+.5)/n
            f.beam('oak',(s*t*width,0,-.20),(s*t*b,L,-.20),.123,.162,.011)
        f.box('drift',s*width*.5,.07,-.128,width,.155,.23,.013)
        if f.lod:return
        # The outer edge is covered by a separate raised party cap.
        span=max(width,b)
        m=round(span/.312);pitch=span/m
        rows=round(L/.42);step=L/rows
        def cut(x,lo,hi):
            if slope>0:lo=max(lo,(x-width)/slope)
            if slope<0:hi=min(hi,(x-width)/slope)
            return lo,hi
        for j in range(rows):
            lo,hi=step*j-.063,(j+1)*step+.016
            for i in range(m+1):
                x=max(0,(i-.5)*pitch);y=min(span,(i+.5)*pitch)
                l,r=cut(x,lo,hi)
                if r-l>.05:
                    p,q=sorted((s*x,s*min(y,extent((r+l)/2))))
                    if q-p>.02:
                        roofing._flat(f,p,q,l,r,r,.035,'smoked' if f.r.random()<.17 else 'fired',j==0)
                if i==m:break
                x=(i+.5)*pitch
                l,r=cut(x+.015,lo,hi)
                if r-l>.065:
                    roofing._roll(f,s*x,l,r,.039,.079,'smoked' if f.r.random()<.16 else 'fired',starter=j==0)

def return_bay(f,*,side,depth,front,rear,owner,joined,inside=False):
    """One solid, usable wing at the outermost pier. No rotational scaling."""
    s=side; a=front;b=rear;d=depth
    delta=(b-a)/d
    def end(y):return a+delta*y
    B=f.box
    def plate(m,lo,hi,z,h,rise=0,lap=.0):
        edge=[(-s*lap,lo),(s*end(lo),lo),(s*end(hi),hi),(-s*lap,hi)][::s]
        f.loft(m,[[(x,y,t+rise*y) for x,y in edge] for t in (z-h,z)])
    # Continuous floor seat at the threshold and under the actual deck edge.
    for z,h,lap,m in ((.005,.82,.012,'oldstone'),(3.396,.168,.097,'oak')):
        if not inside:
            plate(m,0,d+.027,z,h,lap=lap)
        elif z<1.:
            shape=[(0.,0.),(s*a,0.),(s*b,d),(0.,d)]
            if s==-1:shape=[shape[i] for i in (1,0,3,2)]
            settled_flags.splayed(f,shape,.164,stone='freestone',seed='return')
        else:
            plate('oak',.05,d+.022,3.352,.091,lap=.098)
            # End joints tuck into the party fabric. Boards never bridge the
            # stair opening. Fill to the joists at the original deck cut.
            n=ceil((d-.148)/.231)
            for j in range(n):
                y=.132+(j+.5)*(d-.148)/n
                stop=end(y)-.06
                x=-.07
                edges=[x,stop] if stop<4 or f.lod else [x,stop*(.41 if j%2 else .632),stop]
                for lo,hi in zip(edges,edges[1:]):
                    B('cedar',s*(lo+hi)/2,y,3.369,hi-lo-.004,(d-.148)/n-.004,.062,.005)
            for i in range(ceil(max(a,b)/.64)):
                t=(i+.5)/ceil(max(a,b)/.64)
                f.beam('oak',(s*a*t,.119,3.199),(s*b*t,d-.002,3.199),.132,.186,.009)
        n=max(1,ceil(abs(b-a)/.071))
        for i in range(n):
            y0=d*i/n;y1=d*(i+1)/n
            stop=min(end(y0),end(y1))
            f.hit(s*(stop-lap)/2,(y0+y1)/2,z-h/2,stop+lap,y1-y0+.002,h)
    # The full wall behind the seat is existing fort fabric. Close the inner
    # return face and carry the high plate across the wall by 0.15 metres.
    B('oldstone',s*b/2,d+.032,3.482,b+.031,.236,8.044,.006,True)
    B('oak',s*b/2,d-.092,7.299,b+.021,.282,.224,.013)
    f.socket('return',s*b/2,d,0)
    # A true party wall normal to the mitre. Duplicated only in separate cells.
    length=hypot(b-a,d)
    if inside or owner:
        with f.at(s*a,0,0,-atan(s*delta)):
            x=0 if joined else -s*.135
            B('brick',x,length/2,2.757,.274,length+.068,7.062,.008,True)
            with f.at(x,0,0,pi/2):
                f.slab('oldstone',[(-.024,6.17),(length+.043,6.17),
                    (length+.043,6.36+d*F),(-.024,6.36)],0,.27)
            if not inside:
                k=length/d
                def edge(y,z):return (x,y*k,z+F*y)
                f.beam('oak',edge(-.46,6.197),edge(d,6.197),.258,.23,.012)
                f.beam('iron',edge(-.46,6.392),edge(d,6.392),.345,.26,.008)
                for j in range(6):
                    q=(d+.46)/6
                    f.beam('patina',edge(-.46+q*j,6.584),edge(-.464+q*(j+1),6.584),.374,.15,.009)
                if not joined:
                    for y in (.225,length-.17):
                        B('oldstone',x,y,2.73,.339,.367,7.044,.011)
                        for j in range(8):
                            B('freestone',x,y,.29+.772*j,.379,.394,.377,.011)
    # Mortised, leaded lights at both levels with matching cuts on both sides.
    count=max(1,int((a-.39)/1.44));pitch=(a-.41)/count
    for i in range(count):
        mid=s*(.182+(i+.5)*pitch)
        r=min(.421,pitch*.287)
        for j in (0,1):
            z=3.4*j; h=2.865 if j else 3.4
            m='ochre' if j else 'brick'
            with f.at(mid,0,z):
                for t in (-1,1):
                    B(m,t*(pitch/2+r)/2,.169,h/2,pitch/2-r+.003,.34,h,hit=True)
                    B('oak',t*(r+.015),.171,1.596,.078,.382,1.47,.007)
                B(m,0,.169,.45,2*r,.34,.9,hit=True)
                B(m,0,.169,(h+2.292)/2,2*r,.34,h-2.292,hit=True)
                B('quarry',0,.167,1.596,2*r,.032,1.392,hit=True)
                for k in (1.239,1.596,1.953):
                    B('iron',0,.166,k,2*r,.056,.027,.003)
                B('iron',0,.166,1.596,.039,.065,1.398,.004)
                for k in (.895,2.295):
                    B('freestone',0,.151,k,2*r+.214,.512,.118,.011)
                f.socket('daylight',0,.421,1.596)
    for x,w in ((.1,.202),(a-.134,.286)):
        B('oldstone',s*x,.127,2.74,w,.434,7.092,.011,True)
        for z in (.186,3.233,6.108):B('patina',s*x,.095,z,w+.042,.495,.19,.009)
    B('oak',s*a/2,.126,3.222,a,.431,.217,.009)
    B('oak',s*a/2,.126,6.18,a,.431,.211,.009)
    if inside:
        plate('oak',-.049,d+.045,6.318,.174,F,.052)
        for y in (.416,d-.194):
            B('oak',s*end(y)/2,y,5.99+F*y,end(y)+.024,.193,.235,.009)
        # Fixed built-in shelves. Skyrim owns chests and usable furniture.
        for i in range(3):
            w=min(a,b)-.47
            B('oak',s*(w/2+.205),d-.224,.53+.421*i,w,.32,.066,.007)
            for t in (.285,w+.125):
                f.beam('oak',(s*t,d-.078,.263+.421*i),(s*t,d-.342,.511+.421*i),.051,.056,.005)
        f.hit(s*(w/2+.205),d-.224,.709,w,.32,1.409)
    else:
        roof(f,s,d,a,b)
        B('iron',s*b/2,d-.157,7.737,b+.02,.182,.285,.009)
        B('patina',s*b/2,d-.152,7.921,b+.016,.336,.125,.013)
        B('brick',s*b/2,d-.005,8.471,b,.244,1.015,.009)
        if b>2.34:
            r=b/2-.382
            for x in (-r-.082,r+.082):
                B('patina',s*b/2+x,d-.176,8.107,.242,.389,.432,.013)
                B('freestone',s*b/2+x,d-.182,8.266,.282,.42,.122,.009)
            f.arch('freestone',s*b/2,d-.182,8.293,r,.151,.341,13,rise=.517,key=False)
        B('patina',s*b/2,d-.124,9.054,b+.024,.382,.154,.014)
        f.socket('seat',s*b/2,d,6.39+d*F)

def corner(f,angle):
    """Skewback continuing the wall core, coping and walk across an open wedge."""
    s=1 if angle>0 else -1
    def bond(m,r0,r1,lo,hi):
        # One end overlaps the straight stone on each side by 28 mm.
        q=[(-.028,-s*r0),around(.028,-s*r0,angle),
            around(.028,-s*r1,angle),(-.028,-s*r1)][::-s]
        f.loft(m,[[(*pt,z) for pt in q] for z in (lo,hi)])
    bond('oldstone',0,1.123,-4.,9.495)
    bond('splash',0,1.293,-3.85,.328)
    bond('freestone',0,1.263,.316,.559)
    bond('freestone',0,1.394,9.281,9.499)
    bond('freestone',0,1.423,9.49,9.595)
    if s<0:
        bond('oldstone',.758,1.354,9.557,10.188)
        bond('freestone',.717,1.396,10.154,10.27)
    with f.at(a=angle/2):
        f.hit(0,-s*.52,2.75,2.12*abs(tan(angle/2))+.035,1.067,13.5)
        if s<0:f.hit(0,1.061,9.877,2.8*abs(tan(angle/2))+.035,.58,.609)

def install(lib,at,scene,specs,guards=()):
    """Return homes, seat receipts, Quarters and area coverage. Validate before publishing."""
    if not specs:raise ValueError('Empty band')
    host=[wallhomes.resolve(q['axis'],scene) for q in specs]
    turns={}
    for i,row in enumerate(specs):
        if not row.get('joinNext'):continue
        j=(i+1)%len(specs)
        p,a,L,z,_=host[i];q,b,M,h,_=host[j]
        delta=atan2(sin(b-a),cos(b-a))
        if (i==j or abs(delta)>.65 or row['depth']!=specs[j]['depth'] or z!=h or
            row['level']!=specs[j]['level'] or
            np.linalg.norm((p+around(L/2,0,a))-(q+around(-M/2,0,b)))>1e-5):
            raise ValueError('Incompatible joint')
        turns[i,1]=turns[j,-1]=tan(delta/2)
    staged={};parts=[]
    def defer(x,y,a,name,z):
        def station(k,u=0,v=0,w=0,c=0,sx=1,sy=1,sz=1):
            parts.append([(x,y,a,name,z),k,u,v,w,c,sx,sy,sz])
        return station
    homes,fits=wallhomes.install(staged,defer,scene,specs)
    rooms=list(wardrooms.homes(specs))
    if len(set(r.shell for r in rooms))!=len(rooms):raise ValueError('Ambiguous room key')
    offset=0;contacts=[];areas=[];runs=[];exclusions=[Polygon(g) for g in guards]
    if any(not g.is_valid or g.area<=0 for g in exclusions):raise ValueError('Invalid guard')
    for i,row in enumerate(specs):
        p=row['pitch'];d=row['depth'];n=len(row['homes']);shift=row.get('along',0.)
        mid,angle,L,grade,cuts=host[i];trim=row.get('trim',[0,0])
        if abs(turns.get((i,1),0))>1e-6:
            turn=2*atan(turns[i,1])
            key=f'WardBond{"P" if turn>0 else "N"}{round(abs(turn)*1e7):07d}'
            staged[key]=fitted(key)
            defer(*(mid+around(L/2,0,angle)),angle,row['id'],grade)(key)
        if len(trim)!=2 or not np.isfinite(trim).all() or min(trim)<0:raise ValueError('Invalid cut')
        if grade+9.50-row['level']-9.24<0:raise ValueError('Guard walk clearance')
        ext={}
        for s,gap in zip((-1,1),trim):
            joint=(i,s) in turns;t=turns.get((i,s),0.)
            if joint and gap:raise ValueError('Mitre may not contain a setback')
            j=offset+(0 if s==-1 else n-1)
            span=L/2-gap-s*shift-n*p
            a=span+(1.05+d)*t;b=span+1.05*t
            if min(a,b)<1.369 or max(a,b)>5.15:raise ValueError('End room outside bearing range')
            fit=fits[j];room=rooms[j];u,v,z,yaw=fit['frame']
            data=dict(side=s,depth=d,front=a,rear=b,owner=not joint or s==1,joined=joint)
            code=('L' if s<0 else 'R')+('J' if joint else 'F')
            key=f'WardReturn{code}{round(d*1e3):04d}{round(a*1e6):07d}{round(b*1e6):07d}'
            staged[key]=fitted(key)
            data=staged[key].keywords
            defer(u,v,yaw,fit['host'],z)(key,s*p)
            for part in parts:
                if part[0][3]==fit['host'] and part[1].startswith('WardParty') and part[2]==s*p:
                    part[1]=part[1].replace('Party','Knee')
            ext[s]=(a,b)
            def point(x,y):return (np.asarray([u,v])+around(x,y,yaw)).tolist()
            outline=[point(s*x,y) for x,y in ((p,0),(p+a,0),(p+b,d),(p,d))]
            fit.setdefault('returns',[]).append(dict(**data,key=key,outline=outline,
                uses=['shelved store','sleeping recess' if s==-room.side else 'day work']))
            contacts.append(outline[1:3])
            room.extend(data)
        def world(x,y):return (mid+around(x+shift,y-d-1.05,angle)).tolist()
        left,right=ext[-1],ext[1]
        full=Polygon([world(-n*p-left[0],0),world(n*p+right[0],0),
                      world(n*p+right[1],d),world(-n*p-left[1],d)])
        # Allow for pan oversail, terminal trim, and sills. The front of the
        # main bay also accommodates gallery brackets and a clear landing.
        roof=Polygon([world(s*(n*p+ext[s][k]+(0 if k else
                      .519*(ext[s][0]-ext[s][1])/d)),d if k else -.519)
                      for s,k in ((-1,0),(1,0),(1,1),(-1,1))]).buffer(.072)
        porch=Polygon([world(x,y) for x,y in ((-n*p,-2.01),(n*p,-2.01),(n*p,d),(-n*p,d))])
        for block in exclusions:
            if roof.intersects(block) or porch.intersects(block):raise ValueError('Protected route or tower')
        for fit in fits[offset:offset+n]:
            area=unary_union([Polygon(fit['footprint'])]+[Polygon(r['outline']) for r in fit.get('returns',[])])
            if area.geom_type!='Polygon':raise ValueError('Disconnected extension')
            fit['footprint']=[list(x) for x in list(area.exterior.coords)[:-1]]
            areas.append(area)
        runs.append(full)
        offset+=n
    occupied=unary_union(areas)
    target=unary_union(runs)
    if (abs(sum(a.area for a in areas)-occupied.area)>1e-7 or
        occupied.symmetric_difference(target).area>1e-7):raise ValueError('Overlapping or missing end rooms')
    error=max([0.]+[np.linalg.norm(np.array(contacts[2*i+1])-contacts[(2*i+2)%len(contacts)],axis=1).max()
                    for i,q in enumerate(specs) if q.get('joinNext')])
    if error>1e-5:raise ValueError('Open joint')
    lib.update(staged)
    for args,k,*values in parts:at(*args)(k,*values)
    return homes,fits,rooms,dict(area=occupied.area,nominal=target.area,joinError=error,
        reservedEnds=[q.get('trim',[0,0]) for q in specs],cuts=[[c[2] for c in g[-1]] for g in host])

def fitted(key):
    """Recover all dimensions in a fresh process. Millimetre depth, micrometre mitres."""
    if m:=re.fullmatch(r'WardReturn([LR])([JF])(\d{4})(\d{7})(\d{7})',key):
        side,j,d,a,b=m.groups()
        s=1 if side=='R' else -1
        d=int(d)/1e3;a=int(a)/1e6;b=int(b)/1e6
        if (not 3.20<=d<=3.53 or min(a,b)<1.369 or max(a,b)>5.15 or
            abs(a-b)>d*tan(.325)+1.1e-6 or j=='F' and a!=b):
            raise ValueError('Unsafe end section')
        return partial(return_bay,side=s,depth=d,front=a,rear=b,joined=j=='J',owner=s==1 or j=='F')
    if m:=re.fullmatch(r'WardBond([PN])(\d{7})',key):
        a=int(m[2])/1e7
        if not 0<a<=.65:raise ValueError('Unsafe turn')
        return partial(corner,angle=a if m[1]=='P' else -a)
    return wallhomes.fitted(key)

def article(A,runs,*,guards=()):
    """Compile a connected local band. Begin at (0,0), extend along +X,
    and turn in signed degrees before a subsequent leg. Axis lies at z=0.
    Returned fitting and room data remain in this local assembly frame.
    """
    if not isinstance(runs,list) or not runs:raise ValueError('Specify curtain runs')
    cursor=np.zeros(2);angle=0.;rows=[];panels=[]
    for i,item in enumerate(runs):
        if set(item)-{'id','turn','spans','homes','pitch','depth','rise','along','trim'}:
            raise ValueError('Unknown run option')
        turn=item.get('turn',0.)
        if not np.isfinite(turn) or abs(turn)>37 or i==0 and turn:raise ValueError('Use the parent pose for the first leg')
        angle+=turn*pi/180
        axis0=cursor;name=item.get('id','Run'+str(i+1))
        if not isinstance(name,str) or not name.strip() or '/' in name:raise ValueError('Run name')
        for width in item['spans']:
            if type(width) not in (int,float) or not 4.8<=width<=8.:raise ValueError('Curtain course span')
            step=np.array(around(width,0,angle))
            panels.append(['Curtain',*(cursor+step/2),0,angle+pi,name,width/6.4,1,1])
            cursor=cursor+step
        plans=[]
        for j,h in enumerate(item['homes']):
            if set(h)-{'name','occupation','use','door','gallery','face','lamp','ivy'}:
                raise ValueError('Unknown household option')
            plan=dict(occupation='household',use='residence',door=j%2,gallery=0,face='ochre')
            plan.update(h)
            if (not isinstance(plan.get('name'),str) or not plan['name'].strip() or '/' in plan['name']
                    or any(type(plan[k]) is not int for k in ('door','gallery'))
                    or any(type(plan.get(k,False)) is not bool for k in ('lamp','ivy'))):
                raise ValueError('Named household, integer bays and Boolean fittings required')
            plans.append(plan)
        rows.append(dict(id=name,axis=[cursor,axis0],pitch=item.get('pitch',3.6),
            depth=item.get('depth',3.36),level=item.get('rise',.15),along=item.get('along',0.),
            trim=item.get('trim',[0,0]),homes=plans,joinNext=i+1<len(runs)))
    pending=[]
    def at(x,y,a,name,z):
        def add(*values):pending.append((x,y,a,name,z,values))
        return add
    report=install({},at,panels,rows,guards)
    for key,x,y,z,yaw,tag,sx,sy,sz in panels:A(key,x,y,z,yaw,sx,sy,sz)
    for x,y,a,name,z,values in pending:A.child([x,y,z,a*180/pi],name)(*values)
    return report

def seat(lib,at,scene,specs,homes,reserve,towers,porch):
    """Install occupied runs after every other house. Reserve each floor and a
    porch strip of the given depth on the court level, clear of the towers.
    Return the closed end rooms and the survey record."""
    built,fits,rooms,report=install(lib,at,scene,specs,[list(g.exterior.coords)[:-1] for g in towers])
    if {h['name'] for h in built}&{h['name'] for h in homes}:raise ValueError('Duplicate household')
    closed=[];keep=unary_union(list(towers))
    for fit in fits:
        x,y,z,a=fit['frame'];w=fit['width']
        reserve(Polygon(fit['footprint']),z-.15)
        # Stoop, gallery posts and a clear turn stand on the court level.
        strip=Polygon([(x+u,y+v) for u,v in (around(s*w/2,t,a) for s,t in ((-1,-porch),(1,-porch),(1,0),(-1,0)))])
        reserve(strip.difference(keep),z-.15)
        closed.extend(Polygon(r['outline']) for r in fit.get('returns',[]))
    homes.extend(built)
    return closed,dict(fits=fits,report=report,rooms=[r.room() for r in rooms])
