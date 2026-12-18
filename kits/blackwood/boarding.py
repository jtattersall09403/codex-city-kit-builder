"""Low shoe across the water gap. Origin at the last tread, local +Y aboard."""
def shoe(f,raft=False):
 # Ribbed flat on the canoe gunwale. Pitch down to the lower wicker crown instead.
 lip=.243 if raft else .457
 w=1.326
 for s in (-1,1):
  x=s*.496
  f.beam('oak',(x,-.126,-.062),(x,.553,lip-.468-.081),.114,.085,.006)
 for j in range(4):
  y=-.17+(j+.5)*.187
  z=(lip-.468)*j/3+.035*(3-j)/3
  f.box('drift',0,y,z-.036,w,.184,.072,.006)
  f.hit(0,y,z-.035,w,.188,.070)
  if not f.lod:
   for s in (-1,1):
    f.turn('iron',s*.496,y,[(z-.071,.011),(z+.001,.015),(z+.005,.013)],6)
 f.socket('step',0,.338,(lip-.468)*.66+.012)
def register(lib):
 lib['BoatShoe']=shoe
 lib['RaftShoe']=lambda f:shoe(f,True)
def fit(A,k,y,z,angle=0):
 if k not in ('Canoe','TailRaft','Wherry','Ferry'):raise ValueError('unsupported boarding height')
 A('RaftShoe' if k=='TailRaft' else 'BoatShoe',-.342 if k in ('Wherry','Ferry') else 0,y,z,angle)
