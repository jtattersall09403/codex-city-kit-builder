"""Bed courses, votive lights and the relief of the crossing."""
import math
import numpy as np
from vs_stock import Mesh, Face, ASH, METAL, TRIM, block, curve, tube, egg, rand
import vs_tower as T


def drum(r=7., base=1.2, h=6.):
    m, R = Mesh(), rand("split bed")
    for i in range(6):
        a = i*.93*math.pi/12
        z = base+(h-base)*math.sin(a)
        radius = r*math.cos(a)
        for x,b in ((radius,z),(radius+.045,z-.206)):
            n = round(x*4)
            for t in np.linspace(.095+.025*i,math.tau-.095-.025*i,n):
                block(m,(x*math.cos(t),x*math.sin(t),b-.14),
                      (x*(math.tau-.21-.05*i)/(n-1)-.018,.44,.175),R,
                      yaw=t+math.pi/2,solid=False)
    return m


def light_house():
    m = Mesh()
    f = Face((-1,0,0),(1,0,0),(-1,0,2),(1,0,2))
    o = egg(1,.14,.94,1.62)
    T.surround(m,f,o,.21,.16,"web",False)
    m.poly(METAL,f.at(o[:,0],o[:,1],-.64),o*.1,.14)
    for a,b in zip(o,np.roll(o,-1,0)):
        for d,c in ((1,.46),(1.39,.85)):
            p,q=(v*[d,d]+[1-d,.94*(1-d)] for v in (a,b))
            u=[f.at(*p),f.at(*p,-1.05),f.at(*q,-1.05),f.at(*q)]
            m.quad(TRIM,*(u if d==1 else u[::-1]),None,c)
    block(m,(0,-.04,-.07),(1.45,.89,.22),rand("sill"),solid=False)
    return m


def spill(h):
    m,R=Mesh(),rand("ash chute")
    for j in range(11):
        v=np.linspace(0,1,26)
        p=np.stack([.28-.15*v+.045*np.cos(v*23+j)+R.uniform(-.09,.09),
                    (j-5)*(.045+.019*np.sin(v*8))+.032*np.sin(v*17),v*h],1)
        tube(m,ASH,p,R.uniform(.042,.086),6,R.uniform(.82,1.28))
    return m


def crossing(w=2.1):
    """Repoussé insert. Origin at the middle of the bottom of the plate."""
    m=Mesh()
    def line(coords,r=.013,c=1.36,y=-.065):
        tube(m,METAL,np.array([(x,y,z) for x,z in coords])*w,r*w,7,c,True)
    t=np.linspace(-1,1,21)
    for i in range(3):
        line(zip(t*(.27+.044*i),.092+i*.021+(.034+.016*i)*t**4),.012,1.51)
    for s in (-1,1):
        x=s*.358
        line([(x,.206),(s*.39,.244),(s*.37,.254),(s*.362,.232)])
    for i in range(2):
        line(zip(.465*t,.033+.02*i+.012*np.sin(17*t+2*i)),.008,1.55,-.046)
    for j in (-1,0,1):
        a=j*.175
        h=.36-.063*abs(j)
        line([(a,.133),(a,h)],.008)
        line([(a-.109,.143),(a,h-.02),(a+.098,.14)],.004)
        for i in range(5):
            z=.162+i*(h-.189)/5
            b=.079-.006*i
            p=np.stack([a+t*b,-.066-.027*(1-t*t),z+.008*t*t],1)*w
            q=p+[0,0,(h-.189)*w/5]
            m.grid(METAL,np.stack([p,q]),np.stack(np.broadcast_arrays(.4+t[None]*.09,np.array([.72,.74])[:,None]),-1),
                   (1.,1.26,1.12),True)
    return m


def tide_ring(r=1.81,n=32):
    """An inlaid stone circle. Two raised bronze lips contain the carved band."""
    from vs_stock import row
    m,R=Mesh(),rand("crossing stones")
    for j in range(n):
        a=np.linspace(j+.018,j+.982,5)*math.tau/n
        for d,k in ((-.15,"rib"),(-.076,"scallop"),(.11,"names")):
            v=d+(.074 if d<-.1 else .186 if d<0 else .078)
            h=R.uniform(.011,.018)
            arc=np.stack((np.cos(a),np.sin(a),0*a),1)
            p=np.stack([arc*(r+q)+[0,0,z] for q,z in
                        ((d,-.006),(d+.006,h),(v-.006,h),(v,-.006))])
            uv=np.stack(np.broadcast_arrays(((a*r)/2)[None],
                        np.array([row(k,t) for t in (.02,.04,.96,.98)])[:,None]),-1)
            m.grid(TRIM,p,uv,R.uniform(.74,1.14),False,flip=True)
    a=np.linspace(0,math.tau,129)
    for d in (-.076,.11):
        tube(m,METAL,np.stack([(r+d)*np.cos(a),(r+d)*np.sin(a),0*a+.015],1),.012,6,1.2)
    return m


def plinth(w=1.08):
    """The two cast panels on a single stone between the feet of a table."""
    m=Mesh()
    block(m,(0,0,.022),(w*1.28,.94,.54),rand("twin ships"),top=1.,solid=True)
    for sign in (-1,1):
        m.add(crossing(w),(0,.414*sign,.09),math.pi if sign==1 else 0.)
    return m
