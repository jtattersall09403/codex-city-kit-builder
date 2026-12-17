from math import *
import json
from pathlib import Path
p=Path('survey/views.json');v=json.loads(p.read_text())
for b in json.load(open('survey/fleet.json')):
 if 'landing' not in b:continue
 x,y,z=b['centre'];a=b['yaw'];j=b['name'][-1]
 def cam(u,r,h):return [x+u*cos(a)-r*sin(a),y+u*sin(a)+r*cos(a),h]
 v['Slip'+j]=[cam(.132,7.661,4.288),cam(0,1.719,.594),26]
 v['Mooring'+j]=[cam(5.7,-5.676,3),cam(0,1.11,.761),31]
v['Canoe']=v['Mooring1'];v['Raft']=v['Mooring2'];p.write_text(json.dumps(v,indent=1))
v['Twin']=[[-109.22,8.336,3.19],[-99.776,11.583,2.419],37]
v['TwinFoot']=[[-103.081,10.809,2.587],[-99.74,11.716,2.23],26]
v['TwinBow']=[[-106.878,9.176,1.131],[-103,11.811,.897],28]
p.write_text(json.dumps(v,indent=1))
v.update(Quay=[[-86.65,-19.611,4.265],[-85.1,-8,4.879],23],Shop=[[-48.421,-11.489,4.265],[-47.617,-1,5.223],24],Customs=[[-86.166,-5.878,4.26],[-82.9,-5.283,3.811],29],Hoist=[[-84.969,-15.298,4.27],[-87.441,-12,5.079],22],Sign=[[-47.621,-3.983,4.382],[-45.445,-1.73,5.389],23],GaolHatch=[[96.91,29.155,14.874],[99,32,13.244],30],TwinStudy=[[-110.917,14.337,3.337],[-99.557,11.732,2.507],37])
p.write_text(json.dumps(v,indent=1))
v.update(Font=[[-49.746,-8.28,4.256],[-53.143,-10.198,3.967],32],Arc=[[-50.172,3.0,4.269],[-48.264,10,6.293],29],Steps=[[-50.048,-14.683,4.236],[-49.997,-4.64,5.311],25])
p.write_text(json.dumps(v,indent=1))
v.update(Rise=[[-7.8,-43.551,4.345],[-4.94,-26.641,8.231],26],Climb=[[-4.593,-28.327,8.274],[3.54,-15,12.11],25],Terraces=[[-212,-58.4,43],[-41,-8,12],65],Heights=[[-33,-131,41],[0,-6,13],47])
p.write_text(json.dumps(v,indent=1))
v.update(LookDown=[[2.757,-16.46,12.956],[-3.32,-26,6.882],27],Pivot=[[-5.1,-32.735,7.01],[-4,-27,6.823],22],Crown=[[3.436,-23.987,12.467],[-14.493,-17.347,10.4],23])
p.write_text(json.dumps(v,indent=1))
for h in json.load(open('survey/district.json'))['homes']:
 if not h.get('galleries'):continue
 x,y,z,a=h['galleries'][0]
 def near(u,d,b):return [x+d*sin(a)+u*cos(a),y-d*cos(a)+u*sin(a),z+b]
 n=h['name'].replace(' ','')
 v['Gallery'+n]=[near(1.722,5.86,-1.23),near(0,0,.23),34]
 v['Threshold'+n]=[near(-.71,1.31,1.667),near(.243,0,1.19),23]
 q=h['bays'][0];k=1 if n in ['Tenement27','Tenement25','Company'] else 0
 v['Street'+n]=[near(-3.2*k,6.842,-1.76),near(-3.2*k,.3,1),17]
p.write_text(json.dumps(v,indent=1))
v.update(Cloister=[[-50.304,-7.15,4.37],[-59.2,-6.94,4.586],31],CloisterLeft=[[-55.101,-6.363,4.27],[-57.988,-8.59,4.722],22],CloisterRight=[[-55.087,-7.63,4.27],[-57.658,-5.4,4.264],22],TempleRoof=[[-45.23,-10.483,18.945],[-58.821,-7.077,5.315],35])
p.write_text(json.dumps(v,indent=1))
v.update(Font=[[-50.114,-11.481,4.243],[-53.453,-13.384,4.1],27],Chapel=[[-48.841,-7.702,4.28],[-59.87,-7,4.771],27],Lily=[[-52.66,-7.241,4.303],[-53.876,-9.365,5.041],32],CloisterWalk=[[-53.11,-10.47,4.325],[-59.25,-10.416,4.291],25])
p.write_text(json.dumps(v,indent=1))

for h in json.load(open('survey/district.json'))['homes']:
 if h['name']!='Tenement 27':continue
 x,y,z,a=h['galleries'][0]
 def pt(u,d,b):return [x+u*cos(a)+d*sin(a),y+u*sin(a)-d*cos(a),z+b-.041]
 v.update(Finial=[pt(.772,1.341,1.481),pt(1.354,1.928,1.105),42],Lip=[pt(1.06,1.52,1.391),pt(1.354,1.93,1.21),61],EndCheck=[pt(1.277,1.723,1.721),pt(1.354,1.929,1.285),48])
 v.update(Newel=[pt(.43,1.036,1.627),pt(1.354,1.928,.951),45],ReturnRail=[pt(.66,1.339,1.427),pt(1.319,1.163,.811),31],Joint=[pt(.694,1.378,1.231),pt(1.308,1.91,1.146),56],Haunch=[pt(.074,3.707,-1.53),pt(1.184,1.137,-.368),39])
p.write_text(json.dumps(v,indent=1))
v.update(Footway=[[-12.92,42.105,4.186],[-23.482,39.711,4.664],24],Linen=[[-21.1,43.533,4.247],[-7.6,42.74,5.367],24],Herbs=[[13.33,43.588,4.267],[4.61,45.201,5.296],24],RowSky=[[-11.361,28.15,23.753],[-3,44.37,6],29],InnerQuay=[[-48.624,-10.434,4.262],[-47.53,2.625,5.628],24],CastleBank=[[60.283,-11.113,4.28],[58.435,-2.114,5.572],23],MarketTurn=[[-2.412,42.52,4.279],[.031,36.396,4.878],24])
p.write_text(json.dumps(v,indent=1))

v.update(StreetEdge=[[-21.23,41.32,4.27],[-10.632,38.04,4.343],24],Boot=[[-18.783,41.242,3.153],[-15,39.09,2.813],29])
p.write_text(json.dumps(v,indent=1))

v.update(RiseMerge=[[36.6,14.1,12.232],[33.4,24.5,11.644],25])
p.write_text(json.dumps(v,indent=1))

v.update(BathEntry=[[-43.84,35.616,4.286],[-41.24,29.1,5.138],20],ForgeEntry=[[-12.808,-42.662,4.26],[-19.068,-45.39,4.803],23],ForgeReturn=[[-17.54,-45.3,4.27],[-9,-42.35,4.645],23],LinenAlley=[[.31,41.83,4.307],[.1,35.43,4.25],20],Yards=[[-46.1,56.6,32.3],[-40.5,24.1,2.855],30])
p.write_text(json.dumps(v,indent=1))

v.update(ForgeEntry=[[-12.77,-45.364,4.347],[-19.7,-47.7,4.96],24],ForgeReturn=[[-18.22,-47.3,4.427],[-12.57,-42.7,4.318],22])
for k,x,y,z,a,g,*_ in json.load(open('atlas/city.json'))['layout']:
 if not k.startswith('Mark'):continue
 def at(u,r,h):return [x+u*cos(a)+r*sin(a),y+u*sin(a)-r*cos(a),z+h]
 for side,prefix in [(1,'Badge'),(-1,'Reverse')]:v[prefix+k[4:]]=[at(side*1.96,1.37,-.89),at(0,.667,-.503),38]
p.write_text(json.dumps(v,indent=1))
