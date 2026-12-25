"""The fixed gear of a fighting pit: stands, a standing step and a bout bell.

What Skyrim's own arenas have built in and a bare ring lacks. Each piece stands in a bay's frame: +y looks at the sand,
x runs along the wall. Loose things (weapons, buckets, stools, coin) are never part of them,
and a held piece is used where it looks right: the straw post, the weapon rack and the benches are furniture.
"""
from fabric import *
from metalstock import pin


def spun(f,m,profile,n=10,x=0.,y=0.):
 """A plain turned skin, [(height, radius)] from the foot: for rope, hoops and bronze that need no dressing of their own."""
 f.loft(m,[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)] for z,r in profile])


def stand(f,width=3.16):
 """Two tiers of plank seats against a wall. The back row sits high and rests its feet on the front row's inner board."""
 B=f.box;n=4;half=width/2-.12
 for i in range(n):
  # Each trestle is a sawn string with two seats notched in it, on a sleeper.
  x=-half+2*half*i/(n-1)
  B('oak',x,.50,.045,.13,.99,.09,.01)
  for y,z in ((.16,.86),(.55,.42),(.92,.42)):B('oak',x,y,(z+.09)/2,.105,.105,z-.09,.009)
  f.beam('oak',(x,.09,.80),(x,.50,.80),.085,.12,.008);f.beam('oak',(x,.48,.375),(x,.99,.375),.085,.11,.008)
  f.beam('oak',(x,.43,.12),(x,.20,.74),.06,.085,.006)
  for y,z in ((.16,.80),(.55,.375),(.92,.375)):
   if not f.lod:
    for s in (-1,1):f.turn('iron',x+s*.056,y,[(z-.012,.013),(z+.012,.011)],6)
 # Three boards to a row, each worn a little lower than the next, and a kick board that shuts the back tier.
 for y,z,w,t in ((.135,.89,.20,.055),(.345,.893,.205,.055),(.548,.446,.17,.052),(.733,.449,.18,.052),(.918,.443,.17,.052)):
  q=f.r.uniform(-.012,.012);B('oak' if y not in (.345,.733) else 'drift',q,y,z,width-.03,w,t,.011)
 for z in (.545,.66,.775):B('drift',0,.462,z,width-.1,.026,.105,.006)
 # A back rail on short brackets, for the last row to lean on.
 B('oak',0,.052,1.33,width-.06,.05,.15,.009)
 for i in range(3):B('iron',(i-1)*half*.86,.035,1.33,.06,.09,.21,.006)
 f.hit(0,.26,.46,width,.47,.92);f.hit(0,.735,.236,width,.53,.472)


def standing_step(f,width):
 """A plank step behind a rail, open at the ends so the floor drain runs on beneath it: the second row sees over the first."""
 B=f.box
 for i in range(4):
  x=(i/3-.5)*(width-.16);B('oak',x,0,.10,.09,.53,.13,.008)
  for s in (-1,1):B('patina',x,s*.2,.022,.15,.12,.05,.008)
 for j,m in ((-1,'oak'),(0,'drift'),(1,'oak')):B(m,f.r.uniform(-.01,.01),j*.182,.19,width,.176,.05,.009)
 B('oak',0,-.285,.165,width-.02,.03,.11,.006)
 if not f.lod:
  for i in range(4):
   for j in (-1,0,1):f.turn('iron',(i/3-.5)*(width-.16),j*.182,[(.21,.012),(.219,.008)],6)
 f.hit(0,0,.108,width,.56,.216)


def bell(f):
 """The bout bell on an iron bracket, with its pull. +y stands out from the pier the plate is bolted to."""
 B=f.box
 B('iron',0,.012,.05,.13,.024,.52,.005)
 for z in (-.15,.24):pin(f,'iron',(0,.02,z),(0,.038,z),.032,rounds=6)
 f.beam('iron',(0,.02,.22),(0,.42,.22),.036,.036,.004);f.beam('iron',(0,.02,-.10),(0,.30,.21),.026,.026,.003)
 f.beam('iron',(0,.35,.22),(0,.35,.12),.022,rounds=7)
 bronze=[(-.182,.142),(-.176,.149),(-.158,.136),(-.128,.119),(-.126,.125),(-.112,.119),(-.110,.110),(-.10,.103),(-.048,.093),(-.046,.099),(-.034,.097),(-.032,.090),(.045,.078),(.082,.05),(.092,.02)]
 with f.at(0,.35,.03):
  spun(f,'bronze',bronze if not f.lod else bronze[:3]+bronze[-3:],14)
  # The mouth is hollow: a dark throat with the clapper in it.
  ring=lambda r,z:[(r*cos(-tau*i/14),r*sin(-tau*i/14),z) for i in range(14)]
  f.loft('shadow',[ring(.142,-.182),ring(.110,-.15),ring(.062,.0)],cap=False,wrap=False);f.face('shadow',ring(.062,.0))
  f.beam('iron',(0,0,.02),(0,0,-.17),.016,rounds=6);spun(f,'iron',[(-.215,.014),(-.198,.028),(-.176,.026),(-.162,.012)],8)
  if not f.lod:
   f.beam('cord',(0,0,-.20),(.012,.004,-.62),.016,rounds=6);spun(f,'cord',[(-.67,.012),(-.65,.024),(-.62,.012)],7,.012,.004)
