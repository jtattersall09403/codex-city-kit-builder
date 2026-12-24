"""Vertical blind-arch backing. Preserve the parent course chart and bearing."""
from math import floor,ceil,sin,cos
import numpy as np

def is_panel(key,piece='Curtain'):
    """A placed wall panel: the full piece or a panel trimmed at one end (CurtainTrimL/R) is the same wall."""
    return key==piece or key.startswith(piece+'Trim')

def infill(f,width,depth,base,top,y,opening,spring,*,lift=0.,hinge=2.46,run=.77):
    """Set a course through both faces of a blind stone arch.

    The jamb clear half-width is opening. Base, spring and top are
    authored heights before build.fit_defences raises the spring by
    lift across [hinge, hinge+run]. Leave lift zero on unstretched stock.
    """
    h=round(top-base,12)
    mid=round((top+base)*.5,12)
    if f.lod or getattr(f,'profile','source')!='game' or getattr(f,'lean',False):
        return f.box('oldstone',0,y,mid,width,depth,h,hit=True)
    if (opening<=0. or width-2*opening<.29 or h<1.5 or depth<.15 or
        spring+opening+.13>=top or spring<=max(base+.24,.36) or lift<0 or run<=0 or
        lift and (base+.04>=hinge or top-.04<=hinge+run)):
        raise ValueError('Incompatible arch, seats or rise')
    from fabric import Fabric
    blank=Fabric(f.key,f.lod,profile=f.profile)
    blank.box('oldstone',0,y,mid,width,depth,h)
    f.hit(0,y,mid,width,depth,h)
    ox=((f.org@f.R[:,0])+.359*f.org[1])/4%1
    oz=f.org[2]/4%1
    shift=(ox,oz)
    for p,_,_ in blank.faces['oldstone']:
        w,d,H=np.ptp(p,axis=0)
        if d>1.e-7 or H<h-.05 or w<width-.05:
            f.face('oldstone',p,shift)
            continue
        # The fitted defence stretches an intermediate course on the way
        # up. Measure bed centres in the final section, then put each cut
        # back in the source frame for build.fit_defences.
        Y=p[0,1]
        sign=1 if Y<y else -1
        bottom=p[:,2].min()
        upper=p[:,2].max()+lift
        phase=bottom*lift/H
        def stone(x,z,inset=0.):
            t=z-lift*np.clip((z-hinge)/(run+lift),0.,1.)
            return (sign*x,Y+sign*inset,t),(x,z+phase)
        def paint(row):
            f.face('oldstone',[v[0] for v in row],shift,uv=[v[1] for v in row])
        from courses import bond
        # Oldstone and splash have the same physical 4 m bond.
        repeat,heads=bond('splash')
        heads=(heads-ox*repeat)%repeat
        datum=phase+oz*repeat
        rise=repeat/len(heads)
        end=opening+.09
        low=max(base+.065,.255 if sign>0 else -.65)
        high=spring+lift+opening+.095
        first=ceil((low+.039+datum)/rise)
        last=floor((high-.039+datum)/rise)
        levels=[low]+[n*rise-datum for n in range(first,last+1)]+[high]
        claims=[set() for _ in levels]
        centres=[]
        for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
            row=floor((-datum-(lo+hi)*.5)/rise)%len(heads)
            candidates=sorted(float(head) for cut in heads[row] for head in (cut-repeat,cut) if abs(head)<end-.135)
            # Dress individual headers at hand-height, keeping a few
            # replacement stones scattered through the higher courses.
            wanted=.973*sin(5.31*lo+8.45*sign)+.65*cos(10.15*hi)
            if hi-lo<.22 or hi>3.38 and i%3!=1 or hi<.2:
                centres.append([])
                continue
            pairs=[(a,b) for a,b in zip(candidates,candidates[1:])
                         if all(abs(k-q)>.065 for k in (a,b) for q in claims[i])]
            if not pairs:
                centres.append([])
                continue
            selected=min(pairs,key=lambda ab:abs(sum(ab)*.5-wanted))
            if .4<hi<3.31:
                nearby=[z for z in pairs if z[1]==selected[0] or z[0]==selected[1]]
                if nearby:
                    nxt=min(nearby,key=lambda ab:abs(sum(ab)*.5))
                    selected=sorted(set(selected+nxt))
            claims[i].update(selected)
            claims[i+1].update(selected)
            centres.append(selected)
        lines=[]
        for z,row in zip(levels,claims):
            if not row:row=[.42*sin(z*7.19)]
            line=[(-end,z,0.)]
            for x in sorted(row):
                line.append((x,z,.0014+.00125*cos(z*17+x*8)))
            lines.append([*line,(end,z,0.)])
        def plain(a,b):
            i=j=0
            while i+1<len(a) or j+1<len(b):
                if i+1<len(a) and (j+1>=len(b) or a[i+1][0]-b[j][0]<b[j+1][0]-a[i][0]):
                    paint([stone(*a[i]),stone(*a[i+1]),stone(*b[j])])
                    i+=1
                else:
                    paint([stone(*a[i]),stone(*b[j+1]),stone(*b[j])])
                    j+=1
        def dressed(a,b,x,u,lo,hi):
            bottomrow=[p for p in a if x<=p[0]<=u]
            toprow=[p for p in b if x<=p[0]<=u]
            corners=[bottomrow[0],bottomrow[-1],toprow[-1],toprow[0]]
            margin=[]
            for X,Z,_ in corners:
                cut=.023+.0028*sin(25*X+51*Z)
                depth=-.0049+.0018*sin(18*X+16*Z+sign*1.54)
                margin.append(stone(X+(cut if X==x else -cut),Z+(cut if Z==lo else -cut),depth))
            paint(margin)
            for j,row in enumerate((bottomrow,[corners[1],corners[2]],toprow[::-1],[corners[3],corners[0]])):
                k=(j+1)%4
                pivot=len(row)//2
                for l in range(len(row)-1):
                    paint([stone(*row[l]),stone(*row[l+1]),margin[j if l<pivot else k]])
                paint([stone(*row[pivot]),margin[k],margin[j]])
        for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
            a,b=lines[i],lines[i+1]
            if not centres[i]:
                plain(a,b)
                continue
            x,u=centres[i][0],centres[i][-1]
            plain([p for p in a if p[0]<=x],[p for p in b if p[0]<=x])
            plain([p for p in a if p[0]>=u],[p for p in b if p[0]>=u])
            for left,right in zip(centres[i],centres[i][1:]):
                dressed(a,b,left,right,lo,hi)
        lower=[stone(*p) for p in lines[0]]
        higher=[stone(*p) for p in lines[-1]]
        rows=[[stone(*r[0]),stone(*r[-1])] for r in lines]
        # Outside the opening the backing keeps its original chamfer and
        # four contact edges. Tie each new end to that unaltered loop.
        boundary=[stone(x,t) for x,t in ((-w/2,bottom),(w/2,bottom),(w/2,upper),(-w/2,upper))]
        for i,edge in enumerate((lower,[a[-1] for a in rows],higher[::-1],[a[0] for a in rows[::-1]])):
            lo,hi=boundary[i],boundary[(i+1)%4]
            k=len(edge)//2
            for j in range(len(edge)-1):
                paint([lo if j<k else hi,edge[j+1],edge[j]])
            paint([lo,hi,edge[k]])
