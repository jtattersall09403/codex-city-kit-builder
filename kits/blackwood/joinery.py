"""Street joinery in actual section. Local wall datum Y=0. Negative is outside."""
from polish import stud
from fabric import *
def casement(f):
 B=f.box
 f.hit(0,.046,1.14,1.482,.09,2.28)
 # The right leaf carries a rebated meeting stile. Its rear lip covers
 # the daylight line between the pair without moving the pivot or pulls.
 B('oak',.005,.092,1.139,.066,.023,2.278,.004)
 B('oak',.002,.108,1.139,.027,.014,2.264,.003)
 for s in (-1,1):
  x=.37*s
  B('oak',x,.041,.433,.738,.089,.866,.006)
  from quarries import pane
  pane(f,x,.045,1.548,.682,.051,1.384)
  for j in [-1,1]:B('oak',x+j*.315,.038,1.56,.107,.114,1.439,.009)
  for z in [.824,1.613,2.224]:
   f.beam('oak',(x-.316,.015,z),(x+.316,.015,z),.091,.096,.007)
  if f.lod:continue
  B('cedar',x,.016,.457,.529,.042,.539,.011)
  for z in [.145,.727]:
   f.beam('oak',(x-.311,-.021,z),(x+.311,-.021,z),.102,.062,.009)
   B('iron',x+.171*s,-.057,z,.338,.023,.041,.004)
  for i in [-1,1]:
   B('oak',x+i*.289,-.013,.436,.062,.064,.623,.006)
   B('oak',x+i*.119,-.021,1.554,.019,.031,1.363)
  B('iron',s*.066,-.041,1.071,.089,.046,.281,.008)
  f.beam('bronze',(s*.069,-.06,1.16),(s*.069,-.156,1.16),.046,rounds=7)
  from fittings import hoop
  hoop(f,s*.069,-.146,1.108,.052,.013,'bronze')
def ironwork(f,x,s,z,*,compact=False):
 if f.lod:return
 if compact:
  from metalstock import strap
  strap(f,'iron',x,-.231,z,.389,.023,.049,.004)
 else:f.box('iron',x,-.231,z,.389,.023,.049,.004)
 f.turn('iron',x-.198*s,-.219,[(z-.064,.028),(z+.064,.028)],6,game_error=.0008 if compact else None)
 for j in [-1,0,1]:
  xx=x+j*.129
  stud(f,'bronze',(xx,-.24,z),(xx,-.257,z),.027,rounds=5,compact=compact)
def casing(f,w,b,h,timber,brick,*,compact=False):
 if f.lod:return
 B=f.box
 for s in [-1,1]:
  if timber or brick:
   x=s*(.964 if timber else 1.048)
   if brick:
    for i in [-1,0,1]:B('oak',x+i*.142,-.129,b+h/2,.14,.103,h-.022,.009)
    for z in [b+.22,b+h-.22]:B('oak',x,-.182,z,.428,.067,.105,.006)
   for z in [b+.22,b+h-.22]:ironwork(f,x,s,z,compact=compact)
  B('oak',s*(w*.5-.027),.079,b+h/2,.067,.117,h,.009)
 for z in [b+.031,b+h-.031]:
  f.beam('oak',(-w*.5,.049,z),(w*.5,.049,z),.069,.089,.008)
 if timber:
  for x in (-1.49,1.49):
   for z in [.124,2.899,3.185]:
    f.beam('cedar',(x,-.115,z),(x,-.147,z),.052,rounds=7)
def capital(f,m,*,fanlight=False):
 B=f.box
 for s in [-1,1]:
  x=s*.848
  for z,h,w in [(.13,.26,.324),(.297,.091,.286),(2.229,.095,.313),(2.302,.079,.379)]:
   B(m,x,-.049,z,w,.392,h,.01)
  if f.lod:continue
  for i in [-1,1]:B(m,x+i*.063,-.158,1.283,.044,.094,1.844,.009)
 if not f.lod or fanlight:
  f.arch(m,0,-.111,2.29,.926,.067,.26,15,.667)
  f.arch(m,0,-.127,2.29,.718,.042,.157,11,.458)
  for i in [-1,1]:
   for j in range(-2,3):
    v=j*.231
    X=np.linspace(-.718,.718,401);Z=(X-v)*i*1.03;ok=(Z>=.038)&((X/.693)**2+(Z/.437)**2<=1)
    if sum(ok)>8:
     # Bed the crossed straps into the glass by 3-6 mm. Offset their
     # exposed faces so the two directions do not fight at intersections.
     y=-.067+.0015*i if fanlight else -.088
     arr=np.column_stack([X[ok],np.full(sum(ok),y),Z[ok]+2.29])
     f.beam('iron',arr[0],arr[-1],.024)
def course(f,m,w=3.2,cut=False):
 for s in [-1,1]:
  a=.995 if cut else .003
  c=s*(w*.5+a)/2
  f.box('splash',c,-.062,.191,w*.5-a,.193,.382,.009,exposed=True)
  f.box('patina',c,-.052,.422,w*.5-a,.232,.081,.01)
def select(key,i,j,side):
 if key in ('plasterlight','ochrelight','bricklight') and (i+side+j)%2:return key+'B'
 return key
def alternate(f,m):
 from streets import bay
 bay(f,m,glass_shift=(.395,.0 if m=='brick' else .501))
 for mat in (m,):
  f.faces[mat]=[(p,q,(.395,.0 if m=='brick' else .501)) for p,q,s in f.faces[mat]]
from roofing import eaves
