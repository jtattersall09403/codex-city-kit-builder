"""Dry bank woodland. Slender forked stems, radial sprays and trailing foliage."""
from functools import partial
from math import cos, sin, tau
from random import Random

import numpy as np
import shapely as sh

import leafcards
import reedbank
from thorn_water import _branch

# Adult height and branch reach. Keep a narrow shaft and no walking roots.
STOCK=((5.14,1.73),(6.22,2.21),(7.43,2.08),(8.75,2.47),(10.59,2.58))
RADIUS=5.85


def _tree(f,h,r):
    rand=Random(f.key)
    w=.037*h
    bent=rand.uniform(-.4,.4)
    pts=[(0.,0.,-.72),(0.,0.,.49),(bent*.36,0.,h*.49),
         (bent,0.,h*.72),(bent+.14,.11,h)]
    _branch(f,pts,[1.66*w,w,.82*w,.57*w,.12*w],h)
    f.hit_beam(pts[0],pts[2],1.71*w)
    f.hit_beam(pts[2],pts[-1],1.13*w)
    if not f.lod:
        for j in range(4):
            with f.at(a=j*2.39):
                _branch(f,[(.0,0.,1.25),(.35,0.,.326),(.89,.17,-.49)],
                        [.46*w,.68*w,.29*w],j)
    cards=leafcards.selected(f)
    for i in range(7):
        az=i*2.398
        direction=np.array([cos(az),sin(az),0.])
        root=np.asarray(pts[2 if i<3 else 3])
        tip=root+r*rand.uniform(.76,1.)*direction
        tip[2]=h*(.697+.043*i+rand.uniform(-.038,.036))
        if i==6:
            tip=np.asarray(pts[-1])
        elif f.lod:
            f.beam('drift',root,tip,.46*w,rounds=3)
        else:
            _branch(f,[root,.5*(root+tip)+[.15,-.12,.33],tip],
                    [.48*w,.313*w,.108*w],i)
        for j in range(12):
            a=j*2.4+i
            length=r*rand.uniform(.72,1.059)
            side=np.array([-sin(a),cos(a),0.])
            dz=rand.uniform(-1.04,.64)
            if j==0:
                length*=.31
                dz=rand.uniform(-2.64,-1.46)
            end=tip+[cos(a)*length,sin(a)*length,dz]
            if f.lod and j%2:continue
            width=(.628 if j==0 else length*1.22)
            if cards:
                leafcards.sprig(f,tip,end,width,(.24,-.57,1.),tile=3 if j==0 else 1,
                                pair=False,trim=True)
            else:
                mid=.51*tip+.49*end+[0.,0.,.394]
                axis=.47*width*side+[0,0,.19*sin(a+1.31)]
                mat='moss' if (j+i)%4==0 else 'leaf'
                f.sheet(mat,[tip,mid+axis,end,mid-axis])


def install(lib,place,plan,land,field):
    # Consume the terrain solver's full reservations, including off-plan
    # Coldbrine, and the same foreshore restrictions as the low bank flora.
    area=reedbank._habitat(plan,land,field).buffer(-(RADIUS-1.5))
    # Preserve the open sightline down the paddies and to the Hist.
    area=area.difference(sh.Point(*plan['hist']).buffer(21))
    groves=[(sh.box(-231,-31,25,98),195),
            (sh.box(-231,-246,-181,-31),70),
            (sh.box(-177,-248,44,-219),41),
            (sh.box(-18,-216,49,-112),31)]
    rng=np.random.default_rng(903311)
    occupied=[]
    for zone,limit in groves:
        region=area.intersection(zone)
        if region.is_empty:continue
        sh.prepare(region)
        x,y,X,Y=region.bounds
        cores=rng.uniform((x,y),(X,Y),size=(350,2))
        cores=cores[sh.contains_xy(region,*cores.T)]
        samples=(cores[:,None,:]+rng.normal(size=(len(cores),12,2))*8.3).reshape(-1,2)
        samples=samples[sh.contains_xy(region,*samples.T)]
        xx,yy=samples.T
        z=field(xx,yy)
        # Check the root spread as well as the centre, on the actual heightfield.
        levels=field(xx[:,None]+[-.87,0,.87,0],yy[:,None]+[0,.87,0,-.87])
        good=(np.minimum(levels.min(1),z)>field.report['waterLocal_m']+.08)
        good &= (abs(levels-z[:,None]).max(1)<.37)
        count=0
        for (x,y),h in zip(samples[good],z[good]):
            if any((x-u)**2+(y-v)**2<4.3**2 for u,v in occupied):continue
            i=int(rng.integers(0,len(STOCK)))
            key='MarshCrown'+str(i)
            lib.setdefault(key,partial(_tree,h=STOCK[i][0],r=STOCK[i][1]))
            place(key,float(x),float(y),float(h),float(rng.uniform(0,tau)),'Bank woodland')
            occupied.append((x,y))
            count+=1
            if count>=limit:break
