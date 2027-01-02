"""Identity marks for presses, worn thresholds and interchangeable painted faces."""
import random


import engines
import pictures
from lite.mesh import Mesh
from stones import block, rot, weather


def palm(left=True,missing=None,hole=False,wet=True,w=.56,h=.72):
    """One palm facing the viewer. Thumb is digit zero, index through little are 1..4."""
    if missing not in (None,0,1,2,3,4):
        raise ValueError('number the fingers from thumb 0 to little 4')
    mark = [('rust',0,((23,52),(27,28),(34,18),(35,6),(65,6),
                       (67,24),(77,39),(75,55),(50,61)))]
    # The thumb lies on the right of a left palm facing us.
    for i,(x,y,u,v,r) in enumerate(((68,34,91,58,12),(69,50,76,87,10),
                                      (56,55,58,94,11),(43,52,40,89,10),(29,46,19,75,9))):
        if i==missing: continue
        mark.append(('rust',r,((x,y),((x+u)*.5,(y+v)*.5),(u,v))))
        mark.append(('bone',2.7,((u-2,v-2),(u+2,v-2))))
    for line in (((31,42),(51,37),(59,27)),((31,53),(49,51),(66,44)),((40,14),(60,14))):
        mark.append(('ochre',2,line))
    m = pictures.tablet(mark if wet else [],w=w,h=h,mirror=not left)
    if hole and wet:
        m.add(engines.port(.038),(0,-.042,.43*h))
    return m


def threshold(w=1.66,d=.52,scored=True,seed=8):
    """Front edge at y=0, top at z=0. Set between the jambs."""
    m = Mesh()
    rng = random.Random(seed)
    block(m,(0,d/2,-.24),(w,d,.24),ch=.026,rough=.038,R=rng)
    if scored:
        for j in range(8):
            x = (j-3.5)*w/9
            for k in range(rng.randint(2,4)):
                width = rng.uniform(.008,.017)
                block(m,(x+k*.019,d*.54,-.004),(width,d*rng.uniform(.28,.77),.006),
                      rot(rng.uniform(-.21,.21)),.001,tone=rng.uniform(.22,.42))
    m.solid((0,d/2,-.12),(w,d,.24))
    return weather(m,damp=.22,green=.23)


def figure(pose='standing',w=1.4,h=2.1):
    """Single bay. Stand empty bays at the same pitch as the occupied ones."""
    paths = pictures.drawing('bearer')
    if pose=='fallen':
        paths = [(p,d,[(z,71-.58*x) for x,z in xy]) for p,d,xy in paths]
    elif pose=='carrying':
        paths.extend([('jade',7,((74,72),(79,64),(84,72))),('bone',4,((73,76),(86,76)))])
    elif pose=='gap': paths=[]
    elif pose!='standing': raise ValueError(pose)
    return pictures.tablet(paths,w=w,h=h)
