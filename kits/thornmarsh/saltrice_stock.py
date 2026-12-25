"""Saltrice physical stock: anchored curved blades, branched bowed panicles.

Dry non-interactive static plants, in exact native-crop-free patches only.
Reservation circles use local metres. Terrain, harvest refs, water and reset
policy remain site work. All stool geometry shares each root across cuts.
"""
from dataclasses import dataclass
from math import cos,sin,pi,tau
from random import Random
import numpy as np
import leafcards

# Includes the grain head and both leaf/card versions with room for relief.
CROWN=.40
@dataclass(frozen=True)
class Patch:
    nx:int=9
    ny:int=7
    pitch:float=.55
    reserves:tuple=()
    def __post_init__(self):
        if not (1<=self.nx<=12 and 1<=self.ny<=12 and .42<=self.pitch<=.7):
            raise ValueError('Measured mature crop patch outside stock range')
        for x,y,r in self.reserves:
            if not np.isfinite([x,y,r]).all() or r<=0:raise ValueError('Bad reservation')
    @property
    def bounds(self):
        return ((self.nx-1)*self.pitch/2+.09+CROWN,(self.ny-1)*self.pitch/2+.09+CROWN)

def stools(p=Patch(),key='ThornSaltrice'):
    r=Random(key)
    for i in range(p.nx):
        for j in range(p.ny):
            x=(i-(p.nx-1)/2)*p.pitch+r.uniform(-.084,.084)
            y=(j-(p.ny-1)/2)*p.pitch+r.uniform(-.079,.079)
            h=r.uniform(.59,.96);a=r.uniform(0,tau)
            if any(np.hypot(x-X,y-Y)<R+CROWN for X,Y,R in p.reserves):continue
            yield i,j,x,y,h,a

def strip(f,mat,points,widths,guide=(0.,1.,0.),tips=None):
    """Thin real ribbon with two explicit sides and a shared bent midline."""
    P=np.asarray(points,float);guide=np.asarray(guide,float);row=[]
    for i,(p,w) in enumerate(zip(P,widths)):
        tangent=P[min(i+1,len(P)-1)]-P[max(0,i-1)]
        lateral=guide-tangent*(guide@tangent)/(tangent@tangent)
        q=np.linalg.norm(lateral)
        if q<1e-7:lateral=np.cross(tangent,[0,0,1]);q=np.linalg.norm(lateral)
        v=lateral/q*(w*.5)
        row.append((p-v,p+v))
    for j,((a,b),(c,d)) in enumerate(zip(row,row[1:])):
        f.sheet(tips if tips and j==len(row)-2 else mat,[a,b,d,c])

def blade(f,h,reach,width,twist,curl,weathered,card,fold=False):
    if card:
        # The established masked atlas uses two conditioned individual grass
        # blades. Near fold and mid bend carry the same roots and main tips.
        leafcards.lance(f,h,reach,width*.52,twist,curl,weathered=weathered)
        # The card itself starts at the visible planted datum; an opaque stem
        # heel enters the damp soil so no blade floats above the substrate.
        strip(f,'rush' if weathered else 'leaf',[(.009,0,-.028),(.009,0,.02)], [.006,.008])
        return
    ts=(0.,.24,.49,.74,1.) if not f.lod else (0.,.54,1.)
    # Mid-depth blade stays curved; the base enters soil by 28mm.
    P=[(.009 if t==0 else reach*(.42*t+.58*t*t),twist*t*t,
        -.028 if t==0 else h*(1.42*t-(.42+curl)*t*t)) for t in ts]
    widthfunc=lambda t:width*(.27+.73*sin(pi*t)**.75)*(1-.98*t**8)
    W=[max(.0009,widthfunc(t)) for t in ts]
    mat='moss' if weathered else 'leaf'
    if fold and not f.lod:
        rows=[]
        for i,(q,w) in enumerate(zip(P,W)):
            q=np.asarray(q,float);p0=np.asarray(P[max(0,i-1)]);p1=np.asarray(P[min(i+1,len(P)-1)])
            v=p1-p0;v/=np.linalg.norm(v)
            axis=np.array([0.,1.,0.]);axis-=v*(axis@v);axis/=np.linalg.norm(axis)
            face=np.cross(v,axis)
            rows.append([q-w/2*axis-w*.15*face,q,q+w/2*axis-w*.15*face])
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j in range(2):f.sheet('rush' if weathered and i==len(rows)-2 else mat,[a[j],a[j+1],b[j+1],b[j]])
    else:strip(f,mat,P,W,tips='rush' if weathered else None)

def grain(f,base,axis,length,width,guide):
    """Tapered elongated kernel silhouette, positive attachment to branch."""
    v=np.asarray(axis,float);v/=np.linalg.norm(v)
    p=np.asarray(base,float);g=np.asarray(guide,float);g-=v*(g@v);g/=np.linalg.norm(g)
    # Spindle shape, two identical light-visible sides. Mixed plane
    # orientation among kernels provides oblique coverage without crossing
    # every grain with a redundant second sheet.
    if f.lod:
        f.sheet('straw',[p,p+v*length*.40-g*width*.5,p+v*length,p+v*length*.40+g*width*.5])
    else:
        f.sheet('straw',[p,p+v*length*.22-g*width*.42,p+v*length*.64-g*width*.5,p+v*length,p+v*length*.64+g*width*.5,p+v*length*.22+g*width*.42])

def panicle(f,h,phase,secondary=False):
    """One rooted culm, bent rachis and pendent branchlet pairs with kernels."""
    culm=[(0.,0.,-.028),(.014,0.,.36*h),(.020,.006,.69*h),(.044,.008,.82*h)]
    # A second perpendicular strip at the base thickens the cut at eye height.
    strip(f,'rush',culm,[.011,.010,.007,.005],guide=(0,1,0))
    if not f.lod:strip(f,'rush',culm[:3],[.009,.007,.004],guide=(1,0,0))
    P=np.array([culm[-1],(.071,.008,.894*h),(.102,.009,.940*h),(.149,.010,.956*h),(.200,.013,.914*h),(.236,.014,.854*h),(.265,.015,.771*h)])
    axisP=P if not f.lod else P[[0,3,6]]
    strip(f,'straw',axisP,[.004]*(len(axisP)-1)+[.002],guide=(0,1,0))
    # Near five attachment levels; mid fewer pairs, each with lower grouped
    # kernel count, but both cuts preserve the curved overall sweep.
    for j,t in enumerate((.18,.48,.79) if not f.lod else ((.22,.77) if secondary else (.20,.54,.89))):
        n=len(axisP)-1;ii=min(n-1,int(t*n));a=t*n-ii;base=axisP[ii]*(1-a)+axisP[ii+1]*a
        for side in (-1,1):
            length=(.112-.029*t)*(1+.12*sin(phase+j*5+side))
            tip=base+np.array([length*.37,side*length*.48,-length*.85])
            mid=base+(tip-base)*.51+[.007,side*.006,.013]
            nodes=[base,mid,tip]
            strip(f,'straw',[base,tip],[.005,.0026] if not f.lod else [.008,.003],guide=(0,1,0))
            for k,s in enumerate((.32,.58,.85) if not f.lod else (.68,)):
                start=base+(tip-base)*s
                # The seeds alternate out from the twig and hang down.
                angle=phase+side*.91+j*.71+k*1.79
                grain(f,start,(.27*cos(angle),.30*sin(angle),-.89),.033 if not f.lod else .061,.0125 if not f.lod else .020,
                      (sin(angle+.6),cos(angle+.6),.28))

def rice(f,p=Patch(),*,cards=None,canonical='ThornSaltrice'):
    """All static stems: choose default or alternative dimensions/reservations.
    No actor collision, harvest socket or native FLOR ref is emitted.
    Canonical stool placement remains deterministic across stock aliases.
    """
    useCards=leafcards.selected(f) if cards is None else cards
    for i,j,x,y,h,a in stools(p,canonical):
        rnd=Random(f'{canonical}/{i}/{j}')
        leaves=[]
        for k in range(10):
            leaves.append((a+k*2.399+rnd.uniform(-.08,.08),h*rnd.uniform(.76,1.08),rnd.uniform(.21,.32),
                           rnd.uniform(.029,.045),rnd.uniform(-.025,.027),rnd.uniform(.42,.65),(k in (1,6) or (i+j)%4==1 and k==4)))
        for k,(yaw,high,reach,width,twist,curl,weathered) in enumerate(leaves):
            if f.lod and k not in (0,2,3,5,7,9):continue
            with f.at(x+.04*cos(yaw),y+.04*sin(yaw),0,yaw):blade(f,high,reach,width,twist,curl,weathered,useCards,fold=k in (0,4))
        for k in range(2):
            if f.lod and k and (i+j)%2:continue
            yaw=a+1.38+k*2.14
            with f.at(x+.016*cos(yaw),y+.016*sin(yaw),0,yaw):
                panicle(f,h*(.96-.12*k),a+k,secondary=bool(k))

# Dedicated saltrice alpha atlas. The ricecards namespace coexists with the
# ordinary Gideon leafcards sheet, using independent diffuse/normal/rough/mask.
def mature(f,p=Patch(),*,canonical='ThornSaltrice'):
    """A distinct cropped atlas carries many mature leaves and grain clusters.
    Real paired planes and a curved knee maintain roots and a 3-D canopy.
    Both levels preserve tuft placements, heights and maximum crown.
    """
    for i,j,x,y,h,a in stools(p,canonical):
        rnd=Random(f'{canonical}/{i}/{j}/mature')
        for k in range(3):
            # All three angular sprays persist at forced mid; the existing
            # sprig operator drops only its central fold in that cut.
            yaw=a+k*pi/3+rnd.uniform(-.12,.12)
            side=(-1 if (i+j+k)%2 else 1)
            width=rnd.uniform(.49,.58)
            ht=h*rnd.uniform(.91,1.03)
            with f.at(x+.027*cos(yaw),y+.027*sin(yaw),0,yaw):
                leafcards.sprig(f,(0,0,-.029),(.028*side,.049,ht),width,
                    facing=(0,-1,.13),tile=(i+2*j+k)%4,pair=False,bow=.047,
                    material="ricecards",
                    knee=(.012*side,.010,ht*.50))
        # Real, damp root heels persist beneath the three-spray alpha test.
        # Multiple tapered culms carry actual geometry from soil to canopy.
        for k in range(2):
            yaw=a+k*1.68
            with f.at(x+.015*cos(yaw),y+.015*sin(yaw),0,yaw):
                stem=[(0,0,-.027),(.013,0,.27*h),(.026,.009,.55*h)] if not f.lod else [(0,0,-.027),(.026,.009,.55*h)]
                strip(f,'rush',stem,[.012,.006,.004] if not f.lod else [.012,.004],guide=(0,1,0))
