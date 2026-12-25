"""Measure the north approach and wall-side service aisle without adding an actor."""
import sys, math, tempfile
from pathlib import Path
import numpy as np
import roomcheck as nav
from fixed_counter_trial import read, write, geometry, scene
from room_occupancy import claims
import clearance


def run(root):
    room = read(root/'index.json')['Canal25']
    atlas = root/room['shell']/'atlas'
    assert room['revision']==nav.digest([atlas/n for n in ('city.json','city0.bin','city1.bin')])
    model = read(atlas/'city.json')
    f = room['fixedFurnishings'][-1]
    assert f['owner'] is None and f['user'] is None and f['actualForm'] is None
    west = f['approachProbe']['position'][:3]
    rear = [3.93,-1.6,.014]
    route = [west,[west[0],-.20,.014],[3.84,-.20,.014],[3.84,-1.6,.014],rear]
    occupancy = claims(room,model)
    assert not occupancy['conflicts']
    markers = dict(occupancy['markers'], west=west, rear=rear)
    paths = dict(occupancy['paths'], northTurn=route)
    data = dict(revision=room['revision'], reference=model['layout'][-1],
                radius=nav.RADIUS,height=nav.HEIGHT,route=route,objects=occupancy['objects'],
                routeLength=sum(math.dist(a,b) for a,b in zip(route,route[1:])),
                scope='Local metres. Physical access and distance only. No reach animation, activation, owner, or NPC.',
                streams={})
    with tempfile.TemporaryDirectory() as tmp:
        data['recast'],driver=nav.recast(Path(tmp))
        for mode in ('0','1','collision'):
            shell=geometry(atlas,dict(model,layout=model['layout'][:-1]),mode)
            desk=geometry(atlas,dict(model,layout=model['layout'][-1:]),mode)
            assembled=np.concatenate([shell,desk])
            # x limits of the aisle, bounding all visible/hull triangles in the body band.
            lo,hi=shell.min(1),shell.max(1)
            aisle=shell[(lo[:,2]<1.87)&(hi[:,2]>.04)&(lo[:,1]<-.05)&(hi[:,1]>-2.1)&(hi[:,0]>4.0)]
            bound=float(aisle[:,:,0].min())
            back=float(desk[:,:,0].max())
            trial=dict(westEdge=back,eastEdge=bound,width=bound-back,
                       excessWidth=bound-back-2*nav.RADIUS,
                       rearBodyMargin=min(rear[0]-back,bound-rear[0])-nav.RADIUS)
            assert trial['rearBodyMargin']>0
            # Probe the sill and an exposed piece of rod between the hide turns.
            tests=[('sill',-1.6,1.165)]
            if mode!='collision':
                tests.extend([('rod',-1.42,2.12),('lowerCord',-1.59,1.691),('upperCord',-1.59,1.887)])
            sc,pin=scene(shell)
            reach={}
            for label,y,z in tests:
                o=np.array([[rear[0],y,z]],'f')
                result=sc.run(o,np.array([[1.,0,0]],'f'),output=1)
                assert result['geomID'][0]>=0
                target=[float(o[0,0]+result['tfar'][0]),y,z]
                assert 4.43<target[0]<4.6
                material='collision'
                if mode!='collision':
                    face=int(result['primID'][0])
                    for m,off,n in model['pieces'][room['shell']][mode]:
                        if face<n//3:
                            material=m
                            break
                        face-=n//3
                    assert material=={'sill':'freestone','rod':'bronze','lowerCord':'cord','upperCord':'cord'}[label],(label,material)
                reach[label]=dict(target=target,material=material,horizontalFromRear=math.dist(rear[:2],target[:2]),
                                   straightFrom1p5AboveRear=math.dist([*rear[:2],rear[2]+1.5],target))
            trial['reach']=reach
            # Confirm the non-step portion and the lower leg sweep along the turn.
            occupied=np.concatenate([assembled,occupancy['solids']])
            samples=nav.samples(route)
            blocked=[]
            for p in samples:
                if clearance.triangles(occupied-(p+[0,0,.925]),np.array([.458,.458,.9])).any():
                    blocked.append(p.tolist())
            trial['boxGauge']=dict(samples=len(samples),baseAbovePath=.025,extent=[.916,.916,1.8],blocked=blocked)
            for key,tri in [('empty',assembled),('occupied',occupied)]:
                test=nav.validate(tri,driver,4,markers,paths,room['shell'])
                trial[key]=test
                print(mode,key,test['issues'],flush=True)
            data['streams'][mode]=trial
            write(root/'gauges.json',data)
    for t in data['streams'].values():
        assert not t['boxGauge']['blocked']
        assert all(t[k]['ok'] for k in ('empty','occupied'))


if __name__=='__main__':
    run(Path(sys.argv[1]))
