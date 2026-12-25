"""Merchants' forecourt trial. Dry fall on either side of the public cistern.

The open rebate carries roof runoff. A continuous collision deck bridges the
28 cm throat. Head and foot sockets locate the next connections on the survey.
"""
from random import Random
from math import ceil, sin, pi
import numpy as np
from pavers import paver


def alignment():
    """Cubic sweeps joined with one tangent. Stations in developed metres."""
    t = np.linspace(0, 1, 801)
    blend = t*t*(3-2*t)
    upper = np.column_stack((12-14*blend, -7.86*t*(1-t)-10*t**3))
    lower = np.column_stack((-2-4*blend, -10-10*t))
    xy = np.vstack((upper,lower[1:]))
    dist = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    return dist, xy


class Run:
    def __init__(self):
        s, p = alignment()
        self.length = s[-1]
        tx, ty = np.gradient(p, s, axis=0).T
        tx[[0,-1]] = 0.
        scale = np.hypot(tx,ty)
        self.s, self.fields = s, (p[:,0],p[:,1],-ty/scale,tx/scale)

    def xy(self, along, across):
        x,y,nx,ny = (np.interp(along,self.s,v) for v in self.fields)
        return x+across*nx, y+across*ny

    def invert(self,s):
        return -.032-.034*s/self.length


def _register(mat, before, vertices):
    # Constrain the laid substrate across unlike stone recipes. Keep hand
    # dressing on the individual copings, and keep a true downhill invert.
    orig=before.reshape(-1,3)
    vertices[:,:2]=orig[:,:2]
    seated=(orig[:,2] <= -.030) | (orig[:,1]==0) | (orig[:,1]==-20)
    vertices[seated,2]=orig[seated,2]


def _course(f, run, grate_station=None):
    # Each outer flag run starts on the matching offset of the bent edge,
    # then runs horizontally to the court boundary. No fan apex or T joints.
    sections=[]
    count=ceil(run.length/(.31 if f.lod else .12))
    cuts=np.linspace(0,run.length,count+1)
    if grate_station is not None:
        cuts=np.unique(np.r_[cuts,grate_station-.18,grate_station+.18])
    for s in cuts:
        z=run.invert(s)
        row=[]
        for u,h in ((-.65,0),(-.36,-.012),(-.14,-.016),(-.14,z+.013),
                    (-.084,z),(.084,z),(.14,z+.013),(.14,-.016),
                    (.36,-.012),(.65,0)):
            x,y=run.xy(s,u)
            row.append((x,y,h))
        row.insert(0,(-24.,row[0][1],0.))
        row.append((24.,row[-1][1],0.))
        sections.append((s,row))
    mats=['flags','setts','patina','basalt','basalt','wet',
          'basalt','basalt','patina','setts','flags']
    for (s,a),(t,b) in zip(sections,sections[1:]):
        for j,mat in enumerate(mats):
            if j==5 and grate_station is not None and abs((s+t)/2-grate_station)<.18:
                continue
            p=[a[j],b[j],b[j+1],a[j+1]]
            uv=[v[:2] for v in p]
            if j in (3,7):  # carry the stone down the side
                uv=[(v[2] if j==3 else -v[2],d) for v,d in zip(p,(s,t,t,s))]
            f.face(mat,p,uv=uv)


def _lips(f,run):
    # Reuse the worn arris operator in straightened station coordinates.
    # Bend local positions only, preserving crowns, chart phase and trim UV.
    rng=Random('cistern kerb')
    for sign in (-1,1):
        a=.016
        while a<run.length-.02:
            length=rng.uniform(.31,.54)
            if a<1.6:
                length*=.54
            b=min(a+length,run.length-.016)
            if b>run.length-.206:
                b=run.length-.016
            mat=rng.choice(['patina','patina','freestone','oldstone'])
            start=len(f.faces[mat])
            paver(f,mat,(a+b)/2,sign*.254,rng.uniform(-.033,-.028),
                  b-a-.012,.201,.073,.011,traffic=.94)
            for pts,_,_ in f.faces[mat][start:]:
                x,y=run.xy(pts[:,0],pts[:,1])
                pts[:,0],pts[:,1]=x,y
            a=b


def _silt(f,run):
    # Scalloped wash of street earth settles behind the shoulders. Its
    # feathered margins extend through the supporting stones at every edge.
    rng=Random('cistern deposits')
    for side in (-1,1):
        s=1.35
        while s < run.length-1.6:
            size=min(rng.uniform(.54,2.6),run.length-s-.16)
            width=rng.uniform(.11,.62)
            count=ceil(size/.13)
            prev=None
            for i,d in enumerate(np.linspace(s,s+size,count+1)):
                w=width*(.21+.79*sin(pi*i/count))*rng.uniform(.77,1.19)
                row=[]
                for j in range(6):
                    x,y=run.xy(d,side*(.331+j*w/5))
                    h=-.016 if i in (0,count) or j in (0,5) else rng.uniform(-.008,.011)-j*.001
                    if (x-8.5)**2+(y+10)**2 < 5.25**2:
                        h=-.018
                    row.append((x,y,h))
                if prev:
                    for j in range(5):
                        p=[prev[j],row[j],row[j+1],prev[j+1]][::side]
                        f.face('earth',p,uv=[v[:2] for v in p])
                prev=row
            s+=size+rng.uniform(.38,1.43)


def court(f):
    run=Run()
    f.hit(0,-10,-.15,48,20,.3)
    f.socket('rill-head',12,0,run.invert(0),pi)
    f.socket('rill-outlet',-6,-20,run.invert(run.length))
    vars(f).setdefault('normal_guides',[]).append(_register)
    _course(f,run)
    if not f.lod:
        _lips(f,run)
        _silt(f,run)
