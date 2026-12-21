"""Piered apron and three-way carver stair. Host XY, with river to +X."""
from math import ceil, floor, isfinite

LEVEL = 1.5
# The central recess seats the complete six-rise landing. The eastern
# return at +19.32 meets the raised-road tie north of the crane sweep.
PADS = ((43.,-9.,50.,-6.8),(43.,-6.8,45.25,-3.2),(43.,-3.2,50.,3.),
        (40.,3.,50.,20.),(50.,18.67,53.65,19.97))
STEP = .34
HALF = .91


def stations():
    """Two bearing rows per bay, under dressed beams across the deck."""
    for x0,y0,x1,y1 in PADS:
        count=ceil((y1-y0)/3.0)
        span=(y1-y0)/count
        n=max(1,ceil((x1-x0-.80)/3.))
        xs=tuple(x0+.40+(x1-x0-.80)*i/n for i in range(n+1))
        for j in range(count):
            yield xs,y0+(j+.5)*span,span,x0,x1


def seat_depth(bed):
    if not isfinite(bed) or not -4.0<bed<.55:
        raise ValueError('An open pier requires a surveyed bed below its cap')
    return floor((bed-.55)*100)/100


def apron(f,sole):
    """sole(x,y) supplies the bottom of each pier, including embed."""
    for x0,y0,x1,y1 in PADS:
        # Continuous setting bed behind the worked joints of adjacent flags.
        f.box('basalt',(x0+x1)/2,(y0+y1)/2,1.363,x1-x0,y1-y0,.219)
    for xs,y,d,a,b in stations():
        for x in xs:
            base=sole(x,y)
            if not isfinite(base) or not -4.55<base<=0.:
                raise ValueError('Invalid pier seat')
            f.box('basalt',x,y,(base+.73)/2,.54,.54,.73-base,.023,True)
            f.box('patina',x,y,.775,.716,.71,.174,.012,True)
            f.socket('sole',x,y,base)
        centre=(a+b)/2
        f.box('basalt',centre,y,1.0,b-a-.045,.625,.346,.018)
        f.box('basalt',centre,y,1.208,b-a-.013,d,.128,.006)
        count=ceil((b-a)/1.6)
        dx=(b-a)/count
        for i in range(count):
            f.box('patina' if i==count-1 else 'freestone',a+(i+.5)*dx,y,1.377,
                  dx-.002,d-.002,.246,.009)
        f.hit(centre,y,1.328,b-a,d,.344)
        f.hit(centre,y,.991,b-a-.045,.625,.338)
    # Join across the worked coping's back arris under the worn edge.
    f.box('basalt',45.25,-5,1.42,.087,3.58,.105,.004)
    f.hit(45.25,-5,1.450,.087,3.58,.100)
    f.socket('walk',45.25,-5,LEVEL)


def carver(f,door_y,top_end):
    """Join the western door pad to the quay and both bypass flights."""
    if not 9.<door_y<10. or not 41.6<top_end<41.8:
        raise ValueError('Unexpected carver threshold')
    def tread(x,y,w,d,j):
        height=1-j/6
        f.box('patina',x,y,LEVEL+height/2-.004,w+.006,d+.006,height+.008,.009)
        f.hit(x,y,LEVEL+height/2,w,d,height)
    width=top_end-40
    centre=40+width/2
    tread(centre,door_y,width,2*HALF,0)
    for j in range(1,6):
        tread(top_end+(j-.5)*STEP,door_y,STEP,2*HALF,j)
        for s in (-1,1):
            tread(centre,door_y+s*(HALF+(j-.5)*STEP),width,STEP,j)
    f.socket('carver',40,door_y,LEVEL+1)


def close_beds(f,water=0.):
    """Key the open joints down the stair core at the landing's own datum."""
    import landing
    rise=landing.rises(water)
    base=water+.468-.17
    for j in range(6):
        top=landing.WALK-(j+1)*rise-.009
        f.box('basalt',0,j*landing.GOING,(top+base)/2,
              landing.WIDTH-.05,.065,top-base,.004)
