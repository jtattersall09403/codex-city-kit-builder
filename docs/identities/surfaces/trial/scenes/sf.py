import sys; from t1 import *; import numpy as np; from sheets import strand, field
if not (s.OUT/'wattA.png').exists(): q=strand.wattle(strand.Strand(seed=6,twig=.7,straw=(138,112,84))); field.save(s.OUT,'wattA',*q[:5]); (s.OUT/'wattA_d.png').rename(s.OUT/'wattA.png')
SK['wattA']=(2.,(.4,.3,.2),16,.18); s.CUT.add('wattA'); Q=craft.Stock('wattA',strand.rows(),strand.METRES,'fibre')
def f(**k):
    def g():
        m=mesh.Mesh(); cover.soffit(m,lambda u,t:np.array([u*2.4,-t*1.2,t*1.3]),lambda u,t:np.array([0,.73,.68]),Q,[0,.33,.66,.999],loose=.2,age=.9,seed=3,**k); return m
    return g
s.draw('sf',[f(step=.24,shag=1.),f(step=.055,sheaf=.22,hang=.012,belly=.055,rolls=.8,shag=1.)],eye=(.1,-1,-.35),gap=.2,size=(1800,700),skins=SK,sun=(20,200))
