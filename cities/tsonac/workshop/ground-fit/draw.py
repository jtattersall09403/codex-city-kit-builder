"""Local terrain overlay and unfolded sections of the two approach trials."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,TwoSlopeNorm
from matplotlib.lines import Line2D
from fit import (HERE,TRIAL,CONTROL,BOUND,OUT,GEOM,D,ROADS,Z,RING,
                 world,read,section,survey,samples,np,Point)

F=read(HERE/'fit.json')
paths=F['routes']
ink='#173432'; muted='#476260'; gold='#ab5c10'; paper='#fffaf0'
red='#a73526'; teal='#00726e'
mpl.rcParams.update({'font.size':9,'axes.edgecolor':'#a6b7ad','axes.labelcolor':muted,
                     'xtick.color':muted,'ytick.color':muted,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.facecolor':paper,'figure.facecolor':paper})
def title(fig,title,sub):
    fig.text(.045,.932,title,fontsize=20,weight='bold',color=ink)
    fig.text(.045,.88,sub,fontsize=11,color=muted)

def label(ax,x,y,s,c=ink):
    ax.text(x,y,s,ha='center',va='center',fontsize=8,color=c,zorder=7,
            bbox=dict(fc=paper,ec='none',pad=1.8,alpha=.94))

def overlay():
    fig=plt.figure(figsize=(15,8.3))
    title(fig,'Tsonac    /    fitting the full footprint',
          'LOCAL TRIAL     •     Hist 14 m east and 35 m south of the pin     •     22° anticlockwise     •     Water at zero')
    left=fig.add_axes([.055,.143,.42,.645],aspect='equal')
    right=fig.add_axes([.55,.143,.42,.645],aspect='equal')
    fig.text(.053,.815,'01    Terrain and road ties',weight='bold',fontsize=13,color=ink)
    fig.text(.551,.815,'02    Proposed pad height minus terrain',weight='bold',fontsize=13,color=ink)
    y,x=np.mgrid[155:-156:-1,-155:156]
    left.contourf(x,y,Z,levels=[-4,-1.5,0,2,4,6,8,10,12,14],
        colors=['#79b1bc','#aed4d9','#dce3c7','#d0dbac','#c4d09f','#b0c899','#a5bf92','#94ad83','#819d72'])
    left.contour(x,y,Z,levels=[0,4,8,12],colors='#617b66',linewidths=.45)
    left.set(xlim=(-83,96),ylim=(-93,67),xlabel='Metres east of pin',ylabel='Metres north of pin')
    for key,index in [(343,10),(344,55)]:
        route=ROADS[ROADS[:,0]==key]
        left.plot(*route[:,2:].T,lw=1.2,color=muted,ls=':')
        pre=route[route[:,1]>=index] if key==343 else route[route[:,1]<=index]
        left.plot(*pre[:,2:].T,color=ink,lw=2.5)
    left.plot(*world(BOUND.exterior.coords,CONTROL).T,lw=1.5,color='#795231',ls='--')
    for g in GEOM.values():
        left.plot(*world(g.exterior.coords,TRIAL).T,color=ink,lw=.35,alpha=.52)
    left.plot(*world(BOUND.exterior.coords,TRIAL).T,lw=1.5,color=ink)
    left.plot(0,0,'x',color=ink,ms=9,mew=2)
    left.plot(*world(Point(0,0).buffer(RING).exterior.coords,TRIAL).T,color=ink,lw=1.7)
    for k,g in OUT.items():left.fill(*world(g.exterior.coords,TRIAL).T,color='#00668c',alpha=.92)
    for k in ('raftExit','cargoExit'):
        x0,y0,x1,y1=F['trial']['water'][k]['zone']
        left.plot(*world([(x0,(y0+y1)/2),(x1,(y0+y1)/2)],TRIAL).T,color='#00668c',lw=2,ls='--')
    lxy,target=samples(.25)
    surface=np.full((368,416),np.nan)
    i,j=((lxy+[54,44])/.25).astype(int).T
    surface[j,i]=target-survey(world(lxy,TRIAL))
    blend=LinearSegmentedColormap.from_list('fill',['#a63c25','#ed9d61',paper,'#8dc1bd','#116366'])
    im=right.imshow(surface,origin='lower',extent=[-54,50,-44,48],cmap=blend,
                 norm=TwoSlopeNorm(0,-8,17),interpolation='nearest')
    for g in GEOM.values():right.plot(*g.exterior.xy,c=ink,lw=.55,alpha=.75)
    right.plot(*Point(0,0).buffer(RING).exterior.xy,c=ink,lw=1.4)
    right.plot(*Point(34,0).buffer(4.5).exterior.xy,c=ink,lw=1.4)
    right.set(xlim=(-56,53),ylim=(-46,50),xlabel='Local east from Hist (m)',ylabel='Local north from Hist (m)')
    bar=fig.colorbar(im,cax=fig.add_axes([.585,.047,.347,.016]),orientation='horizontal',
                     ticks=[-8,-4,0,4,8,12,16])
    bar.ax.tick_params(labelsize=8,length=2)
    for k,r in paths.items():
        c=red if k in ('343','WestWay','MarketStair') else teal
        for a,frame in [(left,'world'),(right,'local')]:
            v=np.asarray(r[frame])
            a.plot(*v[:,:2].T,c=paper,lw=3.3)
            a.plot(*v[:,:2].T,c=c,lw=1.8)
    for x0,y0,txt in [(-70,30,'343  ·  tie 10'),(30,57,'344  ·  tie 55'),(-42,-3,'High gate'),
                      (41,-79,'Low gate'),(14,-35,'Hist'),(78,-4,'Cargo'),(78,-22,'Raft'),(4,6,'Pin')]:
        label(left,x0,y0,txt)
    for x0,y0,txt in [(-40,22,'Watch'),(-32,-12,'Xanmeer'),(0,0,'Hist'),
                      (34,0,'Mud'),(20,-12,'Market'),(45,13,'Cargo'),(11,27,'Hearth')]:
        label(right,x0,y0,txt)
    fig.legend(handles=[Line2D([0],[0],lw=2,c=c,ls=l,label=s) for s,c,l in
          [('High approach',red,'-'),('Low approach',teal,'-'),('Old road',muted,':'),
           ('North control','#795231','--')]],bbox_to_anchor=(.265,.018),loc='lower center',
           frameon=False,ncol=4,fontsize=8)
    fig.text(.545,.043,'Cut',fontsize=9,color=red)
    fig.text(.94,.043,'Support',fontsize=9,color=teal)
    fig.savefig(HERE/'overlay.png',dpi=125)
    plt.close(fig)


def profile(ax,sequence,labels,caption):
    base=0
    last=None
    for key,reverse in sequence:
        route=paths[key]
        p=np.array(route['world'])
        legs=route['segments']
        if reverse:
            p=p[::-1]
            legs=legs[::-1]
        if last is not None:np.testing.assert_allclose(last,p[0],atol=1e-6)
        last=p[-1]
        for i,(u,v,leg) in enumerate(zip(p,p[1:],legs)):
            s,t=section(u,v,leg)
            grade=t[:,2]
            ground=survey(t[:,:2])
            ax.fill_between(base+s,ground,grade,where=grade>=ground,color='#90c3bc')
            ax.fill_between(base+s,ground,grade,where=grade<ground,color='#e5a069')
            ax.plot(base+s,ground,color='#9f592f',lw=1.25)
            ax.plot(base+s,grade,color=ink,lw=1.9)
            name=labels.get((key,i))
            if name:
                ax.axvline(base,lw=.65,ls=':',c=muted)
                label(ax,base,ax.get_ylim()[1]-1.6,name)
            base+=leg['run']
    ax.set_xlim(-3,base+3)
    ax.set_title(caption,loc='left',color=ink,fontsize=12,weight='bold',pad=9)
    ax.grid(axis='y',alpha=.15)
    ax.set_ylabel('Above water (m)')
    ax.axhline(0,c='#347894',ls='--',lw=.8)


def profiles():
    fig=plt.figure(figsize=(14.3,7.8))
    title(fig,'Approach sections    /    before and after',
          'LOCAL TRIAL     •     Unfolded distance along each route in metres     •     Vertical scale exaggerated')
    a=fig.add_axes([.07,.536,.895,.265])
    a.set_ylim(-3,21)
    profile(a,[('343',True),('WestWay',False),('MarketStair',True)],
            {('343',0):'Road 343',('343',1):'Flights',('WestWay',1):'High arch',
             ('WestWay',5):'Square',('MarketStair',0):'Council side',
             ('MarketStair',4):'Market turns',('MarketStair',10):'Mud ring',('MarketStair',14):'Quay'},
             '01     Tselan road to the upper arch, down through the square and out to the quay')
    a=fig.add_axes([.07,.151,.895,.265])
    a.set_ylim(-3,14)
    profile(a,[('344',True),('BankWalk',True),('ThornCauseway',True)],
            {('344',0):'Road 344',('344',1):'Flights',('BankWalk',0):'Cargo',
             ('BankWalk',2):'Quay',('BankWalk',5):'Bank walk',('ThornCauseway',0):'Low arch',
             ('ThornCauseway',3):'Market side',('ThornCauseway',4):'Square'},
             '02     Thorn road to the cargo deck, round the low arch and up to the square')
    fig.legend(handles=[Line2D([0],[0],lw=3,c=c,label=s) for s,c in
        [('Existing terrain','#9f592f'),('Proposed walking surface',ink),
         ('Cut','#e5a069'),('Support or open pier','#90c3bc'),('Water level','#347894')]],
        loc='lower center',bbox_to_anchor=(.5,.026),ncol=5,frameon=False)
    fig.savefig(HERE/'sections.png',dpi=125)
    plt.close(fig)


if __name__=='__main__':
    overlay()
    profiles()
