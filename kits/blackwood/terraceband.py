"""Occupied upper floors from an uninterrupted house row to a bent retaining line.

Coordinates in metres. Origin at left end of rear wall at house ground datum.
X along the street, positive Y into the hill. Knots are pairs (x,axis setback).
Each replacement includes the whole roof from street eave through the back gutter.
"""
from dataclasses import dataclass,asdict
from math import hypot,ceil,pi,atan2,isfinite
import hashlib,json
import numpy as np
import shapely as sh
import roofing

H=3.4
TILE=.29
RIDGE=8.66
CEILING=6.01
EDGE=1.112
LINING=1.255
GRADE=-.398
@dataclass(frozen=True)
class Bay:
    start: float
    width: float
    knots: tuple
    edgeL: bool=False
    edgeR: bool=False
    pitch: float=.27
    wall: float=8.341
    flue: tuple=()
    datum: float=GRADE

    def __post_init__(self):
        # A 143 mm minimum timber embed below the lowest pavement.
        # Keep clearance under the arch even over proud flag edges.
        if isinstance(self.datum,bool) or not isinstance(self.datum,(int,float)) or not -.55<=self.datum<=-.03:
            raise ValueError('rear paving datum must be -0.55 to -0.03 metres relative to sill')
        xs,ys=zip(*self.knots)
        if not all(map(isfinite,(*xs,*ys,self.width,self.wall,self.pitch,self.start,*self.flue))):raise ValueError('nonfinite datum')
        if min(abs(self.width-q) for q in (9.6,12.8))>1e-6 or xs[0]!=0 or abs(xs[-1]-self.width)>1e-6:raise ValueError('three or four bays required')
        if min(np.diff(xs))<.22 or max(abs(np.diff(ys)/np.diff(xs)))>.55:raise ValueError('unstable splay')
        if min(ys)<2.39 or min(np.diff(ys))<0:raise ValueError('gutter needs a nondecreasing backing. Mirror falling sites')
        if not .251<=self.pitch<=.48:raise ValueError('incompatible tiles')
        if self.z(max(ys)-EDGE)<CEILING+.323:raise ValueError('rear roof enters lining')
        if self.z(min(ys)-EDGE)>self.wall-.434:raise ValueError('roof crowds the parapet')
        if self.flue and not (.72<self.flue[0]<self.width-.72 and -1.205<self.flue[1]<-.609):raise ValueError('bad chimney')
    @property
    def schedule(self):
        # Nominal datums retain the earlier wire format and geometry key.
        data=asdict(self)
        if self.datum==GRADE:del data['datum']
        return data
    @property
    def key(self):
        return 'BackCourt'+hashlib.sha256(json.dumps(self.schedule,sort_keys=True).encode()).hexdigest()[:12]
    def y(self,x):return float(np.interp(x,*zip(*self.knots)))
    def z(self,y):return RIDGE-self.pitch*(y+1.6)
    def poly(self,bite=0):
        return sh.Polygon([(0,0),(self.width,0),*((x,y-bite) for x,y in reversed(self.knots))])
    def stripes(self,step=10):
        for (a,b),(c,d) in zip(self.knots,self.knots[1:]):
            n=ceil((c-a)/step)
            for j in range(n):
                yield a+(c-a)*j/n,a+(c-a)*(j+1)/n
    @property
    def outlet(self):
        # Route the pipe through a dedicated chase between the two skins,
        # avoiding transverse joists and the dressed party return.
        return self.width-.641
    def route(self,x):return min(1.718,(self.y(x)-.56)*.5,self.y(x)-1.553)
    def build(self,f):
        arcade(f,self)
        shell(f,self)
        cover(f,self)
        valley(f,self)

def divide(widths,knots,**settings):
    """Split ONE fitted band at party datums. Bends remain inside each plot."""
    xs,ys=zip(*knots)
    if not widths or xs[0]!=0 or abs(sum(widths)-xs[-1])>1e-6 or min(np.diff(xs))<=0:raise ValueError('unmatched ends')
    a=0.
    for i,w in enumerate(widths):
        b=a+w
        q=[(0.,float(np.interp(a,xs,ys)))]
        q.extend((x-a,y) for x,y in knots if a+1.e-6<x<b-1.e-6)
        q.append((w,float(np.interp(b,xs,ys))))
        yield Bay(a,w,tuple(q),i==0,i+1==len(widths),**settings)
        a=b

def surface(f,b,mat,z0,z1,front,back,step=2.8,hit=False):
    """Scribe both faces at every change of tangent."""
    for l,r in b.stripes(step):
        line=[(l,front),(r,front),(r,b.y(r)-back),(l,b.y(l)-back)]
        f.loft(mat,[[(*p,h) for p in line] for h in (z0,z1)])
        if hit:
            n=max(1,ceil(abs(b.y(r)-b.y(l))/.086))
            for k in range(n):
                x=l+(k+.5)*(r-l)/n
                d=b.y(x)-back-front
                f.hit(x,front+d/2,(z0+z1)/2,(r-l)/n+.002,d,z1-z0)

def arcade(f,b):
    """Transverse masonry arches carry the party trusses. Keep the footway open."""
    B=f.box
    shift=b.datum-GRADE
    # Stop board ends against the brick rear skin. The next space is the
    # wet chase, crossed only by individual joists, outside usable floor.
    surface(f,b,'oak',H-.183,H-.021,-.23,1.111,hit=True)
    n=round(b.width/3.2)
    for j in range(n*5):
        x=(j+.5)*b.width/(n*5);end=b.y(x)
        B('oak',x,(end-.39)/2,3.11,.171,end+.09,.246,.013)
        if j%5==2:
            f.socket('houseBearing',x,-.141,3.097)
            f.socket('wallBearing',x,end-.255,3.097)
    # The arch tapers into actual masonry at each end. Additional skew
    # length behind the spring line remains an accessible workshop aisle.
    for j in range(n+int(b.edgeR)):
        x=j*b.width/n
        if x==0:x=.182 if b.edgeL else 0.
        if abs(x-b.width)<.01:x-=.182
        far=b.y(x);left=.225;right=min(3.323,far-.872)
        r=(right-left)/2;m=(left+right)/2
        with f.at(x,0,0,pi/2):
            for y in (left-.146,right+.146):
                B('oldstone',y,0,.562,.298,.307,2.614,.012,True)
                for z in (-.381+shift,-.205+shift,1.776):B('patina',y,0,z,.356,.392,.171,.014)
                B('brick',y,0,2.365,.289,.258,1.18)
            for z in [1.864]:
                rise=min(.913,r*.736)
                f.arch('brick',m,0,z,r,.191,.268,15,rise)
                for i in range(14):
                    u=i*pi/14;v=(i+1)*pi/14
                    from math import cos,sin
                    p=m+(r+.146)*cos(u);q=m+(r+.146)*cos(v)
                    f.slab('plaster',[(q,z+(rise+.119)*sin(v)),(p,z+(rise+.119)*sin(u)),(p,3.103),(q,3.103)],0,.178)
            if far-right>1.4:
                B('oak',(right+far)/2,0,2.883,far-right+.105,.261,.274,.012)
                f.beam('oak',(right+.141,0,1.861),(right+.843,0,2.795),.139,.179,.011)
            B('oak',(far-.232)/2,0,2.958,far-.151,.27,.186,.011)
    # Deep bays shelter built-in drying rails. No loose work objects.
    for j in range(n):
        x=(j+.5)*b.width/n
        if b.y(x-1.14)<4.97:continue
        y=b.y(x-1.14)-1.267
        for u in (-1,1):
            B('oak',x+u*.989,y,.718,.142,.166,2.822,.011,True)
            f.beam('cedar',(x+u*.99,y,1.513),(x+u*.473,y,2.046),.091,.085,.008)
        B('oak',x,y,2.107,2.303,.163,.148,.012)
        for u in (-.63,-.31,0,.31,.63):f.beam('iron',(x+u,y,1.974),(x+u,y,2.075),.045,rounds=6)
        f.socket('drying',x,y-.825,-.359+shift)

def shell(f,b):
    """Closed exterior envelope. End walls return over both neighbouring roofs."""
    B=f.box
    for l,r in b.stripes():
        u,v=b.y(l)-1.156,b.y(r)-1.156
        line=[(l,u-.11),(r,v-.11),(r,v+.056),(l,u+.056)]
        f.loft('brick',[[(*p,h)for p in line] for h in (H-.116,6.17)])
        with f.at((l+r)/2,(u+v)/2-.027,0,atan2(v-u,r-l)):
            f.hit(0,0,(b.z(v)+H-.21)/2,hypot(r-l,v-u),.136,b.z(v)-H+.02)
        # Close the soffit beneath the service void with a scribed fascia.
        X=b.outlet
        for a,c in ((l,min(r,X-.115)),(max(l,X+.115),r)):
            if c-a<.011:continue
            floor=[(a,b.y(a)-1.132),(c,b.y(c)-1.132),(c,b.y(c)-.265),(a,b.y(a)-.265)]
            f.loft('oak',[[(*p,h)for p in floor]for h in (3.287,3.386)])
        # Mortar-backed parapet, terminated against the coping flashing.
        f.loft('brick',[[(*p,h) for p in line]for h in (6.11,)]+[[(x,y,b.z(y)-.073)for x,y in line]])
    for x in (0,b.width):
        # Gable cheeks are fire stops across the wet chase. Both channels
        # discharge before the stop. End the cap in the retaining masonry.
        if x==0 and not b.edgeL:continue
        u=x+(.119 if x==0 else -.119 if b.edgeR else 0)
        t=b.y(u)-.972
        with f.at(u,0,0,pi/2):
            d=b.y(x);hi=b.z(d-EDGE)+.077
            l=d-1.171;r=d-.113
            B('brick',(l+r)/2,0,(3.252+hi)/2,r-l,.21,hi-3.252,.009,True)
            B('patina',(l+r)/2,0,hi+.021,r-l+.039,.242,.102,.009)
            # A tenoned wall post covers the butt joint with the old gable.
            B('oak',0,0,5.178,.143,.28,3.751,.012)
            # Eave and raking firewall continue the length of the lot.
            B('ochre',t/2,0,4.814,t,.247,3.053,.012,True)
            f.slab('brick',[(0,6.218),(t,6.218),(t,b.z(t)-.12),(0,b.z(0)-.105)],0,.239)
            f.slab('brick',[(-3.29,6.762),(0,6.762),(0,b.z(0)),(-1.6,RIDGE),(-3.29,7.011)],0,.239)
            for a,c,h,k in [(-3.596,-1.6,6.78,RIDGE),(-1.6,t,RIDGE,b.z(t))]:
                # Dressed stone party coping, sized to the actual roof pitch.
                n=ceil(hypot(c-a,k-h)/.614)
                for j in range(n):
                    p=j/n;q=(j+.993)/n
                    pt=lambda s:(a+s*(c-a),0,h+(k-h)*s+.112)
                    f.beam('patina',pt(p),pt(q),.267,.284,.014)
            B('oak',t/2,0,3.521,t+.142,.308,.181,.01)
            for v in np.linspace(.137,t-.137,ceil(t/1.45)+1):
                B('oak',v,0,4.844,.159,.302,2.707,.009)
            for i in range(ceil(t/2.19)):
                v=i*t/ceil(t/2.19)
                f.beam('oak',(v,0,3.538),(v+t/ceil(t/2.19),0,6.091),.279,.142,.007)

def cover(f,b):
    """Front rake matches the 3.2 m pan. The rear is a single course system
    down from that ridge to a scribed wet verge. No roof under another roof.
    """
    W=b.width
    with f.at(W/2,-1.6,6.8):
        L=hypot(1.993,1.86)
        with f.at(0,-1.993,0,axes=np.array([[1,0,0],[0,1.993/L,-1.86/L],[0,1.86/L,1.993/L]])):
            roofing.sheet(f,W,L)
            f.hit(0,L/2,-.028,W,L,.191)
        f.box('oak',0,-1.956,-.103,W,.218,.189,.009)
        if not f.lod:
            n=ceil(W/.54)
            for x in (np.arange(n)+.5)*W/n-W/2:
                f.beam('oak',(x,-1.993,-.239),(x,-1.373,-.11),.151,.159,.009)
        roofing.ridge(f,W,1.86)
    scale=hypot(1,b.pitch)
    # A continuous collision surface below the rolls. Divide the sloping
    # boundary so a box never protrudes more than 62 mm into the wet chase.
    axes=np.array([[1.,0,0],[0,1/scale,b.pitch/scale],[0,-b.pitch/scale,1/scale]])
    with f.at(0,-1.6,RIDGE,axes=axes):
        for a,c in b.stripes():
            n=max(1,ceil((b.y(c)-b.y(a))/.124))
            for j in range(n):
                x=a+(j+.5)*(c-a)/n
                L=(b.y(x)-EDGE+1.6)*scale
                f.hit(x,L/2,-.028,(c-a)/n+.002,L+.006,.194)
    # Yield sheets around the chimney and maintain a rectangular cutout.
    flue=b.flue
    for l,r in b.stripes(3.2):
        xs=[l,*([x for x in (flue[0]-.36,flue[0]+.36)if l<x<r] if flue else []),r]
        for x,y in zip(xs,xs[1:]):
            cuts=[(-1.621,None)]
            if flue and abs((x+y)/2-flue[0])<.36:
                cuts=[(-1.621,flue[1]-.291),(flue[1]+.291,None)]
            for a,c in cuts:
                line=[(x,a),(y,a),(y,c or b.y(y)-EDGE),(x,c or b.y(x)-EDGE)]
                far=roofing.distant_map(f)
                f.loft(far if f.lod else 'smoked', [[(u,v,b.z(v)+h)for u,v in line]for h in (-.141,.031)])
                if f.lod and far=='fired':
                    # Reuse the actual chimney cut and bent gutter. Local X
                    # reverses on the back pitch and Y climbs to the ridge.
                    edge=max(line[2][1],line[3][1])
                    lower=tuple((edge-p[1])*scale for p in line[2:4])
                    up=np.array([[-1.,0,0],[0,-1/scale,b.pitch/scale],[0,b.pitch/scale,1/scale]])
                    with f.at((x+y)/2,edge,b.z(edge),axes=up):
                        roofing._far_pans(f,(edge-a)*scale,width=y-x,lower=lower,spacing=TILE)
    if flue:
        X,Y=flue
        f.socket('flue',X,Y,b.z(Y)-.27)
        for s in (-1,1):
            x=X+s*.407
            f.beam('bronze',(x,Y-.429,b.z(Y-.429)+.062),(x,Y+.429,b.z(Y+.429)+.062),.152,.104,.009)
            f.box('bronze',X,Y+s*.365,b.z(Y+s*.365)+.064,.96,.154,.138,.009)
    if f.lod:return
    n=round(W/TILE);span=W/n
    axes=np.array([[-1.,0,0],[0,-1/scale,b.pitch/scale],[0,b.pitch/scale,1/scale]])
    with f.at(0,-1.6,RIDGE,axes=axes):
        # Negative local Y descends from the ridge. The last course takes
        # the taper so the remaining courses align across party boundaries.
        def bands(x,half):
            tail=-(b.y(x)-EDGE+1.6)*scale-.041
            end=.014
            cuts=[]
            if flue and abs(x-flue[0])<.349+half:
                cuts=[(-(flue[1]+1.6+.32)*scale,-(flue[1]+1.6-.32)*scale)]
            for j in range(ceil(-tail/.416)):
                p=-.416*(j+1)-.054
                q=-.416*j+.017
                if q<tail+.071:continue
                p=max(tail,p)
                for hi,lo in cuts:
                    if hi<q and lo>p:
                        if p<hi-.062:yield p,hi,p==tail
                        p=max(p,lo)
                if p+.063<q:yield p,q,p==tail
        def fired():return 'smoked' if f.r.random()<.145 else 'fired'
        for j in range(n):
            x=(j+.5)*span
            for a,c,first in bands(x,.082):
                roofing._roll(f,-x,a,c,.039,.079+f.r.uniform(-.003,.003),fired(),starter=first,divisions=11 if first else 6)
        for j in range(n+1):
            x=j*span
            for a,c,first in bands(x,span*.5):
                roofing._flat(f,-min(W,x+span/2),-max(0,x-span/2),a,c,c,.036,fired(),first)

def valley(f,b):
    """Water escapes on the low side of each party cut. The lining rises
    against the battered wall, with a dropped bronze throat outside the room."""
    # Fall measured along the wall. Follow actual changes in roof grade and
    # add 1:95 in X so straight, level backings never trap water.
    def bed(x):return b.z(b.y(min(x,b.outlet))-EDGE)-.179-min(x,b.outlet)/95+max(0,x-b.outlet)/45
    outlet=b.outlet
    def profile(x):
        y=b.y(x)
        z=bed(x)
        return [(x,y+u,h)for u,h in [(-1.257,z+.159),(-1.117,z+.071),(-1.047,z),(-.861,z),(-.812,z+.079),(-.812,z+.292),(-.123,z+.343)]]
    for a,c in b.stripes():
        q=[a,*[x for x in (outlet-.085,outlet+.085) if a<x<c],c]
        for l,r in zip(q,q[1:]):
            p,t=profile(l),profile(r)
            for j in range(len(p)-1):
                if j==2 and abs((l+r)/2-outlet)<.085:continue
                line=[p[j],t[j],t[j+1],p[j+1]]
                v=np.cross(np.subtract(t[j],p[j]),np.subtract(p[j+1],p[j]))
                shift=v*.016/np.linalg.norm(v)
                f.loft('bronze',[(np.array(line)-shift).tolist(),line])
            f.beam('iron',p[5],t[5],.054,rounds=7)
    # Dress the two mitred stops between adjacent staggered channels.
    for x in (.018,b.width-.018):
        y=b.y(x);z=bed(x)
        B=f.box
        B('bronze',x,y-.963,z+.053,.033,.316,.157,.009)
    y=b.y(outlet)-.956;high=bed(outlet)
    lift=b.datum-GRADE
    # Cut through the floor only in the chase between lining and stonework.
    f.turn('bronze',outlet,y,[(high-.335,.06),(high-.224,.065),(high-.072,.111),(high+.02,.148),(high+.02,.125),(high-.089,.069),(high-.278,.045)],11)
    f.beam('bronze',(outlet,y,high-.25),(outlet,y,-.154+lift),.128,rounds=9)
    for z in (.205+lift,1.519,2.84,high-.52):
        f.turn('iron',outlet,y,[(z-.044,.089),(z+.044,.089)],9)
        f.box('iron',outlet,y+.27,z,.062,.483,.053,.006)
    # On shallow rows empty onto the back of the same grate, clear of
    # the footpath. Keep the grate and service socket at the same station.
    toe=min(.156,max(.04,b.y(outlet)-2.35))
    f.beam('bronze',(outlet,y,-.128+lift),(outlet-.18,y-toe,-.284+lift),.139,rounds=9)
    # Removable slotted shoe at grade. Grate bridges to the surface runnel.
    with f.at(outlet-.18,y-.156,b.datum):
        for q in (-.151,.151):
            f.box('patina',q,0,-.12,.064,.345,.256,.007)
            f.box('iron',q,0,.0,.037,.32,.056,.005)
        for end in (-.168,.168):f.box('oldstone',0,end,-.127,.315,.048,.223,.005)
        for j in range(7):
            f.box('iron',0,(j-3)*.045,.0,.327,.023,.037,.003)
    f.socket('drain',outlet-.18,y-.156,b.datum)
    f.socket('highSeat',b.width/2,b.y(b.width/2)-.123,bed(b.width/2)+.328)

def link(h,b,stock,programme):
    """Install after House construction. Portal faces the stair landing.
    Use House.rear and House.extension hooks in hooks.patch.
    """
    if not (h.thin and h.levels==2 and abs(h.W*2-b.width)<.001):raise ValueError('two storey single-depth row required')
    W,D=h.W,h.D
    def rear(f,j,l,c,mat):
        if j!=1:return False
        if l==0:
            stock.passage(f,1.6,formal=h.spec['rank']>1)
        elif l==1:
            # Borrowed light above a protected stair wall.
            B=f.box
            B(mat,0,.074,.741,3.2,.15,1.482,.01,True)
            B(mat,0,.074,2.908,3.2,.15,.984,.012,True)
            for x in (-1.351,1.351):B(mat,x,.074,1.939,.498,.15,.995,.009,True)
            B('quarry',0,.071,1.934,2.265,.038,1.038,hit=True)
            for x in np.linspace(-1.124,1.124,8):B('oak',x,.061,1.948,.052,.198,1.039,.006)
            for z in (1.454,2.465):B('oak',0,.061,z,2.461,.221,.104,.006)
        else:stock.bay(f,'S',mat)
        return True
    def extension(f):
        with f.at(-W,D,H):
            lining(f,b,stock,programme)
    h.rear=rear;h.extension=extension
    threshold=W-1.6
    h.checks['pass']=[threshold,D+.021,H+.034]
    h.checks[programme]=[0,D+min(1.31,(b.y(W)-LINING)*.5),H]
    axis=[[x-W,D+min(1.19,(b.y(x)-LINING)*.5),H]for x in np.linspace(b.width-1.6,1.17,8)]
    h.checks['rearEnd']=axis[-1]
    landing=h.checks['landing0']
    # In the wider house, cross the landing before turning into the
    # opening. A direct diagonal sweeps the stair-side reveal.
    turn=[[threshold,landing[1],H]] if h.n==4 else []
    h.routes['through']=[landing,*turn,h.checks['pass'],*axis]
    h.views['Rear']=[[axis[0][0],axis[0][1],H+1.547],[-W+.47,axis[-1][1],H+1.211],18]
    if b.y(W)-LINING>2.48:
        h.checks['drying']=[0,D+b.y(W)-LINING-1.317,H]
    h.reserves.append(dict(role=programme+' marker',position=[*h.checks[programme],0],extent=[.774,.721,1.82]))
    return h

def lining(f,b,stock,programme):
    """Trim every board and the wall lining to the actual terrace breaks."""
    B=f.box
    surface(f,b,'oak',-.169,-.042,-.117,LINING-.221,hit=True)
    surface(f,b,'oak',CEILING-H,CEILING-H+.126,-.097,LINING-.22,hit=True)
    for a,c in b.stripes(.226 if not f.lod else 1.64):
        w=c-a
        outline=[(a+.001,-.075),(c-.001,-.075),(c-.001,b.y(c)-LINING+.12),(a+.001,b.y(a)-LINING+.12)]
        if w>.012:f.loft('cedar',[[(*p,z) for p in outline]for z in (-.057,.0)])
    for a,c in b.stripes(2.94):
        u,v=b.y(a)-LINING,b.y(c)-LINING
        L=hypot(c-a,v-u)
        with f.at((a+c)/2,(u+v)/2,0,atan2(v-u,c-a)):
            B('ochre',0,.077,1.347,L+.111,.157,2.824,.01,True)
            for z in (.167,2.443):B('oak',0,-.024,z,L+.066,.104,.161,.009)
            B('oak',-L/2,-.011,1.28,.147,.167,2.584,.012)
            # A fitted hanging rail or drying rack faces the free work lane.
            if L>1.42:work_frame(f,L-.436,min(u,v),programme)
    for x in (0.,b.width):
        y=b.y(x)-LINING
        q=x+(.087 if x==0 else -.087)
        B('brick',q,(y+.243)/2-.087,1.282,.197,y+.389,2.767,.009,True)
        for z in (.145,2.428):B('oak',q,(y-.029)*.5,z,.342,y+.112,.172,.013)
    B('oak',b.width-.073,0,1.284,.169,.448,2.647,.013,True)
    for x in np.arange(.314,b.width,.598):
        d=b.y(x)-LINING
        B('oak',x,d/2,CEILING-H-.082,.131,d+.132,.177,.01)
    # Continuous timber head over the opening and the ceiling step.
    B('oak',b.width-1.6,0,2.586,3.2,.244,.196,.015,True)


def work_frame(f,w,depth,trade):
    """Pegs on shallow walls, threaded rails for sheets, shoes for binding boards.
    Bracket depth follows the narrowest end of the fitted wall panel.
    """
    B=f.box
    width=w/2
    dense=trade=='binding boards' and depth>2.54
    papers=trade=='copy drying' and depth>1.76
    d=.462 if dense else .239 if papers else min(.137,depth-1.165)
    d=max(.072,d)
    # Continuous top member, housed into both uprights, with a rebated lip.
    B('oak',0,-.059,2.018,w+.143,.121,.153,.01)
    for s in (-width,width):
        B('oak',s,-.069,1.291,.128,.143,2.332,.013)
        for z in (1.953,2.075):f.beam('iron',(s,-.126,z),(s,-.157,z),.027,rounds=6)
    if dense:
        for h in (.57,1.072,1.674,2.177):
            for s in (-width,width):
                B('oak',s,-d*.5,h-.068,.131,d+.024,.138,.009)
                f.beam('oak',(s,-.094,h-.389),(s,-d+.049,h-.094),.084,.088,.005)
            for y in (.11,.298):
                B('cedar',0,-y,h+.019,w+.193,.182,.063,.006)
            B('oak',0,-.413,h+.039,w+.223,.056,.096,.006)
        f.hit(0,-d/2,1.37,w+.172,d,1.747)
    elif papers:
        for z in (1.347,2.034):
            for s in (-width,width):
                B('oak',s,-d*.5,z,.103,d+.129,.11,.01)
            for y in (d*.65,d):
                f.beam('cedar',(-width,-y,z),(width,-y,z),.051,rounds=8)
        f.hit(0,-d/2,1.711,w+.136,d,.821)
    else:
        # Short upward tapering pegs in a wall rail. Leave low passage clear.
        for s in np.linspace(-width+.167,width-.167,max(3,round(w/.282))):
            f.beam('cedar',(s,-.096,2.037),(s,-.106-d,2.097),.047,rounds=7)
