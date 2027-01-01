import sys; from h1 import *; from sheets import mire
MUD=mire.stock('mireA') ; SK['mireA']=(2.,(.2,.15,.1),14,.1)
CL=craft.Stock('riverA',dict(all=(.05,.5)),1.5,'stone')
def a(): m=mesh.Mesh(); H.ring(m,(0,0,0),.48,E,W,'riverA',size=.135,seed=4,stone_col=(.62,.59,.55),bed=CL); return m
def b(): m=mesh.Mesh(); H.ring(m,(0,0,0),.46,E,W,'riverA',size=.175,seed=4,stone_col=(.50,.48,.46),bed=CL,bed_col=(.60,.53,.45),boulders=True); return m
s.draw('hr',[a,b],eye=(.2,-1,.6),gap=.25,size=(1700,750),skins=SK)
