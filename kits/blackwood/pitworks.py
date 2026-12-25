"""The fixed gear of a fighting pit: stands, a standing step, practice posts, a bout bell and an odds board.

What Skyrim's own arenas have built in and a bare ring lacks. Each piece stands in a bay's frame: +y looks at the sand,
x runs along the wall. Loose things (weapons, buckets, stools, coin) are never part of them.
"""
from fabric import *
from metalstock import pin


def spun(f,m,profile,n=10,x=0.,y=0.):
 """A plain turned skin, [(height, radius)] from the foot: for rope, hoops and bronze that need no dressing of their own."""
 f.loft(m,[[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)] for z,r in profile])


def stand(f,width=3.46):
 """Two tiers of plank seats against a wall. The back row sits high and rests its feet on the front row's inner board."""
 B=f.box;n=4;half=width/2-.12
 for i in range(n):
  # Each trestle is a sawn string with two seats notched in it, on a sleeper.
  x=-half+2*half*i/(n-1)
  B('oak',x,.56,.045,.13,1.09,.09,.01)
  for y,z in ((.17,.86),(.60,.42),(1.02,.42)):B('oak',x,y,(z+.09)/2,.105,.105,z-.09,.009)
  f.beam('oak',(x,.09,.80),(x,.52,.80),.085,.12,.008);f.beam('oak',(x,.53,.375),(x,1.09,.375),.085,.11,.008)
  f.beam('oak',(x,.43,.12),(x,.20,.74),.06,.085,.006)
  for y,z in ((.17,.80),(.60,.375),(1.02,.375)):
   if not f.lod:
    for s in (-1,1):f.turn('iron',x+s*.056,y,[(z-.012,.013),(z+.012,.011)],6)
 # Three boards to a row, each worn a little lower than the next, and a kick board that shuts the back tier.
 for y,z,w,t in ((.135,.89,.20,.055),(.345,.893,.205,.055),(.595,.446,.19,.052),(.80,.449,.20,.052),(1.005,.443,.19,.052)):
  q=f.r.uniform(-.012,.012);B('oak' if y not in (.345,.80) else 'drift',q,y,z,width-.03,w,t,.011)
 for z in (.545,.66,.775):B('drift',0,.462,z,width-.1,.026,.105,.006)
 # A back rail on short brackets, for the last row to lean on.
 B('oak',0,.052,1.33,width-.06,.05,.15,.009)
 for i in range(3):B('iron',(i-1)*half*.86,.035,1.33,.06,.09,.21,.006)
 f.hit(0,.26,.46,width,.47,.92);f.hit(0,.78,.236,width,.66,.472)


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


def pell(f):
 """A practice post: a hewn trunk in a stone socket, bound with rope where the blows fall and cut to the heart below it."""
 B=f.box
 f.turn('patina',0,0,[(-.03,.29),(.10,.285),(.15,.235),(.155,.12)],9)
 f.turn('oak',0,0,[(.08,.113),(.42,.108),(.60,.094),(.70,.099),(.92,.086),(1.02,.103),(1.70,.099),(1.76,.082)],11)
 for z,h in ((.24,.05),(1.655,.045)):spun(f,'iron',[(z,.108),(z+.006,.119),(z+h-.006,.119),(z+h,.108)],11)
 if f.lod:f.turn('straw',0,0,[(1.08,.118),(1.42,.118)],9)
 else:
  # Eleven turns of rope laid close, with one end hanging.
  spun(f,'cord',[(1.06,.10),*[(1.06+.034*k+h,r) for k in range(11) for h,r in ((.004,.108),(.017,.123),(.030,.108))],(1.434,.10)],10)
  f.beam('cord',(.121,.01,1.09),(.133,.02,.86),.02,rounds=6)
  # The cuts: pale splinters stand out at the two hollows.
  for i in range(9):
   a=f.r.uniform(0,tau);z=f.r.choice((.62,.90))+f.r.uniform(-.06,.05);c,s=cos(a),sin(a)
   f.beam('cedar',(c*.088,s*.088,z),(c*.116,s*.116,z+f.r.choice((-1,1))*.07),.016,.022)
 # The arm a shield is hung on, pegged through.
 B('oak',0,0,1.49,.74,.075,.075,.009)
 for s in (-1,1):f.turn('iron',s*.33,0,[(1.525,.011),(1.585,.009)],6)
 f.hit(0,0,.86,.21,.21,1.78);f.hit(0,0,.06,.5,.5,.18);f.hit(0,0,1.49,.74,.09,.09)


def bell(f):
 """The bout bell on an iron bracket, with its pull. +y stands out from the pier the plate is bolted to."""
 B=f.box
 B('iron',0,.012,.05,.13,.024,.52,.005)
 for z in (-.15,.24):pin(f,'iron',(0,.02,z),(0,.038,z),.032,rounds=6)
 f.beam('iron',(0,.02,.22),(0,.42,.22),.036,.036,.004);f.beam('iron',(0,.02,-.10),(0,.30,.21),.026,.026,.003)
 f.beam('iron',(0,.35,.22),(0,.35,.12),.022,rounds=7)
 bronze=[(-.182,.142),(-.176,.149),(-.158,.136),(-.10,.103),(-.02,.088),(.045,.078),(.082,.05),(.092,.02)]
 with f.at(0,.35,.03):
  spun(f,'bronze',bronze,14)
  # The mouth is hollow: a dark throat with the clapper in it.
  ring=lambda r,z:[(r*cos(-tau*i/14),r*sin(-tau*i/14),z) for i in range(14)]
  f.loft('shadow',[ring(.142,-.182),ring(.118,-.15),ring(.075,.0)],cap=False,wrap=False);f.face('shadow',ring(.075,.0))
  f.beam('iron',(0,0,.02),(0,0,-.17),.016,rounds=6);spun(f,'iron',[(-.215,.014),(-.198,.028),(-.176,.026),(-.162,.012)],8)
  if not f.lod:
   for z,r in ((-.125,.118),(-.045,.094)):spun(f,'bronze',[(z,r-.004),(z+.006,r+.004),(z+.014,r-.004)],14)
  f.beam('cord',(0,0,-.20),(.012,.004,-.62),.016,rounds=6);spun(f,'cord',[(-.67,.012),(-.65,.024),(-.62,.012)],7,.012,.004)


def odds(f,width=1.5,height=1.02):
 """A slate in an oak frame on the wall, ruled in columns and chalked in fives. No word is written on it."""
 B=f.box
 B('shadow',0,.018,0,width,.03,height,.003)
 for s in (-1,1):
  B('oak',s*(width/2+.035),.03,0,.09,.062,height+.17,.009);B('oak',0,.034,s*(height/2+.035),width+.2,.07,.095,.009)
 B('oak',0,.085,-height/2-.02,width*.86,.11,.03,.006)          # the ledge the chalk lies on
 for s in (-1,1):B('iron',s*width*.36,.05,height/2+.1,.05,.03,.12,.004)
 if f.lod:return
 r=f.r
 def chalk(a,b,w=.007):
  (x,z),(u,v)=a,b;L=math.hypot(u-x,v-z);p,q=(v-z)/L*w/2,-(u-x)/L*w/2          # a stroke lies on the slate: seen only from the room
  f.face('ivory',[(x+p,.0345,z+q),(x-p,.0345,z-q),(u-p,.0345,v-q),(u+p,.0345,v+q)])
 for i in (-1,0,1):chalk((i*width*.23,-.45*height),(i*width*.23,.41*height),.006)
 chalk((-.46*width,.33*height),(.46*width,.33*height),.006)
 for c in range(4):
  for row in range(5):
   x=(c-1.5)*width*.235-.09;z=height*.21-row*.15;n=r.choice((3,4,5,5,5,2)) if row<4-c%2 else 0
   for k in range(min(n,4)):chalk((x+k*.032,z-.045),(x+k*.032+r.uniform(-.006,.006),z+.045))
   if n==5:chalk((x-.022,z-.03),(x+.118,z+.034))
