"""Independent actual-NIF collision bounds and planar water mouth continuity."""
from pathlib import Path
import argparse,json
import numpy as np
import packcheck
def run(native,net,meshes,out,plan):
    j=json.loads(native.read_text());n=json.loads(net.read_text());plan=json.loads(plan.read_text())
    report={}
    for key,val in j['families'].items():
        W,c,s=val['dimensions'];k=np.tan(s);H=W/(2*np.cos(s));B=c/2+.52
        path=meshes/val['exported']['near']['filename']
        _,coll,_=packcheck.decode(path);q=coll.reshape(-1,3)/70.
        y=q[:,1]-k*q[:,0];z=q[:,2]-val['slope']*q[:,1]
        # Floor's tilted OBB underside and skew strip margin may extend below
        # the mouth solid's edge. Measure extent against the real footprint.
        # Source hulls preserve outer x/collision slab Z, floor bottom follows
        # exact incline. Z above slab and X outside support forbidden.
        dx=max(0,float(abs(q[:,0]).max()-B));dy=max(0,float(abs(y).max()-H));above=max(0,float(q[:,2].max()-.45));below=max(0,float(-.42-z.min()))
        assert dx<1e-5 and above<1e-5 and below<.006 and dy<=.06,(key,dx,dy,above,below)
        report[key]=dict(outerXOverhang=dx,planMouthOverhang=dy,aboveDeck=above,belowGradeBed=below,collisionTriangles=len(coll))
    # Linear extrapolation across the true skew mouth's whole width. Verify
    # all four authored surface and invert vertices in registered coordinates.
    joins=[]
    for r in j['instances']:
        # prior network id comes from plan, not ordinal; plan provided via CLI
        i=r['ordinal'];d=plan[i];water=np.array(n['water'][d['water']]['xyz'])
        a,b=water;axis=b[:2]-a[:2];den=float(axis@axis)
        E=np.array(r['waterEnvelope']['surfaceWorld']);I=np.array(r['waterEnvelope']['invertWorld'])
        t=((E[:,:2]-a[:2])@axis)/den;z=a[2]+t*(b[2]-a[2])
        err=float(abs(z-E[:,2]).max());depth=float(abs(E[:,2]-I[:,2]-.2).max())
        assert err<.00002 and depth<1e-7,(i,err,depth)
        joins.append(dict(ordinal=i,water=d['water'],wholeMouthGradeError=err,invertDepthError=depth,segmentFraction=[float(t.min()),float(t.max())]))
    out.write_text(json.dumps(dict(nativeCollisionBounds=report,wholeMouths=joins),indent=2)+'\n')
    print('max mouth grade',max(r['wholeMouthGradeError'] for r in joins),'max plan overhang',max(r['planMouthOverhang'] for r in report.values()))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for f in ('native','net','meshes','out','plan'):p.add_argument('--'+f,required=True,type=Path)
    a=p.parse_args();run(a.native,a.net,a.meshes,a.out,a.plan)
