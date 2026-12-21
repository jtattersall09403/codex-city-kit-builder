"""Six fixed fitting trials. +Y wall at zero. Z is the board or bar centre.
Keep all hooks empty. Host provides wall collision, reserve projections when fitting.
"""
from functools import partial
from math import sin, cos, pi, tau
import numpy as np

WIDTH={'DockCupRail':1.18,'CanalWrapRail':.78,'KeepBeltRail':1.42,
       'HideDryingBar':1.7,'UlvarysSkid':1.82,'GrainRubBoard':1.92}

def fixture(f,key):
    a=WIDTH[key]/2
    def box(m,x,y,z,w,d,h,b=.004):
        f.box(m,x,y,z,w,d,h,b,False,as_course=False)
    def pin(x,y,z):
        f.beam('bronze',(x,.017,z),(x,y,z),.026,rounds=7)
        f.socket('wall-pin',x,0,z)
    def tie(x,y,z,r):
        # Outward-facing rings advance in +X.
        n=7 if f.lod else 12
        for dx in ([0.] if f.lod else [-.019,0,.019]):
            f.loft('cord',[[(x+dx+l,min(y+rad*cos(tau*j/n),-.004) if key=='DockCupRail' else y+rad*cos(tau*j/n),z+rad*sin(tau*j/n)) for j in range(n)]
                 for l,rad in [(-.01,r),(.01,r)]],wrap=True)
    def board(m,y,z,w,h,d,lift):
        rings=[]
        for u in [-1,-.91,-.75,0,.75,.91,1]:
            rise=lift*max(0,(abs(u)-.75)*4)**2
            if m=='drift':rise+=.011*sin(7*u)
            rings.append([(u*w/2,y+v*d,z+rise+t*h) for v,t in
                [(-.5,-.38),(-.41,-.5),(.5,-.5),(.5,.5),(-.41,.5),(-.5,.38)]])
        f.loft(m,rings,wrap=True)
    if key in ('DockCupRail','CanalWrapRail'):
        cup=key=='DockCupRail'
        board('drift',-.037,0,2*a,.114,.078,.018)
        for s in [-1,1]:
            x=s*(a-.049)
            pin(x,-.094,.009)
            if cup:tie(s*(a-.112),-.037,0,.073)
        for x in np.linspace(-a+.20,a-.20,5 if cup else 2):
            p=(x,-.045,-.016)
            q=(x,-.179,.091) if cup else (x,-.227,.225)
            f.beam('drift',p,q,.039 if cup else .054,rounds=8)
            if cup:
                f.beam('oak',(x,-.166,.081),q,.056,rounds=8)
            else:
                for i in range(3):
                    v=np.subtract(q,p)
                    f.beam('cord',p+(.24+i*.06)*v,p+(.305+i*.06)*v,.071,rounds=8)
            f.socket('peg-tip',*q)
    elif key=='KeepBeltRail':
        box('oak',0,-.028,0,a*2,.062,.14,.008)
        for s in [-1,1]:
            x=s*(a-.048)
            box('bronze',x,-.065,0,.091,.022,.15)
            pin(x,-.087,0)
        for x in np.linspace(-.425,.425,4):
            box('bronze',x,-.068,-.014,.04,.026,.146)
            pin(x,-.09,.03)
            f.loft('bronze',[[(x+dx,-.124+r*cos(t),-.083-r*sin(t)) for dx,r in
                [(-.018,.04),(.018,.04),(.018,.058),(-.018,.058)][::-1]]
                for t in np.linspace(0,pi,6 if f.lod else 11)],wrap=False)
            f.socket('belt-hook',x,-.124,-.122)
    elif key=='HideDryingBar':
        for x in (-a+.16,a-.16):
            box('drift',x,-.031,0,.108,.07,.594)
            for z in (-.246,.238):pin(x,-.08,z)
            box('drift',x,-.169,.084,.077,.267,.072)
            f.beam('drift',(x,-.043,-.18),(x,-.24,.067),.052,bevel=.005)
            tie(x,-.278,.17,.064)
        f.beam('drift',(-a,-.278,.17),(a,-.278,.17),.114,rounds=12)
        f.socket('bar-centre',0,-.278,.17)
    elif key=='UlvarysSkid':
        for x in (0,-a+.19,a-.19):
            box('oak',x,-.033,0,.08,.072,1.08)
            for z in (-.365,0,.365):pin(x,-.137,z)
        for z in (-.365,0,.365):board('cedar',-.092,z,2*a,.192,.054,.065)
    else:
        box('oak',0,-.046,0,2*a,.1,.31,.009)
        for x in (-a+.1,0,a-.1):
            box('patina',x,-.065,-.217,.118,.123,.144,.009)
            for z in (-.085,.085):pin(x,-.108,z)
        box('bronze',-.225,-.099,.055,.136,.012,.093)
def makers():
    return {key:partial(fixture,key=key) for key in WIDTH}
