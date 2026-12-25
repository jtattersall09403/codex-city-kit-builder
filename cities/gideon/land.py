"""Survey, graded roadbeds and a disposable height-field for composition."""
from fabric import *
import register
from scipy.ndimage import minimum_filter,gaussian_filter,distance_transform_edt,map_coordinates
import shapely as sh
from PIL import Image,ImageDraw
from landform import transplant,curtain_support,hold_foot
plan=json.load(open('survey/plan.json'))
def loc(p):return ((p[0]-663)*600/1280,(542-p[1])*600/1259)
x0,y1=loc([0,0]);x1,y0=loc(plan['pixels'])
wall=plan['wall'];wall[5]=[55,-38];gates={int(k):v for k,v in plan['gates'].items()}
roads=plan['roads']
def geometry():
 for k,p in plan['external'].items():
  if k!='north':roads[k]=[[*loc(i),2.6] for i in p]
 roads['east'][-1]=[75.2,-44.4,2.6]
 roads['Blackwood Way'][-2:]=[[55,-38,2.6],roads['east'][-1]]
 roads['Castle Road'][0]=[43,-36,2.6]
 # The east landing was surveyed at (103, -42). The river it must clear is wider than
 # the first survey drew, so the plan extends the span along the same axis.
 a,b=np.array(roads['east'][-1][:2]),np.array([103,-42.]);b+=(b-a)/np.linalg.norm(b-a)*plan.get('spans',{}).get('East Bridge',{}).get('extend',0)
 roads['east'][-2]=[*b.round(3).tolist(),2.6]
 # Drop any drawn station the longer span has overtaken, up to the Watch fork,
 # and run straight off the seat before the road turns north-east.
 roads['east'][6:-2]=[p for p in roads['east'][6:-2] if p[0]>b[0]+10]+[[*(b+(b-a)/np.linalg.norm(b-a)*4).round(3).tolist(),2.6]]
 roads['south'][:2]=[[-1.46,-85.53,2.6],[-9.38,-90.26,2.6]]
 roads['Blackwood Way'][0]=roads['south'][0]
 roads['North Rise'][4:9]=[[33,26,11.3],[23,30,11.3],[-15,30,11.3],[-27.9,26.5,11.3],[-29.6,5,11.3]]
 roads['North Rise'][9]=[-28.4,-14.7,11.3]
 roads['North Rise'][11]=[28,-14.4,11.3]
 roads['North Rise'][5]=[22,32,11.3]
 # Reach the plateau before the ramp starts to share a tread with the inner return.
 roads['North Rise'][3:4]=[[39,11,9.967],[36,18.5,11.3]]
 # Two streets part at one height. The rise stays level until its pavement is clear of Blackwood Way's and then
 # climbs evenly; begun at the fork itself, one pavement stood 0.8 m over the other where they met.
 roads['North Rise'][1:2]=[[33.27,-27.25,2.6],[39,-21,4.12]]
 roads['Castle Road'][3:5]=[[57,20,2.6],[42,34,2.6],[42,40,2.6],[48,46,2.6]]
 roads['Quayside'][-1]=[42,40,2.6]
 # The map's northern trace supplies just the gate departure. One approach
 # grades across the saddle into the hamlet. Keep its final junction stationary.
 roads['Castle Road'][-1]=[*loc(plan['external']['north'][0]),3.4]
 roads['Giovesse']=[[81.8,7.892,13.2],[88.16,7.33,13.2],[95,7.45,13.2],[99,9.42,13.2],[104,12.8,13.2],[104,14.4,13.2],[104,24,18.0],[104,29,18.0]]
 # Fixed elevation landings at both intersections and through the turn.
 p,q,r=map(np.array,roads['Triumph'])
 def offset(p,q,d):
  v=q-p;return [*(p[:2]+d*v[:2]/np.linalg.norm(v[:2])),p[2]]
 roads['Triumph']=[list(p),offset(p,q,3.156),offset(q,p,1.637),list(q),offset(q,r,1.62),offset(r,q,3.537),list(r)]
 roads['Bath approach']=[[-44.93,28.59,2.6],[-48.39,33.24,2.6]]
 roads['Forge approach']=[[-17.22,-47.36,2.6],[-14.57,-44.62,2.6],[-7,-42,2.6]]
 register.align(roads)
 gate=np.array(roads['Castle Road'][-1]);base=np.array(roads['Giovesse'][0])
 forward=base[:2]-gate[:2];perp=np.array([-forward[1],forward[0]])/np.linalg.norm(forward)
 for t,lift in [(.221,6.73),(.427,9.47),(.626,8.06),(.803,3.274)]:
  q=gate+t*(base-gate);q[:2]+=lift*perp
  roads['Castle Road'].append(q.tolist())
 roads['Castle Road'].append(base.tolist())
 assert 'north' not in roads and roads['Castle Road'][-1]==roads['Giovesse'][0]
 roads['Common entry']=[[*register.place(x,y,'Giovesse'),13.2] for x,y in [(92,7.397),(92,10),(92,13.8)]]
 # A garrison track leaves the east road for the South Watch. Levels follow in field().
 wx,wy=register.place(139.21875,-171.5647,'Watch')
 roads['Watch track']=[[*roads['east'][5][:2],2.6],[147.5,-52,2.6],[146,-82,2.6],[146,-100,2.6],[146+(wx-139.21875)*.5,-140+(wy+171.5647)*.5,2.6],[wx+4.8,wy+21.6,2.6],[wx+2.4,wy+9.2,2.6]]
crossings={}
def outbound(ground):
 # Routes beyond the gates take their levels, spans and landings from the
 # ground they meet. The two surveyed crossings at the walls stay declared.
 import roadway
 crossings.clear()
 way=roads['Blackwood Way']
 def watch(done):
  # The track leaves square from the kerb of the east road and turns south after 7 m.
  # A deck begun on the centreline, or running beside the falling carriageway, would stand proud of it.
  line=done['East Road']['stations'];fork=min(line,key=lambda p:math.dist(p[:2],roads['Watch track'][0][:2]))
  i=line.index(fork);axis=unit(np.subtract(line[min(i+1,len(line)-1)][:2],line[max(i-1,0)][:2]))
  square=np.array([-axis[1],axis[0]]);square*=np.sign(square@np.subtract(roads['Watch track'][1][:2],fork[:2]))
  head=[[*(np.array(fork[:2])+square*d).round(3).tolist(),2.6] for d in (width('east')/2,width('east')/2+7)]
  return dict(line=head+roads['Watch track'][1:],width=width('Watch track'),start=fork[2],end=7.143,dry=1.5)
 routes={
  # The gate jambs close the near parapets and the south road turns across the far seat.
  'Causeway':dict(span=(way[1],way[0],'deck',(False,False))),
  'East Bridge':dict(span=(roads['east'][-1],roads['east'][-2])),
  # The east road settles outward from its bridge seat; the fill holds the first 16 m.
  'East Road':dict(line=roads['east'][-2::-1],width=width('east'),start=2.6,dry=1.5,fill=[(0,16)]),
  # The south road is a dyke through the shallows with two sluices for the tide.
  'South Road':dict(line=roads['south'],width=width('south'),start=2.6,dry=1.5,spans=[{'from':a,'to':a+12,'kind':'deck'} for a in (87,197)]),
  'Watch Track':watch}
 done=roadway.survey(routes,ground)
 for name,route in done.items():crossings[name]=route['crossings']
 roads['east'][:-1]=done['East Road']['stations'][::-1]
 roads['south']=done['South Road']['stations']
 roads['Watch track']=done['Watch Track']['stations']
def cheek():
 # The run of North Rise whose west shoulder is retained above the level yard.
 return roads['North Rise'][:4]
def rising():
 # The same run with the climb to the plateau. Its east shoulder is retained from the foot to the terrace wall.
 return roads['North Rise'][:6]
def width(k):
 return {'Blackwood Way':5.7,'North Rise':4.9,'Triumph':5.1,'east':5.2,'south':4.7,'Common entry':2.455,'Giovesse':3.7,'Bath approach':2.73,'Forge approach':3.05}.get(k,3.8)
def dist(x,y,p,q):
 a,b=p[:2];u,v=q[0]-a,q[1]-b
 t=np.clip(((x-a)*u+(y-b)*v)/max(.00001,u*u+v*v),0,1)
 return np.hypot(x-a-t*u,y-b-t*v),t
def grade(x,y):
 mind=1e6;nearest=0
 for k,line in roads.items():
  for p,q in zip(line,line[1:]):
   d,t=dist(x,y,p,q);d-=width(k)*.5
   nearest=np.where(d<mind,p[2]+(q[2]-p[2])*t,nearest);mind=np.minimum(mind,d)
 return mind,nearest
def field(pads,retaining=(),*,support=None,foot=None):
 n=1201
 def mask(polys):
  im=Image.new('L',(n,n));d=ImageDraw.Draw(im)
  for poly in polys:d.polygon([((x-x0)*2,(y1-y)*2) for x,y in poly],fill=1)
  return np.asarray(im)
 def signed(m):return (distance_transform_edt(m)-distance_transform_edt(1-m))*.5
 y,x=np.mgrid[y1:y0:n*1j,x0:x1:n*1j]
 rnd=np.random.default_rng(918)
 def noise(s):return gaussian_filter(rnd.normal(size=x.shape),s)*s*3.44
 detail=noise(2.5)
 shoreline=signed(mask([[loc(p) for p in poly] for poly in plan['land']]))
 city=signed(mask([wall]))
 # Metres outside the built curtain axis, for the bank held at its foot.
 beyond=-signed(mask([foot])) if foot is not None else None
 # Open each surveyed reach that a planned span has to clear. A reach is one ring or a list of rings.
 for span in plan.get('spans',{}).values():
  if span.get('reach'):
   rings=span['reach'];rings=rings if np.ndim(rings[0][0]) else [rings]
   shoreline=np.minimum(shoreline,-signed(mask(rings)))
 # keep channel clear beside the port
 shoreline=np.maximum(shoreline,city+1)
 shoreline=np.minimum(shoreline,np.where((x<-77)&(y>-41)&(y<33),x+79.,999))
 # wet edges and two sinuous mud ridges just above the tidal datum
 shoreline=np.minimum(shoreline,np.where((x<-80)&(x>-176)&(y>-52)&(y<77),-7.,999))
 # West of the town the dug harbour ends on open marsh. Its floor rises there over about twelve metres, as a bank does, not as a cut face.
 out=np.minimum(np.hypot(np.maximum(-176-x,0),np.maximum(np.maximum(y-77,-52-y),0)),np.maximum(np.maximum(y-33,-41-y),0))
 shoreline=np.minimum(shoreline,np.where(x<-110,-7+out*(1+.12*np.sin(x*.21+y*.17))+.6*detail+np.maximum(x+116,0)*2,999))
 for cx,cy,rx,ry in [(-155,47,6,23),(-139,10,4,16),(-126,50,2,6),(-162,1,3,8)]:
  d=np.hypot((x-cx+2*np.sin(y*.19))/rx,(y-cy)/ry)
  shoreline=np.maximum(shoreline,1.37-d**2*1.8+detail*.54)
 inlet=np.hypot((x+5)/58,(y+80)/10)
 shoreline=np.minimum(shoreline,np.where((x>-83)&(x<60)&(y<-58)&(y>-121),np.minimum((inlet-1)*9,np.maximum(y+65,5.5+np.sin(x*.2)*2.33))+.74*detail,999))
 shoreline=np.minimum(shoreline,np.where((x<-33)&(x>-113)&(y<-43)&(y>-80),-y-72+np.sin(x*.16)*2+detail*.69,999))
 z=np.clip(shoreline*.42,-3.6,2.02)+.28*detail+.58*noise(13)+.038*noise(.82)
 z+=np.clip((x-105)/17,0,4)*np.clip(shoreline*.24,0,1)
 # The project registration moves the South Watch; its bank travels with it. The disc is the
 # terrain-delta site file's moved site (45 m about the surveyed pin), so the patch and the build agree.
 moved=json.load(open('plans/terrain-delta.json'))['moved']
 z=transplant(z,x,y,register.place(*loc(plan['pins']['SouthWatch']),'Watch'),register.offset('Watch'),origin=(x0,y1),radius=moved['radius'])
 # Extra gate returns support paving only. Preserve the shore, tidal
 # channels and hill mask. Road beds and existing surveyed pads still win.
 floor=city>-.6
 if support is not None:
  # Keep a metre free for the blur kernel behind the x=-80 channel edge.
  floor|=(mask([support])>0)&(x>-79.)
 z=np.where(floor,2.367+.048*detail,z)
 core=mask([[(-30,-14),(-10,-19),(25,-16),(34,0),(34,25),(19,31),(-24,32),(-32,17)]])
 z=np.maximum(z,np.clip(11.14+signed(core)*.67,0,11.14)+.16*detail-22*(city<0))
 for cx,cy,z0,r in [(*register.place(104,34,'Giovesse'),13.12,30.1),(*register.place(139.21875,-171.5647,'Watch'),7.04,10)]:
  z=np.maximum(z,z0-.61*np.maximum(0,np.hypot(x-cx,y-cy)-r)+.07*detail)
 for polygon,level in pads:
  X,Y,X2,Y2=polygon.bounds
  i=slice(max(0,int((y1-Y2-8)*2)),min(n,int((y1-Y+8)*2)))
  j=slice(max(0,int((X-x0-8)*2)),min(n,int((X2-x0+8)*2)))
  d=sh.distance(sh.points(x[i,j],y[i,j]),polygon)
  blend=np.clip(1-(d-.55)/3.3,0,1)
  z[i,j]+=blend*(level-.143-z[i,j])
 outbound(lambda u,v:map_coordinates(z,[(y1-np.asarray(v))*2,(np.asarray(u)-x0)*2],order=1,mode='nearest'))
 # confine expensive roadbed evaluation to its corridor
 md=np.full_like(z,999.);height=z.copy()
 for k,line in roads.items():
  for p,q in zip(line,line[1:]):
   i=slice(max(0,int((y1-max(p[1],q[1])-10)*2)),min(n,int((y1-min(p[1],q[1])+10)*2)))
   j=slice(max(0,int((min(p[0],q[0])-x0-10)*2)),min(n,int((max(p[0],q[0])-x0+10)*2)))
   d,t=dist(x[i,j],y[i,j],p,q);d-=width(k)*.5
   height[i,j]=np.where(d<md[i,j],p[2]+(q[2]-p[2])*t,height[i,j])
   md[i,j]=np.minimum(md[i,j],d)
 # Broad road embankment on the upland, retaining the tidal channels.
 cx,cy=register.place(104,34,'Giovesse')
 collar=np.maximum(0,md-.74)
 bank=(x>55)&(y>39)&(shoreline>1)&(city<-2)
 z=np.where(bank,np.maximum(z,height-.18-collar*.565+.09*detail),z)
 # Match both sidewalks before feathering into the hillside.
 z=np.where(bank,np.minimum(z,height-.115+np.maximum(0,md-1.65)*.765),z)
 blend=np.clip(1-(md-.57)/3.6,0,1)
 import roadway
 bridge=roadway.channel(x,y,[k for found in crossings.values() for k in found])
 z+=blend*(height-.103-z)*(~bridge)
 z[bridge]=np.minimum(z[bridge],-1.47+.07*detail[bridge])
 # The foot of the steep rise and the two concave lane joins need independent anchoring.
 for k in ['Triumph','North Rise','east']:
  for q in roads[k]:
   radius=width(k)*.5
   if k=='east' and q[0]<roads['east'][-2][0]+2:continue
   d=np.hypot(x-q[0],y-q[1]);mask=(d<radius+.73)&(abs(height-q[2])<.8)&(~bridge)
   z[mask]=np.maximum(z[mask],height[mask]-.124)
 # Soil above the South Watch conduit, tapered clear of the eastern
 # flight, the return path and the separate hatch seating.
 wx,wy=register.place(139.21875,-171.5647,'Watch')
 cover=np.clip((2.1-np.maximum(abs(x-wx-17)-2.5,0))/2.1,0,1)*np.clip((4.39-abs(y-wy))/1.14,0,1)
 z+=.38*cover*cover*(3-2*cover)
 z=gaussian_filter(z,.51)
 # Uphold the road shoulder through the join on the steep rise.
 z=np.where((md<.2)&(~bridge),np.maximum(z,height-.112),z)
 # Continuous upper envelope at a shared switchback. Preserve the steeper lane on the concave corner.
 for line in roads.values():
  for p,q in zip(line,line[1:]):
   if p[2]==q[2] and p[2]<6:continue
   i=slice(max(0,int((y1-max(p[1],q[1])-2)*2)),min(n,int((y1-min(p[1],q[1])+2)*2)))
   j=slice(max(0,int((min(p[0],q[0])-x0-2)*2)),min(n,int((max(p[0],q[0])-x0+2)*2)))
   d,t=dist(x[i,j],y[i,j],p,q)
   z[i,j]=np.where((d<1.127)&~bridge[i,j],np.maximum(z[i,j],p[2]+(q[2]-p[2])*t-.097),z[i,j])
 # Excavate only on the exposed side of the actual supporting masonry.
 for u,v,b,a,length in retaining:
  i=slice(int(2*(y1-v-13)),int(2*(y1-v+13)))
  j=slice(int(2*(u-x0-13)),int(2*(u-x0+13)))
  dx=x[i,j]-u;dy=y[i,j]-v
  along=dx*cos(a)+dy*sin(a);outward=dx*sin(a)-dy*cos(a)
  local=(abs(along)<length/2+.69)&(outward>-.338)&(outward<10.9)&((md[i,j]>1.026)|(height[i,j]<3)|((outward<2.9)&(outward>.05)&(abs(along)<length/2+.3)))
  new=2.456+.021*detail[i,j]+np.clip((outward-9)*.7,0,1)*1.33
  away=np.minimum(abs(along)-length*.5,0)
  z[i,j]=np.where(local,np.minimum(z[i,j],new),z[i,j])
 # The lower North Rise stands on a cheek wall where it passes the court and the hill walk.
 # Hold the yard at the wall foot rather than feather an earth wedge up to the shoulder.
 for p,q in zip(cheek()[:-1],cheek()[1:]):
  d,t=dist(x,y,p,q)
  west=(q[0]-p[0])*(y-p[1])-(q[1]-p[1])*(x-p[0])>0
  low=west&(t>0)&(t<1)&(md>1.25)&(d<width('North Rise')/2+6)&(z<p[2]+(q[2]-p[2])*t)
  z=np.where(low,np.minimum(z,2.456+.021*detail),z)
 # East of the rise the core hill came down to the lanes as one bank across the custody house and the toll court.
 # The town stands level there: the rise has a wall on that side too, and the terrace wall takes over at its head.
 east=sh.LineString(np.array(rising())[:,:2]).buffer(-13,single_sided=True,join_style='mitre');sh.prepare(east)
 low=sh.contains_xy(east,x,y)&(md>1.25)&(city>-.6)
 z=np.where(low,np.minimum(z,2.456+.021*detail),z)
 for p,q in [(roads['Triumph'][1],roads['Triumph'][2]),(roads['Triumph'][4],roads['Triumph'][5])]:
  d,t=dist(x,y,p,q)
  h=p[2]+(q[2]-p[2])*t
  z=np.where(d<3.187,np.minimum(z,h-.196),z)
  # The side beyond the cheek drops to the lower building pad.
  if p[2]<3:
   z=np.where((d>2.11)&(d<4.38)&(t>.073)&(t<.99),np.minimum(z,2.438),z)
 # Clear the two outer vaults without removing the core supporting the stair.
 flight=roads["Triumph"][1:6]
 along=np.minimum.reduce([dist(x,y,p,q)[0] for p,q in zip(flight,flight[1:])])
 z=np.where((along>.63)&(along<8.52)&(y < -19.26),np.minimum(z,2.455+.016*detail),z)
 # Land is stepped under the outer masonry so the rear of a hut cannot inherit the keep's level.
 cx,cy=register.place(104,34,'Giovesse')
 outer=(np.abs(x-cx)<24)&(y>cy-19.8)&(y<cy+20)
 fort=(np.abs(x-cx)<19.22)&(y>cy-10.19)&(y<cy+16.55)
 slope=13.07+np.clip(y-cy+19.6,0,9.6)*.5
 z=np.where(outer,np.where(fort,17.862,np.where((np.abs(x-cx)<2.06)&(y<cy-9),slope,13.076)),z)
 # At angled junctions a neighbouring strip can push soil above the lower branch.
 z=np.where(bank&(md<1.55),np.minimum(z,height-.145),z)
 under=(np.abs(x-cx+10.91)<7.26)&(np.abs(y-cy+18.73)<5.6)
 z=np.where(under,np.minimum(z,13.079),z)
 for p,q in zip(roads['Castle Road'][6:],roads['Castle Road'][7:]):
  d,t=dist(x,y,p,q)
  z=np.where(d<2.95,np.minimum(z,p[2]+t*(q[2]-p[2])-.115),z)
 # The curtain stands at 2.6 m with its plinth top at 2.94 m and the plinth face 1.14 m out from the
 # axis. Natural bank above that rode up the ledge to the wall face. Hold it 0.15 m below the plinth
 # top to 1.45 m out and let it climb back at 0.6 beyond. Roads keep their own beds.
 if foot is not None:
  z=hold_foot(z,beyond,top=2.79,face=1.45,keep=(md<=2)|bridge)
 # No graded crease may stand through an outbound carriageway or its shoulders.
 # The east gate apron beyond the tower faces counts as part of its outbound route.
 ways=[(roads[k],width(k)) for k in ('east','south','Watch track')]+[(roads['Blackwood Way'][-2:],width('Blackwood Way'))]
 # Its paved corner against the south tower reaches a metre past the shoulder for the first 3 m.
 a,b=np.array(roads['Blackwood Way'][-2:]);ways.append(([a.tolist(),(a+(b-a)*3/math.dist(a[:2],b[:2])).tolist()],7.7))
 for line,w in ways:z=roadway.bed(x,y,z,line,w)
 # The streets inside the walls are laid on the level of the nearest one. Yard paving stands .047 over this
 # ground, so the ground keeps a hand below every carriageway and footway; the great stair has its own bed.
 inner=np.minimum.reduce([dist(x,y,p,q)[0] for p,q in zip(flight,flight[1:])])>4.2
 # The natural bank stands higher than the yards along the east and south wall. It stops under the masonry: smoothed
 # across the wall's axis it came through the inner face as a ramp of paving, worst by the Coach Gate.
 if foot is not None:z=np.where((beyond<.3)&(beyond>-5)&(md>1.6)&~bridge,np.minimum(z,2.456+.021*detail),z)
 street=(city>-.6)&inner&~bridge
 z=np.where((md<1.6)&street,np.minimum(z,height-.125),z)
 # At a fork the paving runs straight from one level to the other: under it the lower one of a pace round rules.
 z=np.where((md<.9)&street,np.minimum(z,minimum_filter(np.where(md<1.6,height,99.),5)-.125),z)
 from ground import surface
 surface(z,city,md,x0,y1)
 Image.fromarray(np.uint16(np.clip((z+12)/40,0,1)*65535)).save('survey/height.png')
 np.save('survey/height.npy',z.astype('f'))
 def survey(x,y):return map_coordinates(z,[(y1-y)*2,(x-x0)*2],order=1,mode='nearest')
 def sample(x,y):
  # The half-metre survey cannot turn up a wall face .55 m out from the parapet's line: the bank began to climb in front of it
  # and stood through the stone in points. The first hand inside the masonry keeps the level outside.
  h=survey(x,y);X,Y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
  for u,v,_,a,length in retaining:
   dx,dy=X-u,Y-v;out=dx*sin(a)-dy*cos(a);m=(abs(dx*cos(a)+dy*sin(a))<length/2+.06)&(out>.24)&(out<.85)
   if m.any():h=np.where(m,np.minimum(h,survey(X+(.85-out)*sin(a),Y-(.85-out)*cos(a))),h)
  return h
 sample.seats=retaining
 sample.foot=foot
 sample.routes=ways
 return sample
def triangulation(sample,lod):
 # Adaptive sampling tightly follows streets and water edges.
 from scipy.spatial import Delaunay
 def grid(l,r,b,t,k):
  return np.mgrid[l:r:complex(0,1+round((r-l)/k)),b:t:complex(0,1+round((t-b)/k))].reshape(2,-1).T
 g=grid(x0,x1,y0,y1,4);h=grid(-138,145,-120,117,1.25 if not lod else 2)
 dx,dy=register.offset('Watch');w=grid(113+dx,167+dx,-202+dy,-148+dy,1.5)
 cx,cy=register.place(104,34,"Giovesse");c=grid(cx-36,cx+36,cy-33,cy+32,.75)
 pts=np.unique(np.round(np.vstack([g,h,w,c]),6),axis=0)
 # Tighten the mesh at every cut. A metre-wide diagonal from the high side pierced the back lanes.
 if hasattr(sample,'seats'):
  samples=[]
  for u,v,z,a,L in sample.seats:
   t,h=np.meshgrid(np.linspace(-L*.5-.31,L*.5+.31,14),np.arange(-1.34,1.24,.177))
   samples.append(np.stack((u+t*cos(a)+h*sin(a),v+t*sin(a)-h*cos(a)),2).reshape(-1,2))
  if samples:pts=np.unique(np.vstack([pts,np.round(np.vstack(samples),5)]),axis=0)
 # Follow each outbound roadbed, both shoulders and the wall line beyond the fine city grid.
 import roadway
 # Under a retained shoulder the yard steps down just inside the wall face, never across it.
 line=np.asarray(cheek());q,n=roadway.along(line,np.arange(0,roadway.chain(line)[-1],.75 if not lod else 3.))
 w=width('North Rise')/2
 pts=np.unique(np.vstack([pts,*[np.round(q[:,:2]+n*o,4) for o in (w+1.2,w+1.3,w+1.5,w+2.1,w+2.8)]]),axis=0)
 line=np.asarray(rising());q,n=roadway.along(line,np.arange(0,roadway.chain(line)[-1],.75 if not lod else 3.))
 pts=np.unique(np.vstack([pts,*[np.round(q[:,:2]-n*o,4) for o in (w+1.2,w+1.3,w+1.5,w+2.1,w+2.8)]]),axis=0)
 # Follow the curtain foot so the held bank is not bridged by the coarse grid.
 if getattr(sample,'foot',None) is not None:
  line=np.asarray([*sample.foot,sample.foot[0]],float);q,n=roadway.along(line,np.arange(0,roadway.chain(line)[-1],1. if not lod else 3.))
  pts=np.unique(np.vstack([pts,*[np.round(q[:,:2]+n*o,4) for o in (-1.6,-1.2,1.2,1.6,2.2,3.)]]),axis=0)
 for line,w in getattr(sample,'routes',()):
  line=np.asarray(line);q,n=roadway.along(line,np.arange(0,roadway.chain(line)[-1],1.5 if not lod else 3.))
  offsets=np.r_[0,w/2-.02,w/2+.02,w/2+1.36,w/2+2.1,w/2+3.2,w/2+4.6]
  pts=np.unique(np.vstack([pts,*[np.round(q[:,:2]+n*o*s,4) for o in offsets for s in (-1,1)]]),axis=0)
 tr=Delaunay(pts).simplices
 p=np.column_stack([pts,sample(*pts.T)])[tr]
 return p
def terrain(f,sample):
 p=triangulation(sample,f.lod)
 mx,my,mz=p.mean(axis=1).T
 rock=np.abs(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,2])
 for mat,part in [('silt',(mz>-15))]:
  v=p[part]
  norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);norm/=np.maximum(1e-9,np.linalg.norm(norm,axis=1)[:,None])
  f.raw[mat]=np.concatenate([v,np.repeat(norm[:,None,:],3,axis=1),(v[:,:,:2]-[x0,y0])/600],2).reshape(-1,8).astype('f')
