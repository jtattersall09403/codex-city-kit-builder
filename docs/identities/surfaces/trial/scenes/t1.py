import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[5]/'tools'))
import surfaces_proof as s; from pathlib import Path; from lite import cover, reed, craft, mesh; from sheets import fibre, wood
s.OUT=Path(__file__).resolve().parents[5]/'work/scratch/scenes'; s.OUT.mkdir(parents=True,exist_ok=True); P=[(0,0),(5,0),(5,3.6),(0,3.6)]
SK={k:(2.,(.5,.4,.3),12,.12) for k in ('reedA','fibA')}|{k:(2.,(.3,.2,.1),20,.25) for k in ('woodA','woodB','woodC')}; s.CUT|={'reedA','fibA'}
W=craft.Stock('woodA',wood.rows(),2.); A,R=fibre.stock('fibA'),fibre.stock('reedA')
def old(): m=mesh.Mesh(); cover.thatch_roof(m,P,1.,lambda d:d*1.05,A,gables=(1,3),wood=W); return m
def new(**k):
    def f(): m=mesh.Mesh(); cover.thatch_roof(m,P,1.,lambda d:d*1.05,R,gables=(1,3),wood=W,lay=reed.coat,rods=(.10,),**k); return m
    return f
if __name__=='__main__':
    s.draw('th1',[old,new(),new(age=.9,moss=.5,rag=1.5,patch=0)],eye=(.35,-1,.30),gap=.8,size=(2400,800),skins=SK)
    s.draw('th2',[new()],eye=(.5,-1,.25),size=(1600,1000),skins=SK)
