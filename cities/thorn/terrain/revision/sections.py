"""Draw the local profile and map directly from the repeatable trial."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import shapely as sh

if __package__:
    from .relief import solve, stairs, GRID, HERE
else:
    from relief import solve, stairs, GRID, HERE


def plot(site, out):
    ink, bg, old, ascent = '#202622', '#f8f6ef', '#80766a', '#992f19'
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10, 'axes.edgecolor':'#a8a89e',
                         'axes.spines.top':False,'axes.spines.right':False,
                         'axes.facecolor':bg,'figure.facecolor':bg,
                         'xtick.color':ink,'ytick.color':ink,'text.color':ink})
    fig = plt.figure(figsize=(13,8.25))
    fig.text(.07,.94,'Thorn   /   The two climbs',fontsize=23,weight='bold')
    fig.text(.07,.90,'Proposed LAND heights in metres above water    •    Regional replay    /    Native sample spacing 1.83 m',fontsize=11)
    ax = fig.add_axes([.07,.495,.82,.365])
    cmap = LinearSegmentedColormap.from_list('earth', ['#ece4c8','#a4ab8a','#748460','#bb864d','#8a4c27'])
    cmap.set_bad('#91b2c0')
    dims = (site.east[0]-GRID/2,site.east[-1]+GRID/2,site.north[-1]-GRID/2,site.north[0]+GRID/2)
    im=ax.imshow(np.ma.masked_where(site.z<=0,site.z/70),cmap=cmap,extent=dims,vmin=0,vmax=20)
    ax.contour(site.east,site.north,site.z/70,[5,8,12,16],colors=ink,linewidths=.5,alpha=.5)
    for g in site.land.geoms:
        ax.plot(*g.exterior.xy, color='#315d71',lw=.75)
    for name,item in site.report['pads'].items():
        ax.plot(*sh.box(*item['bounds']).exterior.xy,color='white',lw=1.4)
    for path in [site.road[:site.road.index(site.approach[-1])+1],site.postern]:
        ax.plot(*np.array(path).T,color='white',lw=3)
        ax.plot(*np.array(path).T,color=ascent,lw=1.55)
    ax.plot(*np.array(site.inner).T,color='white',lw=3)
    ax.plot(*np.array(site.inner).T,color=ascent,lw=1.45,ls='--')
    ax.scatter(*np.array([site.inner[0], site.inner[-1]]).T,s=32,color=ascent,
               edgecolors='white',zorder=5)
    hist = site.report['fieldHist']
    ax.add_patch(plt.Circle(hist['xy'], hist['radius_m'], color='#295843', alpha=.85))
    ax.plot([-61,-61],[-100,-60],color='white',lw=4)
    ax.plot([-61,-61],[-100,-60],color=ascent,lw=2)
    ax.set(xlim=(-340,5),ylim=(-120,-22),aspect='equal',xticks=np.arange(-300,1,50))
    ax.set_ylim(-124,-9)
    for xy,s in [((-318,-35),'346'),((-245,-24),'FORT'),((-158,-22),'Inlet'),((-67,-22),'Palace'),((-61,-116),'Market'),((-155,-50),'West gate'),((-107,-101),'Inner toll'),((-160,-96),'Hist')]:
        ax.text(*xy,s,ha='center',fontsize=10,weight='bold',color='white' if s=='FORT' else ink)
    ax.set_ylabel('North (m)')
    ax.set_xlabel('East from Thorn pin (m)',labelpad=2)
    cb = fig.colorbar(im,cax=fig.add_axes([.906,.498,.014,.356]),ticks=[0,5,10,15,20])
    cb.ax.set_title('m',fontsize=10)

    for j, title in enumerate(['Market to palace','Road 346 through Thornmoth to the inner toll']):
        a=fig.add_axes([.07+j*.47,.135,.405,.235])
        a.set_title(title,loc='left',weight='bold',fontsize=12,pad=10)
        if j==0:
            d=np.linspace(0,68,3000)
            x,y=np.full_like(d,-61),d-110
            a.plot(d,stairs(y),color=ascent,lw=1.6,zorder=4)
            a.text(2,15,'96 risers\n+16.8 m',fontsize=11,color=ascent)
        else:
            p=sh.LineString(site.road)
            d=np.linspace(0,p.length,1800)
            x,y=np.array([p.interpolate(t).coords[0] for t in d]).T
            a.axvspan(p.project(sh.Point(-265,-35)),p.project(sh.Point(-225,-35)),color='#e7dfcf',zorder=0)
            a.text(78,11.5,'+10.29 m',ha='center')
            west = p.project(sh.Point(site.inner[0]))
            a.axvline(west, color=ascent, ls=':', lw=1.25)
            a.text(west-3, 9.8, 'West gate', ha='right', color=ascent, weight='bold')
            a.text(west+4, 8.45, 'Inside city', color=ink)
            a.text(west-3, 8.45, f"{site.report['paths']['toll']['legs']['fortToWest']['length_m']} m", ha='right')
            a.text(west+4, 7.15, f"{site.report['paths']['toll']['legs']['westToInner']['length_m']} m")
        z=site(x,y)
        a.fill_between(d,z,color='#d7ddc8',alpha=.8)
        a.plot(d,z,color='#38583e',lw=2)
        a.plot(d,site(x,y,before=True),color=old,lw=1.6,ls='--')
        a.grid(axis='y',alpha=.35)
        a.set_xlim(0,d[-1])
        a.set_ylim(0,21 if j==0 else 14)
        a.yaxis.set_major_locator(mticker.MultipleLocator(5 if j==0 else 3))
        a.set_xlabel('Distance along section (m)')
    for x,c,s in [(.07,old,'Grey   /   Existing trial'),(.33,'#38583e','Green   /   Revised ground'),(.61,ascent,'Red   /   Proposed routes and stair surface')]:
        fig.text(x,.035,s,color=c,fontsize=10,weight='bold')
    fig.savefig(out,dpi=130)
    plt.close(fig)


if __name__ == '__main__':
    plot(solve(),HERE/'sections.png')
