from t1 import *; from lite import hearth as H; from sheets import embers, metal; import numpy as np
E=embers.stock('emberA'); I=craft.Stock('metalA',metal.rows(1),metal.METRES,'iron',whole=metal.EDGED); SK.update(emberA=(1.,(.1,.1,.1),10,.05),metalA=(.5,(.1,.1,.1),160.,1.),riverA=(1.5,(.4,.4,.4),25,.2))
def r1(): m=mesh.Mesh(); H.ring(m,(0,0,0),.55,E,W,'riverA',seed=1); H.crane(m,(.62,.25,0),I,turn=3.5); return m
def r2(): m=mesh.Mesh(); H.fire(m,(0,0,0),.34,E,W,seed=2); H.spit(m,(0,0,0),W,I); return m
def r3(): m=mesh.Mesh(); H.ring(m,(0,0,0),.45,E,W,'riverA',seed=4,lit=False); H.trivet(m,(0,0,0),I); return m
if __name__=='__main__': s.draw('he',[r1,r2,r3],eye=(.2,-1,.55),gap=.25,size=(2200,900),skins=SK)
