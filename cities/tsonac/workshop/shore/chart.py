"""District shore plan and 22 degree bed section. Reuse measured coordinates."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from inspect_shore import HERE, fit, np, landing, sweep, shore_seat, LineString, PIVOT

d=fit.read(HERE/'report.json')
cargo=d['crane']
cut=d['trial']['cuts']['near']
sea,ink,paper='#d7e8e9','#153536','#fffaf1'
teal,red,amber='#00635e','#9e3622','#a97733'
fig=plt.figure(figsize=(13,8.4),facecolor=paper)
fig.text(.045,.922,'Tsonac    /    landing and cargo clearance',fontsize=21,color=ink,weight='bold')
fig.text(.045,.876,'LOCAL TRIAL     •     22° anticlockwise     •     Dimensions in metres     •     Height above water',fontsize=11,color=teal)
ax=fig.add_axes([.014,.089,.392,.716],aspect='equal',facecolor=sea)
ax.set(xlim=(39,55),ylim=(-10,21),xlabel='Local east',ylabel='Local north')
side=fig.add_axes([.435,.46,.526,.34],facecolor=paper)
side.set(xlim=(42.95,54),ylim=(-1.95,2.35),xlabel='Local east',ylabel='Height')
for a in (ax,side):
    a.tick_params(labelsize=8,colors=ink)
    a.spines[['top','right']].set_visible(False)
    a.spines[['bottom','left']].set_color(ink)
def text(a,x,y,label,c=ink,size=8):
    a.text(x,y,label,color=c,ha='center',va='center',fontsize=size,zorder=10,
           bbox=dict(fc=paper,alpha=.92,ec='none',pad=1.3))

for x0,y0,x1,y1 in shore_seat.PADS:
    ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#e9dfcb',ec='#9e9278',lw=.55))
for xs,y,*_ in shore_seat.stations():
    ax.scatter(xs,[y]*len(xs),s=9,c='#9d8a70',zorder=1)
for j in range(-5,6):
    if j==0:
        ax.add_patch(Rectangle((40,sweep.NORTH-.91),sweep.TOP_END-40,1.82,fc='#bbac93',ec=ink,lw=.5))
    else:
        y=sweep.NORTH+np.sign(j)*(.91+(abs(j)-.5)*.34)-.17
        ax.add_patch(Rectangle((40,y),sweep.TOP_END-40,.34,fc='#cdb597',ec=ink,lw=.5))
        if j>0:ax.add_patch(Rectangle((sweep.TOP_END+(j-1)*.34,sweep.NORTH-.91),.34,1.82,fc='#cdb597',ec=ink,lw=.5))
for k in range(6):
    ax.add_patch(Rectangle((46.85+landing.GOING*k,-6.8),landing.GOING,3.6,fc='#cdb597',ec=ink,lw=.4))
ax.add_patch(Rectangle((48.54,-6.8),1.46,3.6,fc='#cdb597',ec=ink,lw=.4))
ax.add_patch(Rectangle((50,-7.1),5,4.2,fc='#92c7cb',ec=teal,ls='--',lw=1))
ax.add_patch(Rectangle((50.06,-7.014),1.562,3.958,fc=amber,ec=ink,lw=.6))
a=np.linspace(0,np.pi,257)
curve=LineString(PIVOT+cargo['reach']*np.c_[np.cos(a),np.sin(a)])
ax.fill(*curve.buffer(cargo['loadRadius']).exterior.xy,color='#e9ae99',ec=red,lw=.8)
ax.plot(*curve.xy,color=red,ls=':',lw=.8)
ax.add_patch(Circle(PIVOT,3.228,edgecolor=ink,facecolor='#bdb9a9',ls=':',lw=1))
for path,w,c,ls in [('old',.90,red,'--'),('route',.60,teal,'-')]:
    line=LineString(cargo[path])
    ax.fill(*line.buffer(w,cap_style='flat').exterior.xy,fc=c,alpha=.13)
    ax.plot(*line.xy,c=c,ls=ls,lw=2)
ax.plot([44,51.2],[-5,-5],c=teal,lw=2)
ax.scatter(*PIVOT,s=38,c=ink)
text(ax,48.3,11.4,'Crane')
text(ax,48.6,16.96,'Moving load',red)
text(ax,43.25,7.57,'Old path',red)
text(ax,42.98,1.55,'Bypass',teal)
text(ax,52.5,-1.75,'Departure',teal)
text(ax,45,-8.05,'Landing')
ax.set_title('01   Working quay',loc='left',weight='bold',fontsize=12,color=ink,pad=11)
side.set_title('02   Stair and raft at north −5 m',loc='left',weight='bold',fontsize=12,color=ink,pad=11)
x=np.linspace(42.95,54,500)
z=fit.survey(fit.world(np.c_[x,np.full(len(x),-5.)],fit.TRIAL))
side.fill_between(x,z,-1.95,color='#e1c9a8')
side.fill_between(x,z,0,color=sea)
side.plot(x,z,color=amber,lw=1.2)
side.axhline(0,color='#2e7a96',lw=.85)
side.add_patch(Rectangle((43,1.16),2.25,.34,fc='#b1b1a2',ec=ink,lw=.7))
base=d['trial']['base']
for j in range(7):
    left=45.25 if not j else 46.85+(j-1)*landing.GOING
    right=50 if j==6 else 46.85+j*landing.GOING
    side.add_patch(Rectangle((left,base),right-left,landing.WALK-j*landing.rises(0.)-base,
                             fc='#c7beaa',ec=ink,lw=.7))
side.plot(x,z,color=amber,lw=1.3,ls='--')
for j in range(4):
    side.add_patch(Rectangle((49.83+j*.187,.503-j*.26/3-.072),.184,.072,fc='#846239',ec=ink,lw=.4))
for j in range(8):
    side.add_patch(Circle((50.827+(j-3.5)*.189,.022),.104,fc='#ab8554',ec=ink,lw=.6))
side.add_patch(Rectangle((50.10,.122),1.46,.039,fc=amber))
text(side,47.6,-1.24,'Stair base   −1.62')
text(side,50.84,.765,'Raft')
text(side,44.11,1.84,'Apron   +1.50')
text(side,52.7,-1.54,'Bed')
side.annotate('30 m departure',xy=(53.8,.38),xytext=(51.8,.38),va='center',fontsize=8,color=teal,
              arrowprops={'arrowstyle':'->','color':teal})
for j,(label,detail) in enumerate([
    ('1.20 m transfer','The three-way stair takes pedestrians west of the load.'),
    ('82 mm clear','The north turn clears the swept cargo envelope.'),
    ('4.20 m strip','The longest log exceeds the original strip by 14 mm.'),
    ('440 mm clear','Minimum beneath the moving raft at low water.')]):
    fig.text(.431,.323-j*.071,label,color=teal,fontsize=11,weight='bold')
    fig.text(.574,.323-j*.071,detail,color=ink,fontsize=9.8)
fig.savefig(HERE/'shore.png',dpi=135)
