"""Bedded single pavers in metres. The caller provides a continuous bearing.
The toe of each buried skirt must sit below that bearing. No collision on
individual lips. Coordinate phases and wear are local to the stone or tile.
"""
from math import pi,sin,cos,hypot,ceil,isfinite
from random import Random

def paver(f,m,x,y,z,width,depth,height,lip=.006,*,seed='floor',traffic=.55):
    if lip<=0 or min(width,depth)<.09 or height<.018 or not all(map(isfinite,(x,y,z,width,depth,height,lip,traffic))) or not 0<=traffic<=1:
        raise ValueError('Invalid paver dimensions or traffic')
    if f.lod:return
    clay=m in ('smoked','fired','clay','umber')
    # Match the material sampler used by ordinary stone beds. Keep the
    # casting variation independent of the remaining room random stream.
    phase=(f.r.random(),f.r.random()) if m in ('basalt','ivory','freestone') else None
    rnd=Random((f.key,seed,m,round(x,5),round(y,5),round(z,5)).__repr__())
    phase=phase or (rnd.random(),rnd.random())
    a,b=width*.5,depth*.5
    lip=min(lip,.225*height,.115*min(a,b))
    rim=rnd.uniform(.73,1.33)*lip
    tilt=rnd.uniform(-.0012,.0012),rnd.uniform(-.0013,.0013)
    level=z+height*.5+rnd.uniform(-.0016,.0011)
    cup=(.00046 if clay else .0009)+traffic*rnd.uniform(.001,.0027)
    # Opposed out-of-square offsets come from a shrinking wooden mould.
    angle=rnd.uniform(-.00135,.00135)
    dye=rnd.random()*2*pi
    def surface(u,v):
        U,V=u/a,v/b
        return level+U*tilt[0]+V*tilt[1]+angle*U*V-cup*(1-U*U)*(1-V*V)+.00073*sin(37*u+9*v+dye)+.00039*cos(64*v-23*u+dye)
    def station(u,v,offset):
        return (x+u,y+v,surface(u,v)-offset)
    game=f.profile=="game"
    first=len(f.faces[m])
    outer=[]; idx=[]
    corners=[(-a,-b),(a,-b),(a,b),(-a,b)]
    for i,(u,v) in enumerate(corners):
        du,dv=corners[(i+1)%4]
        du-=u;dv-=v
        L=hypot(du,dv)
        n=max(2,ceil(L/(.074 if clay else .081)))
        scar=rnd.randrange(1,n) if rnd.random()<.12+.47*traffic else -5
        angle0=rnd.uniform(.012,.038)
        for j in range(n+1):
            t=angle0 if not j else 1-rnd.uniform(.01,.04) if j==n else (j+rnd.uniform(-.18,.18))/n
            X,Y=u+t*du,v+t*dv
            flake=lip*rnd.uniform(.65,2.1) if j==scar else 0
            gap=rnd.uniform(.00015,.0017)
            def inset(g):return (X*(1-g/a),Y*(1-g/b))
            g=gap+rim*rnd.uniform(.66,1.24)+flake
            top=station(*inset(g),.26*flake)
            U,V=inset(gap)
            if game and j not in (0,n) and j!=(scar if scar>=0 else n//2 if L>.35 else -1):continue
            idx.append(i)
            outer.append([(x+U,y+V,z-height*.5),station(U,V,rim+.46*flake),top])
    # Turn UVs along the arris, never stretch the walking face down its side.
    if not hasattr(f,"paver_crowns"):f.paver_crowns=set();f.paver_faces=set()
    def crown_face(points):
        # Keep the crown independent of the tooling on the bevel. A smooth
        # normal crossing the arris changes the entire reflection of a tile.
        f.face(m,points,phase,uv=[point[:2] for point in points])
        f.paver_crowns.add(id(f.faces[m][-1][0]))
    run=0.
    centre=station(a*rnd.uniform(-.13,.13),b*rnd.uniform(-.13,.13),0.)
    for i,q in enumerate(outer):
        p=outer[i-1]
        end=run+hypot(q[0][0]-p[0][0],q[0][1]-p[0][1])
        for j in (0,1):
            face=[p[j],q[j],q[j+1],p[j+1]]
            f.face(m,face,phase,uv=[(s,r[2]+(.42*rim if j==1 and k>1 else 0)) for k,(s,r) in enumerate(zip((run,end,end,run),face))])
        # Resample the fired surface inside its arris. A single central
        # fan over a large face leaves a visible star at grazing incidence.
        if game:
            # Use an offset inner quadrilateral in preference to a conical fan.
            # Each side of the arris bridges two adjacent shoulder stations.
            def field(j):
                u,v=corners[j%4]
                return station(u*.43+(centre[0]-x)*.64,v*.43+(centre[1]-y)*.64,0.)
            j=idx[i]
            if idx[i-1]!=j:
                crown=[p[2],q[2],field(j)]
            else:
                link=(i==len(idx)-1 or idx[i+1]!=j)
                crown=[p[2],q[2],field(j+1),field(j)] if link else [p[2],q[2],field(j)]
            crown_face(crown)
            if i==0:
                crown=[field(k) for k in range(4)]
                crown_face(crown)
            run=end
            continue
        bands=max(2,ceil(max(a,b)/.098))
        last=[p[2],q[2]]
        for k in range(1,bands):
            t=k/bands
            inner=[station((1-t)*r[0]+t*centre[0]-x,(1-t)*r[1]+t*centre[1]-y,0.) for r in (p[2],q[2])]
            strip=last+inner[::-1]
            crown_face(strip)
            last=inner
        crown=last+[centre]
        crown_face(crown)
        run=end

    f.paver_faces.update(id(t[0]) for t in f.faces[m][first:])

def finish_tiles(f,groups,meta):
    import numpy as np
    from relief import form
    # Both parts carry their own metric cut stations. Share the deformation
    # seed but compute independent normals on the shoulder and walking face.
    for mat,pairs in list(groups.items()):
        joined=[]
        for crown in (False,True):
            parts=[v for tag,v in pairs if tag==crown]
            if not parts:continue
            v=np.concatenate(parts)
            form(f.key,f.lod,{mat:v},meta=meta,profile='game',
                 origin=getattr(f,'surface_origin',None))
            joined.append((crown,v))
        groups[mat]=joined
