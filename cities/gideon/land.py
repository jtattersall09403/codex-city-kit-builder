"""Survey, graded roadbeds and a disposable height-field for composition."""
from fabric import *
import register
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
import shapely as sh
from PIL import Image,ImageDraw
plan=json.load(open('survey/plan.json'))
def loc(p):return ((p[0]-663)*600/1280,(542-p[1])*600/1259)
x0,y1=loc([0,0]);x1,y0=loc(plan['pixels'])
wall=plan['wall'];wall[5]=[55,-38];gates={int(k):v for k,v in plan['gates'].items()}
roads=plan['roads']
def geometry():
 for k,p in plan['external'].items():
  roads[k]=[[*loc(i),2.6 if k!='north' else z] for i,z in zip(p,[3.4,6.6,9.3,10.6,12.2,13.2]+[2.6]*25)]
 roads['east'][-1]=[75.2,-44.4,2.6]
 roads['Blackwood Way'][-2:]=[[55,-38,2.6],roads['east'][-1]]
 roads['Castle Road'][0]=[43,-36,2.6]
 roads['east'][-2]=[103,-42,2.6]
 roads['south'][:2]=[[-1.46,-85.53,2.6],[-9.38,-90.26,2.6]]
 roads['Blackwood Way'][0]=roads['south'][0]
 roads['North Rise'][4:9]=[[33,26,11.3],[23,30,11.3],[-15,30,11.3],[-27.9,26.5,11.3],[-29.6,5,11.3]]
 roads['North Rise'][9]=[-28.4,-14.7,11.3]
 roads['North Rise'][11]=[28,-14.4,11.3]
 roads['North Rise'][5]=[22,32,11.3]
 # Reach the plateau before the ramp starts to share a tread with the inner return.
 roads['North Rise'][3:4]=[[39,11,9.967],[36,18.5,11.3]]
 roads['Castle Road'][3:5]=[[57,20,2.6],[42,34,2.6],[42,40,2.6],[48,46,2.6]]
 roads['Quayside'][-1]=[42,40,2.6]
 roads['Castle Road'][-1]=roads['north'][0]
 roads['Castle Road'].append([77.4,43,6.4])
 roads['Giovesse']=[[77.4,43,6.4],[81,24,9.3],[84,15,11.4],[97,13,12.73],[104,17,13.2],[104,29,13.2]]
 # Fixed elevation landings at both intersections and through the turn.
 p,q,r=map(np.array,roads['Triumph'])
 def offset(p,q,d):
  v=q-p;return [*(p[:2]+d*v[:2]/np.linalg.norm(v[:2])),p[2]]
 roads['Triumph']=[list(p),offset(p,q,3.156),offset(q,p,1.637),list(q),offset(q,r,1.62),offset(r,q,3.537),list(r)]
 roads['Bath approach']=[[-42.14,31.76,2.6],[-43.81,35.46,2.6]]
 roads['Forge approach']=[[-17.17,-44.75,2.6],[-13.35,-42.57,2.6],[-7,-42,2.6]]
 register.align(roads)
def width(k):
 return {'Blackwood Way':5.7,'North Rise':4.9,'Triumph':5.1,'east':5.2,'south':4.7,'north':3.6,'Giovesse':3.7,'Bath approach':2.73,'Forge approach':3.05}.get(k,3.8)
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
def field(pads,retaining=()):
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
 # keep channel clear beside the port
 shoreline=np.maximum(shoreline,city+1)
 shoreline=np.minimum(shoreline,np.where((x<-77)&(y>-41)&(y<33),x+79.,999))
 # wet edges and two sinuous mud ridges just above the tidal datum
 shoreline=np.minimum(shoreline,np.where((x<-80)&(x>-176)&(y>-52)&(y<77),-7.,999))
 for cx,cy,rx,ry in [(-155,47,6,23),(-139,10,4,16),(-126,50,2,6),(-162,1,3,8)]:
  d=np.hypot((x-cx+2*np.sin(y*.19))/rx,(y-cy)/ry)
  shoreline=np.maximum(shoreline,1.37-d**2*1.8+detail*.54)
 inlet=np.hypot((x+5)/58,(y+80)/10)
 shoreline=np.minimum(shoreline,np.where((x>-83)&(x<60)&(y<-58)&(y>-121),np.minimum((inlet-1)*9,np.maximum(y+65,5.5+np.sin(x*.2)*2.33))+.74*detail,999))
 shoreline=np.minimum(shoreline,np.where((x<-33)&(x>-113)&(y<-43)&(y>-80),-y-72+np.sin(x*.16)*2+detail*.69,999))
 z=np.clip(shoreline*.42,-3.6,2.02)+.28*detail+.58*noise(13)+.038*noise(.82)
 z+=np.clip((x-105)/17,0,4)*np.clip(shoreline*.24,0,1)
 z=np.where(city>-.6,2.367+.048*detail,z)
 core=mask([[(-30,-14),(-10,-19),(25,-16),(34,0),(34,25),(19,31),(-24,32),(-32,17)]])
 z=np.maximum(z,np.clip(11.14+signed(core)*.67,0,11.14)+.16*detail-22*(city<0))
 for cx,cy,z0,r in [(*register.place(104,34,'Giovesse'),13.12,16),(*register.place(139.21875,-171.5647,'Watch'),7.04,10)]:
  z=np.maximum(z,z0-.61*np.maximum(0,np.hypot(x-cx,y-cy)-r)+.07*detail)
 for polygon,level in pads:
  X,Y,X2,Y2=polygon.bounds
  i=slice(max(0,int((y1-Y2-8)*2)),min(n,int((y1-Y+8)*2)))
  j=slice(max(0,int((X-x0-8)*2)),min(n,int((X2-x0+8)*2)))
  d=sh.distance(sh.points(x[i,j],y[i,j]),polygon)
  blend=np.clip(1-(d-.55)/3.3,0,1)
  z[i,j]+=blend*(level-.143-z[i,j])
 # confine expensive roadbed evaluation to its corridor
 md=np.full_like(z,999.);height=z.copy()
 for k,line in roads.items():
  for p,q in zip(line,line[1:]):
   i=slice(max(0,int((y1-max(p[1],q[1])-10)*2)),min(n,int((y1-min(p[1],q[1])+10)*2)))
   j=slice(max(0,int((min(p[0],q[0])-x0-10)*2)),min(n,int((max(p[0],q[0])-x0+10)*2)))
   d,t=dist(x[i,j],y[i,j],p,q);d-=width(k)*.5
   height[i,j]=np.where(d<md[i,j],p[2]+(q[2]-p[2])*t,height[i,j])
   md[i,j]=np.minimum(md[i,j],d)
 blend=np.clip(1-(md-.57)/3.6,0,1)
 bridge=((x>77)&(x<102.35)&(abs(y+42)<8))|((y< -66.68)&(y> -84.51)&(abs(x)<7+np.sin(y*.6)))
 z+=blend*(height-.103-z)*(~bridge)
 z[bridge]=np.minimum(z[bridge],-1.47+.07*detail[bridge])
 # The foot of the steep rise and the two concave lane joins need independent anchoring.
 for k in ['Triumph','North Rise','east']:
  for q in roads[k]:
   radius=width(k)*.5
   if k=='east' and q[0]<105:continue
   d=np.hypot(x-q[0],y-q[1]);mask=(d<radius+.73)&(abs(height-q[2])<.8)&(~bridge)
   z[mask]=np.maximum(z[mask],height[mask]-.124)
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
   z[i,j]=np.where(d<1.127,np.maximum(z[i,j],p[2]+(q[2]-p[2])*t-.097),z[i,j])
 # Excavate only on the exposed side of the actual supporting masonry.
 for u,v,b,a,length in retaining:
  i=slice(int(2*(y1-v-7)),int(2*(y1-v+7)))
  j=slice(int(2*(u-x0-7)),int(2*(u-x0+7)))
  dx=x[i,j]-u;dy=y[i,j]-v
  along=dx*cos(a)+dy*sin(a);outward=dx*sin(a)-dy*cos(a)
  local=(abs(along)<length/2+.083)&(outward>-.121)&(outward<5.2)&(md[i,j]>1.095)
  new=b-4.62+.19*detail[i,j]+np.maximum(0,outward-1.14)*1.133
  away=np.minimum(abs(along)-length*.5,0)
  z[i,j]=np.where(local,np.minimum(z[i,j],new),z[i,j])
 for p,q in [(roads['Triumph'][1],roads['Triumph'][2]),(roads['Triumph'][4],roads['Triumph'][5])]:
  d,t=dist(x,y,p,q)
  h=p[2]+(q[2]-p[2])*t
  z=np.where(d<3.187,np.minimum(z,h-.196),z)
  # The side beyond the cheek drops to the lower building pad.
  if p[2]<3:
   z=np.where((d>2.11)&(d<4.38)&(t>.073)&(t<.99),np.minimum(z,2.438),z)
 from ground import surface
 surface(z,city,md,x0,y1)
 Image.fromarray(np.uint16(np.clip((z+12)/40,0,1)*65535)).save('survey/height.png')
 np.save('survey/height.npy',z.astype('f'))
 def sample(x,y):return map_coordinates(z,[(y1-y)*2,(x-x0)*2],order=1,mode='nearest')
 return sample
def triangulation(sample,lod):
 # Adaptive sampling tightly follows streets and water edges.
 from scipy.spatial import Delaunay
 def grid(l,r,b,t,k):
  return np.mgrid[l:r:complex(0,1+round((r-l)/k)),b:t:complex(0,1+round((t-b)/k))].reshape(2,-1).T
 g=grid(x0,x1,y0,y1,4);h=grid(-138,145,-120,117,1.25 if not lod else 2)
 dx,dy=register.offset('Watch');w=grid(113+dx,167+dx,-202+dy,-148+dy,1.5)
 pts=np.unique(np.round(np.vstack([g,h,w]),6),axis=0)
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
