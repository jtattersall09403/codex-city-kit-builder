"""Dressing for Thorn's 24 × 16 saltrice beds, in thorn_water.paddy coordinates.

Seat stock on the existing raised bund, irrespective of the site's ground
offset. Keep the harvest cut on x=1.02 and both ends of the feeder accessible.
"""
from math import cos, pi, sin, tau
import numpy as np
from estuary import binding


def _fence(f):
    """Two hurdles on three split posts, 4.2 m per run."""
    for i,x in enumerate((-1.97,0.,1.97)):
        h=(1.18,1.257,1.133)[i]
        f.beam('drift',(x,0,-.064),(x,.021,h),.128,rounds=9)
        for z in (.42,.89):
            binding(f,x,.009,z,.080,2)
    for s in (-1,1):
        x=s*2.087
        for z in (.48,.96):
            f.beam('oak',(0,-.062,z),(x,-.062,z-.052*s),.084,rounds=8)
        f.beam('drift',(s*.028,.075,.44),(s*1.96,.075,.956-.052*s),.062,rounds=7)
        for j in range(1,6):
            u=j*.33*s
            f.beam('rush',(u-.021,0,.263),(u+.032,0,1.004+.057*cos(j*4)),.039,rounds=6)
    f.hit(0,0,.667,4.17,.178,.995)


def _sheaf(f,r,h):
    # Gold, flared straw under a high binding. Bent seed heads droop away
    # from the neck, in loose bunches with staggered ends.
    n=10 if f.lod else 19
    levels=[(0,.91),(.181,.96),(.694,.33),(.79,.32),(.929,.458),(1.,.065)]
    rings=[]
    for z,w in levels:
        ring=[]
        for j in range(n):
            a=tau*j/n
            d=r*w*(1+.055*sin(5*a+.3))
            ring.append((d*cos(a),d*sin(a),z*h))
        rings.append(ring)
    f.loft('straw',rings)
    binding(f,0,0,.697*h,.345*r,3 if h>1.5 else 2)
    for j in range(9 if f.lod else 23):
        a=tau*j/(9 if f.lod else 23)
        with f.at(a=a):
            w=.082*r
            top=h*(.927+.031*sin(a*7))
            f.sheet('rush',[(.93*r,-w,.013),(.98*r,w,.013),
                            (.33*r,w,.69*h),(.33*r,-w,.69*h)])
            f.sheet('straw',[(.32*r,-w,.756*h),(.32*r,w,.756*h),
                             (.55*r,w,top),(.55*r,-w,top)])
            f.sheet('straw',[(.55*r,-w,top),(.55*r,w,top),
                             (.768*r,w,top-.066*h),(.768*r,-w,top-.066*h)])


def _stook(f):
    """A trio of shocks standing on a slatted dry rack above the bank."""
    for x in (-.674,.674):
        f.box('drift',x,0,.156,.157,1.017,.273,.009)
    for i in range(6):
        f.box('cedar',0,(i-2.5)*.167,.332,1.936,.159,.091,.008)
    for x,h in ((-.619,1.21),(0,1.41),(.619,1.134)):
        with f.at(x,0,.377):_sheaf(f,.302,h)
    f.hit(0,0,.318,1.936,1.,.13)
    f.hit(0,0,.987,1.82,.532,1.22)


def _rick(f):
    """Long tied grain stack on a pallet narrow enough for the bund crown."""
    for s in (-1,1):
        f.box('drift',s*.522,0,.146,.169,1.026,.242,.014)
    for j in range(9):
        f.box('oak',(j-4)*.163,0,.302,.154,1.041,.084,.006)
    with f.at(z=.344):
        _sheaf(f,.509,2.11)
    for i in range(8):
        with f.at(a=tau*i/8):
            f.beam('rush',(.495,0,.396),(.126,0,1.931),.072,rounds=7)
    f.hit(0,0,.26,1.479,1.026,.17)
    f.hit(0,0,1.004,.822,.822,1.32)
    f.hit(0,0,1.894,.367,.367,.46)


def _lift(f):
    """Static undershot scoop wheel between the two feeder banks.

    The 0.66 m blades turn in the 0.81 m wet channel. The hollow spill
    trough runs back over the inner bank towards the westernmost crop row.
    """
    h=1.286
    for s in (-1,1):
        x=.733*s
        f.box('drift',x,0,.726,.182,.237,1.581,.015)
        f.box('oak',x,0,h,.271,.392,.312,.018)
        for side in (-1,1):
            f.beam('oak',(x,.742*side,.082),(x,0,1.217),.137,.135,.011)
        f.hit(x,0,.712,.215,.413,1.589)
        binding(f,x,0,.978,.151,3)
    f.beam('oak',(-.96,0,h),(.96,0,h),.176,rounds=13)
    f.beam('drift',(-.403,0,h),(.403,0,h),.383,rounds=13)
    for x in (-.923,.923):
        f.beam('iron',(x-.067,0,h),(x+.067,0,h),.233,rounds=10)
    n=16
    for i in range(n):
        t=i*tau/n
        # X is the axle. Local Z points away from it, local Y follows the rim.
        axes=np.array([[1.,0.,0.],[0.,cos(t),-sin(t)],[0.,sin(t),cos(t)]])
        with f.at(z=h,axes=axes):
            for s in (-1,1):
                x=.231*s
                if not i%2:f.box('oak',x,0,.639,.083,.094,1.057,.009)
                f.box('drift',x,0,1.131,.111,.454,.151,.011)
                if not f.lod:f.beam('iron',(x-.067,0,1.13),(x+.067,0,1.13),.048,rounds=7)
            f.box('cedar',0,.141,1.216,.662,.057,.181,.005)
            f.box('oak',0,.041,1.267,.662,.203,.051,.006)
    # Collision tracks the polygon rim instead of blocking its square corners.
    for j in range(4):
        t=j*pi/4
        axes=np.array([[1.,0.,0.],[0.,cos(t),-sin(t)],[0.,sin(t),cos(t)]])
        with f.at(z=h,axes=axes):
            f.hit(0,0,0,.656,2.442,.976)
    for j in (0,1):
        f.box('drift',.748+j*.56,.537,.945,.113,.113,1.892,.008)
    f.box('cedar',1.092,.537,1.914,1.383,.368,.082,.007)
    for s in (-1,1):
        f.box('oak',1.092,.537+.172*s,2.006,1.383,.056,.132,.006)
    f.hit(1.092,.537,1.976,1.383,.395,.194)
    f.socket('axle',0,0,h)


def dress(lib,put,i):
    """Fit both long crowns. Break the returns at field paths and the sluice."""
    if not 0<=i<6:raise ValueError('unplanned paddy')
    lib.update(ThornHurdle=_fence,ThornStook=_stook,ThornRick=_rick,ThornLift=_lift)
    for side in (-1,1):
        y=7.44*side
        phase=(i+side)%3
        bays=[-6.97,-2.42,4.15,8.62]
        skip=(i+(2 if side>0 else 0))%4
        for j,x in enumerate(bays):
            x+=.112*(phase-1)
            if j==skip:
                put('ThornRick' if side==(-1)**i else 'ThornStook',x,y,0,pi*(side>0))
            elif (j+phase)%4 or i==1:
                put('ThornHurdle',x,y,0,pi*(side<0))
    for s in (-1,1):
        put('ThornHurdle',11.41,4.39*s,0,s*pi/2)
    if i%2:put('ThornHurdle',-11.41,4.23,0,pi/2)
    if i==1:put('ThornLift',-10.42,-3.27)
