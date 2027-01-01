import sys; from c1 import *; from sheets import pelt
if 'pelt' in sys.argv or not (s.OUT/'peltA.png').exists(): q=pelt.pelt(); field.save(s.OUT,'peltA',*q[:5]); (s.OUT/'peltA_d.png').exists() and (s.OUT/'peltA_d.png').rename(s.OUT/'peltA.png')
F=pelt.stock('peltA'); SK['peltA']=(1.,(.5,.4,.3),14,.08); s.CUT.add('peltA')
def bedf(c,rim,seed):
    def f():
        m=mesh.Mesh(); z=.42; w,l=.95,1.95
        for i in range(5): craft.member(m,(-l/2,-w/2+.1+i*.19,z-.16),(l/2,-w/2+.1+i*.19,z-.16),.18,.05,W,'board0')
        D.cushion(m,(-.18,0,z-.13),1.45,.95,.17,C,row='sacking',col=(.72,.62,.48),seed=seed,dent=.1,n=20,hem=True,slump=.5); D.cushion(m,(.66,0,z-.13),.55,.80,.20,C,row='sacking',col=(.80,.70,.55),seed=seed+1,n=14)
        D.fur(m,D.lying((-.35,0,z+.03),0,.95,seed=seed),F,(1.0,1.25),c,rim,seed,turn=.3); return m
    return f
if __name__=='__main__':
    s.draw('fu1',[bedf((.34,.22,.14),(.95,.86,.70),1),bedf((.45,.38,.32),(.9,.86,.8),2)],eye=(.35,-1,.75),gap=.5,size=(2000,900),skins=SK)
