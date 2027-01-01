from wk2 import *
def f():
    m=mesh.Mesh(); [craft.member(m,(-1.1,-.9+i*.22,-.03),(1.1,-.9+i*.22,-.03),.21,.05,W,'board0',col=.6) for i in range(9)]
    cover.rushes(m,(0,0,0),.15,1.5,1.1,O,A,col=(1.,.86,.62),cord_col=(.8,.66,.45),seed=2); return m
s.draw('mt',[f],eye=(-.3,-1,.75),size=(1400,800),skins=SK,sun=(40,200))
