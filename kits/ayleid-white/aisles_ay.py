"""Gandranen's archive. X across a shelf, +Y towards the reader.
A flight runs along +Y from its top landing. Distances are metres.
"""
import math

import numpy as np

import bays
import works_ay as W
from deposits_ay import SPRING
from lite.mesh import Mesh
from stock import CODEX, BRONZE, PAVE, TRIM, WHITE, slab, sweep


def volume(m, g, at, thick=.078, depth=.23, height=.31, lean=0., yaw=0., pages=False, *, close=False,detailed=False):
    """One damaged binding, foot centred on at. Tilt towards +X before yaw.
    A quarter turn lays it flat, projecting from at out to +height in X.
    One row of AyCodex supplies the boards, joints and fore-edge.
    """
    w, d, h = thick/2, depth/2, height
    c, s = math.cos(lean), math.sin(lean)
    u, v = math.cos(yaw), math.sin(yaw)
    sign = -1 if pages else 1
    # Rotate the bound edge to the back on reversed books. Both orientations
    # share the same bearing at any angle between upright and flat.
    T = np.array([[u*c, v*c, -s], [-v, u, 0], [u*s, v*s, c]])
    row=g.integers(4)
    cover=2+g.integers(2)
    hue=np.array(((1.,.84,.62),(.49,.8,.93),(1.,.5,.34),(.55,.84,.56),
                  (.74,.59,.62),(1.,.92,.81))[g.integers(6)])*g.uniform(.87,1.19)
    paper=np.array((1.,.92,.74))*g.uniform(.82,1.23)
    if close:
        # Spend the extra edges only where the reader can reach the boards.
        axes=T*np.array([sign,sign,1])[:,None]
        _binding(m,g,np.array(at)+[0,0,abs(w*s)],
                 axes,w,d,h,row,cover,hue,paper,detailed=detailed)
        return m
    a = np.array([[-w,-d,0], [w,-d,0], [w,d,0], [0,d+.012,0], [-w,d,0]])
    p = np.vstack((a, a+[0,0,h]))*[sign,sign,1] @ T + at
    p[:,2] += abs(w*s)
    faces,maps,tones=[],[],[]
    def panel(ids,col,tint,left=.022,right=.978):
        faces.append(p[list(ids)])
        maps.append([((col+u)/4,(row+v)/4) for u,v in
                     ((left,.022),(right,.022),(right,.978),(left,.978))])
        tones.append(tint)
    panel((2,3,8,7),0,hue,.022,.5)
    panel((3,4,9,8),0,hue,.5,.978)
    panel((0,1,6,5),1,paper)
    panel((5,6,7,9),1,paper)
    panel((4,2,1,0),1,.68*paper)
    panel((7,8,9,9),0,hue)
    panel((4,3,2,2),0,.69*hue)
    for i,j in ((1,2),(4,0)):
        panel((i,j,j+5,i+5),cover,hue)
    # Shallow raised cords. The small return keeps the ridge from looking
    # painted on, especially where the spine is turned into the aisle.
    if g.random()<.52:
        for z in (.128,.85):
            for k in (2,3):
                a,b=p[k:k+2]+T[1]*sign*.0014
                t=T[2]*h
                faces.append([a+t*z,b+t*z,b+t*(z+.025),a+t*(z+.025)])
                maps.append(((.336,.07),(.365,.07),(.365,.077),(.336,.077)))
                tones.append((1.,.71,.31))
    ix = [0,1,2,0,2,3]
    m.tris(CODEX,np.asarray(faces)[:,ix],np.asarray(maps)[:,ix],np.repeat(np.asarray(tones)[:,None,:],6,1))
    return m


def _binding(m,g,foot,axes,w,d,h,row,cover,hue,paper, *, detailed=False):
    """Clipped leather boards round sewn signatures. All coordinates before tilt."""
    faces,maps,tones=[],[],[]
    def panel(points,col,tint,uv):
        order=[0,1,2] if len(points)==3 else [0,1,2,0,2,3]
        faces.extend(np.asarray(points)[order])
        maps.extend((np.asarray(uv)[order]+[col,row])/4)
        tones.extend([tint]*len(order))

    inset=w-g.uniform(.004,.007)
    # Local wear must never change the sequence used to place the next book.
    wear=np.random.default_rng(int(1e10*inset))
    flat=abs(axes[0,2])>.9
    exposed=axes[1,1]<0
    rim=[(.02,.025),(.98,.025),(.98,.06),(.02,.06)]
    for hand in (-1,1):
        # Each corner is worn back separately. A narrow inner lip casts
        # shadow over the glued ends. The spine closes the rear edge.
        a,b=g.uniform(.003,.019,2)
        outline=np.array([[-d+a,0],[d,0],[d,h],[-d+b,h],[-d,h-b],[-d,a]])
        if hand<0:
            outline=outline[::-1]
        outer=np.column_stack((np.full(6,w*hand),outline))
        inner=outer.copy()
        inner[:,0]=inset*hand
        uv=.022+.956*(outline+[d,0])/[2*d,h]
        for ids in ([0,1,2,3],[0,3,4,5]):
            panel(outer[ids],cover,hue,uv[ids])
            panel(inner[ids][::-1],cover,hue*.53,uv[ids][::-1])
        for j in range(6):
            if outline[j,0]==outline[j-1,0]==d:
                continue
            tint=hue*g.uniform(.64,1.34)
            fore_edge=max(outline[j-1,0],outline[j,0])<0
            if fore_edge:
                tint=tint*.56+np.array([.58,.37,.21])
            # A folded dog-ear turns inwards. Only the thin, abraded tip
            # bends, leaving the broad board and its bearing plane intact.
            if detailed and (flat or exposed) and fore_edge and outline[j,0]!=outline[j-1,0]:
                tip=(outer[j-1]+outer[j])*.5
                corner=[-d,h if tip[2]>h/2 else 0.]
                tip[1:]+=wear.uniform(.35,.81)*(corner-tip[1:])
                tip[0]-=hand*wear.uniform(.001,.004)
                back=tip.copy()
                back[0]-=hand*(w-inset)*.44
                mark=.022+.956*(tip[1:]+[d,0])/[2*d,h]
                panel([outer[j-1],tip,outer[j]],cover,tint,[uv[j-1],mark,uv[j]])
                panel([inner[j],back,inner[j-1]],cover,hue*.56,[uv[j],mark,uv[j-1]])
                panel([inner[j-1],back,tip,outer[j-1]],cover,tint*1.38,rim)
                panel([back,inner[j],outer[j],tip],cover,tint*.72,rim)
            else:
                panel([inner[j-1],inner[j],outer[j],outer[j-1]],cover,tint,rim)

    # Folded sections extend unevenly past one another at the cut edge.
    steps=5 if w>.04 else 4
    sections=[]
    for i,x in enumerate(np.linspace(-inset,inset,steps+1)):
        cut=-d+g.uniform(.003,.012)
        tail,head=g.uniform(.003,.009,2)
        shade=g.uniform(.88,1.09,3) if i else None
        sections.append((x,cut,tail,h-head,shade))
    lip=min(q[1] for q in sections)
    # Keep the longest leaf and both board contacts. Turn back the torn
    # corners of shorter gatherings and let the centre ripple independently.
    folds=0
    prev=None
    for i,(x,cut,low,high,shade) in enumerate(sections):
        edge=[[x,d,low],[x,cut,low],[x,cut+.002,high],[x,d,high]]
        if detailed:
            curl=wear.uniform(.003,.019,2)
            if cut>lip:
                edge[1][1]+=curl[0]*wear.random()
            edge[2][1]+=curl[1]*wear.random()
            sway=wear.uniform(-.002,.002) if 0<i<steps else 0.
            edge[2:2]=[[x,cut,low+curl[0]],
                       [x+sway,max(lip,cut+wear.uniform(-.004,.006)),h*wear.uniform(.36,.64)],
                       [x,cut+.002,high-curl[1]]]
        edge=np.array(edge)
        u=.115+.77*i/steps
        if i in (0,steps):
            # Fan each half from the spine so the creases stay outside.
            caps=([0,1,2],[0,2,3],[0,3,6],[6,3,4],[6,4,5]) if detailed else ([0,1,2],[0,2,3])
            for ids in caps:
                face=edge[ids if i==0 else ids[::-1]]
                panel(face,1,paper*.67,.12+.76*(face[:,1:]+[d,0])/[2*d,h])
        if prev is not None:
            for j in range(len(edge)-1):
                points=np.array([prev[j],edge[j],edge[j+1],prev[j+1]])
                if j in (0,len(edge)-2):
                    uv=[(last,.034),(u,.034),(u,.96),(last,.96)]
                    panel(points,1,paper*shade[0 if j==0 else 2],uv)
                    continue
                uv=np.column_stack(([last,u,u,last],.034+.926*points[:,2]/h))
                tint=paper*shade[1]
                if detailed and j in (1,4):
                    # A raised fold replaces the flat corner. Keep the
                    # fold inside the old block, even at the longest leaf.
                    room=points[:,1].mean()-lip
                    if folds<4 and room>.003 and wear.random()<.48:
                        folds+=1
                        tip=points.mean(0)
                        tip[1]-=min(room,.007)
                        for k,factor in enumerate((.58,1.22,.77,1.04)):
                            panel([points[k-1],points[k],tip],1,tint*factor,
                                  [uv[k-1],uv[k],uv.mean(0)])
                        continue
                    tint=tint*wear.uniform(.64,1.)
                panel(points,1,tint,uv)
        prev,last=edge,u

    if detailed and exposed:
        # Slit leaves at different depths in the gathering. Set both ends
        # back into the paper. A narrow nick divides the two loose tips.
        for j in range(6):
            k=wear.integers(steps)
            x,cut,*_=sections[k]
            x1,cut1,*_=sections[k+1]
            x+=(x1-x)*wear.uniform(.21,.79)
            y=min(cut,cut1)
            z=wear.uniform(.09,.62)*h
            length=wear.uniform(.14,.32)*h
            rise=wear.uniform(.0015,.005)
            drift=wear.uniform(.0006,.0018)*(-1)**j
            notch=wear.uniform(.31,.66)
            profile=[(0.,.017,0.),(notch-.19,-rise,.6),
                     (notch,-rise*.25,.24),(notch+.09,-rise*.78,1.),(1.,.017,0.)]
            edge=np.array([[x+drift*f,y+offset,z+t*length] for t,offset,f in profile])
            uv=np.column_stack((.35+edge[:,1]-y,.034+.926*edge[:,2]/h))
            for ids in ([0,1,2],[0,2,4],[2,3,4]):
                panel(edge[ids],1,paper*wear.uniform(.91,1.28),uv[ids])
                panel(edge[ids[::-1]],1,paper*.75,uv[ids[::-1]])
    if detailed and flat:
        # The head and tail show in the stack even with the fore-edge
        # hidden. Stagger the free tips and curl them into the next leaf.
        for i in range(1,steps,2):
            x,cut,lo,hi,_=sections[i]
            for sign in (-1,1):
                lip_z=hi if sign>0 else lo
                length=wear.uniform(.047,.133)
                start=cut+wear.uniform(.008,.046)
                rise=min(wear.uniform(.002,.007),h-hi if sign>0 else lo)
                split=wear.uniform(.18,.52)
                curl=wear.uniform(.001,.003)*sign
                for t,f in ((0.,-.5),(split,1.),(split+.12,.34),(1.,-.76)):
                    y=start+t*length
                    u=.024+.952*t
                    root=[x,y,lip_z-sign*.016]
                    tip=[x+curl*f,y,lip_z+sign*rise*f]
                    if t:
                        face=[base,root,tip,last_tip]
                        uv=[(.371,v),(.371,u),(.378,u),(.378,v)]
                        panel(face,1,paper*1.11,uv)
                        panel(face[::-1],1,paper*.68,uv[::-1])
                    base,last_tip,v=root,tip,u

    # The endcaps enclose a convex back.
    arc=np.array([[w,d,0],[w*.65,d+.011,0],[0,d+.015,0],[-w*.65,d+.011,0],[-w,d,0]])
    panel([arc[4],arc[0],arc[0]+[0,0,h],arc[4]+[0,0,h]],0,hue*.54,rim)
    for z,order in ((0,[4,3,2,1,0]),(h,[0,1,2,3,4])):
        cap=arc[order]+[0,0,z]
        panel(cap[:4],0,hue,rim)
        panel(cap[[0,3,4]],0,hue,rim[:3])
    # Reuse the small front-board stamp on narrow backs. Offset the bands
    # independently of the sewing so no two editions align down the run.
    stamp=wear.choice([0,0,2,2,3])
    bottom,top=wear.uniform(.019,.233),wear.uniform(.769,.982)
    tint=hue*wear.uniform(.74,1.19)
    if wear.random()<.39:
        top,bottom=bottom,top
    # Repeat the board die in shorter fields on long, narrow backs.
    # A mirrored pair can meet at the tooling line without a texture seam.
    fields=[(0.,h,bottom,top)]
    if detailed and not exposed:
        # The centres of neighbouring flat volumes lie 58–93 mm apart.
        # Each crosses one or two divisions of the three-die cycle.
        die=int(foot[2]//.056)%3 if flat else wear.integers(3)
        if die==2:
            stamp=wear.choice([2,3])
            split=h*wear.uniform(.41,.59)
            fields=[(0.,split,.033,.953),(split,h,.953,.033)]
        elif die==1:
            stamp=wear.choice([2,3])
            fields=[(0.,h,.035,.965)]
        else:
            stamp=0
    for j in range(4):
        a,b=arc[j:j+2]
        lo=.022+.239*j
        hi=lo+.239
        for start,end,v0,v1 in fields:
            panel([a+[0,0,start],b+[0,0,start],b+[0,0,end],a+[0,0,end]],
                  stamp,tint,[(lo,v0),(hi,v0),(hi,v1),(lo,v1)])
    for z in g.choice([.13,.32,.69,.86],size=2 if w>.035 else 1,replace=False):
        # Leather sewing bands retain different amounts of leaf.
        if detailed:
            z+=wear.uniform(-.047,.047)
        width=wear.uniform(.003,.006)
        gilding=wear.uniform(.22,.92)
        gold=np.array([1.25,.89,.39])*gilding+hue*(1-gilding)
        ridge=arc.copy()
        ridge[:,1]+=[0,.003,.004,.003,0]
        ridge[:,2]=z*h+wear.uniform(-.0015,.0015,5)
        for j in range(4):
            a,b=arc[j:j+2]+[0,0,z*h]
            c,e=ridge[j:j+2]
            panel([a-[0,0,width],b-[0,0,width],e,c],0,hue*.71,rim)
            foil=gold
            if detailed:
                loss=wear.uniform(.18,.71) if j in (1,2) else wear.uniform(.03,.24)
                foil=gold*(1-loss)+hue*.48*loss
            panel([c,e,b+[0,0,width],a+[0,0,width]],1,foil,
                  [(.38,.4),(.62,.4),(.62,.43),(.38,.43)])
    m.tris(CODEX,np.asarray(faces)@axes+foot,np.asarray(maps),np.asarray(tones))


def _roll(m,g,x,z,r,depth,sides=16):
    """An open spiral of parchment with a lifted flap and a leather tie."""
    phase=g.uniform(0.,math.tau)
    out=g.uniform(.64,.94)*depth
    a=np.linspace(0.,math.tau,sides+1)+phase
    cs,sn=np.cos(a),np.sin(a)
    torn=np.interp(np.linspace(0.,16.,len(a)),np.arange(17),g.uniform(-.003,.003,17))
    torn[-1]=torn[0]
    edge=out+torn*1.74+.005*np.sin(2*a)+.004*np.cos(3*a)+.009*np.sin(phase+a)
    col=np.array([1.,g.uniform(.66,.9),g.uniform(.36,.61)])*g.uniform(.59,1.14)
    bore=r*g.uniform(.602,.729)*(1.+.074*sn-.039*np.cos(3*a))
    # Keep a deep, dark bore. Face the rolled surface outwards, the bore
    # inwards and the exposed cut end towards the reader.
    radius=np.stack([np.full_like(a,r),np.full_like(a,r),bore,bore*.8])
    y=np.array([np.full_like(a,.04),edge,edge-.003,edge-.147])
    P=np.stack((x+radius*cs,y,z+radius*sn),2)
    UV=np.stack(np.broadcast_arrays(a*r/4,np.array([0.,.09,.1,.13])[:,None]),2)
    tones=np.array([.36,1.,.79,.067])[:,None,None]*col
    tones=tones*(.88+.12*np.cos(a*3))[None,:,None]
    # Wrap the exposed cut sheet across the parallel signatures on the
    # paper strip. A slight drift in U leads the eye into the spiral.
    m.grid(WHITE,P[:2],UV[:2],tones[:2],smooth=True,back=True)
    m.grid(WHITE,P[2:],UV[2:],tones[2:],smooth=True,back=True)
    t=np.linspace(0.,1.,sides+1)
    cut=np.stack([np.stack([u+.008*t,.028+.19*t],1) for u in (.295,.446)])
    m.grid(CODEX,P[1:3],cut,tones[1:3]*[1.81,2.18,2.54],smooth=True,back=True)
    m.poly(WHITE,P[-1,-2::-1],col=.046)
    # The spiralling rim buckles and turns back over itself. Sink the
    # inner edge through the cut face so there is no gap at the crease.
    ids=np.arange((sides*3 if sides>16 else sides*3//2)+1)%sides
    t=np.linspace(.014,.992,len(ids))[:,None]
    q=P[1,ids]*(1-t)+P[2,ids]*t
    v=np.stack([cs[ids],0*ids,sn[ids]],1)
    f=t[:,0]*math.pi
    height=.003+.001*np.sin(12*f+phase)+.009*np.sin(f)**2*np.sin(4*f+phase)**4
    lip=q+(.001+.16*height[:,None])*v
    lip[:,1]+=height
    root=q-.002*v-[0.,.003,0.]
    uv=np.stack(np.broadcast_arrays(np.arange(len(ids))*.007,[[0],[.002]]),2)
    m.grid(WHITE,[root,lip],uv,col=col*1.36,smooth=True)
    if sides>16:
        # The last turn comes loose at the mouth. Pitch one edge outward
        # while the other disappears into the dark centre of the scroll.
        ids=np.arange(sides//2+1)
        t=np.linspace(0.,1.,len(ids))
        curl=P[2,ids].copy()
        curl[:,1]+=.028*np.sin(math.pi*t)+.004*np.sin(5*math.pi*t)
        curl[:,0]-=.016*t*cs[ids]
        curl[:,2]-=.016*t*sn[ids]
        heel=P[2,ids].copy()
        heel[:,1]-=.036
        heel[:,0]-=.007*cs[ids]
        heel[:,2]-=.007*sn[ids]
        m.grid(WHITE,[heel,curl],UV[:2,:len(ids)],col=col*1.61,smooth=True)
        if phase>1.3:
            # Draw a second free sheet inside the bore. A long tapered edge
            # unwinds, exposing its dark reverse where the corner folds back.
            count=sides*3//4
            ids=(np.arange(count)+int(phase*7))%sides
            t=np.linspace(0.,1.,count)
            outward=np.stack([cs[ids],0*t,sn[ids]],1)
            lift=np.sin(math.pi*t)**.56
            rip=np.sin(21*t+phase)*np.sin(13*t+phase)**6
            corner=np.exp(-((t-.74)/.135)**2)
            A=P[2,ids]
            def leaf(offset,reach):
                return A-outward*offset[:,None]+np.outer(reach,[0.,1.,0.])
            toe=leaf(.006*lift-.002,-.04+0*t)
            fold=leaf(lift*.012,-.018+.016*lift)
            lip=leaf((.023*lift+.009*corner)*r/.082,
                     lift*(.014+.004*rip+.018*corner)-.002)
            paper=np.stack([toe,fold,lip])
            uv=np.stack(np.broadcast_arrays(.092*t,[[0.],[.008],[.016]]),2)
            for back,bleach in ((False,.77),(True,1.56)):
                m.grid(WHITE,paper,uv,col=bleach*col,back=back,smooth=True)
    # A torn corner of the outer sheet hangs over the cut face. One
    # edge stays under the strap, the other curls up from the roll.
    knots=7 if sides>16 else 4
    ids=np.arange(knots)
    t=np.linspace(0.,1.,knots)
    reach=.029+.019*math.sin(7*phase)
    flap=P[1,ids].copy()
    torn=np.sin(math.pi*t)**.65
    flap[:,1]+=reach*torn+.006*np.sin(t*16)
    flap[:,[0,2]]+=np.outer(torn,[.009,.012])*np.stack([cs[ids],sn[ids]],1)
    base=P[1,ids].copy()
    base[:,1]-=.072
    bow=(base+flap)*.5
    bow[:,[0,2]]+=.003*torn[:,None]*np.stack([cs[ids],sn[ids]],1)
    paper=np.stack([base,bow,flap]) if sides>16 else np.stack([base,flap])
    for back,k in ((True,1.45),(False,.81)):
        m.grid(WHITE,paper,UV[:len(paper),:knots],col=k*col,back=back,smooth=True)
    if g.random()<.63:
        # Visible portion of a flat binding strip on the upper shoulder.
        t=np.linspace(-.35,math.pi+.35,10)
        belt=np.stack([x+(r+.002)*np.cos(t),out-.063+.009*np.sin(t),z+(r+.002)*np.sin(t)],1)
        m.grid(WHITE,[belt,belt+[0,.016,0]],UV[:2,:10],col=(.34,.143,.055),back=True)
        if sides>16 and phase>4.93:
            # The folded witness tab is held beneath the binding.
            t=np.linspace(0.,1.,9)
            path=belt[3]+np.stack([.026*np.sin(2*t),.121*t,
                                   .012*np.sin(4*t)-.052*t**3],1)
            tab=np.stack([path-.009*np.array([1.,0.,0.]),path+.009*np.array([1.,0.,0.])])
            tab[0,-1,2]+=.012
            for back in (True,False):
                m.grid(WHITE,tab,UV[:2,:9],col=np.array([.84,.54,.29]),back=back)



def _tablet(m,g,x,z,w,depth):
    """Thumb-smoothed clay, impressed with a branching reed."""
    h=g.uniform(.26,.37)
    y=g.uniform(.59,.86)*depth
    c=np.array([.95,g.uniform(.31,.55),.21])*g.uniform(.56,1.)
    # Eight corners share the same outline through the chamfer and
    # the narrow sunken border. The bottom flats bear on the shelf.
    a,b,d,e=g.uniform(.035,.118,4)
    outline=np.array([[.5-a,0],[-.5+b,0],[-.5,b],[-.5,1-d],
                      [-.5+d,1],[.5-e,1],[.5,1-e],[.5,a],[.5-a,0]])
    relief=[(-.14,.94,.54),(-.026,1.,.79),(-.009,.96,1.14),
            (0.,.86,1.),(-.009,.819,.41),(-.004,.77,.96)]
    rings=[]
    for off,size,_ in relief:
        rings.append(np.column_stack([x+w*size*outline[:,0],np.full(9,y+off),
                                      z+h*((0 if off==-.14 else .5*(1-size))+size*outline[:,1])]))
    # Split the long facets into individual bites along the rolled
    # edge. Preserve the two bearing flats and the inscribed field.
    chip=bays.rng(f"fired rim {x} {z} {w}")
    pos=np.asarray(rings)
    uv=np.stack(np.broadcast_arrays(np.arange(9)*.037,np.array([0,.03,.035,.04,.043,.046])[:,None]),2)
    shades=np.array([t for _,_,t in relief])[:,None,None]*c
    t=np.array([0.,.19,.48,.72])
    def split(a):
        rows=np.stack([a[:,:-1]*(1.-k)+a[:,1:]*k for k in t],axis=2)
        return np.concatenate([rows.reshape((len(a),-1,a.shape[-1])),a[:,-1:]],1)
    q=split(pos)
    uv=split(uv)
    scuff=chip.uniform(.0,1.,q.shape[:2])**4
    scuff[:,-1]=scuff[:,0]
    scuff[[0,-1]]=0.
    q[:,:,1]-=.009*scuff
    q[:,:,0]+=(x-q[:,:,0])*scuff*.067
    q[:,:,2]+=(z+h*.5-q[:,:,2])*scuff*.043
    shades=shades*(1.-scuff[:,:,None]*[.43,.58,.63])
    m.grid(WHITE,q,uv,shades,smooth=False)
    m.poly(WHITE,pos[-1,:-1],col=c)
    m.poly(WHITE,pos[0,-1:0:-1],col=.55*c)

    # Join the leaves to a curving midrib. Both halves of each leaf meet
    # along a single ridge, with their margins embedded in the clay.
    def blade(X,Z,width,rise):
        path=np.column_stack([X,np.full(len(X),y-.0043),Z])
        v=np.gradient(path,axis=0)
        across=np.stack([-v[:,2],v[:,1],v[:,0]],1)/np.linalg.norm(v,axis=1)[:,None]
        delta=across*np.array(width)[:,None]
        centre=path.copy()
        centre[:,1]+=rise
        P=np.stack([path+delta,centre,path-delta])
        shade=np.broadcast_to(np.array([.48,1.28,.73])[:,None,None]*c,P.shape)
        m.grid(WHITE,P,P[:,:,[0,2]]/4,col=shade,smooth=False)

    # Running impressions made with the same split stylus run around
    # the field, including places where the outer ridge has flaked.
    for side in (-1,1):
        for j in range(7):
            if chip.random()<.18:
                continue
            cx=x+w*(j-3)*.091
            cz=z+h*(.5+.32*side)
            blade(np.array([cx-.008,cx,cx+.006]),
                  np.array([cz,cz+.008*side,cz+.011*side]),[.0007,.004,.001],.004)
    n=g.integers(2,5)
    bend=g.uniform(-.069,.069)
    def stem(t):
        return x+w*bend*np.sin(t*math.tau)
    # The signs use the width of the nib as a unit. A double flower marks
    # a heading, a crescent the moon and the notches a count of dry seasons.
    # Keep a border of unmarked clay between the cuts and the retainer.
    sign = int(1000*y+80*w)%5
    def stroke(points,thickness=.007,rise=.006):
        p=np.asarray(points)
        widths=np.sin(np.linspace(.065,math.pi-.065,len(p)))**.55
        blade(x+w*p[:,0],z+h*p[:,1],widths*thickness,rise)
    def star(cx,cz,rays,scale):
        for a in np.arange(rays)*math.tau/rays:
            t=np.array([.03,.52,1.])*scale
            stroke(np.stack((cx+t*math.cos(a),cz+t*math.sin(a)*.79),axis=1),.011,.011)
    if sign==1:
        star(0.,.61,8,.279)
        for j in range(3):
            stroke([(-.26+.19*j,.22),(-.215+.19*j,.29),(-.21+.19*j,.36)],.009)
    elif sign==2:
        for offset in (0.,.064):
            a=np.linspace(.13,math.pi-.13,11)
            stroke(np.stack((.285*np.cos(a),.55+offset-.252*np.sin(a)),1))
        star(0.,.68,6,.145)
    elif sign==3:
        for row in range(4):
            for j in range(3+int(row%2==0)):
                u=-.275+j*.151
                v=.245+.153*row
                stroke([(u,v+.083),(u+.047,v+.04),(u+.105,v+.007)],.01,.007)
    else:
        t=np.linspace(.155,.844,2*n+1)
        blade(stem(t),z+h*t,np.linspace(.009,.002,len(t)),.009)
        for j in range(n):
            for hand in (-1,1):
                u=t[j*2]+(.024 if hand==1 else 0)
                tip=x+hand*w*g.uniform(.247,.314)
                X=stem(u)+(tip-stem(u))*np.array([0.,.4,.76,1.])
                Z=z+h*(u+g.uniform(.151,.199)*np.array([0.,.22,.53,1.]))
                blade(X,Z,w*np.array([.009,.047,.061,.002]),[.005,.014,.01,.002])
                # Incise two side veins at the base of the pointed leaf.
                for k in (1,2):
                    side=hand*w*.081
                    vein=np.array([X[k]-.033*w*hand,X[k],X[k]+side])
                    levels=Z[k]+np.array([-.028,.059,.074])*h
                    blade(vein,levels,[.00078,.0026,.00084],[.008,.006,.001])
    for hand in (-1,1):
        stroke([(hand*.32,.16),(hand*.305,.26),(hand*.33,.54),(hand*.318,.84)],.003,.004)


def _stock(m,g,layer,left,right,z,depth,full,sides=16,detailed=False):
    x = left
    if layer=="rolls":
        # Rows sit in the hollows of those below, never over an empty slot.
        step = .185
        n = int((right-left)/step)
        count = min(n,round(n*full*g.uniform(.85,1.25)))
        x += g.uniform(0.,right-left-count*step)
        # Rest each upper roll on the actual pair below. A little play
        # between the rolls lets the scribe file thinner sheets alongside.
        for j in range(count):
            r=g.uniform(.065,.091)
            centre=np.array([x+(j+.5)*step,z+r])
            _roll(m,g,*centre,r,depth,sides)
            if j and g.random()<.82:
                top=g.uniform(.071,.09)
                delta=centre-prev
                dist=np.linalg.norm(delta)
                along=((old+top)**2-(r+top)**2+dist**2)/(2*dist)
                lift=math.sqrt((old+top)**2-along**2)
                seat=prev+(delta*along+np.array([-delta[1],delta[0]])*lift)/dist
                _roll(m,g,*seat,top,depth,sides)
            prev,old=centre,r
        return
    while x < right-.085:
        if g.random()>full:
            x+=g.uniform(.12,.31)
        elif layer=="clay":
            w = g.uniform(.20,.32)
            if x+w>right:
                break
            _tablet(m,g,x+w/2,z,w,depth)
            x+=w+.014
        elif g.random()<.17 and x+.36<right:
            base=z
            for _ in range(g.integers(2,5)):
                thick=g.uniform(.058,.093)
                volume(m,g,(x+.023,g.uniform(.19,.28),base),thick,.237,g.uniform(.265,.308),
                       math.pi/2,g.uniform(-.047,.047),g.random()<.45,close=True,detailed=detailed)
                base+=thick
            x+=.36
        else:
            thick,h = g.uniform(.063,.112),g.uniform(.247,.359)
            tilt = g.uniform(.16,.62) if g.random()<.18 else g.uniform(-.032,.035)
            span = thick+abs(math.sin(tilt))*h+.017
            if x+span>right:
                break
            volume(m,g,(x+thick/2,g.uniform(.20,.29),z),thick,g.uniform(.19,.255),h,
                   tilt,g.uniform(-.028,.028),g.random()<.29,close=True,detailed=detailed)
            x+=span+.004


def _broken_board(m,half,side,seed):
    """Cut the shelf across the grain and leave a torn edge and crumbling fillet."""
    from stock import jag,unit
    rng=bays.rng(f"fallen-board {half} {side} {seed}")
    base=np.array([side*(half-.07),.24,1.077])
    end=np.array([base[0]*rng.uniform(.19,.37),.24,rng.uniform(.745,.914)])
    axis=unit(end-base)
    across=unit(np.cross(axis,[0,0,1]))
    up=np.cross(across,axis)
    shape=np.array([[-.206,-.024],[-.181,-.036],[.18,-.036],[.206,-.024],
                    [.206,.019],[.183,.036],[.072,.036],[-.063,.036],[-.182,.036],[-.206,.019]])
    ring=shape[:,:1]*across+shape[:,1:]*up
    a=base+ring
    b=end+ring+rng.uniform(-.086,.087,(len(ring),1))*axis
    b+=rng.uniform(-.01,.01,(len(ring),1))*up
    for j in range(len(a)):
        k=(j+1)%len(a)
        bays.toward(m,WHITE,[a[j],a[k],b[k],b[j]],end+ring[j]*3,rng.uniform(.61,.9))
    jag(m,WHITE,b,axis,rng,.071,.61)
    for i in (1,4,7,9):
        tip=b[i]
        bays.block(m,tip-[0.,0.,.01],rng,rng.uniform(.018,.041),WHITE,.61)
    for j in range(8):
        pos=(rng.uniform(.06,half-.13)*side,rng.uniform(.151,.437),.185)
        bays.block(m,pos,rng,rng.uniform(.023,.086),WHITE,rng.uniform(.47,.82))


def _pinheads(m,g,at):
    """Fruit bodies and grains in the damp skin on top of one cover."""
    for j in range(15):
        pin=j<5
        radius=g.uniform(.005,.012) if pin else g.uniform(.002,.006)
        stem=g.uniform(.011,.028) if pin else .002
        n=8 if pin else 5
        a=np.linspace(0.,math.tau,n+1)
        x,y=g.uniform(-.051,.051,2)
        base=at+[x,y,-.001]
        radial=np.stack((np.cos(a),np.sin(a),np.zeros_like(a)),1)
        wobble=g.uniform(.84,1.21,len(a))
        wobble[-1]=wobble[0]
        radial*=wobble[:,None]
        lean=g.uniform(-.29,.29,2)
        direction=np.r_[lean,1.]
        tone=g.uniform(.62,1.12)*np.array([.82,.52,.235] if pin else [.22,.25,.08])
        rings=[(.21,0.,.47),(.14,stem,.84),(.97,stem-.001,.44),
               (.81,stem+radius*.33,.91),(.34,stem+radius*.74,1.19)] if pin else [
               (1.,0.,.24),(.63,radius*.91,.81)]
        points=np.stack([base+r*radius*radial+z*direction for r,z,_ in rings])
        uv=np.stack(np.broadcast_arrays(a[None,:]*radius/4,
                    np.arange(len(rings))[:,None]*.003),2)
        shades=np.array([c for _,_,c in rings])[:,None,None]*tone
        m.grid(WHITE,points,uv,col=np.broadcast_to(shades,points.shape),smooth=True)
        m.poly(WHITE,points[-1,:-1],col=tone)


def press(width,layer,seed,full=.91,broken=False,clear=None,depth=.46,rows=4, *, portable=False,detailed=False):
    """A stack with its back against the wall. Leave one whole course dry
    for titled books, or lose the middle shelves into a drift of bindings.
    """
    m = Mesh()
    g = bays.rng(f"press-{seed}-{layer}")
    b = width/2
    for s in (-1,1):
        x = s*(b-.057)
        slab(m,TRIM,x-.055,.012,x+.055,depth-.056,.02,.23+.45*rows,.012,row=bays.band("flutes"))
        bays.spun(m,(x,depth-.05,0),bays.shaft(.23+.45*rows,.066),6,0,math.pi)
    for i in range(rows+1):
        z = .19+.45*i
        if broken and i in (1,2):
            continue
        if detailed and i<2:
            # A smooth seat for books, with scallops worn out of the
            # projecting lip. The centre of each usable board stays flat.
            thick=.19 if not i else .072
            u=np.linspace(.117-b,b-.117,13 if width>1.7 else 8)
            side=bays.rng(f"rub {i} {seed}")
            bite=.001+.014*side.random(len(u))**4
            bite[[0,-1]]=.003
            prof=np.stack([np.stack([u,depth-dist+0*u,z-drop+0*u],1)
                           for dist,drop in ((.01,.0),(.0,bite),(.0,thick-.009),(.009,thick))])
            prof[1,:,1]-=.48*bite
            prof[0,:,1]-=.59*bite
            y0,y1=bays.band("knots" if i in (0,rows) else "mould")
            v=np.array([y1,y1-.009,y0+.009,y0])
            rub=side.uniform(.67,.99,len(u))-.31*bite/.015
            for j in range(3):
                for k in range(len(u)-1):
                    q=prof[[j,j+1,j+1,j],[k,k,k+1,k+1]]
                    uv=np.stack([q[:,0]/4.,v[[j,j+1,j+1,j]]],1)
                    m.quad(TRIM,*q[::-1],uv[::-1],col=rub[[k+1,k+1,k,k]])
            for k in range(len(u)-1):
                a,c=prof[0,k:k+2]
                m.quad(WHITE,[u[k],.01,z],[u[k+1],.01,z],c,a,col=.83)
                a,c=prof[-1,k:k+2]
                m.quad(WHITE,a,c,[u[k+1],.01,z-thick],[u[k],.01,z-thick],col=.57)
            for k in (0,-1):
                x=u[k]
                eye=[2*x,0,z]
                for j in range(3):
                    a,c=prof[j:j+2,k]
                    bays.toward(m,WHITE,[a,c,[x,.01,c[2]],[x,.01,a[2]]],eye,.72)
            m.quad(WHITE,[u[0],.01,z-thick],[u[-1],.01,z-thick],
                   [u[-1],.01,z],[u[0],.01,z],col=.53)
        else:
            slab(m,TRIM,.117-b,.01,b-.117,depth,z-(.19 if i==0 else .072),z,.009,
                 .96,True,bays.band("knots" if i in (0,rows) else "mould"))
        if i!=rows and i!=clear and not (broken and i==0):
            _stock(m,g,layer,.124-b,b-.124,z,depth,full,12 if portable else 40,detailed)
    m.solid((0,depth/2,.1+.225*rows),(width,depth,.2+.45*rows))
    if broken:
        # Small damp mats trapped under the fallen boards. The outer
        # strands wrap over the sill, within the footprint of the drift.
        cover=bays.m_cover(m)
        import roots_ay as roots
        wet=bays.rng(f"stacks wet {seed}")
        for _ in range(9):
            at=np.array([g.uniform(.2-b,b-.2),depth+.006,.191])
            side=np.array([g.uniform(.048,.135),0,0])
            curl=g.uniform(.045,.15)
            # The root is pinned between the board and its seat. A few
            # stems double back into damp channels on the face.
            t=np.linspace(0.,1.,13)
            line=at+np.stack([side[0]*np.sin(4*t),-.079+.097*np.sin(2.28*t),
                              .003+.006*np.sin(5*t)-curl*t**3],1)
            roots._root(cover,line,.009*(1-.88*t),5,side[0]*47.,1.31)
            # Alternate pale, curled leaf tips on a jointed stalk.
            for k in (3,8):
                p=line[k]
                lean=wet.uniform(-1.,1.)
                length=wet.uniform(.053,.14)
                def axis(v):
                    return p+length*np.array([v*lean+.072*math.sin(4*v),.65*v,v*(1.82-1.52*v)])
                stalk=np.stack([axis(t) for t in np.linspace(0.,1.,10)])
                roots._root(cover,stalk,np.linspace(.0029,.0007,10),4,lean,1.29)
                for i in range(8):
                    f=i/8
                    hand=(-1)**i
                    centre=axis(f)
                    lengthwise=axis(f+.18)-centre
                    lobe=length*math.sin(.56+2.29*f)*np.array([.32*hand,.04,.11])
                    tip=centre+lengthwise+lobe
                    curl=np.array([0.,.004,.004])
                    mid=(centre+tip)*.5+curl
                    blade=.38*lengthwise-.13*lobe
                    border=[centre,centre+.2*(tip-centre)-blade*.61,mid-blade-curl,
                            centre+.78*(tip-centre)-blade*.53,tip,
                            centre+.79*(tip-centre)+blade*.36,mid+blade*.89-curl,
                            centre+.17*(tip-centre)+blade*.62]
                    tone=np.array([.23,.32,.077])*wet.uniform(.56,1.29)
                    for j in range(8):
                        bays.toward(m,WHITE,[border[j-1],border[j],mid],mid+[0.,1.,.5],tone*(1.-j*.057))
        for j in range(17):
            pos=[wet.uniform(.19-b,b-.19),wet.uniform(.47,.73),.003]
            roots._fallen(m,wet,np.array(pos),np.array([0.,0.,1.]),wet.uniform(.043,.123))
        # Split shelf stone gripped at one end, split across the centre above the spill.
        for s in (-1,1):
            _broken_board(m,b,s,seed)
        # Dark patches run along the stone joint between the books,
        # then return on the step. Keep the old stack sequence intact.
        side=np.array([1.,0.,0.])
        forward=np.array([0.,1.,0.])
        for k in range(6):
            x=wet.uniform(.36-b,b-.36)
            roots._wash(cover,wet,np.array([x,depth-.015,.002]),side,-forward,.49,.164)
        for x in np.arange(.303-b,b-.268,.343):
            start = g.uniform(.207,.241)
            for j in range(2):
                y = start+j*.42
                base=.19 if not j else 0.
                for _ in range(g.integers(2,8-j*3)):
                    thick=g.uniform(.049,.092)
                    turn=g.uniform(-.19,.19)
                    foot=(x-.141*math.cos(turn),y-.141*math.sin(turn),base)
                    volume(m,g,foot,thick,.222,.282,math.pi/2,turn,g.random()<.42,close=True,detailed=detailed)
                    base+=thick
                if wet.random()<.34:
                    continue
                # Pin the mat over the far corner of the top book and
                # drape its tips down the face of that exact binding.
                u=np.array([math.cos(turn),math.sin(turn),0.])
                v=np.array([-math.sin(turn),math.cos(turn),0.])
                position=np.array([x,y,base])
                sign=wet.choice([-1.,1.])
                fuzz=bays.rng(f"lichen {x} {base}")
                _pinheads(m,fuzz,position+sign*.057*u+.049*v)
                for i in range(12):
                    anchor=position+sign*fuzz.uniform(.013,.104)*u+fuzz.uniform(.011,.098)*v
                    # Splinter the advancing edge into folded lobes.
                    anchor[2]+=.002
                    radius=fuzz.uniform(.004,.015)
                    for j in range(3):
                        theta=fuzz.uniform(0,math.tau)
                        axis=u*math.cos(theta)+v*math.sin(theta)
                        cross=u*math.sin(theta)-v*math.cos(theta)
                        mid=anchor+radius*.56*axis+[0.,0.,fuzz.uniform(.002,.009)]
                        tip=anchor+radius*axis+[0.,0.,fuzz.uniform(.002,.012)]
                        colour=np.array([.27,.311,.062])*fuzz.uniform(.36,1.27)
                        for side in (-1,1):
                            edge=anchor+radius*(.49*axis+.28*side*cross)
                            bays.toward(m,WHITE,[anchor,mid,edge],mid+[0.,0.,1.],colour*.54)
                            bays.toward(m,WHITE,[tip,edge,mid],mid+[0.,0.,1.],colour)
                for k in range(4):
                    w=wet.uniform(.018,.053)
                    tuck=position+sign*wet.uniform(.036,.101)*u+.114*v+[0.,0.,.003]
                    roots.lock(cover,tuck-w*u,tuck+w*u,-v*wet.uniform(.051,.139),
                               'moss',N=(0.,0.,1.),bow=.003,col=wet.uniform(.76,1.46))
                    roots.lock(cover,tuck-w*u,tuck+w*u,v*.009-[0.,0.,wet.uniform(.041,.115)],
                               'beard',N=v,bow=.008,col=wet.uniform(.76,1.46))
        m.solid((0,.52,.13),(width-.18,.49,.26))
    return m


def lectern(w=.82,d=.625,h=1.04):
    """A level reading desk, clasped by two bronze sprays."""
    import bloom_ay as B
    m = Mesh()
    slab(m,TRIM,-w*.42,-d*.42,w*.42,d*.42,0,.12,.025,row=bays.band("knots"))
    bays.spun(m,(0,0,.12),[(.245,0,"plain"),(.19,.079,"mould"),(.095,.27,"flutes"),
                          (.118,h-.46,"flutes"),(.253,h-.24,"wells")],12)
    for i in range(10):
        a = i*math.pi/5
        f = np.array([math.cos(a),math.sin(a),0])
        B.folio(m,.098*f+(0,0,h-.35),.26*f+(0,0,h-.093),f,.061,.047,.018)
    slab(m,TRIM,-w/2,-d/2,w/2,d/2,h-.12,h,.021,under=True,row=bays.band("script"))
    for s in (-1,1):
        B.bead(m,[(s*w*.29,0,.08),(s*w*.28,0,.22),(s*w*.175,0,.54),
                  (s*w*.33,0,.83),(s*w*.45,0,h-.09)],.026,BRONZE.mat)
        B.folio(m,(s*w*.17,0,.55),(s*w*.39,0,.86),(0,1,0),.049,.027,.025,BRONZE.mat)
        W.crystal(m,(s*w*.42,-.224,h-.02),.165,.047)
    m.solid((0,0,h/2),(w*.8,d*.81,h))
    m.solid((0,0,h-.06),(w,d,.12))
    return m


def wall(width=3.,high=3.6,seed=0):
    """A solid wall for the ends of the side aisles, front along +Y."""
    import bloom_ay as B
    m = Mesh()
    slab(m,WHITE,0,-.22,width,0,-.12,high,.012,.91)
    m.solid((width/2,-.105,high/2),(width,.21,high))
    bays.run(m,bays.PLINTH,0,width,0,bays.band("mould"))
    bays.run(m,[(0.,0),(.04,.03),(.04,.37),(.14,.42),(.18,.56)],
             0,width,high-.56,bays.band("script"))
    if width==3.:
        from stock import FLOOD
        # Bed the metal tree in a darker inset. Its arched head follows the
        # same springing as the roll above it. Joints die under that roll.
        arc=B.outline(.94,1.31,2.,.014,n=14)
        fraction=np.linspace(0.,1.,9)[:,None]
        X=np.broadcast_to(arc[None,:,0],(len(fraction),len(arc)))
        Z=.19+fraction*(arc[None,:,2]-.19)
        web=np.stack([width*.5+X,.012+.004*np.sin(7*X+Z),Z],2)
        tone=(.61+.08*np.sin(11*X+Z)+.06*np.cos(4*Z-X*3))
        tone[[0,-1]]*=.58
        tone[:,[0,-1]]*=.46
        m.grid(FLOOD,web,web[:,:,[0,2]]/4,tone)
        # Waterleaf capitals with a line of bronze running up the jambs.
        for s in (-1.,1.):
            centre=np.array([1.5+s*1.333,.067,1.68])
            for j in range(-2,3):
                p=centre+[.061*j,.043-.016*abs(j),0]
                B.bead(m,[p-[0,0,1.56],p,p+[.012*j,.035,.26]],.039,WHITE,n=8)
                B.folio(m,p,p+[.026*j,.038,.34-.025*abs(j)],(0,1,0),
                        .05,.074,.048,WHITE,n=6)
            p=centre+[0,.086,0]
            B.bead(m,[p-[0,0,1.52],p,p+[0,.04,.255]],.017,BRONZE.mat)
            for j in (-1,1):
                path=B.outline(.92,1.31,2.,.103)
                path=path[:10] if s>0 else path[9:]
                path[:,0]=1.5+path[:,0]*(1+j*.056)
                path[:,2]+=j*.068*(path[:,2]-2)
                B.bead(m,path,.029,BRONZE.mat,n=6)
        for i in range(0,len(arc)-1,2):
            a,b=arc[i],arc[i+2]
            u=(a+b)*.5
            tip=1.5+u[0]*.85,.076,1.95+(u[2]-2)*.85
            B.folio(m,u+[1.5,.042,0],tip,(0,1,0),.063,.054,.004,WHITE,n=5)
    # Carve a flowering branch into the arch above the furniture.
    for i in range(-3,4):
        a = i*.37
        B.folio(m,(width*.5,0,2.31),(width*(.5+.375*math.sin(a)),.012,2.38+.682*math.cos(a)),
                (0,1,0),width*.049,.072,.02,n=5)
    arch = Mesh()
    B.lancet(arch,width*.86,2.94,.029,r=.059)
    m.add(arch,(width/2,0,0))
    return m


def gateway(width=2.8):
    """A stone tympanum over a lateral exit, visible from either aisle."""
    import bloom_ay as B
    m = Mesh()
    slab(m,WHITE,0,-.065,width,.065,0.,1.51,.009,under=True)
    m.solid((width/2,0,.75),(width,.13,1.5))
    for s in (-1,1):
        for i in range(-3,4):
            a = i*.356
            B.folio(m,(width*.5,s*.07,-.082),(width*(.5+.32*math.sin(a)),s*.068,.66*math.cos(a)),
                    (0,s,0),.094,.037,.015,n=5)
    return m


def flight(length,drop,radius,seed):
    """Flat flags and nosed treads have exactly the same bearing at each seam."""
    m = Mesh()
    g = bays.rng(f"riser-{seed}")
    n = max(1,round(drop/.15) if drop else round(length/.65))
    pitch = length/n
    for i in range(n):
        y,z = pitch*i,-drop*(i+1)/n
        x = g.uniform(-.4,.4)
        for lo,hi in ((-radius,x),(x,radius)):
            from stock import FLOOD
            material=FLOOD if not drop else WHITE
            slab(m,material,lo,y,hi,y+pitch,z-.26,z,.017,g.uniform(.74,.96))
        m.solid((0,y+pitch/2,z-.13),(2*radius,pitch,.26))
        if not drop:
            for s in (-1,1):
                a = np.linspace(0.,math.pi,8)
                path = np.column_stack((s*(.63+.073*np.sin(a)),y+pitch*a/math.pi,z+0*a-.007))
                import bloom_ay as B
                B.bead(m,path,.014,BRONZE.mat,normal=(0,0,1))
                # The return of each inlaid eye is worn through in places.
                # Its tip runs under the surviving guide at both joints.
                a=np.linspace(0.,math.pi,13)
                lobe=np.sin(a)
                worn=bays.rng(f"flag wear {s} {seed} {i}")
                dip=worn.uniform(.0,.011,len(a))*(lobe**2)
                path=np.column_stack((s*(.63-.085*lobe),y+pitch*a/math.pi,z-.007-dip))
                B.bead(m,path,.012,BRONZE.mat,normal=(0,0,1),n=5)
                if (seed+i)%4:
                    for hand in (-1,1):
                        b=np.array([s*.63,y+pitch*.22,z-.005])
                        tip=b+[.032*hand,pitch*.4,0.]
                        B.folio(m,b,tip,(0,0,1),.015,.008,.0,BRONZE.mat,.83,5)
    return m


def vault(length,drop,radius,stone=WHITE):
    """Continue a fan vault along a descending flight, including both ribs
    and web. Shear each vertex from its station, so adjacent mouths coincide.
    """
    import bloom_ay as B
    fan = B.vault(2*radius,length,1.4,stone)
    m = Mesh()
    for k,(p,u,c,_) in fan.merged().items():
        p[...,1]+=length/2
        p[...,2]+=SPRING-drop*p[...,1]/length
        m.tris(k,p,u,c)
    n = max(1,round(drop/.28))
    for i in range(n):
        m.solid((0,length*(i+.5)/n,SPRING+1.41-drop*(i+.5)/n),(radius*2,length/n,.26))
    return m


def cheek(length,drop,side,radius):
    """The outer wall remains continuous, even where a shelf has failed."""
    m = Mesh()
    x = side*radius
    for z,h,t in ((-.28,2.4,.64),(2.12,1.16,.93)):
        from stock import FLOOD
        bays.toward(m,FLOOD if z<0 else WHITE,[(x,0,z),(x,length,z-drop),(x,length,z+h-drop),(x,0,z+h)],(0,0,0),t)
    # Moulded impost under the web. The wall above is visible between ribs.
    path = [(x,0,2.08),(x,length,2.08-drop)]
    sweep(m,TRIM,path,[(-.13,-.068),(.065,-.068),(.086,.055),(-.13,.055)],
          row=bays.band("knots"),caps=(True,True))
    n=max(1,round(drop/.28))
    for i in range(n):
        m.solid((x+side*.08,length*(i+.5)/n,1.35-drop*(i+.5)/n),(.18,length/n,3.14))
    return m


def _curve(m,length,bend):
    """Carry the two radial end planes and collision around a turn."""
    radius=length/bend
    def warp(p):
        a=p[...,1]/radius
        r=radius+p[...,0]
        return np.stack((r*np.cos(a)-radius,r*np.sin(a),p[...,2]),-1)
    out=Mesh()
    for mat,(p,u,c,_) in m.merged().items():
        out.tris(mat,warp(p),u,c)
    corners=np.array(np.meshgrid(*[[-.5,.5]]*3)).reshape(3,-1).T
    for x,y,z,w,d,h,_ in m.boxes:
        out.hull(warp(corners*[w,d,h]+[x,y,z]))
    return out


def members(length=2.8,drop=0.,layer="books",seed=0,fork=0,radius=1.4,bend=0.,
            fullness=(.94,.67),failed=(),clear=None, *, setback=0.):
    """Straight, forked or turning. +1 opens right. Left then right fullness.
    On turns, the next origin is R*(cos(bend)-1), R*sin(bend), -drop,
    with yaw bend and R = length / bend. Use straight landings for pickups.
    """
    if setback and (drop or bend or setback<0 or length-setback<.86):
        raise ValueError("shelf setback needs a level bay with room for a press")
    if fork and (bend or drop):
        raise ValueError("a branch needs a level landing")
    if bend and (abs(length/bend)<radius*2 or clear):
        raise ValueError("tight bend or goods on curved shelving")
    pieces={"Flight":flight(length,drop,radius,seed),"Fan":vault(length,drop,radius)}
    for s,key,f in zip((-1,1),("L","R"),fullness):
        if s==fork:
            continue
        pieces[key+"Wall"]=cheek(length,drop,s,radius)
        n = 2 if drop or bend else 1
        for j in range(n):
            # Each short press hangs from the upper tread, so it neither
            # disappears into the stairs nor projects above the vault.
            y = (j+.5)*length/n+setback*.5
            z = -drop*j/n
            trays = 3 if drop else 4
            bank=press(length/n-.115-setback,layer,seed*11+s+3*j,f,s in failed,
                       clear.get(s) if clear else None,rows=trays,detailed=True)
            piece=Mesh().add(bank,(s*radius,y,z),s*math.pi/2)
            if drop:
                a,b=j*length/n,(j+1)*length/n
                lo,hi=sorted([s*radius,s*(radius-.478)])
                slab(piece,TRIM,lo,a,hi,b,z-drop/n-.1,z+.015,.008,row=bays.band("flutes"))
                # A projecting sill under both flared posts returns into the wall.
                slab(piece,WHITE,lo-.037,a,hi+.037,b,z-.114,z,.017,.76,True)
                piece.solid(((lo+hi)/2,y,z-drop/(2*n)),(hi-lo,b-a,drop/n+.04))
            if piece.count>5600:
                # Fill the frame first, keeping its collision in place. Share
                # a single batch counter across all materials on this press.
                groups={mat:piece.parts.pop(mat) for mat in (WHITE,CODEX) if mat in piece.parts}
                batch=piece
                serial=0
                for mat,parts in groups.items():
                    for part in parts:
                        if batch.count+len(part[0])>5600:
                            batch=Mesh()
                            pieces[f"{key}Sheets{j}p{serial}"]=batch
                            serial+=1
                        batch.parts.setdefault(mat,[]).append(part)
            pieces[key+"Press"+str(j)]=piece
    return {key:_curve(m,length,bend) for key,m in pieces.items()} if bend else pieces


def cabinet(width,seed):
    """A reader's freestanding press, origin under the dry board."""
    return Mesh().add(press(width,"books",seed,.95,clear=1),(0.,-.23,0.))


def bracket():
    """Join the projecting crystal cups to the wall between the niches."""
    m = Mesh()
    slab(m,TRIM,-.077,-.414,.077,.042,-.122,.111,.016,under=True,row=bays.band("knots"))
    return m


def drowned_brow():
    """The end of a root enters above the middle sack through a split in the arch."""
    import bloom_ay as B
    import roots_ay as roots
    from stock import FLOOD
    m=Mesh()
    g=bays.rng("pack arch")
    cover=bays.m_cover(m)
    # The blocks turn with the intrados and break into shorter splinters
    # under the heaviest root. Keep the whole projection above the player.
    path=B.outline(.925,1.225,1.975,.115,n=22)
    for i in range(0,len(path)-1,2):
        u=path[i:i+3]
        line=u.copy()
        line[:,0]*=.99
        line[:,1]=.089+g.uniform(.01,.066)
        if i in (26,28,30):
            line[:,1]=.032
        B.bead(m,line,.121,FLOOD,tone=g.uniform(.53,.94),n=9,depth=1.38)
        for j in range(2):
            at=(line[j]+line[j+1])*.5
            at[1]+=.097
            bays.block(m,at,g,g.uniform(.092,.18),FLOOD,g.uniform(.62,1.))
    def strand(points,radius,steps):
        line=roots._curve(np.array(points),steps)
        roots._root(cover,line,np.linspace(radius,.008,steps),8,g.uniform(-2.,2.),1.08)
        return line
    root=strand([(-.58,-.025,3.21),(-.69,.226,3.025),(-.72,.358,2.83),
                 (-.89,.394,2.69),(-1.04,.355,2.42),(-1.21,.3,2.29),
                 (-1.27,.24,2.03),(-1.14,.107,1.82),(-1.19,-.012,1.39)],.093,37)
    vine=strand([root[9],(-.623,.33,2.54),(-.535,.173,2.39),
                 (-.427,.074,2.09),(-.459,-.018,1.85)],.052,21)
    strand([root[16],(-.96,.307,2.19),(-1.02,.103,1.88),(-.84,.013,1.59)],.043,18)
    for stem,indices in ((root,(7,10,13,16,18,22,26)),(vine,(5,9,13))):
        for k in indices:
            at=stem[k]+[0.,.034,0.]
            roots._ivy(m,g,at,np.array([0.,1.,0.]),g.uniform(.145,.274),g.uniform(.23,.66))
    return m


def reed_panel():
    """A bronze reed with branches in pairs, chased into the end niche of the library."""
    import bloom_ay as B
    m=Mesh()
    t=np.linspace(0.,1.,15)
    for hand in (-1,1):
        path=np.stack([hand*(.046+.27*(1.-t)**5),.045+.009*t,.36+1.98*t],1)
        B.bead(m,path,.043,BRONZE.mat,n=6)
        for j in range(4):
            base=np.array([.04*hand,.044,.53+.32*j])
            tip=np.array([(1.08-.049*j*j)*hand,.049,1.44+.293*j])
            p=base+np.stack([(tip[0]-base[0])*np.sin(t*math.pi/2)**1.6,.02*t,(tip[2]-base[2])*t],1)
            # Trim each sprig back to the flared stem. Bury the open ring
            # on its centreline without moving the outer leaves.
            stem_x=np.interp(p[:,2],path[:,2],path[:,0])
            start=np.argmin(abs(p[:,0]-stem_x))
            p[start,:2]=stem_x[start],np.interp(p[start,2],path[:,2],path[:,1])
            B.bead(m,p[start:],.029,BRONZE.mat,n=6,taper=1.-.66*t[start:])
            for n in (6,9):
                at=p[n]
                B.folio(m,at,at+[.31*hand,.012,.041],(0,1,0),.07,.048,.022,WHITE,n=6)
            B.folio(m,p[10],tip+[0,0,.15],(0,1,0),.084,.037,.026,BRONZE.mat,n=6)
    return m


def court_reveal():
    """Paired bronze reeds set along the stone throat of the burial court."""
    import bloom_ay as bloom
    m=Mesh()
    eye=np.array([0.,1.,0.])
    edge=bays.bone(1.62,2.95)[1:11]
    for s in (-1,1):
        for width,deep,reach in ((.032,.066,.055),(.018,.083,.11),(.039,.07,.157)):
            path=np.stack([s*(edge[:,0]+reach),np.full(len(edge),deep),edge[:,1]],1)
            path[-1,0]=0.
            path[-1,2]+=reach
            bloom.bead(m,path,width,BRONZE.mat if width<.02 else WHITE,
                       (0,1,0),.81 if width>.02 else 1.84,n=7)
        x=s*.94
        for z,w,y,h in ((.0,.32,.177,.128),(.122,.28,.147,.134),(.25,.292,.162,.055)):
            slab(m,TRIM,x-w/2,-.072,x+w/2,y,z,z+h,.014,.76,True,bays.band("mould"))
        # Trace the existing inlay. Finish each of its clipped ends with a
        # collar and fork a pair of short leaf tips out from behind it.
        for x,z in ((.96,1.87),(.77,2.49),(.5,2.86)):
            at=np.array([s*(x+.24),.10,z+.23])
            tip=np.array([s*(x+.34),.0,z+.55])
            stem=tip-at
            for hand in (-1,1):
                p=at+.036*eye
                q=tip+.053*eye+[s*.125*hand,0.,-.044*hand]
                bloom.folio(m,p,q,eye,.058,.059,.045,BRONZE.mat,1.88,n=7)
            bloom.bead(m,[at-.35*stem,at,tip],.042,BRONZE.mat,eye,1.47,
                       taper=np.array([.63,1.19,.47]),n=7)
        # Press a palmette between the rails above the base moulding.
        for j in range(5):
            z=.31+.29*j
            x=s*(np.interp(z,edge[:,1],edge[:,0])+.111)
            for h in (-1,1):
                bloom.folio(m,[x,.078,z],[x+.061*h,.089,z+.294],eye,
                            .039,.044,.029,WHITE,.93,n=6)
    return m
