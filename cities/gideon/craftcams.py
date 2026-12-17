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
 n=h['name'].replace(' ','')
 if not h.get('galleries'):
  # Rebind historical gallery close-ups to the present ground threshold.
  # Keep the original camera offset and historical evidence separate.
  if 'Threshold'+n not in v or not h.get('doors'):continue
  x,y,z,a=h['doors'][0]
  v.pop('Gallery'+n,None)
  def entry(u,d,b):return [x+d*sin(a)+u*cos(a),y-d*cos(a)+u*sin(a),z+b]
  v['Threshold'+n]=[entry(-.71,1.31,1.667),entry(.243,0,1.19),23]
  v['Facade'+n]=[entry(1.722,5.86,1.67),entry(0,0,2.2),34]
  v['Street'+n]=[entry(0,6.842,1.67),entry(0,.3,2.6),17]
  continue
 x,y,z,a=h['galleries'][0]
 v.pop('Facade'+n,None)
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

import register
cx,cy=register.place(104,34,'Giovesse')
def castle(e,f):return [[cx+x,cy+y,z] for x,y,z in [e,f]]
v.update(HamletEdge=[*castle([34,-37,31],[5,-8,16]),31],RuinJoint=[*castle([-2,-22,18.17],[-12.74,-13.6,17.82]),33],Fell=[*castle([-8,-27,15.14],[-13,-14,16.18]),24])
p.write_text(json.dumps(v,indent=1))

v.update(ArcCorner=[[-49.6,-17.9,17.73],[-40.2,-7.81,6.4],22],Merchants=[[-48,-15,4.27],[-43,-7.12,5.72],22],GuildRoad=[[-40,39,17],[-56.6,31,7.47],26],Ward=[[65,-7,18.7],[53,6,6.87],26],BankGate=[[60.5,6.38,4.24],[56.33,12.427,5.36],22],BathSky=[[-64.38,42.77,26.47],[-39.17,24.87,6.77],31],NorthBank=[[-35.4,34.2,15.04],[-29,46,6.17],23],NorthTurn=[[-43.02,36.5,4.25],[-33.32,42.31,5.613],24])
p.write_text(json.dumps(v,indent=1))

v.update(ScriptBack=[[-21,34.47,4.14],[-10,34.91,4.272],20],OverPass=[[.21,39.925,4.278],[-.65,36.495,4.528],22])
p.write_text(json.dumps(v,indent=1))

v.update(ArenaStudy=[[-71.44,-39.724,10.57],[-57,-40,5.638],34],ArenaDoor=[[-65.72,-39.37,4.237],[-57.35,-40.169,4.857],26],ArenaEdge=[[-60.843,-34.299,4.244],[-58.4,-39.71,4.568],22],ArenaRoof=[[-64.764,-58.68,21.96],[-51.59,-40.55,5.17],27])
p.write_text(json.dumps(v,indent=1))

v.update(Giovesse=[*castle([-44,-67,44],[0,0,21]),34],HamletEdge=[*castle([48,-59,29],[0,-5,20]),31],RuinJoint=[*castle([-8,-20,17.43],[-19.1,-13.6,18.31]),33],Fell=[*castle([-14,-28,15.14],[-19,-14,18.87]),24],GaolHatch=[*castle([-6.6,-4.72,19.68],[-5.09,-1.886,18.08]),28],Huddle=[*castle([1,-41,17.4],[0,-8,21]),24],Spread=[[31,-105,92],[54,20,7],33])
p.write_text(json.dumps(v,indent=1))
v.update(Overland=[[76,-186,132],[88,54,8],35],RidgeSight=[[43,36,21],[126,78,20],28],FortLanding=[*castle([-4,-24.2,14.87],[0,-18,15.31]),23],OldRoad=[[61.21,58.37,5.28],[83,68.33,9],29])
p.write_text(json.dumps(v,indent=1))

line=json.load(open('survey/district.json'))['roads']['Castle Road']
def over(q,h=1.66):return [*q[:2],q[2]+h]
v.update(Bend=[over(line[-4]),over(line[-1],3.2),24],RuinRoad=[[96,-47,89],[91,58,3],33],HamletSteps=[*castle([8.8,-26,16],[1,-14,16]),32])
p.write_text(json.dumps(v,indent=1))

v.update(Huddle=[*castle([-15.73,-22.93,15.031],[-9.81,-15.48,15.81]),20],HighHuddle=[*castle([-26,-40,29],[-10,-16,16]),38],ReedCourt=[*castle([-11.27,-21.4,14.908],[-11.91,-14.99,15.089]),25],Rake=[*castle([-13.46,-18.44,15.67],[-14.98,-15.37,16.37]),32],GableTurn=[*castle([-11.12,-18.87,14.91],[-6.03,-17.57,15.053]),29])
p.write_text(json.dumps(v,indent=1))
# Public palace approach, fountain, underside and pavement turns.
v.update({
 "Promenade": [
  [
   -30.698,
   1.645,
   13.117
  ],
  [
   -26.095,
   11.737,
   14.136
  ],
  19
 ],
 "PalaceFont": [
  [
   -28.731,
   6.566,
   12.913
  ],
  [
   -24.747,
   8.519,
   13.076
  ],
  26
 ],
 "CoveredWalk": [
  [
   -25.835,
   8.652,
   13.024
  ],
  [
   -26.096,
   16.733,
   13.329
  ],
  19
 ],
 "Hopper": [
  [
   -30.778,
   7.886,
   13.199
  ],
  [
   -24.6,
   12.375,
   18.624
  ],
  22
 ],
 "Tessera": [
  [
   -30.314,
   5.782,
   12.63
  ],
  [
   -28.918,
   7.432,
   11.313
  ],
  34
 ],
 "PromenadeReturn": [
  [
   -29.492,
   23.402,
   12.996
  ],
  [
   -27.625,
   10.196,
   14.36
  ],
  20
 ]
}
)
p.write_text(json.dumps(v,indent=1))

v.update({'WatchwalkWalk': [[-80.31, -15.177, 19.27], [-80.51, -7.52, 19.566], 23], 'WatchwalkEstuary': [[-112.31, -15.7, 1.95], [-80, -8.5, 17.39], 56], 'WatchwalkStudy': [[-87.53, -22.48, 20.663], [-80.947, -11.777, 19.413], 29], 'WatchwalkRoof': [[-85.86, -19.879, 24.44], [-80.823, -14, 21.408], 36], 'WatchwalkOrders': [[-85.273, -15.762, 19.88], [-81.29, -13.17, 19.469], 35], 'WatchwalkTurn': [[-79.642, -20.344, 17.958], [-80.105, -15.38, 19.308], 23]})
p.write_text(json.dumps(v,indent=1))

# Records Court, plaza and castle ward
v.update({'AtCourt': [[18.9, -11.857, 13.299], [19.512, -4.931, 14.152], 29], 'Writs': [[17.411, -6.345, 14.221], [17.395, -4.858, 14.313], 21], 'CourtBell': [[18.948, -6.154, 14.44], [19.105, -4.965, 14.532], 30], 'CourtCrest': [[22.03, -14.61, 20.168], [21, -7.31, 20.338], 44], 'WardBase': [[123.374, 81.782, 20.097], [125, 84.18, 19.087], 33], 'IronDog': [[124.413, 83.47, 20.337], [124.867, 84.18, 19.631], 42], 'WhiteStone': [[13.793, -52.863, 4.49], [15.16, -51.542, 3.547], 32], 'Recurved': [[16.984, -49.253, 6.998], [15.16, -48, 5.995], 39], 'LostCourt': [[18.553, -46.993, 4.197], [21.492, -52.2, 4.033], 19], 'CourtLeaf': [[21.065, -7.458, 14.191], [21, -4.81, 14.174], 22], 'CourtBay': [[20.62, -5.93, 14.226], [17.535, -4.96, 14.23], 26], 'CourtSteps': [[21.24, -13.39, 12.906], [20.65, -7.129, 12.746], 24], 'CourtFoot': [[18.422, -5.725, 13.452], [17.86, -4.877, 13.414], 29], 'RailPins': [[17.814, -5.274, 13.798], [17.62, -4.893, 13.693], 27], 'CourtSeal': [[17.281, -5.623, 14.793], [17.395, -4.9, 14.908], 36], 'CourtHood': [[17.979, -5.516, 14.504], [17.905, -4.9, 14.452], 16], 'WardStone': [[125.641, 79.396, 19.624], [124.819, 84.18, 18.935], 24]})
p.write_text(json.dumps(v,indent=1))

# Keep fittings in their own section for street-level inspection.
ledger=Path('survey/ground-dressing.json')
if ledger.exists():
 fittings=json.loads(ledger.read_text())['placements']
 for name,kind,zone in [('CompanyBed','DrainShell','Company lane'),('FishBed','QuayScupper','Fish court'),('WheelBed','RubStone',''),('IronBed','CoverRound','')]:
  r=next((o for o in fittings if o['key']==kind and zone in o['zone']),None)
  if r is None:
   v.pop(name,None)
   continue
  x,y,z,a=r['pose']
  def view_local(l,h,d):
   return [x+l*cos(a)-d*sin(a),y+l*sin(a)+d*cos(a),z+h]
  v[name]=[view_local(.69,1.22,-1.32),view_local(.02,.08,.14),39]
p.write_text(json.dumps(v,indent=1))
