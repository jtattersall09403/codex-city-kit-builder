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


def cistern(f):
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
                f.loft(mat,[[(s*u*tan(pi/8),-u,h) for s,u in
                             ((-1,R),(1,R),(1,r),(-1,r))] for h in (z,Z)],wrap=False)
            f.hit(0,-1.95,.253,1.716,.35,.53)
            b('basalt',0,-2.091,.244,.411,.119,.544,.019)
            lozenge(f,0,-2.16,.286,.141)
            if not f.lod:
                for s in (-1,1):
                    for j in range(3):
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
                        mouth(f)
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
