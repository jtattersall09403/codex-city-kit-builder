"""South Watch. One underground load destination, five connected structural bays.

Local west follows the tower bearing. The parallel conduit has no outside door.
The separate Hatch, notes, key, enemies and lockable chest use game references.
"""
from functools import partial
from math import pi, sin, cos
import numpy as np
from fabric import site_plan
from gaol import P, half, roots as strands, remnant

def roots(f,x,height=3.14,wall=.204):
    strands(f,x,growth="earth",height=height,wall=wall)

PLAN=site_plan('southcellar.json')
A=half

def fall(p):
    return p['risers']*p['rise']

def check(p):
    b=p['bays']
    for row in b:
        if 'batter' in row and (row['kind'] not in ('crossing','post','cache') or
                type(row['batter']) not in (float,int) or not 0<=row['batter']<=.078):
            raise ValueError('invalid cellar pier spread')
    if [r['station'] for r in b]!=list(range(len(b))) or b[0]['kind']!='landing' or b[-1]['kind']!='cache':
        raise ValueError('invalid watch span')
    if [r.get('bypass') for r in b[1:]]!=['mouth']+['run']*(len(b)-3)+['outlet']:
        raise ValueError('disconnected drain')
    if not 4<=p['risers']<=8 or not .145<=p['rise']<=.18 or not .299<=p['going']<=.356:
        raise ValueError('unsupported stair grade')
    if p['hatch'][2]-p['shaft']-fall(p)<.31 or not 2.31<=p['returnWidth']<=2.62:
        raise ValueError('watch footings require dry headroom above water')
    dx,dy=np.subtract(p['tower'][:2],p['hatch'][:2])
    if abs(dx+P*(len(b)-1))>1.1 or abs(dy)>.3:raise ValueError('inner room must lie under the tower')

def flags(f,drain=False,slip=False):
    B=f.box
    B('basalt',0,0,-.159,P+.024,P+.026,.258)
    f.hit(0,0,-.183,P+.01,P+.02,.358)
    # Two unbroken rails contain the narrow covered channel under its lift stones.
    courses=[-A,-2.18,-1.56,-.957,-.342,.29,.853,1.28,1.983,A]
    for j,(a,b) in enumerate(zip(courses,courses[1:])):
        n=8 if j%2 else 7
        for i in range(n):
            off=.082*sin(8*j)
            l=P*i/n-A+(off if i else 0)
            r=P*(i+1)/n-A+(off if i<n-1 else 0)
            h=.004 if j!=6 or not drain else .012
            m='wet' if f.r.random()<.66 else 'worn'
            grate=drain and j==6
            if grate:m='patina'
            B(m,(l+r)/2,(a+b)/2,h-.063,r-l-.009,b-a-(.043 if grate else .009),.122,.008)
            if grate and not f.lod and i%3==1:
                x=(l+r)/2
                B('shadow',x,1.067,.011,.138,.079,.009,.004)
                f.beam('bronze',(x-.079,1.067,.019),(x+.078,1.067,.019),.016,rounds=6)
    if drain:
        for y in (.854,1.281):
            B('shadow',0,y,-.008,P,.038,.017)
            B('basalt',0,y,.003,P,.021,.015,.003)
    if slip:
        B('earth',0,-2.023,.011,P,.458,.024)
        for x in np.linspace(-2.515,2.515,9):
            B('splash',x,-1.754,.061,.551,.118,.137,.014)
            B('glaze',x,-2.08,.021,.563,.273,.007)

def spread(z,batter,h=2.34):
    # The lowest three of five courses spread out, maintaining a plumb
    # upper shaft, abacus and spring. Preserve the water-table footprint.
    return batter*max(0.,min(1.,1.-(z-.412)/(.6*(h-.638))))

def pier(f,x,y,h=2.34,*,batter=0.):
    if not 0<=batter<=.078 or not 1.94<=h<=3.9:
        raise ValueError('pier must bear inside the 824 mm footing')
    B=f.box
    with f.at(x,y):
        for z,w,t,m in [(.16,.824,.318,'basalt'),(.355,max(.731,.654+2*batter),.127,'patina'),(h-.179,.693,.116,'patina'),(h-.058,.825,.119,'worn')]:
            B(m,0,0,z,w,w,t,.018)
        for i in range(5):
            t=(h-.638)/5
            from weathering import block
            z0=.412+i*t
            block(f,'worn' if i>0 else 'wet',0,0,.412+(i+.5)*t,.61,.63,t-.005,.017,
                  (-1 if x>0 else 1,-1 if y>0 else 1),pitch=.049,
                  batter=(spread(z0,batter,h),spread(z0+t,batter,h)))
        f.hit(0,0,h*.5,.714,.739,h)
        if batter:
            f.hit(0,0,.21,.824,.824,.42)
            f.hit(0,0,.412+.1*(h-.638),.61+2*batter,.63+2*batter,.2*(h-.638))
        from weathering import silt_line
        # Only the aisle faces receive silt. Protect the clearance at the
        # two returned walls. Shift the sampling independently on each face.
        for angle in (pi/2 if x>0 else -pi/2,pi if y>0 else 0):
            with f.at(a=angle):
                silt_line(f,.387,.412,x*17.21+y*7.71+angle*1.27)

def vault(f,h=2.332,rise=1.032,*,batter=0.):
    # A square groin, cut at the intersections of two elliptical barrels.
    # Triangle fans meet the corner piers, with continuous backing above.
    f.box('oldstone',0,0,h+rise+.097,5.655,5.663,.211)
    n=6 if f.lod else 14
    for k in range(4):
        with f.at(a=k*pi/2):
            for s in (-1,1):
                for i in range(n):
                    a,b=pi*.5*i/n,pi*.5*(i+1)/n
                    x,y=A*sin(a),A*sin(b)
                    z,t=h+rise*cos(a),h+rise*cos(b)
                    q=[(s*x,x,z),(s*x,A+.019,z),(s*y,A+.019,t),(s*y,y,t)]
                    f.face('oldstone',q[::s])
                    f.face('oldstone',[(u,v,w+.132) for u,v,w in q[::-s]])
                    if s>0:
                        # Narrow stone rib at the hip, tapering into the apex.
                        f.beam('patina',(x,x,z-.026),(y,y,t-.026),.133,.152,.014)
    f.turn('patina',0,0,[(h+rise-.176,.138),(h+rise-.085,.237),(h+rise+.071,.193)],8)
    for x in (-2.394,2.394):
        for y in (-2.172,2.172):pier(f,x,y,batter=batter)

def partition(f,r,offset=0,spring=2.148,rise=.743,h=3.519,brick=True):
    # Local +Y points into the bay. The asymmetric reveal on the sentry side
    # masks the lower conduit while the central alignment remains visible.
    B=f.box
    top=spring+rise
    for sign in (-1,1):
        width=A-r-sign*offset
        u=offset+sign*(r+width/2)
        B('oldstone',u,.115,h*.5,width+.021,.261,h+.041,.008,True)
        B('splash',u,.156,.225,width+.015,.331,.471,.014)
        B('patina',u,.182,.476,width+.031,.372,.084,.009)
        for i in range(5):
            B('worn',offset+sign*(r+.129),.168,(i+.5)*spring/5,.26,.37,spring/5-.006,.014)
        B('worn',offset+sign*(r+.135),.161,spring-.055,.381,.481,.146,.012)
    B('oldstone',offset,.115,(h+top)/2,2*r+.044,.266,h-top+.051,.005,True)
    n=8 if f.lod else 20
    for i in range(n):
        a,b=i*pi/n,(i+1)*pi/n
        l=offset+r*cos(b);v=offset+r*cos(a)
        f.slab('oldstone',[(l,spring+rise*sin(b)),(v,spring+rise*sin(a)),(v,top+.041),(l,top+.041)],.113,.262)
    # Both courses bear on one mortar bed let into the spandrel. The
    # radial joints terminate at the impost, clear of the adjoining capital.
    for j in range(n):
        a,b=pi*j/n,pi*(j+1)/n
        q=[(offset+(r+d)*cos(t),spring+(rise+d)*sin(t))
           for t,d in ((a,.012),(a,.294),(b,.294),(b,.012))]
        f.slab('splash',q,.193,.174)
    with f.at(a=pi):
        f.arch('smoked' if brick else 'patina',-offset,-.204,spring,r,.215,.352,21,rise,False)
        f.arch('patina',-offset,-.233,spring,r+.216,.072,.249,21,rise+.216,False)
    # The old grille was removed. Empty sockets in the jamb are part of the stone.
    for sign in (-1,1):
        for z in (.798,1.742):
            B('shadow',offset+sign*(r+.001),.177,z,.014,.123,.133,.005)

def scar_patch(f,u,w,plane,b,t,m,seed):
    # The chipped edge of the render stands proud by 9–14 mm. Each
    # strip penetrates the course behind by 35 mm even at the feather.
    if f.lod:return
    height=t-b
    edge=min(.171,height*.235)
    n=max(21,int(w/.049))
    for i in range(n+1):
        q=i/n
        x=u+w*(q-.5)
        lo=b+edge*(.61*sin(i*.81+seed)+.37*cos(i*2.2-seed)+.23*sin(i*3.68))
        hi=t+edge*(.78*cos(i*.63+seed)+.36*sin(i*3.31))
        taper=(4*q*(1-q))**.42
        mid=.5*(b+t)+.134*height*sin(seed+3*q)
        lo=mid+(lo-mid)*taper-.004
        hi=mid+(hi-mid)*taper+.004
        if i:
            X,a,c=old
            proud=.0074+.0027*cos(i*2.114+seed)
            f.slab(m,[(X,a),(x,lo),(x,hi),(X,c)],plane+(proud-.035)/2,proud+.035)
        old=x,lo,hi

def wall(f,w=P,h=3.53,seed=0,scar=True):
    B=f.box
    B('damp',0,.102,h*.5,w+.036,.261,h+.094,.008,True)
    B('splash',0,.131,.277,w+.032,.341,.562,.011)
    B('patina',0,.136,.571,w+.034,.358,.093,.012)
    if scar:
        for i in range(3):
            x=(i-1)*w*.272
            scar_patch(f,x,w*.244,.2325,.719+i*.215,1.734+.487*sin(i+seed),'worn' if i or seed%2 else 'patina',seed+3*i)
            scar_patch(f,x,w*.245,.3015,.074,.324+.126*sin(i+seed),'earth',seed+3*i+4)

def basket(f):
    # Fixed stone-supported grate. The candle recess is entirely separate.
    B=f.box
    B('iron',0,.008,1.787,.121,.062,.486,.006)
    f.beam('iron',(0,0,1.801),(0,.296,1.768),.064,.069,.007)
    f.beam('iron',(0,.006,1.599),(0,.267,1.773),.034,.033,.004)
    for j in range(7):
        a=j*2*pi/7
        f.beam('iron',(.057*cos(a),.29+.057*sin(a),1.762),(.157*cos(a),.29+.157*sin(a),2.058),.021,.019,.003)
    for z,r in [(1.811,.085),(1.924,.126),(2.037,.155)]:
        for j in range(8):
            a=j*pi/4;b=a+pi/4
            f.beam('iron',(r*cos(a),.29+r*sin(a),z),(r*cos(b),.29+r*sin(b),z),.018,.023,.002)
    f.turn('amber',0,.29,[(1.826,.052),(1.948,.108),(2.017,.09)],7)
    f.socket('light',0,.376,2.076)

def landing(f,p):
    B=f.box;H=p['shaft']; T=2.709
    flags(f)
    with f.at(A,0,0,pi/2):wall(f,h=T+.16)
    for s in (-1,1):
        with f.at(0,s*A,0,pi if s==1 else 0):wall(f,h=T+.16,seed=3+s)
        # Overlapping brick coaming runs from the low roof up to the hatch.
        B('oldstone',s*1.924,0,T+.131,1.864,P+.067,.289,.013,True)
        B('oldstone',0,s*1.818,T+.131,2.1,1.998,.289,.013,True)
        B('damp',s*1.119,0,(H+T)/2,.222,2.059,H-T+.019,.008,True)
        B('damp',0,s*.924,(H+T)/2,2.243,.192,H-T+.019,.008,True)
        B('oak',s*1.021,0,H-.176,.192,2.074,.342,.01)
        B('oak',0,s*.873,T+.033,2.327,.17,.298,.008)
        for x in (.995,1.958):
            B('oak',s*x,0,T-.114,.195,5.198,.232,.015)
        B('oak',0,s*2.345,T-.234,5.263,.199,.233,.014)
        for x in (-2.316,2.316):
            B('oak',x,s*2.339,1.228,.197,.198,2.468,.016,True)
            f.beam('drift',(x,s*2.337,1.773),(x,s*1.628,2.55),.137,.133,.01)
        x=s*.519
        f.beam('drift',(x,-.328,.013),(x,.524,H-.088),.151,.127,.011,True)
        B('patina',x,-.289,.112,.299,.312,.251,.018)
        B('iron',x,-.264,.257,.166,.172,.085,.012)
        B('oak',x,.617,H-.203,.184,.428,.165,.009)
    for i in range(13):
        z=.273+i*(H-.535)/12;y=-.33+.852*z/H
        f.beam('oak',(-.587,y,z),(.587,y,z),.088,.093,.009)
        for s in (-1,1):f.beam('iron',(s*.52,y-.038,z),(s*.52,y-.091,z),.039,rounds=7)
    f.hit(0,.094,H*.5,1.112,.326,H-.088)
    f.socket('trap',0,0,H)
    f.socket('arrival',0,-1.135,.033,pi/2)
    # A continuous timber portal at the head of the stair.
    for s in (-1,1):
        B('oldstone',-2.711,s*2.021,1.422,.345,1.64,2.946,.008,True)
        B('oak',-2.585,s*1.253,1.252,.27,.18,2.515,.01)
    B('oak',-2.711,0,2.557,.389,5.53,.405,.018,True)

def conduit(f,p,edge):
    w=p['returnWidth'];y=-A-w/2
    B=f.box
    with f.at(0,y):
        B('basalt',0,0,-.168,P+.035,w+.155,.313,.008,True)
        for j in range(4):
            for k in range(7):
                B('wet' if j%2 else 'earth',(k-3)*.8,(j-1.5)*w/4,-.078,.795,w/4-.006,.163,.014)
        B('oldstone',0,-w/2,1.365,P+.077,.303,2.79,.008,True)
        B('splash',0,-w/2+.081,.399,P+.028,.289,.862,.014)
        B('oldstone',0,0,2.568,P+.057,w+.154,.296,.011,True)
        for j in (-1,1):
            u=j*1.423
            B('oak',u,0,2.341,.199,w,.179,.011)
            for s in (-1,1):
                B('oak',u,s*(w/2-.197),1.141,.166,.174,2.345,.008,True)
                f.beam('oak',(u,s*(w/2-.216),1.891),(u,s*.571,2.331),.093,.112,.008)
        if edge!='run':
            s=1 if edge=='mouth' else -1
            B('brick',s*A,0,1.325,.447,w+.112,2.781,.016,True)
            with f.at(s*(A-.088),0,0,s*pi/2):roots(f,.513,2.47,.13)
        else:
            with f.at(0,-w/2,0):
                roots(f,.017,2.47,.152)
                scar_patch(f,-.479,1.402,.1515,1.026,2.374,'earth',18)
        # Settled water continues under a raised curb along the outer toe.
        B('shadow',0,-.875,.014,P,.346,.037)
        for j in range(8):
            u=(j-3.5)*.7
            B('glaze',u,-.876,.041,.697,.284,.014)
            B('splash',u,-.659,.073,.693,.145,.158,.013)
        if edge=='run':
            for x in (-.963,.73):
                B('quarry',x,-w/2+.155,1.939,.263,.026,.563,.006)
                B('patina',x,-w/2+.239,1.648,.446,.176,.103,.009)
                for s in (-1,1):B('oldstone',x+s*.172,-w/2+.166,1.934,.103,.188,.674,.009)

def descent(f,p):
    B=f.box;D=fall(p);n=p['risers'];d=p['going'];r=p['rise']
    start=A-.21;end=start-d*(n-1)
    B('patina',(A+start)*.5,0,-.146,A-start+.062,P,.291,.009,True)
    for i in range(n-1):
        x=start-(i+.5)*d;z=-(i+1)*r
        B('worn',x,0,z-.153,d+.015,3.184,.311,.011,True)
        for u in (-1,1):
            B('patina',x-d*.428,u*.797,z-.023,.081,1.588,.059,.008)
        if not f.lod:
            for u in (-1,0,1):
                B('wet' if (i+u)%3==0 else 'worn',x+.034,u*1.051,z+.001,d-.072,1.048,.021,.008)
        B('oldstone',x,0,z-.719,d+.04,3.194,1.057)
    B('basalt',(end-A)*.5,0,-D-.163,A+end+.015,P+.035,.285)
    f.hit((end-A)*.5,0,-D-.167,A+end+.015,P+.035,.328)
    for j in range(7):
        count=5+j%2
        for k in range(count):
            mat='wet' if j in (2,3,4) or (3*k+5*j)%7<4 else 'worn'
            B(mat,-A+(k+.5)*(end+A)/count,(j-3)*.8,-D-.059,(end+A)/count-.008,.791,.124,.01)
    for s in (-1,1):
        for i in range(n):
            x=start-i*d;z=-i*r
            B('splash',x,s*1.739,z-.538,d+.031,.433,1.51,.016,True)
            B('patina',x,s*1.739,z+.181,d+.024,.494,.134,.014)
        # The original landing cheeks were cut down with the steps. Keep
        # the embedded riser bed, burnt brick shoulders and a weathered cap.
        for i in range(n):
            x=start-i*d
            z=.326-r*i
            B('oldstone',x,s*2.259,z-.707,d+.024,.925,1.441,.008,True)
            B('smoked',x,s*2.238,z+.071,d+.016,.873,.144,.013)
            B('wet',x,s*2.221,z+.159,d+.027,.908,.084,.012)
            if not f.lod:
                f.beam('patina',(x-.166,s*1.883,z+.199),(x+.153,s*1.883,z+.227),.045,.041,.006)
        B('splash',1.921,s*2.161,-D-.128,2.128,1.282,.291,.011,True)
    # Reduced beam depth where the muddy saddle passes over the drain.
    B('oldstone',0,0,2.372,P+.064,P+.128,.175,.005,True)
    for x in (-2.394,-.928,.636,2.159):
        B('oak',x,0,2.203,.196,P-.159,.216,.013)
        for s in (-1,1):f.beam('drift',(x,s*2.374,1.697),(x,s*1.845,2.178),.144,.171,.009)
    with f.at(0,A,-D,pi):wall(f,h=3.408,seed=45)
    with f.at(0,-A,-D):partition(f,.949,-.793,2.01,.411,3.415)
    with f.at(-A,0,-D,-pi/2):partition(f,1.339,-.123,2.064,.669,3.449)
    with f.at(-1.586,A-.21,-D,pi):roots(f,0)

def niche(f):
    # Shuttered stone recess under the spring of the lost winding stair.
    # Carved dragon head, double wing and a long recurved neck in low relief.
    B=f.box
    B('basalt',0,.148,1.344,1.396,.227,1.611,.011)
    B('smoked',0,.263,1.411,1.224,.041,1.622,.012)
    for s in (-1,1):
        B('oldstone',s*.718,.348,1.291,.197,.441,1.237,.016)
        B('patina',s*.706,.359,1.831,.289,.479,.116,.011)
    with f.at(a=pi):f.arch('worn',0,-.371,1.874,.617,.192,.393,13,.443)
    B('patina',0,.414,.752,1.719,.651,.182,.021)
    B('basalt',0,.403,.602,1.479,.527,.141,.012)
    B('oldstone',0,.348,.29,1.461,.443,.511,.014,True)
    # An empty socket and wax-stained ledge, with no flame or altar object.
    f.turn('shadow',.391,.528,[(.843,.071),(.849,.061)],11)
    f.socket('akatosh-recess',.391,.528,.849)
    def relief(outline,mat='patina',y=.318):
        p=np.asarray(outline)
        if np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))<0:p=p[::-1]
        f.slab(mat,p,y,.065)
    def stroke(pts,width,m='worn'):
        for a,b in zip(pts,pts[1:]):f.beam(m,(a[0],.354,a[1]),(b[0],.354,b[1]),width,rounds=7)
    relief([(-.172,1.619),(-.437,1.839),(-.286,1.405),(-.478,1.282),(-.102,1.475)])
    relief([(.021,1.592),(-.131,1.914),(-.446,1.862),(-.272,1.714),(-.056,1.389)])
    relief([(-.124,1.337),(.053,1.569),(.187,1.912),(.065,2.031),(.294,1.978),(.475,1.812),(.431,1.743),(.269,1.799),(.233,1.548),(.111,1.304),(-.225,1.148)])
    stroke([(.48,1.838),(.305,1.944),(.132,1.896),(.095,1.611),(.171,1.389),(.043,1.233),(-.207,1.123),(-.361,1.003),(-.022,.933),(.236,1.047)],.062)
    for x,z in ((-.468,1.328),(-.431,1.815),(-.157,1.881)):
        stroke([(x,z),(-.052,1.451),(.053,1.402)],.037)
    stroke([(.18,1.883),(.075,1.98),(-.107,2.048)],.048)
    B('shadow',.311,.371,1.874,.032,.023,.015,.004)
    # Weathered curls cut into the main silhouette. The scalloped web
    # is recessed from the finger bones and the face receives a lower jaw.
    if not f.lod:
        for j in range(9):
            t=j/8
            u=.161+.044*cos(6*t);v=1.801-.512*t
            stroke([(u-.077,v-.037),(u+.014,v-.016),(u+.086,v+.024)],.024,'freestone')
            stroke([(u+.063,v+.016),(u+.098,v+.054),(u+.128,v+.057)],.023,'patina')
        for j in range(4):
            t=j/3
            stroke([(.196,1.91),(.094-.045*t,2.007-.126*t),(-.126-.041*t,2.093-.128*t)],.027)
        stroke([(.241,1.85),(.287,1.736),(.373,1.684),(.438,1.729)],.038)
        stroke([(.273,1.925),(.329,1.901),(.407,1.884)],.04,'freestone')
        stroke([(.249,1.526),(.329,1.477),(.39,1.346),(.468,1.406)],.045)
        for j in range(3):
            stroke([(.421,1.384),(.456+j*.029,1.389),(.474+j*.022,1.337+j*.017)],.022)
        for i in range(4):
            q=i/3
            stroke([(.066,1.397),(-.131-.11*q,1.604),(-.404-.067*q,1.455+.288*q)],.018)
        stroke([(.14,1.228),(.277,1.122),(.376,1.203),(.465,1.154)],.044)
        relief([(.218,1.01),(.335,1.155),(.309,.969)],'freestone',.347)

def inner(f):
    B=f.box
    # The original stair rose along the south cheek of the tower. Its
    # lower flight now ends against a damp, impenetrable collapsed return.
    with f.at(1.123,-2.563):niche(f)
    with f.at(.995,-2.38):
        for i in range(7):
            x=(i-3)*.337
            B('patina',x,.158,2.758+.172*i,.358,.382,.158,.012)
            B('brick',x,.133,2.603+.172*i,.331,.261,.211,.015)
        f.beam('oldstone',(-1.222,.147,2.491),(1.241,.147,3.709),.341,.371,.014)
    # The first three rising stones have lost their upper turn.
    for i in range(3):
        B('worn',1.44-i*.315,-1.304,.071*(i+1),.328,1.045,.142*(i+1),.014,True)
    B('splash',.636,-1.315,.24,.182,1.018,.477,.013,True)
    # Former hoist rebate for a future locked game container. Stepped
    # plinth, paired chequered reveals and an empty socket wall.
    with f.at(-A,0,0,-pi/2):
        B('oldstone',0,.293,1.42,3.621,.143,2.83,.009)
        for s in (-1,1):
            for j in range(5):B('worn',s*1.316,.574,.212+j*.426,.383,.743,.421,.019)
            B('patina',s*1.311,.565,2.107,.556,.879,.181,.014)
            B('basalt',s*1.294,.578,.194,.514,.841,.388,.011)
            for z in (.77,1.522):B('shadow',s*1.206,.955,z,.124,.046,.097,.009)
        with f.at(a=pi):
            f.arch('oldstone',0,-.553,2.148,1.121,.387,.723,17,.656)
            f.arch('smoked',0,-.723,2.148,1.476,.174,.232,21,.993)
        for i in range(2):
            d=1.865-i*.362
            B('wet',0,.221+d*.5,.073+i*.144,3.334-i*.137,d,.15,.016,True)
            B('patina',0,.186+d,.121+i*.144,3.391-i*.114,.128,.069,.009)
        for s in (-1,1):
            f.beam('drift',(s*1.823,.555,2.091),(s*.919,.591,3.118),.179,.202,.011)

def exposed_edges(f,p,kind,index,batter):
    # Leave the walkable treads and occupied landing clear. Dose exposed
    # pier corners in the splash zone and the alternating outside cheeks.
    if f.lod:return
    from weathering import Loss
    marks=[]
    if kind=='descent':
        for i in (0,2,3,p['risers']-1):
            side=-1 if i%3 else 1
            x=A-.21-i*p['going']+.019*sin(5*i)
            marks.append(Loss('patina',(x,side*1.497,.239-i*p['rise']),
                (.13,side,-.82),(.117,.068,.057),.023,.041,19*i))
    elif kind!='landing':
        for j,s in enumerate((1,-1)):
            t=1 if (index+j)%2 else -1
            z=.889+.317*((index+2*j)%4)
            e=spread(z,batter)
            marks.append(Loss('worn',(s*(2.099-e),t*(1.866-e),z),(s,t,-.04),(.093,.098,.13),.038,.045,11*index+j))
            marks.append(Loss('basalt',(s*2.062,t*1.772,.233),(.2*s,t,-.38),(.116,.09,.128),.036,.046,7*j+index))
    if marks:
        for stamp in marks:stamp.check()
        f.losses=(marks,2250)

def build(f,row,p):
    kind=row['kind'];index=row['station'];D=fall(p)
    batter=row.get("batter",0.)
    exposed_edges(f,p,kind,index,batter)
    if kind=='landing':
        landing(f,p)
        for s in reservations(p):f.socket('reserve-'+s['role'].replace(' ','-'),*s['position'])
        return
    if kind=='descent':
        descent(f,p)
        with f.at(0,0,-D):conduit(f,p,row['bypass'])
        return
    flags(f,True,kind=='crossing');vault(f,batter=batter)
    with f.at(0,A,0,pi):
        wall(f,seed=index)
        with f.at(0,.19,0):
            roots(f,-1.286,3.16,.05)
            if kind!='post':remnant(f,.49,index)
            else:
                # Drying rails fixed into the buttresses, stolen fittings
                # represented by holes in the timber instead of intact bars.
                for x in (-1.487,1.487):
                    f.box('oak',x,.214,1.473,.204,.214,2.954,.012)
                    for z in (1.306,1.891):f.box('shadow',x,.324,z,.08,.022,.086,.01)
                for z in (.579,2.542):f.box('oak',0,.184,z,3.228,.199,.169,.009)
    with f.at(0,-A):
        if kind=='cache':partition(f,.788,-.859,2.012,.392,3.447)
        else:wall(f,seed=9+index)
    with f.at(-A,0,0,-pi/2):
        if kind=='cache':wall(f,seed=17,scar=False)
        else:partition(f,.982,-.348,2.115,.752,3.473,kind=='crossing')
    conduit(f,p,row['bypass'])
    if kind=='cache':inner(f)
    else:
        with f.at(3.042,-1.885,0,-pi/2):basket(f)
        with f.at(0,-A+.089,0):roots(f,-1.367)
        if kind=='post':
            with f.at(0,-A+.073):
                for s in (-1,1):f.box('oldstone',s*.761,.151,1.114,.242,.427,2.224,.017)
                with f.at(a=pi):f.arch('smoked',0,-.163,2.038,.647,.26,.393,11,.465)
                f.box('wet',0,.227,.68,1.612,.426,.128,.008)

def reservations(p):
    z=-fall(p)+.015
    X=-(len(p['bays'])-1)*P
    def slot(role,x,y,b,w,d,h,a=0):
        return dict(role=role,position=[x,y,b,a],extent=[w,d,h])
    return [
        slot('smugglers chest',X-1.735,0,z+.296,1.316,.748,1.783,pi/2),
        slot('lock access',X-.211,0,z,.921,.921,1.84,pi/2),
        slot('sentry marker',X+P,-1.442,z,.921,.921,1.84,-pi/2),
        slot('follower marker',X+.364,1.377,z+.017,.921,.921,1.84),
        slot('ladder return marker',0,-1.134,.029,.921,.921,1.84),
    ]

def stations(p):
    D=fall(p);z=-D+.015
    X=-(len(p['bays'])-1)*P
    checks={s['role']:s['position'][:3] for s in reservations(p)[1:]}
    checks.update(stairHead=[-2.385,0,.018],stairFoot=[-5.268,0,z],cellar=[-11.2,.266,z],
                  inlet=[-6.393,-1.223,z],concealment=[-11.2,-4,z],
                  outfall=[X-1.086,-3.848,z],niche=[X+1.123,-.31,z],cache=[X-.859,.133,z+.145])
    lo=-A-.21;end=lo-p['going']*(p['risers']-1)
    y=-A-p['returnWidth']*.495
    routes={}
    for sign in (-1,1):
        v=sign*.52
        paths=[[lo+.73,v,.014],[lo,v,-p['rise']*.5],[end,v,-D+p['rise']*.5],[end-.88,v,z]]
        routes['down' if sign>0 else 'up']=paths[::sign]
    direct=[[-5.268,.18,z],[X+1.25,.18,z],[X-.211,.18,z]]
    hidden=[[-5.268,.18,z],[-6.393,-1.023,z],[-6.393,y,z],[X-.812,y,z],
            [X-.812,-1.949,z],[X-.38,-1.115,z],[X-.211,0,z]]
    routes.update(direct=direct,stealth=hidden,withdrawal=hidden[::-1])
    return checks,routes

def lights(p):
    data=[]
    def lamp(x,y,z,w,tone,size=.464,**more):
        data.append(dict(position=[x,y,z],watts=w,color=tone,size=size,**more))
    cool=[.717,.815,.926];amber=[1.,.606,.303]
    lamp(0,-.066,p['shaft']-.332,79,cool,1.412,direction=[-.31,-.248,-1],sizeY=1.111)
    lamp(-1.867,.416,1.845,64,cool,.879)
    lamp(-5.173,.285,1.25,31,[.747,.836,.86],.861)
    for r in p['bays'][2:]:
        x=-P*r['station']
        if r['kind']!='cache':lamp(x+3.488,-1.886,1.032,38,amber,.179)
        else:lamp(x-1.076,.184,1.263,15,[1,.701,.443],.773,direction=[-.728,0,-.583],sizeY=1.089)
        lamp(x,.664,1.372,43,[.714,.779,.825],.893)
        lamp(x,-4.01,.654,27,cool,.529)
    # Soft bounce from the stair side. The historic candle cup is empty.
    lamp(-21.071,-.088,.893,33,[.763,.805,.761],1.103)
    lamp(-6.398,-3.828,.756,53,cool,.711)
    return data

def register(lib,spec=PLAN):
    check(spec)
    for row in spec['bays']:
        lib[spec['shell'] if row['station']==0 else row['part']]=partial(build,row=row,p=spec)

def rooms(spec=PLAN):
    check(spec)
    checks,routes=stations(spec)
    return {spec['name']:dict(exterior=spec['exterior'],slot=spec['slot'],shell=spec['shell'],door='Hatch',
        transform=[0,0,spec['shaft'],0],arrival=[0,-1.135,.033,pi/2],
        parts=[[r['part'],-P*r['station'],0,0 if r['kind']=='descent' else -fall(spec),0] for r in spec['bays'][1:]],
        checks=checks,routes=routes,reserves=reservations(spec),views=spec['views'],
        lights=lights(spec),exposure=1.175,questSpace=spec['questSpace'])}
