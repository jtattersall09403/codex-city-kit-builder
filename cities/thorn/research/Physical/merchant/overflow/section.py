"""Draw longitudinal sections from exact decoded geometry (not illustration)."""
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import roomkit,roomcheck
from cistern_probe import triangles,digest
from probe_overflow import factory,MATS
import market_overflow as o
import cistern_court as cc

def plane(tri,A,B):
    # Intersect actual triangles with vertical longitudinal plane.
    u=(B-A)/np.linalg.norm(B-A);L=np.linalg.norm(B-A)
    n=np.array([-u[1],u[0]])
    delta=(tri[:,:,:2]-A)@n
    along=(tri[:,:,:2]-A)@u
    keep=(np.min(delta,axis=1)<=1e-6)&(np.max(delta,axis=1)>=-1e-6)&(np.min(along,axis=1)<=L+1e-6)&(np.max(along,axis=1)>=-1e-6)
    segments=[]
    for T,d in zip(tri[keep],delta[keep]):
        xy=[]
        for i,j in ((0,1),(1,2),(2,0)):
            if abs(d[i])<=1e-7:xy.append(T[i])
            if d[i]*d[j]<-1e-14:xy.append(T[i]+d[i]/(d[i]-d[j])*(T[j]-T[i]))
        if len(xy)<2:continue
        for i in range(1,len(xy)):
            a,b=(np.array([((P[:2]-A)@u),P[2]]) for P in (xy[0],xy[i]))
            if a[0]>b[0]:a,b=b,a
            if b[0]<0 or a[0]>L:continue
            if a[0]<0:a=a+(0-a[0])/(b[0]-a[0])*(b-a)
            if b[0]>L:b=a+(L-a[0])/(b[0]-a[0])*(b-a)
            segments.append([a,b])
    return np.array(segments).reshape(-1,2,2)
def sections(tri,path):
    s=0.;all=[]
    for A,B in zip(path,path[1:]):
        q=plane(tri,A,B);q[:,:,0]+=s
        s+=np.linalg.norm(B-A);all.extend(q)
    return all,s

def main(out):
    p=o.Plan()
    # Longitudinal plan from inside basin to through collector, following both
    # actual conduit directions. The developed x-axis bends at its mitre.
    u=p.target-p.route[-2];u/=np.linalg.norm(u)
    path=np.vstack((p.world([o.PX,-1.55]),p.route,p.target,p.target+u*.34))
    lib,rows,_=factory(p,integrated=False)
    with TemporaryDirectory() as d:
        root=Path(d);city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False);atlas=root/'atlas'
        tri=triangles(atlas,city,0);mid=triangles(atlas,city,1);col=roomcheck.geometry(atlas,city,'collision')
        expected=json.loads((out/'coupon.json').read_text())
        assert {k:digest(atlas/k) for k in expected['atlas']}==expected['atlas']
        fig,axes=plt.subplots(3,1,figsize=(14,7.5),layout='constrained',sharex=True)
        for ax,mesh,label in zip(axes,(tri,mid,col),('Actual near visual mesh','Actual forced-mid visual mesh','Actual collision hulls')):
            segments,L=sections(mesh,path)
            ax.add_collection(LineCollection(segments,colors='#4a4840',linewidths=1.0))
            dx=np.linalg.norm(path[0]-path[1]);pitStart=dx+p.length
            # These lines represent datum and required hydraulic gradient, not surfaces.
            ax.plot([0,dx],[.431,.431],color='#118099',lw=1.25,ls='--')
            ax.plot([dx,dx+p.length],[o.START_INVERT,o.START_INVERT-o.GRADE*p.length],color='#118099',lw=1.25,ls='--')
            ax.plot([dx+p.length,dx+p.length],[o.START_INVERT-o.GRADE*p.length,cc.Run().invert(p.station)],color='#bb4836',ls=':',lw=1.5)
            ax.axhline(0,color='#888',ls='--',lw=.7)
            ax.set_xlim(0,L);ax.set_ylim(-.86,.64);ax.set_ylabel('z (m)')
            ax.set_title(label,loc='left',fontsize=11);ax.grid(True,alpha=.15)
            ax.axvline(dx,color='#808080',lw=.7);ax.axvline(pitStart,color='#808080',lw=.7)
        axes[-1].set_xlabel('Developed distance along the exact sampled route (m)')
        axes[0].text(.1,.53,'Basin rear intake',fontsize=9)
        axes[0].text(1.25,-.29,'Buried 1.5% gravity conduit',fontsize=9)
        axes[0].text(3.9,.10,'Pedestrian deck z = 0',fontsize=9)
        axes[0].annotate('Sump and rill grate',xy=(pitStart+.18,-.04),xytext=(pitStart-1.65,.42),arrowprops={'arrowstyle':'->'},fontsize=9)
        axes[0].annotate('Impossible direct rise: +0.539 m',xy=(pitStart,-.31),xytext=(pitStart-2.3,-.08),arrowprops={'arrowstyle':'->','color':'#bb4836'},fontsize=8,color='#bb4836')
        fig.suptitle('Overflow experiment: sections intersected from decoded triangles\nBlue dashed = water-level/invert datums · red dotted = failed direct outfall rise')
        fig.savefig(out/'measured-section.png',dpi=132)
        plt.close(fig)
        # Close section at source and sump: native exact geometry lines.
        f2,ax2=plt.subplots(1,2,figsize=(9,5),layout='constrained')
        seg,L=sections(tri,path)
        for ax,c,w,label in ((ax2[0],dx-.18,.65,'Rear chute'),(ax2[1],pitStart+.25,.65,'Rill collector')):
            ax.add_collection(LineCollection(seg,colors='#46443b',linewidths=1.0))
            ax.set_xlim(c-w,c+w);ax.set_ylim(-.86,.64);ax.set_aspect('equal');ax.grid(alpha=.18);ax.set_title(label);ax.set_xlabel('Developed m');ax.set_ylabel('z (m)')
        f2.savefig(out/'measured-detail.png',dpi=145)
        plt.close(f2)
if __name__=='__main__':main(Path('/tmp/thorn-overflow17/results'))
