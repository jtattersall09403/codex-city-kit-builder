"""Audit the packed assembly and detached collision together, in metres."""
from contextlib import chdir
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from clearance import triangles
from fabric import frame
from roomcheck import geometry


def pieces(atlas,model,level):
    if level is not None:
        rows=np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,8)
    mesh={}
    for row in model['layout']:
        k,x,y,z,a,*_=row
        if level is None:
            batch=geometry(atlas,dict(model,layout=[row]),'collision')
        else:
            blocks=[rows[offset//32:offset//32+count,:3]
                    for _,offset,count in model['pieces'][k][str(level)]]
            batch=(np.concatenate(blocks)@frame(a).T+[x,y,z]).reshape(-1,3,3)
        mesh.setdefault(k,[]).append(batch)
    return {k:np.concatenate(v) for k,v in mesh.items()}


def first(mesh,points,axis,sign):
    scene=EmbreeScene()
    hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    origins=np.ascontiguousarray(points,'f')
    rays=np.zeros_like(origins)
    rays[:,axis]=sign
    hit=scene.run(origins,rays,output=1)
    if np.any(hit['geomID']<0):
        raise ValueError(('Open seam',origins[hit['geomID']<0][:3]))
    return origins[:,axis]+sign*hit['tfar']


def grid(a,b):
    x,y=np.meshgrid(a,b)
    return x.ravel(),y.ravel()


def bounds(values):
    return np.round(1000*np.percentile(values,[0,50,100]),2).tolist()


def contacts(mesh,collision):
    entry=mesh['ArnesianFront']
    returns=mesh['MarketReturn']
    apron=mesh['MarketApron']
    report={}
    def bed(label,a,b,axis,p):
        move=np.zeros(3)
        move[axis]=.72
        gap=first(a,p+move,axis,-1)-first(b,p-move,axis,1)
        if np.min(gap)<=0 or np.max(gap)>.14:
            raise ValueError((label,bounds(gap)))
        report[label]=dict(samples=len(gap),overlapMm=bounds(gap))
    x,z=grid(np.r_[np.linspace(-1.62,-1.17,17),np.linspace(1.17,1.62,17)],np.linspace(.035,2.376,97))
    bed('pierReturns',entry,returns,1,np.column_stack((x,x*0+.32,z)))
    x,z=grid(np.linspace(-1.62,1.62,91),np.linspace(2.60,3.315,32))
    bed('lintelBack',entry,mesh['MarketCeiling'],1,np.column_stack((x,x*0+.32,z)))
    x,y=grid(np.r_[np.linspace(-1.69,-1.11,20),np.linspace(1.11,1.69,20)],np.linspace(-.328,.328,24))
    # Only the foundation contact face is above the apron bed. Cast from
    # the gap between the service cheek and the road plane.
    bed('footings',apron,entry,2,np.column_stack((x,y,x*0)))
    if not collision:
        shade=mesh['MarketShade']
        hood=shade.reshape(-1,3)
        i=np.argmin(hood[:,2])
        p=hood[i].copy()
        p[2]=1.
        shelf=first(returns,[p],2,-1)[0]
        report['pullAboveCounterMm']=round(float((hood[i,2]-shelf)*1000),2)
        if report['pullAboveCounterMm']<10:
            raise ValueError('Pull touches sill')
    return report


def route(parts,collision):
    mesh=np.concatenate(list(parts.values()))
    # Full swept boxes on the front, service throat, turn and cashier route.
    sweep=[(-.2,1.62,1.10,1.46,4.86,2.15),
           (-.2,4.18,1.10,1.03,1.32,2.15),
           (1.24,4.50,1.10,3.78,1.02,2.15),
           (2.72,3.09,1.10,1.05,3.44,2.15)]
    clear=[int(triangles(mesh-p[:3],np.array(p[3:])/2).sum()) for p in sweep]
    controls=[int(triangles(mesh-centre,np.array(half)).sum())
              for centre,half in [([-.03,1.65,1.1],[.73,.55,1.075]),
                                  ([-.20,3.50,1.28],[.73,.36,1.075]),
                                  ([1.24,4.09,1.1],[.95,.51,1.075])]]
    if any(clear) or not all(controls):
        raise ValueError(('Prisms',clear,controls))
    x,y=grid(np.linspace(-.90,.50,21),np.linspace(-.245,3.82,101))
    p=np.column_stack((x,y,x*0+1))
    clearance=first(mesh,p,2,1)-first(mesh,p,2,-1)
    if np.min(clearance)<2.18:
        raise ValueError('Insufficient headroom')
    x,y=grid([-.72,-.4,.25,.48],np.linspace(-1.65,4.75,641))
    walk=first(parts['MarketApron'],np.column_stack((x,y,x*0+1)),2,-1)
    step=np.max(abs(np.diff(walk.reshape(-1,4),axis=0)))
    if step>.17:
        raise ValueError(('Step',step))
    drain=[]
    for k in (0,1):
        y=np.linspace(-.41,-.794,17)-k*.475
        p=np.column_stack((y*0-.08,y,y*0+1))
        middle=first(parts['MarketApron'],p,2,-1)
        edge=first(parts['MarketApron'],p+[.13,0,0],2,-1)
        fall=middle[0]-middle[-1]
        if not collision and (fall<.018 or np.min(edge-middle)<.010):
            raise ValueError(('Lost drain',fall,bounds(edge-middle)))
        drain.append(dict(fallMm=round(float(1000*fall),2),depthMm=bounds(edge-middle)))
    return dict(sweeps=clear,controls=controls,headroomMm=bounds(clearance),samples=len(clearance),
                gradeSamples=len(walk),maximumRiseMm=round(float(1000*step),2),drain=drain)


def audit(folder,model):
    out={}
    for name,d in [('near',0),('mid',1),('collision',None)]:
        parts=pieces(folder/'atlas',model,d)
        out[name]=dict(contacts=contacts(parts,d is None),route=route(parts,d is None))
    return out


def transfer(folder,model):
    """Decode every member and put the verified cut back in the assembly."""
    import hashlib
    import export,packcheck,site_export,locale_bindings
    export.writer=export.writer.resolve()
    export.out=folder
    stock={}
    rebuilt={k:{} for k in ('near','mid','collision')}
    with chdir(folder):
        for k,info in model['pieces'].items():
            stock[k]={}
            for level,label in enumerate(('near','mid')):
                data=export.bake(k,np.ones(3),level,'tsonac')
                file=folder/(data[0]+'.nif')
                parts,hulls,layers=packcheck.decode(file)
                row=dict(zip(('shapes','vertices','triangles','collision','minUV2','bytes'),data[1:]))
                bound=locale_bindings.bind(file,'tsonac',('freestone','patina'))
                row['boundSHA256']=hashlib.sha256(bound).hexdigest()
                for m,offset,n in info[str(level)]:
                    reference=export.source(level)[offset//32:offset//32+n]
                    np.testing.assert_allclose(parts[m]['xyz']/70,reference[:,:3],rtol=0,atol=1.e-6)
                    rgb=export.vertex_rgb(k,m,reference,'tsonac')
                    np.testing.assert_array_equal(parts[m]['rgba'][:,:3],rgb)
                stock[k][label]=row
                rebuilt[label][k]=np.concatenate([v['xyz'] for v in parts.values()]).reshape(-1,3,3)/70
                if not level:
                    drift=float(site_export.error(info['hulls'],hulls,np.ones(3)))*1000/70
                    if drift>.002 or set(layers)!={1}:
                        raise ValueError((k,'collision',drift,set(layers)))
                    row['hullErrorMm']=round(drift,6)
                    rebuilt['collision'][k]=hulls/70
    tests={}
    for label,parts in rebuilt.items():
        placed={}
        for k,x,y,z,a,*_ in model['layout']:
            placed.setdefault(k,[]).append(parts[k]@frame(a).T+[x,y,z])
        mesh={k:np.concatenate(v) for k,v in placed.items()}
        tests[label]=dict(contacts=contacts(mesh,label=='collision'),route=route(mesh,label=='collision'))
    return dict(stock=stock,tests=tests)
