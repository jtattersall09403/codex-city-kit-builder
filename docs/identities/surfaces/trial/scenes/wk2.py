from wk import *
from lite import cover
O=craft.Stock('osiA',{'osier':(0,1)},1.6,'wood')
def w2():
    m=mesh.Mesh(); X=np.linspace(0,2.28,11); m.quad('woodA',(-.02,.05,0),(2.3,.05,0),(2.3,.05,1.5),(-.02,.05,1.5),None,(.05,.035,.025))
    cover.osiers(m,lambda x,z,o:np.stack(np.broadcast_arrays(x,-np.asarray(o,float),z),-1),X,.05,1.48,O,lambda x:np.broadcast_to((0,-1.,0),(len(x),3)),stakes=(A,(.95,.78,.58)),seed=3); return m
s.draw('osiers',[w2],eye=(-.35,-1,.08),size=(1200,800),skins=SK,sun=(50,200))
