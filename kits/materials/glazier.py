"""Crown glass, rolled lead and old brick. Height field units are mm."""
from surface_core import *
meta.update(json.load(open('materials/index.json')))
def window():
 x=u*7+.003*mid+.0013*fine
 y=v*4+.005*coarse+.002*mid
 p=x+y;q=x-y
 # Periodic per-lozenge variation. Uniform leading catches small highlights.
 i=np.floor(p);j=np.floor(q)
 seed=rng.normal(0,.132,(8,14)).astype('f')[(i-j).astype(int)%8,(i+j).astype(int)%14]
 d=np.minimum(.5-abs(fract(p)-.5),.5-abs(fract(q)-.5))*.199*1000
 pane=sat((d-5.4)*.62)
 ripple=noise(25,21)*.49+noise(68,55)*.113
 glass=1.177+seed*1.24+.092*ripple+.134*coarse-.168*runs-.067*mid
 lead=.61+.231*sat((3.7-d)/.85)+.046*mid
 h=4.3*(1-pane)+1.18*sat(1-d/5.4)+.774*ripple+2*seed+rock*.092
 tint=glass*pane+(1-pane)*lead
 out('quarry',(82,90,85),h,tint,1.62,158,(1-pane[:,:,None])*[3,-8,-11]+seed[:,:,None]*[-46,6,23])
def brick():
 X=u*10+mid*.008+fine*.004
 Y=v*26+mid*.013+fine*.01
 j=np.floor(Y).astype(int)%26
 X+=j%2*.5+rng.uniform(-.109,.109,26).astype('f')[j]
 a=np.floor(X).astype(int)%10
 dev=rng.normal(0,.113,(26,10)).astype('f')[j,a]
 edge=np.minimum((.5-abs(fract(X)-.5))/10,(.5-abs(fract(Y)-.5))/26)*3200
 edge-=chip*11+sat(-coarse-mid-1)*7
 core=sat((edge-4)/8)**.53
 raw=(.927+.083*coarse+.094*mid+.072*fine-.119*chip-.102*pits-.052*runs)
 remnant=sat((noise(5)*.74+noise(12)*.41+noise(29)*.169+.071*fine-.964+.107*mid)*13)
 clay=raw[:,:,None]*(1+dev[:,:,None])*[142,83,59]
 mortar=raw[:,:,None]*[127,109,90]
 c=clay*core[:,:,None]+mortar*(1-core[:,:,None])
 c=c*(1-remnant[:,:,None])+remnant[:,:,None]*raw[:,:,None]*[185,153,119]
 h=rock*1.15+core*(10.1+dev*18)-chip*3
 h=h*(1-remnant)+remnant*(15.5+.68*rock)
 out('brick',(1,1,1),h,np.zeros_like(u),3.2,37,c+lichen)
runs=noise(68,6)
window();brick()
Path('materials/index.json').write_text(json.dumps(meta,indent=1))
