from t1 import *; from lite import drape as D, wares; from sheets import weave, goods, field; import numpy as np, math
C=weave.stock('clothA'); SK['clothA']=(2.,(.5,.45,.35),10,.06); s.CUT.add('clothA'); SK['goodsA']=(2.,(.4,.3,.2),20,.2); GO=goods.Goods(heaps=('peach','greens','rice'),seed=1)
if not (s.OUT/'goodsA.png').exists(): q=goods.goods(GO); field.save(s.OUT,'goodsA',*q[:4]); (s.OUT/'goodsA_d.png').rename(s.OUT/'goodsA.png')
GS=wares.shelf(GO,'goodsA')
def M(f,*a,**k):
    def g(): m=mesh.Mesh(); f(m,*a,**k); return m
    return g
def rail(f):
    def g(): m=mesh.Mesh(); f(m); craft.turned(m,(-.15,0,1.9),(1,0,0),[(0,.025),(1.6,.025)],W,'beam0',8); return m
    return g
if __name__=='__main__':
    s.draw('cl1',[lambda:wares.sack('rice',GS),lambda:wares.pile(GS,R),M(D.sack,(0,0,0),C,tie=R,seed=1),M(D.sack,(0,0,0),C,tie=R,seed=2,full=.5,slump=.5),M(D.sack,(0,0,0),C,open_=True,seed=3),M(D.stack,(0,0,0),0.,C,tie=R,seed=2)],eye=(.2,-1,.35),gap=.18,size=(2600,620),skins=SK)
    s.draw('cl2',[M(D.bed,(0,0,.3),1.95,.95,C,stripes=[(.12,.22,(.85,.66,.3)),(.3,.34,(.2,.3,.3))]),M(D.bed,(0,0,.3),1.95,.95,C,col=(.30,.40,.42),seed=5),rail(lambda m:D.curtain(m,(0,0,1.9),(1.3,0,1.9),1.75,C,col=(.3,.38,.5),rings=R)),rail(lambda m:D.over(m,(.2,0,1.9),(1.1,0,1.9),.9,C,col=(.7,.35,.2),stripes=[(.7,.8,(.9,.8,.5))]))],eye=(.3,-1,.45),gap=.35,size=(2600,700),skins=SK)
