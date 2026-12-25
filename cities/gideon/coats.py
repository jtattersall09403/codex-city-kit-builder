"""Three coats of plaster for each plastered wall bay, so that no two that touch show the same marks.

Every bay of one kind read its plaster from the same corner of the sheet, and a street of them repeated each stain and
crack every 3.2 m. A second and a third coat are the same bay, corner for corner, read from another part of the sheet.
Bays with a door keep their one coat. Outside only: the rooms are never built with KIT_PROFILE=game.
"""
import math
BAYS=('ochrelight','ochrelightB','ochresolid','plasterlight','plasterlightB','plastersolid')
COATS={'':(0.,0.),'Coat2':(.37,.41),'Coat3':(.71,.17)}
NEAR=4.2                    # two bays side by side, one over the other, or round a corner
def _coat(base,build,by):
 def wall(f):
  build(f);f.key=base       # relief and edges are chosen by the bay's own name
  for m in ('plaster','ochre'):
   if m in f.faces:f.faces[m]=[(p,q,(s[0]+by[0],s[1]+by[1])) for p,q,s in f.faces[m]]
 return wall
def choose(rows):
 """The coat of each plastered bay, by its place alone: the one its done neighbours use least, nearest counting most."""
 done=[];out={};tags=list(COATS)
 for i in sorted((i for i,r in enumerate(rows) if r[0] in BAYS),key=lambda i:tuple(round(float(v),2) for v in rows[i][1:4])):
  p=tuple(float(v) for v in rows[i][1:4]);cost=[0.]*len(tags)
  for q,t in done:
   d=math.dist(p,q)
   if d<2.5*NEAR:cost[t]+=(100. if d<NEAR else 1.)/max(d,.5)
  first=int(abs(p[0]*7.3+p[1]*3.1+p[2]*1.7))%len(tags);t=min(range(len(tags)),key=lambda t:(round(cost[t],6),(t-first)%len(tags)))
  done.append((p,t));out[i]=tags[t]
 return out
def install(lib,rows):
 for base in BAYS:
  if base in lib:
   for tag,by in COATS.items():
    if tag:lib[base+tag]=_coat(base,lib[base],by)
 for i,tag in choose(rows).items():
  if tag:rows[i]=(rows[i][0]+tag,*rows[i][1:])
