"""Merchants' cistern, open to -Y. The seat and water markers need game bindings."""
from math import pi, sin, cos, tan
from tsonac_bay import hook


def lozenge(f,x,y,z,r):
    for m,scale,d in [('bronze',1.,0), ('quarry',.76,-.018)]:
        a=r*scale
        f.slab(m,[(x-a,z),(x,z-1.42*a),(x+a,z),(x,z+1.42*a)],y+d,.034)


def mouth(f):
    b=f.box
    f.beam('basalt',(0,.08,0),(0,-.157,0),.622,rounds=14)
    f.beam('bronze',(0,-.115,0),(0,-.171,0),.479,rounds=14)
    for i in range(13):
        a=i*2*pi/13
        def point(u):
            return (u*cos(a),-.13,u*sin(a))
        f.beam('patina',point(.249),point(.404),.077,.139,.009)
    b('patina',0,-.236,.009,.323,.292,.249,.04)
    b('bronze',0,-.366,.02,.268,.156,.107,.017)
    for s in (-1,1):
        f.beam('quarry',(.12*s,-.29,.093),(.12*s,-.369,.093),.077,rounds=8)
        f.beam('bronze',(.018*s,-.346,.124),(.19*s,-.307,.167),.051,.073,.008)
    b('shadow',0,-.389,-.063,.197,.061,.067,.009)
    f.socket('water-out',0,-.418,-.062)



def carved_mouth(f):
    """Jade-faced, hollow spout, seated into the same cistern wall datum.

    All of the added relief stays within the catch basin.  The existing water
    socket marks the centre of the open throat; the emitter and basin water
    remain separately bound native effects.  Every radial tile bears on the
    stone collar and every mouth lip has a return into the recess.
    """
    # One plate and one shallow raised meander per sector. Use directly
    # authored faceted geometry at this scale rather than thick round rods.
    n=20 if not f.lod else 12
    def ring(y,rx,rz,z0=0,x0=0,power=1.):
        def w(t):return (1 if t>=0 else -1)*abs(t)**power
        return [(x0+rx*w(cos(j*2*pi/n)),y,z0+rz*w(sin(j*2*pi/n))) for j in range(n)]
    def plate(mat,coords,front,back):
        # Concave relief plates retain correct capped silhouettes and normals.
        import shapely as sh
        from shapely.geometry.polygon import orient
        poly=orient(sh.Polygon(coords),sign=1)
        if not poly.is_valid:raise ValueError('Invalid carved plate')
        edge=list(poly.exterior.coords)[:-1]
        for t in sh.constrained_delaunay_triangles(poly).geoms:
            ring2=list(orient(t,sign=1).exterior.coords)[:-1]
            f.face(mat,[(x,front,z) for x,z in ring2])
            f.face(mat,[(x,back,z) for x,z in ring2[::-1]])
        f.loft(mat,[[(x,y,z) for x,z in edge] for y in (back,front)],cap=False,wrap=False)
    def strip(mat,A,B,width,depth=.009):
        # Raised bronze inlay, rectangular chart measured along the stroke.
        x,y,z=A;X,Y,Z=B;dx,dz=X-x,Z-z;l=(dx*dx+dz*dz)**.5
        px,pz=-dz*width/(2*l),dx*width/(2*l)
        coords=[(x+px,z+pz),(x-px,z-pz),(X-px,Z-pz),(X+px,Z+pz)]
        if f.lod:f.face(mat,[(u,y-depth,v) for u,v in coords])
        else:plate(mat,coords,y-depth,y+.002)
    f.loft('basalt',[ring(.08,.321,.321),ring(-.114,.321,.321)],wrap=True)
    f.loft('bronze',[ring(-.098,.293,.293),ring(-.147,.293,.293)],wrap=True)
    def point(r,a,y):return (r*cos(a),y,r*sin(a))
    for i in range(14):
        a=(i+.5)*2*pi/14;h=pi/14-.014
        rings=[]
        for y,inner,outer in [(-.10,.219,.397),(-.157,.232,.425),(-.195,.247,.399)]:
            rings.append([point(inner,a-h,y),point(outer,a-h,y),point(outer,a+h,y),point(inner,a+h,y)])
        f.loft('quarry' if i%3 else 'patina',rings,wrap=False)
        edges=[point(.265,a-h*.7,-.195),point(.375,a-h*.7,-.195),point(.375,a+h*.7,-.195),point(.298,a+h*.7,-.195),point(.298,a-h*.18,-.195)]
        for A,B in zip(edges,edges[1:]):strip('bronze',A,B,.018)
    # Carve three coupled planes into the face. Almond eyes are sunk within
    # thick faceted relief, with a ridge sharing the same head silhouette.
    f.loft('patina',[ring(.018,.238,.224,.012),ring(-.143,.279,.235,.028),ring(-.220,.250,.204,.025)],wrap=True)
    for side in (-1,1):
        coords=[(side*.053,.092),(side*.094,.139),(side*.155,.146),(side*.215,.119),(side*.19,.074),(side*.131,.055),(side*.077,.063)]
        if side>0:coords.reverse()
        centre=(side*.133,.100)
        def inner(fr):return [(centre[0]+(x-centre[0])*fr,centre[1]+(z-centre[1])*fr) for x,z in coords]
        rings=[[(x,-.184,z) for x,z in coords],[(x,-.273,z) for x,z in inner(.93)],[(x,-.287,z) for x,z in inner(.66)],[(x,-.238,z) for x,z in inner(.5)]]
        f.loft('quarry',rings,cap=False,wrap=False)
        plate('shadow',inner(.62),-.251,-.236)
        f.loft('bronze',[ring(-.245,.037,.022,.097,side*.133),ring(-.276,.032,.020,.097,side*.133)],wrap=True)
        f.loft('shadow',[ring(-.273,.012,.018,.097,side*.133),ring(-.279,.012,.018,.097,side*.133)],wrap=True)
        # Integrated sloped brow, flared ear and lower cheek, polygonal carving.
        for coords,Y in [([(side*.035,.157),(side*.104,.193),(side*.183,.187),(side*.241,.234),(side*.246,.172),(side*.17,.14),(side*.076,.138)],-.262),
                         ([(side*.20,.082),(side*.25,.058),(side*.246,-.049),(side*.202,-.116),(side*.163,-.082),(side*.181,.02)],-.260)]:
            if side<0:coords.reverse()
            plate('quarry',coords,Y,-.175)
        strip('bronze',(side*.224,-.263,.051),(side*.22,-.263,-.049),.019)
    f.loft('quarry',[ring(-.180,.11,.106,.077),ring(-.278,.12,.075,.064,power=.75),ring(-.333,.082,.046,.066,power=.65)],wrap=True)
    for side in (-1,1):
        f.loft('shadow',[ring(-.317,.026,.015,.061,side*.049),ring(-.336,.022,.013,.061,side*.049)],wrap=True)
    # Wide sculpted jaw, flattened aperture and annular return rather than
    # a narrow tube. The test's 80x40mm interior rectangle stays open.
    outer=[ring(-.216,.192,.099,-.054,power=.7),ring(-.32,.187,.083,-.054,power=.67),ring(-.406,.163,.074,-.062,power=.62),ring(-.416,.154,.067,-.062,power=.62)]
    inner=[ring(-.416,.101,.044,-.062,power=.7),ring(-.395,.096,.041,-.062,power=.7),ring(-.233,.076,.039,-.061),ring(-.216,.076,.039,-.061)]
    f.loft('quarry',outer,cap=False,wrap=True)
    f.loft('bronze',[outer[-1],inner[0]],cap=False,wrap=True)
    f.loft('shadow',inner,cap=False,wrap=True)
    f.loft('patina',[inner[-1],outer[0]],cap=False,wrap=True)
    # Two wedge teeth per side stay outside the central protected aperture.
    for side in (-1,1):
        for x in (.072,.096):
            coords=[(side*(x-.010),-.019),(side*(x+.01),-.019),(side*x,-.045)]
            if side<0:coords.reverse()
            plate('bronze',coords,-.417,-.392)
    f.socket('water-out',0,-.418,-.062)


def cistern_carved(f):
    cistern(f,carved=True)

def cistern(f, *, carved=False, overflow=False):
    b=f.box
    # Octagonal catch basin. Continuous lining backs the mitred coping.
    f.loft('splash', [[(2.243*cos(i*pi/4+pi/8),2.243*sin(i*pi/4+pi/8),h) for i in range(8)] for h in (-.108,.177)])
    # Two crossing rectangles cover the octagonal floor up to its rim.
    f.hit(0,0,.036,2.93,2.93,.282)
    for angle in (0,pi/4):
        with f.at(a=angle):
            f.hit(0,0,.036,4.102,1.71,.282)
            f.hit(0,0,.036,1.71,4.102,.282)
    f.socket('water-level',0,0,.431)
    for i in range(8):
        with f.at(a=pi*i/4):
            for mat,r,R,z,Z in [('splash',1.78,2.083,.15,.434),('patina',1.726,2.123,.422,.532)]:
                if overflow and i==4:
                    from market_overflow import notched_band
                    notched_band(f,mat,r,R,z,Z)
                else:
                    f.loft(mat,[[(s*u*tan(pi/8),-u,h) for s,u in
                                 ((-1,R),(1,R),(1,r),(-1,r))] for h in (z,Z)],wrap=False)
            if overflow and i==4:
                from market_overflow import rear_chute
                rear_chute(f)
            else:
                f.hit(0,-1.95,.253,1.716,.35,.53)
            b('basalt',0,-2.091,.244,.411,.119,.544,.019)
            lozenge(f,0,-2.16,.286,.141)
            # Preserve the projecting belt at mid for the opt-in carved
            # variant. Fabric.box uses the same footprint without bevels
            # in its mid cut; the original fixture stays byte-for-byte unchanged.
            if not f.lod or carved:
                for s in (-1,1):
                    for j in range(3):
                        if overflow and i==4 and s==1 and j==1: continue
                        b('patina',s*(.332+.202*j),-2.085,.308,.172,.048,.121,.008)
    with f.at(a=pi/4):
        b('splash',0,0,.521,1.853,1.853,.851,.027,True)
        b('oldstone',0,0,1.218,1.684,1.684,1.245,.018,True)
        b('basalt',0,0,1.524,1.973,1.973,.144,.02)
        b('patina',0,0,1.603,2.028,2.028,.082,.013)
        b('basalt',0,0,1.889,1.433,1.433,.512,.018,True)
        b('patina',0,0,2.178,1.631,1.631,.122,.014)
        f.turn('basalt',0,0,[(2.21,.52),(2.32,.46),(2.34,.278),(2.5,.399),(2.536,.414)],8)
        for i in range(4):
            with f.at(a=pi*i/2):
                for s in (-1,1):
                    b('patina',s*.755,-.781,1.149,.205,.315,.649,.012)
                    b('patina',s*.836,-.837,.651,.294,.294,.471,.02)
                b('quarry',0,-.718,1.896,1.279,.052,.361,.012)
                for j in range(-2,3):
                    lozenge(f,j*.235,-.752,1.895,.103)
                if i in (0,3):
                    with f.at(0,-.843,1.085):
                        (carved_mouth if carved else mouth)(f)
                else:
                    with f.at(0,-.645,0):
                        hook(f,0,1.11,1)
                lozenge(f,0,-.938,.62,.134)


def seat(f):
    """Three facets in a shallow arc. The midpoint faces local -Y."""
    for i in (-1,0,1):
        with f.at(.609*i,.061*abs(i),0,.2*i):
            f.box('basalt',0,0,.185,.601,.391,.418,.016)
            f.box('patina',0,0,.427,.604,.499,.106,.014)
            f.hit(0,0,.24,.613,.474,.48)
            for s in (-1,1):
                f.box('bronze',0,s*.199,.233,.546,.022,.127,.007)
                for k in (-1,0,1):
                    f.box('patina',k*.174,s*.219,.233,.136,.043,.089,.006)
    f.socket('seat',0,0,.48)
    f.socket('seat-access',0,-.87,0)


def planter(f):
    """A planted stone pot. Stem nodes seat each leaf and each blossom."""
    from fibre_stock import blade
    f.turn('patina',0,0,[(-.04,.326),(.11,.344),(.14,.287),(.63,.467),
                        (.68,.435),(.763,.482),(.817,.476),(.817,.398),(.73,.385)],14)
    f.turn('earth',0,0,[(.709,.393),(.754,.409)],14)
    f.hit(0,0,.383,.705,.705,.83)
    for i in range(6 if f.lod else 15):
        a=i*2.4
        with f.at(a=a):
            r=.169+.233*(i%4)/3
            z=1.11+.45*cos(i*.91)**2
            root=(.11,-.077,.739)
            node=(r,-.167,z)
            f.beam('moss',root,node,.029,rounds=5)
            with f.at(*node):
                for side in (-1,1):
                    blade(f,'leaf' if i%3 else 'moss',side,.14+.038*sin(i),a,broad=True)
                if i%3:
                    for k in range(4):
                        with f.at(a=k*pi/2):
                            f.beam('madder',(0,0,0),(.061,0,.071+.024*cos(i+k)),.075,rounds=5)
                    f.beam('amber',(0,0,.028),(0,0,.089),.034,rounds=5)
