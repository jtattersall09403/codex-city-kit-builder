"""Ivy that grows from somewhere: a woody stem along the ledge, a mound of leaf on it, and shoots of uneven length over the edge.

One model stood in every place, so the same clump showed on every arch. The model keeps its name and its places. Each place
is given one of three companions as well, picked by where it stands and never the same as its neighbour's.
Local frame as civic.planted: the ledge's top is z=0, its edge is near y=0, and the growth hangs towards -y.
"""
import random
from math import exp,pi,sin,tau
import numpy as np

W=1.37
# Where the shoots are long: (middle, spread, length) of each mass, in the frame's metres. Few and uneven.
FORMS={'Ivy':((-.55,.5,.95),(.62,.24,.5)),
       'IvyRunA':((-1.15,.26,1.12),(.05,.2,.34),(.8,.3,.62)),
       'IvyRunB':((.98,.34,1.06),(-.3,.3,.46)),
       'IvyRunC':((.22,.22,1.24),(-1.0,.32,.42),(1.2,.16,.7))}
RUNS=tuple(k for k in FORMS if k!='Ivy')

def growth(f,name):
 """Leaf cards where the export has their sheet, folded blades of leaf where it has not. The same plant either way."""
 from fibre_stock import blade,vine
 from leafcards import hanging,selected,sprig
 cards=selected(f)
 if f.lod and not cards:return
 def leaf(at,s,size,a):
  with f.at(*at,a=a):blade(f,'leaf' if q.random()<.62 else 'moss',s,size,q.random()*tau,broad=True)
 q=random.Random('growth/'+name);main=name=='Ivy';form=FORMS[name]
 reach=lambda x:sum(l*exp(-((x-m)/s)**2) for m,s,l in form)
 # The stem wanders along the ledge and dips over its edge where the growth is heaviest.
 a,b=(-W*.96,W*.9) if main else (min(m-s*1.3 for m,s,_ in form),max(m+s*1.3 for m,s,_ in form))
 t=np.linspace(0,1,9 if main else 7);x=a+(b-a)*t;p0=q.random()*6
 stem=np.stack([x,.07+.06*np.sin(x*3.1+p0),.018+.02*np.sin(x*5.3+p0)],1)
 if not f.lod:vine(f,stem,.034 if main else .026)
 # A low mound of leaf on the stem, turned to the light.
 n=9 if main else 6
 for i in range(n):
  u=a+(b-a)*(i+.5+q.uniform(-.35,.35))/n
  if reach(u)<.12:continue
  r=np.array([u,.07+.06*sin(u*3.1+p0),.02]);tip=r+[q.uniform(-.16,.16),-q.uniform(.1,.26),q.uniform(.02,.15)]
  if not cards:
   for k in range(4):leaf(r+(tip-r)*(k/3)+[q.uniform(-.12,.12),0,q.uniform(0,.07)],q.choice((-1,1)),q.uniform(.07,.14),q.uniform(-1.2,1.2))
   continue
  # Cards stand on the ledge and lean out over its edge. Laid flat they are a dark line to anybody in the street below.
  for lean,rise in ((-q.uniform(.02,.08),q.uniform(.2,.3)),(-q.uniform(.17,.25),q.uniform(.02,.1))):
   top=r+[q.uniform(-.14,.14),lean,rise];sprig(f,r+[q.uniform(-.06,.06),-.02,0],top,q.uniform(.32,.44),(q.uniform(-.45,.45),-1,.45),tile=q.choice((1,3)),trim=True,pair=False,bow=.07)
 # Shoots: close where the growth is heavy, single and short between.
 for i in range(13 if main else 9):
  for _ in range(20):
   u=q.uniform(a,b)
   if q.random()<.12+reach(u):break
  L=max(.18,1.3*reach(u)*q.uniform(.45,1.1));count=max(2,round(L/.076));d=q.uniform(-.5,.5)*.2
  path=[(u,.05,.01)]
  for j in range(count):
   s=(j+1)/count;path.append((u+d*s+.05*sin(j*.55+i*1.7),-.075-.05*q.random()-.02*sin(pi*s),-L*s))
  if cards:hanging(f,path,.013,i+len(name)*3,broad=i%3!=1);continue
  # Leaves are largest near the stem and small at the growing tip.
  for j,at in enumerate(path[1:]):leaf(at,1 if j%2 else -1,q.uniform(.085,.14)*(1.08-.55*(j+1)/count),q.uniform(-.8,.8))
  vine(f,path[::2] if len(path)%2 else [*path[:-1:2],path[-1]],.013)

def install(lib,put,scene):
 """Reshape Ivy and lay a companion with each. Rows already in the scene are never touched, so every id stays."""
 for k in FORMS:lib[k]=lambda f,k=k:growth(f,k)
 last={};old=[r for r in scene if r[0]=='Ivy']
 for r in old:
  k,x,y,z,a,section,sx,sy,sz=r;pick=int(abs(x*7.3+y*11.9+z*3.1))%3;near=[v for (X,Y),v in last.items() if abs(X-x)+abs(Y-y)<7]
  for _ in range(2):
   if pick in near:pick=(pick+1)%3
  last[x,y]=pick;put(RUNS[pick],x,y,z,a,section,sx,sy,sz)
 return len(old)
