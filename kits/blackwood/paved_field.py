"""Grade-level flagstone bands, split at mounting distances for local culling.
Start at the midpoint of the south edge. All measurements in metres.
Each band is [depth, single stone grain, nominal block length, course depth].
"""
from math import ceil, isfinite, pi
from functools import partial
from settled_flags import floor

STONES=('worn','wet','patina','basalt','ivory','freestone')
PREFIX='FlagBand_'

def mm(value,lower,upper):
    if type(value) not in (float,int) or not isfinite(value) or not lower<=value<=upper:
        raise ValueError('paving dimension out of range')
    v=round(value*1000)
    if abs(v*.001-value)>1e-8:raise ValueError('specify whole millimetres')
    return v

def key(stone,w,d,a,b,phase):
    if stone not in STONES or phase not in (0,1):raise ValueError('stone or bond variant')
    return PREFIX+stone+'_'+'_'.join(map(str,(w,d,a,b,phase)))

def fitted(name):
    if not name.startswith(PREFIX):raise ValueError('paving key')
    stone,*args=name[len(PREFIX):].split('_')
    w,d,a,b,phase=map(int,args)
    if key(stone,w,d,a,b,phase)!=name:raise ValueError('invalid paving key')
    for x,lo,hi in [(w,230,5000),(d,230,5000),(a,520,1400),(b,520,1400)]:
        if not lo<=x<=hi:raise ValueError('invalid paving cut')
    return partial(floor,width=w*.001,depth=d*.001,thickness=.238,
                   stone=stone,pitch=(a*.001,b*.001),seed='band'+str(phase),joined=True)

def divide(length):
    # Avoid a paper-thin end cut and keep equal cuts in the same stock.
    n=ceil(length/5000)
    size,rem=divmod(length,n)
    return [size+(i<rem) for i in range(n)]

def place(A,width,bands):
    w=mm(width,.23,240)
    if not bands or len(bands)>128:raise ValueError('specify paving bands')
    plan=[];j=0;y=0
    for depth,stone,pitch,course in bands:
        a=mm(pitch,.52,1.4);b=mm(course,.52,1.4)
        for d in divide(mm(depth,.23,80)):
            x=-w/2
            for i,span in enumerate(divide(w)):
                k=key(stone,span,d,a,b,(i+j//2)%2)
                plan.append((k,(x+span/2)*.001,(y+d/2)*.001,0,pi*((i//2+j)%2)))
                x+=span
            j+=1;y+=d
    for row in plan:A(*row)
