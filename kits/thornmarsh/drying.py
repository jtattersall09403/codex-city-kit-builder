"""D2 drying dock stock. All dimensions relative to the rear wall, local -Y out.

A cart can meet the open middle. Five equal risers on the left form a
separate carrying route. The blind louvres cover the existing gable backing.
"""
import numpy as np
from fittings import hoop
from thatching import post_binding


def platform(f):
    b=f.box
    # The ledger bolts to the stonework. Three stand-off shoes bear the
    # wall ends of tied knees. The outer edge is left free of ground posts.
    b('oak',0,-.141,.523,4.84,.442,.183,.015)
    b('oak',0,-1.812,.548,4.84,.187,.163,.014)
    for x in (-2.156,0.,2.156):
        b('splash',x,-.168,.164,.431,.447,.328,.016,True)
        b('oak',x,-.957,.661,.21,2.036,.149,.011)
        f.beam('oak',(x,-.277,.186),(x,-1.854,.558),.172,.194,.016)
        for y in (-.365,-1.721):
            b('iron',x,y,.642,.234,.093,.191,.006)
        if not f.lod:
            for k in (-1,0,1):
                f.beam('cord',(x-.132,-1.666+.039*k,.535),(x+.132,-1.666+.039*k,.535),.029,rounds=6)
    for i in range(11):
        b('cedar',0,-.124-.172*i,.769,4.86,.168,.088,.007)
    f.hit(0,-.984,.678,4.86,1.907,.27)
    # The top tread doubles as the landing. Run is entirely along the wall.
    for i in range(5):
        h=.813*(i+1)/5
        x=-4.14+i*.38
        b('oak',x,-1.05,h-.097,.372,1.348,.171,.012)
        b('drift',x,-1.05,h-.031,.384,1.415,.062,.007)
        f.hit(x,-1.05,h/2,.38,1.415,h)
    for y in (-1.661,-.439):
        f.beam('oak',(-4.25,y,.012),(-2.407,y,.688),.117,.156,.008)
    # Rail leaves the loading nose and the stair landing open.
    for a,bx in ((-2.312,-1.048),(1.048,2.312)):
        for x in (a,bx):
            f.beam('drift',(x,-1.842,.662),(x,-1.842,1.782),.157,rounds=9)
            f.hit(x,-1.842,1.28,.165,.165,.964)
            post_binding(f,x,-1.842,1.562,.081,3)
        for z in (1.113,1.702):
            f.beam('drift',(a-.095,-1.835,z),(bx+.095,-1.835,z),.114,rounds=8)
        f.hit((a+bx)/2,-1.835,1.371,bx-a,.117,.758)
    f.socket('landing',-1.979,-1.103,.813)
    f.socket('cart',0.,-1.516,.813)


def hood(f):
    """Fixed load shelter on wall brackets. Keep the central carrying run clear."""
    b=f.box
    for s in (-1,1):
        x=1.394*s
        # The eaves run level along Y. Seat the top of the wall post
        # and the rail inside the 167 mm roof plate, clear of its top.
        b('oak',x,-.148,2.621,.163,.417,1.198,.013)
        # Keep the complete brace over a 128/70 m actor on the .813 m deck.
        f.beam('oak',(x,-.115,2.792),(x,-1.882,3.018),.153,.16,.013,hit=True)
        f.beam('oak',(x,.081,3.14),(x,-2.089,3.14),.17,.191,.015)
        for z in (2.739,3.061):
            b('iron',x,-.263,z,.204,.236,.102,.009)
        f.beam('oak',(x,-2.059,3.067),(x*.715,-2.059,3.407),.137,.131,.009)
        p=[(0,3.862),(1.69*s,3.012),(1.69*s,3.179),(0,4.029)]
        f.slab('smoked',p[::s],-.991,2.195)
        f.hit_beam((0,-.991,3.944),(s*1.69,-.991,3.093),.163,2.195)
        f.beam('oak',(1.766*s,-2.104,3.01),(-s*.247,-2.104,4.049),.163,.171,.009)
        if not f.lod:
            for i in range(7):
                u=(i+.5)/7
                f.beam('smoked',(1.69*u*s,-2.128,4.019-.85*u),
                       (1.69*u*s,.026,4.019-.85*u),.091,rounds=6)
    b('oak',0,-2.042,3.089,3.428,.142,.171,.013)
    b('oak',0,-1.023,3.565,.181,2.406,.185,.012)
    b('oak',0,-2.042,3.517,.131,.16,.799,.012)
    b('iron',0,-2.148,3.518,.209,.143,.229,.009)
    hoop(f,0,-2.144,3.311,.13,.039)
    f.socket('hook',0.,-2.144,3.181)


def grille(f):
    """Weather louvres with a dark backing. The original sealed shell remains behind."""
    b=f.box
    b('shadow',0,-.073,.812,2.262,.085,1.128)
    for s in (-1,1):
        b('oak',s*1.145,-.114,.819,.127,.308,1.265,.013)
        f.beam('oak',(1.31*s,-.224,.984),(.737*s,-.224,.297),.112,.11,.009)
    for z in (.264,1.38):
        b('oak',0,-.138,z,2.643,.358,.154,.012)
    for i in range(8):
        # Projecting drip blades expose the dark back between successive slots.
        z=.348+i*.126
        with f.at(0,-.181,z,axes=np.array([[1,0,0],[0,.8,-.6],[0,.6,.8]])):
            b('cedar',0,0,0,2.174,.175,.036,.005)
    for x in (-.512,.512):
        b('iron',x,-.254,.797,.061,.061,1.079,.006)
    f.hit(0,-.143,.815,2.421,.318,1.258)
