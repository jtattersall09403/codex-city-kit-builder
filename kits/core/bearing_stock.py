"""Bearing stone for local +Z masonry. All spans are full widths in metres.
Place with Fabric.at under a supported article, inside its existing footprint.
The host owns collision. A core is recessed from the face of each course.
"""
from math import isfinite, ceil

def _validate(*args):
    if not all(isfinite(t) for t in args):raise ValueError('non-finite bearing')

def _ring(width,depth,chamfer,n=1):
    a=width*.5
    b=depth*.5
    c=chamfer
    if not 0<c<min(a,b):raise ValueError('unusable return')
    corners=((-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c))
    row=[]
    for j,((x,y),(u,v)) in enumerate(zip(corners,corners[1:]+corners[:1])):
        count=1 if j%2 else n
        row.extend((x+(u-x)*i/count,y+(v-y)*i/count) for i in range(count))
    return row

def _solid(f,stone,rows,centre):
    # A return sampled to suit a curved seat need not lie in one plane.
    # Give both caps a fan, including every vertex along the long sides.
    f.loft(stone,rows,cap=False)
    for row,p,sign in [(rows[0],(0.,0.,rows[0][0][2]),-1),(rows[-1],centre,1)]:
        for j in range(len(row)):
            tri=[p,row[j-1],row[j]][::sign]
            f.face(stone,tri,uv=[v[:2] for v in tri])

def core(f,width,depth,base,top,*,batter=0.,knee=None,inset=.031,stone='basalt'):
    """Packed masonry between horizontal beds. Match the outer stones'
    taper up to the knee and remain plumb above. Overlap both end beds.
    """
    _validate(width,depth,base,top,batter,inset)
    if not .008<=inset<.33*min(width,depth) or top-base<.05 or batter<0:
        raise ValueError('invalid bearing core')
    tiers=[(base,batter)]
    if batter:
        if knee is None or not base+.04<knee<=top or batter>.27*(knee-base):
            raise ValueError('unsupported change of section')
        if knee<top:tiers.append((knee,0.))
    tiers.append((top,0.))
    if f.lod:
        f.loft(stone,[[(u*(width*.5+b-inset),v*(depth*.5+b-inset),z)
                       for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                      for z,b in tiers],wrap=False)
        return
    c=min(.027,.08*min(width,depth))
    rows=[[(x,y,z) for x,y in _ring(width+2*(b-inset),depth+2*(b-inset),c)] for z,b in tiers]
    _solid(f,stone,rows,(0.,0.,top))

def pad(f,width,depth,base,top,*,stone='basalt'):
    """Flat levelling block. Sink it through paving into backing, or key
    it inside an abacus and a flat spring bed. Use no coincident faces.
    """
    _validate(width,depth,base,top)
    if top-base<.022 or min(width,depth)<.08:raise ValueError('insufficient pad section')
    c=min(.027,.08*min(width,depth))
    if f.lod:
        f.loft(stone,[[(u*width*.5,v*depth*.5,z)
                       for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
                      for z in (base,top)],wrap=False)
        return
    e=min(.008,(top-base)*.17)
    rows=[[(x,y,z) for x,y in _ring(width-2*q,depth-2*q,c)] for z,q in
          [(base,e),(base+e,0.),(top-e,0.),(top,e)]]
    _solid(f,stone,rows,(0.,0.,top))

def springer(f,width,depth,base,soffit,*,offset=(0.,0.),splay=.051,lap=.032,stone='patina'):
    """A skewback cut to a receiving soffit. soffit(x,y) returns the local
    intrados elevation. Leave at least lap plus relief within the vault.
    Offset shifts the upper bearing toward a neighbouring rib. Each crown
    edge follows the receiving geometry, with no single flat top plate.
    """
    dx,dy=offset
    _validate(width,depth,base,dx,dy,splay,lap)
    if not .15<=min(width,depth) or not 0<=splay<=.22*min(width,depth) or not .01<=lap<=.09:
        raise ValueError('invalid springer')
    n=max(2,ceil((max(width,depth)+2*splay)/(.23 if f.lod else .14)))
    def ring(q):return _ring(width+2*q,depth+2*q,.037,n)
    def height(x,y):
        h=soffit(x,y)
        _validate(h)
        if h<base+.14:raise ValueError('insufficient height under vault')
        return h+lap
    crown=[(x+dx,y+dy,height(x+dx,y+dy)) for x,y in ring(splay)]
    if max(abs(dx),abs(dy))>.46*min(depth,width):
        raise ValueError('eccentric bearing')
    # A square bed shoulders the splayed springing stone. The lower
    # quirk is cut back behind the lip and a narrower neck gathers the
    # thrust. Preserve the first and last levels in the far profile.
    h=min(.231,.6*(min(z for _,_,z in crown)-base))
    e=min(.036,.16*min(width,depth),h*.24)
    shape=[(0.,.61),(.09,.93),(.51,1.),(.72,.13),(.8,.46),(.91,.51),(1.,0.)]
    if f.lod:shape=shape[::3]
    rows=[[(x,y,base+q*h) for x,y in ring(t*e)] for q,t in shape]
    rows.append(crown)
    _solid(f,stone,rows,(dx,dy,height(dx,dy)))
