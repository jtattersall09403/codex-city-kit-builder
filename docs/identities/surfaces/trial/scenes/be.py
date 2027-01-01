from f1 import *
def bed(W_,drop,turn,seed=32):
    def f():
        m=mesh.Mesh(); b=mesh.Mesh(); l,w=2.12,.95
        for i in range(5): craft.member(m,(-l/2,-w/2+.1+i*.19,.09),(l/2,-w/2+.1+i*.19,.09),.18,.05,W,'board0')
        craft.member(m,(-l/2,-w/2-.03,-.02),(l/2,-w/2-.03,-.02),.10,.20,W,'beam0')
        for u,k,h,i in ((-.21*l,.56,.21,0),(.19*l,.36,.24,1),(.385*l,.20,.33,2)): D.cushion(b,(u,0,.12),k*l,w*(.97 if i<2 else .7),h,C,.03*(i-1),(.6,.53,.44),seed+i,'sacking',.18,20,True,.45)
        m.add(b); face=D.resting(D.lying((-.5,0,.232),0,w*W_,(-1,),seed,.016,.045),b); D.fur(m,lambda x,y:face(x,y-drop*.5),F,(1.1,w+drop),(.106,.0605,.0345),(.8,.64,.48),seed,turn=turn,long=.13,near=True); return m
    return f
s.draw('be',[bed(1.2,.34,.62)],eye=(.25,-1,.55),size=(1700,900),skins=SK)
