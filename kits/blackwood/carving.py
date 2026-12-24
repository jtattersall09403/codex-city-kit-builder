from fabric import *
def banner(f):
 f.beam('bronze',(-1.09,0,.08),(1.09,0,.08),.068,rounds=9)
 for s in [-1,1]:
  f.beam('iron',(s*.79,0,.08),(s*.79,.49,.08),.09)
  f.beam('bronze',(s*1.02,0,.08),(s*1.126,0,.08),.123,rounds=7)
 nx,ny=(12,6) if f.lod else (14,8) if f.lean else (40,27)
 rag=[f.r.uniform(0,.24) for i in range(nx+1)]
 def pt(i,j,sgn):
  u=i/nx;v=j/ny
  ext=(.42-abs(u-.5))*3.68+rag[i]+.08*sin(u*21.8)
  x=(u-.5)*1.77+.066*sin(v*6)*v
  y=-.036+.037*cos(u*29+v*.82)+.022*sin(u*49+2*v)+.033*cos(u*7-v*3)-.059*v
  # A high central notch can reverse the last rows over the hanging
  # hem. Leave room for the lining while keeping the original cut.
  z=max(-6.49*v+ext*v**6,-6.49+ext+2.1*(1-v))
  return ((x,y,.12+z),(u,1-v))
 from fibre_stock import faced_cloth
 patches=[]
 for i in range(nx):
  for j in range(ny):
   p,q=zip(*(pt(ii,jj,1) for ii,jj in [(i,j+1),(i+1,j+1),(i+1,j),(i,j)]))
   patches.append(('brocade',p,q))
 for m,p,q in faced_cloth(f,patches):f.face(m,p,uv=q)
 for j in range(7):f.box('iron',.247*(j-3),-.049,.09,.044,.104,.172,.008)
def relief(f,rise):
 if f.lod:return
 B=f.box
 for r,t,y,m in [(2.193,.083,-1.347,'patina'),(2.282,.049,-1.369,'ivory'),(2.347,.313,-1.29,'patina'),(2.667,.065,-1.352,'freestone'),(2.744,.108,-1.28,'patina')]:
  f.arch(m,0,y,rise,r,t,.187,23,key=False)
 for s in [-1,1]:
  x=2.498*s
  B('patina',x,-1.223,.427,.791,.797,.854,.028)
  B('freestone',x,-1.281,.901,.723,.812,.145,.02)
  f.turn('patina',x,-1.336,[(.94,.31),(1.07,.31),(1.11,.26),(1.16,.277),(1.218,.219),(rise-.496,.202),(rise-.473,.267),(rise-.375,.267),(rise-.31,.234),(rise-.15,.36)],14)
  B('freestone',x,-1.346,rise-.112,.78,.785,.207,.02)
  B('patina',x,-1.35,rise+.024,.816,.84,.083,.01)
  for i in range(7):
   a=pi*i/6
   f.beam('freestone',(x+.205*cos(a),-1.336-.205*sin(a),rise-.437),(x+.32*cos(a),-1.336-.32*sin(a),rise-.151),.064,rounds=6)
 for i in range(23):
  if f.lean and i%2:continue
  with f.at(0,0,rise,axes=np.array([[cos((i+.5)*pi/23),0,-sin((i+.5)*pi/23)],[0,1,0],[sin((i+.5)*pi/23),0,cos((i+.5)*pi/23)]])):
   for side in (-1,1):
    line=[(2.50+.114*sin(t*pi/4),-1.391,.163*t/4*side) for t in range(-4,5,2)]
    if f.lean:line=line[::2]
    for a,b in zip(line,line[1:]):f.beam('freestone',a,b,.034)
   f.beam('ivory',(2.502,-1.385,0),(2.502,-1.448,0),.095,rounds=6)
 f.slab('patina',[(-.234,rise+2.103),(.234,rise+2.103),(.328,rise+2.953),(-.328,rise+2.953)],-1.321,.439)
 for s in [-1,1]:
  for i in range(4):
   z=rise+2.18+i*.119
   f.beam('freestone',(0,-1.552,z),(s*(.172+.02*i),-1.555,z+.283),.066,.046,.009)
def mend(f,x,z,ends,face=0.,*,course=1/3):
 """A hole in coursed stone made good in brick: x is the middle, z the bed it starts on, face the wall's own front.

 ends gives each stone course its [left, right] reach, so the edge steps out and back by whole stones as a
 mason leaves it. The brick's own sheet draws the courses: single modelled bricks fought with them. A finger proud.
 """
 for n,(a,b) in enumerate(ends):f.box('brick',x+(a+b)/2,face+.014,z+(n+.5)*course,b-a,.05,course,.004)
def repairs(f):
 # High on the shaft only. The lower one stood on the ledge over the carved panel, half hidden by the facing slabs.
 mend(f,-1.42,6.303,[(-.42,.36),(-.55,.42),(-.29,.5)],-2.515)
def spout(f):
 if f.lean:
  # Nine metres up: a pipe of six sides, its dark mouth, its collar and the strut under it.
  f.box('patina',0,-.13,0,.438,.441,.662)
  ring=lambda y,z,r:[(r*sin(j*pi/3),y,z+r*cos(j*pi/3)) for j in range(6)]
  a,b=ring(-.05,-.007,.164),ring(-.94,-.133,.164);f.loft('patina',[a[::-1],b[::-1]],cap=False);f.face('patina',b[::-1]);f.face('shadow',ring(-.944,-.133,.107)[::-1])
  a,b=ring(-.34,-.048,.2075),ring(-.402,-.057,.2075);f.loft('freestone',[a[::-1],b[::-1]],cap=False);f.face('freestone',b[::-1])
  f.beam('patina',(0,-.73,-.21),(0,-.167,-.55),.18,.21);return
 f.box('patina',0,-.13,0,.438,.441,.662,.036)
 f.beam('patina',(0,0,0),(0,-.94,-.133),.328,rounds=8)
 f.beam('shadow',(0,-.941,-.133),(0,-.955,-.137),.214,rounds=8)
 f.beam('freestone',(0,-.34,0),(0,-.402,-.047),.415,rounds=8)
 f.beam('patina',(0,-.73,-.21),(0,-.167,-.55),.18,.21,.027)

def carved_stem(f,points,*,z=1.88,bed=2.846,reed=True):
 """Cut a fading channel with two arrises into the grey bed. Widths in metres."""
 from scipy.interpolate import CubicSpline
 p=np.array(points)
 t=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
 c=CubicSpline(t,p,bc_type='natural')
 s=np.linspace(0,t[-1],1+ceil(t[-1]/(.036 if f.profile!='game' else .2 if f.lean else .085)))
 x,y,r=c(s).T
 dx,dy,_=c(s,1).T
 norm=np.hypot(dx,dy)
 # Leave the lower edge in the matrix. The separate strokes share a bed.
 strip=[]
 # The ends descend under the bed. The far edge of a chipped leaf
 # loses more depth than the sheltered base of the same cut.
 fade=np.clip(np.minimum(s,t[-1]-s)/.063,0.,1.)**.68
 phase=1.7*p[-1,0]+.89*p[-1,1]
 widths=((-1,0),(-.81,.49),(-.38,.94),(-.16,.87),(.02,.46),(.22,.93),(.49,.82),(.86,.36),(1,0))
 if not reed:widths=((-1,0),(-.68,.72),(-.27,1),(.41,.79),(.79,.48),(1,0))
 if f.lean:widths=((-1,0),(-.3,.92),(.45,.8),(1,0))
 elif f.profile=='game':widths=((-1,0),(-.5,.9),(.02,.46),(.3,.93),(1,0)) if reed else ((-1,0),(-.45,.95),(.6,.66),(1,0))
 for a,weight in widths:
  u=x-a*dy*r/norm
  v=y+a*dx*r/norm
  chatter=1+.086*np.sin(s*78+phase*1.2+a*9)+.06*np.sin(159*s+a*4.8)
  scar=.67*np.exp(-((s/t[-1]-.56-.23*sin(phase))/.085)**2-((a-.46*cos(phase*3))/.39)**2)
  depth=weight*np.minimum(.058,r*.85)*fade*chatter*(1-scar)
  strip.append(np.stack([u,-bed-depth,v+z],axis=1))
 # Each reed is a separate relief with a buried perimeter and an
 # unregistered freestone repeat. Fit along its rise before cutting quads.
 from relief_chart import relief_chart
 points=np.vstack(strip)
 grid=np.arange(len(points)).reshape(len(strip),len(s))
 quads=np.stack((grid[:-1,:-1],grid[:-1,1:],grid[1:,1:],grid[1:,:-1]),axis=2).reshape(-1,4)
 triangles=quads[:,[[0,1,2],[0,2,3]]].reshape(-1,3)
 uv=relief_chart(points,triangles)
 for q in quads:
  f.face('freestone',points[q],uv=uv[q])

def delta_tablet(f):
 """An inferred local civic stonecutters' pattern. No sign of a faction."""
 # Split a Nibenese palmette into a stand of reeds rising from tidal water.
 # The left and right halves wear and trail off at different lengths.
 for side in (-1,1):
  def cut(points):carved_stem(f,[(side*x,y+side*.011*sin(9*x),r) for x,y,r in points])
  cut([(.02,-.181,.037),(.178,-.061,.056),(.27,.118,.074),(.449,.271,.009)])
  cut([(.08,-.184,.027),(.306,-.102,.067),(.582,.083,.092),(.862,.103,.011)])
  cut([(.294,-.173,.024),(.578,-.146,.046),(.794,-.037,.061),(1.036,-.073,.012)])
 carved_stem(f,[(-1.083,-.292,.013),(-.89,-.272,.041),(-.6,-.326,.039),(-.254,-.264,.04),(-.04,-.297,.045),(.271,-.25,.033),(.614,-.318,.042),(.872,-.26,.033),(1.069,-.29,.012)],reed=False)
 carved_stem(f,[(.003,-.328,.029),(.014,-.078,.077),(-.012,.189,.092),(.012,.392,.012)])

def tablet(f,design=None):
 B=f.box
 B('patina',0,-2.688,1.88,2.62,.331,1.219,.028)
 for z in (1.29,2.48):B('freestone',0,-2.77,z,2.82,.416,.146,.014)
 for s in [-1,1]:B('freestone',s*1.207,-2.813,1.88,.156,.227,1.03,.011)
 if design not in (None,'delta'):raise ValueError(design)
 if not f.lod and design=='delta':delta_tablet(f)
