"""Discharge for every `outfall` socket: where a downpipe shoe turns out, the water needs somewhere to go.

A placed piece reports an outfall socket at the mouth of each shoe (arcades.gutter does,
0.2 m above the piece datum). `drain` seats a stock drain under each one on a new site.
`audit` checks a built site without changing it: each outfall needs a drain or grated
channel within reach, or must fall on open ground.
"""
import math
import numpy as np
# Stock that takes water at the surface: slot and shell drains, scuppers, grated channels, shoes and catches.
DRAINS=('DrainSlot','DrainShell','QuayScupper','Grate','Scupper','RainShoe','Catch')
# Keys whose builders emit outfall sockets. Only these are built to read their sockets.
EMITTERS=('TieFall',)

def sockets(rows,pieces,name='outfall'):
    """World positions of every named socket on placed rows [key, x, y, z, yaw, group, sx, sy, sz].
    pieces maps a key to its local sockets [name, x, y, z, yaw, ...] (Fabric.sockets or the atlas)."""
    out=[]
    for i,(k,x,y,z,a,*rest) in enumerate(rows):
        group=rest[0] if rest else ''
        sx,sy,sz=([*rest[1:4]]+[1,1,1])[:3]
        c,s=math.cos(a),math.sin(a)
        for n,u,v,w,*_ in pieces.get(k,()):
            if n!=name:continue
            u,v,w=u*sx,v*sy,w*sz
            out.append(dict(placement=i,key=k,host=group,position=[x+u*c-v*s,y+u*s+v*c,z+w],datum=z,yaw=a))
    return out

def local(lib,rows,emitters=EMITTERS):
    """Build each emitting key once and return its sockets."""
    from fabric import Fabric
    out={}
    for k in dict.fromkeys(r[0] for r in rows):
        if k.startswith(emitters) and k in lib:
            f=Fabric(k);lib[k](f);out[k]=f.sockets
    return out

def drain(lib,rows,ground=None,*,piece='DrainSlot',merge=.8,reach=1.5,group='Outfalls',emitters=EMITTERS):
    """Seat one stock drain under each outfall of the placed rows and append it to rows.

    The drain stands at the outfall in plan, on ground(x, y, z) when a sampler is given, z being
    the shoe mouth to search below, or else on the datum of the host placement, which is also
    used where the sampler finds no surface (nan). An outfall with a drain already within reach, or one this
    call placed within merge, takes no other. Returns the new rows.
    """
    if piece not in lib:
        import ground_fittings
        stock={};ground_fittings.register(stock);lib[piece]=stock[piece]
    have=[r[1:3] for r in rows if r[0].startswith(DRAINS)]
    new=[]
    for o in sockets(rows,local(lib,rows,emitters)):
        x,y,_=o['position']
        if any(math.dist((x,y),q)<reach for q in have) or any(math.dist((x,y),q[1:3])<merge for q in new):continue
        z=float(np.ravel(ground(np.array([x]),np.array([y]),np.array([o['position'][2]])))[0]) if ground is not None else math.nan
        if not math.isfinite(z):z=o['datum']
        new.append([piece,x,y,z,o['yaw'],group or o['host'],1,1,1])
    rows.extend(new)
    return new

def audit(outfalls,rows,top=None,*,reach=1.5,rise=.6):
    """Verdict for each outfall: 'drain' with a drain or grated channel within reach in plan and
    no more than rise below it, 'open ground' where top(x, y, z) names the terrain as the first
    surface under the shoe, else 'open' with the surface the water would run across."""
    drains=[(r[0],np.array(r[1:4],float)) for r in rows if r[0].startswith(DRAINS)]
    out=[]
    for o in outfalls:
        p=np.array(o['position'],float)
        near=sorted((float(math.dist(p[:2],q[:2])),k) for k,q in drains if 0<=p[2]-q[2]<=rise)
        row=dict(o,nearest=dict(key=near[0][1],distance=round(near[0][0],3)) if near else None)
        if near and near[0][0]<=reach:row['verdict']='drain'
        else:
            surface=top(*p) if top is not None else None
            row['surface']=surface
            row['verdict']='open ground' if surface=='Land' else 'open'
        out.append(row)
    return out
