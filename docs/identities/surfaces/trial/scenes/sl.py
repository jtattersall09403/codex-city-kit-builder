from t1 import *; from sheets import mire, field; import numpy as np
q=mire.mire(2048,gloss=.3,ragged=1.,wet=(45,33,23),damp=(66,50,35),dry=(98,78,57)); field.save(s.OUT,'mireA',*q[:5]); (s.OUT/'mireA_d.png').rename(s.OUT/'mireA.png'); MI=mire.stock('mireA'); SK['mireA']=(2.,(.2,.15,.1),20,.2); s.CUT.add('mireA')
def fl():
    m=mesh.Mesh(); [craft.member(m,(-1.6,-1.1+.1+i*.2,-.025),(1.6,-1.1+.1+i*.2,-.025),.195,.05,W,'board0',seed=i) for i in range(11)]; cover.mire(m,(-.4,.1,0),2.4,1.7,MI,.1,1,n=18,clods=.014); cover.mire(m,(.55,-.35,0),1.7,1.2,MI,2.9,4,n=18,clods=.012); return m
s.draw('sl',[fl],eye=(.15,-1,.8),size=(1500,900),skins=SK)
