"""Measured plan and east-facing projection of the unchanged near gauge."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Circle, Rectangle
from survey import HERE, read, R, SQUARE, D, stock, thorn_water

r = read(HERE/'report.json')
m,space = r['metres'],r['reserves']
tree = stock('ThornHist',thorn_water._hist)[0]['near']
ink,paper,green,teal = '#132f35','#faf8f1','#38654d','#006768'
ochre,red,grey = '#b16a22','#973e2b','#5b6b70'
fig = plt.figure(figsize=(15,8.25),facecolor=paper)
ax = fig.add_axes([.035,.188,.462,.602],aspect='equal')
side = fig.add_axes([.537,.242,.43,.579],aspect='equal')
for a in (ax,side):
    a.set_facecolor(paper)
    a.set_axis_off()
fig.text(.04,.915,'Sleeping Hist    /    space at the shrine',fontsize=24,weight='bold',color=ink)
fig.text(.04,.864,'TSONAC     •     L1-05     /     Thorn stock as a static clearance gauge     /     All dimensions in metres',fontsize=12,color=green)
fig.text(.04,.800,'01   Square plan',fontsize=14,color=ink,weight='bold')
fig.text(.54,.800,'02   Side projection, south to north',fontsize=14,color=ink,weight='bold')
fig.add_artist(plt.Line2D([.04,.96],[.84,.84],color=ink,lw=.9,transform=fig.transFigure))

def label(a,x,y,s,c=ink,size=9,align='center',rot=0,background=False):
    a.text(x,y,s,color=c,fontsize=size,ha=align,va='center',rotation=rot,zorder=10,
           bbox=dict(facecolor=paper,edgecolor='none',pad=1.5) if background else None)

def dim(a,p,q,text,rot=0):
    a.annotate('',q,p,arrowprops={'arrowstyle':'<->','lw':1,'color':ink,'shrinkA':0,'shrinkB':0},zorder=9)
    label(a,(p[0]+q[0])/2,(p[1]+q[1])/2,text,ink,9,rot=rot,background=True)

def circle(a,p,size,fc,ec,style='-'):
    a.add_patch(Circle(p,size,fc=fc,ec=ec,ls=style,lw=1.2))

ax.set(xlim=(-19.8,17.6),ylim=(-15.5,15.8))
a,b,c,d = SQUARE.bounds
ax.add_patch(Rectangle((a,b),c-a,d-b,fc='#efeadd',ec=ink,lw=1.3))
dim(ax,(-17,14.3),(15,14.3),'32.00')
dim(ax,(-18.3,-13),(-18.3,13),'26.00',90)
circle(ax,(0,0),m['crown'],'none',green,'--')
for i in range(4):
    circle(ax,(0,0),m['outer']-i*m['going'],'#dfcaad' if i<3 else '#f6f1e3',ochre)
circle(ax,(0,0),m['root'],'#d0dfce',green)
low = tree[tree[:,:,2].min(1)<m['headroom']]
ax.add_collection(PolyCollection(low[:,:,:2],facecolor='#67876e',edgecolor='none'))
ax.plot(0,0,'o',ms=4,color=ink)
label(ax,0,1.6,'Roots  R %.3f'%m['root'],background=True)
label(ax,0,-2.1,'Void  R %.3f'%m['inner'],background=True)
label(ax,9.0,6.0,'Crown  R %.2f'%m['crown'],green,align='left')
ax.plot([5.85,8.72],[5.85,6.0],c=green,lw=.9)
label(ax,-8.5,3.4,'Treads\nR %.2f'%m['outer'],ochre,align='right')
ax.plot([-6.35,-8.21],[2.7,3.4],c=ochre,lw=.9)
x0,y0,x1,y1=space['seatBox']
ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=ink))
circle(ax,space['pot'],m['plant'],'#809f73',green)
for key,spur in r['spurs'].items():
    p,q=spur['origin'],spur['end']
    ax.plot([p[0],q[0]],[p[1],q[1]],lw=4,c=teal)
    circle(ax,p,R,teal,teal)
label(ax,-7.7,11.39,'Seat',align='right')
label(ax,-2.65,11.95,'Planter',align='left')
for key in ('TreeMindersHall','Xanmeer'):
    ray=r['rays'][key]
    p,q=ray['eye'],ray['target']
    ax.plot([p[0],q[0]],[p[1],q[1]],color=red,lw=1,ls='--')
    ax.plot(q[0],q[1],'s',ms=4,color=red)
ax.plot(10,-5,'o',c=red,ms=5)
label(ax,10,-3.85,'Square eye',red)
label(ax,-16.6,-8.9,'Council',red,align='left')
label(ax,-10.5,-13.95,'Minders',red)
label(ax,2.1,-10.15,'Prayer',teal)
ax.plot([0,1],[r['spurs']['prayer']['origin'][1],-9.56],color=teal)
ax.annotate('N',xy=(12.8,11.6),xytext=(12.8,8.9),ha='center',color=ink,
            arrowprops={'arrowstyle':'-|>','color':ink})
side.set(xlim=(-13.3,14.2),ylim=(-3.6,15.45))
side.add_collection(PolyCollection(tree[:,:,1:3],facecolor='#56755e',edgecolor='none'))
top = r['stock']['ThornHist']['near']['bounds'][1][2]
side.plot([-13,13],[0,0],color=ink,lw=1.1)
for s in (-1,1):
    for i in range(3):
        t=s*(m['outer']-m['going']*i)
        side.add_patch(Rectangle((t,0),-s*m['going'],m['rise']*(i+1),fc='#c99d68',ec=ink,lw=.6))
    t=s*m['outer']
    side.plot([t,t],[-1.7,m['branch']],color=grey,lw=.85,ls='--')
    side.add_patch(Rectangle((t,0),s*(13-m['outer']),m['headroom'],fc='#ccdfdf',ec='none',zorder=-1))
side.plot([8.35,11.4],[top,top],color=grey,lw=.75)
dim(side,(11.42,0),(11.42,top),'%.3f  top'%top,90)
dim(side,(-m['outer'],-1.65),(m['outer'],-1.65),'%.2f  outer diameter'%(2*m['outer']))
dim(side,(-12.35,0),(-12.35,m['branch']),'%.3f'%m['branch'],90)
side.plot([-12.35,-6.90],[m['branch']]*2,color=grey,ls='--',lw=.9)
label(side,-9.6,5.52,'Lowest overhang',grey)
label(side,8.99,1.12,'2.33 clear',teal)
p,q = (r['rays']['blessing'][k] for k in ('eye','target'))
side.plot([p[1],q[1]],[p[2],q[2]],'-o',ms=3,lw=1.5,color=red)
label(side,-9.45,2.99,'Blessing ray',red)
label(side,0,-3.0,'Three treads    /    %.3f going    /    %.3f rise'%(m['going'],m['rise']),grey,10)
fig.add_artist(plt.Line2D([.04,.96],[.17,.17],color=ink,lw=.9,transform=fig.transFigure))
fig.text(.04,.115,'Original ring',fontsize=12,color=red,weight='bold')
fig.text(.04,.074,'%.3f m of overlap with roots'%(-r['negativeMargins']['originalRing']),fontsize=11,color=ink)
fig.text(.36,.115,'Trial ring',fontsize=12,color=green,weight='bold')
fig.text(.36,.074,'%.3f m of radial space beside roots'%r['margins']['root'],fontsize=11,color=ink)
fig.text(.69,.115,'Held for integration',fontsize=12,color=teal,weight='bold')
fig.text(.69,.074,'Owned meshes, motion and site fit',fontsize=11,color=ink)
fig.savefig(HERE/'clearance.png',dpi=120)
