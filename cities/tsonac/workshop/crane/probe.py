"""Static cargo tests on a district-scale section of the Tsonac quay."""
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from math import pi

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'stone'))
import trial as stone_trial
from trial import Fabric, roomkit, thorn_lens
import landing
import quay_crane as stock

from sweep import KEY, PIVOT, ORIGIN, TOP_END, NORTH, LEVEL, STAIR, check, local_cut

VIEWS={
    'main': ([42.5,-1.9,5.3],[49.8,12.5,5.10],41.),
    'winch': ([46.1,16.6,3.94],[48,12.5,3.12],44.),
    'shoe': ([51.4,9.8,2.52],[48.67,12.28,2.17],50.),
    'walk': ([63.8,-7.1,18.4],[46,3.65,2.3],23.),
}


def apron(f):
    # Test surrounds only, with the landing let into a 3.60 m recess.
    for lo,hi,x in [(-9,-6.8,50),(-6.8,-3.2,ORIGIN[0]-1.6),(-3.2,20,50)]:
        middle=(lo+hi)/2
        f.box('splash',(40+x)/2,middle,.19,x-40-.03,hi-lo,2.105,.021)
        f.hit((40+x)/2,middle,.35,x-40,hi-lo,2.30)
        n=round((hi-lo)/1.2)
        dy=(hi-lo)/n
        for j in range(n):
            xc=np.linspace(40,x,7)
            xc[1:-1]+=(j%2-.5)*.65
            for a,b in zip(xc,xc[1:]):
                f.box('patina' if b==x else 'freestone',(a+b)/2,lo+(j+.5)*dy,
                      1.365,b-a-.003,dy-.003,.27,.012)
    for j in range(6):
        a=40 if j==0 else TOP_END+(j-1)*.34
        b=TOP_END+j*.34
        h=1-j/6
        f.box('patina',(a+b)/2,NORTH,LEVEL+h/2,b-a,1.82,h,.009,True)


def transfer(folder,city):
    import packcheck
    stone_trial.KEY=KEY
    records=stone_trial.transfer(folder,city)
    _,hulls,_=packcheck.decode(folder/(records[0]['stem']+'.nif'))
    ref=np.unique(local_cut(folder/'atlas',city,KEY,None).reshape(-1,3),axis=0)
    got=np.unique(np.asarray(hulls).reshape(-1,3)/70,axis=0)
    distances=np.linalg.norm(ref[:,None]-got[None,:],axis=2)
    gap=max(distances.min(0).max(),distances.min(1).max())
    if gap>1.e-6:
        raise ValueError('Collision changed in transfer')
    records[0]['collisionCornerErrorMm']=float(gap*1000)
    return records


def trial(folder,mats,dest):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1',KEEP_BURIED='0')
    meta=roomkit.read(mats/'index.json')
    lib={KEY:stock.crane,'CraneApron':apron,
         'ArnesianLanding':lambda f:landing.landing(f,bed=STAIR['bank']['bed'])}
    layout=[[KEY,*PIVOT,pi/2,'Tsonac',1,1,1],
            ['CraneApron',0,0,0,0,'Tsonac',1,1,1],
            ['ArnesianLanding',*ORIGIN,-pi/2,'Tsonac',1,1,1]]
    city,counts=roomkit.bake(folder,lib,layout,meta,interior=False)
    atlas=folder/'atlas'
    info=city['pieces'][KEY]
    report=dict(profile='game',generator=thorn_lens.digest(Path(stock.__file__)),
                sockets=info['sockets'],boxes=len(info['hulls']),sceneTriangles=counts,renders={})
    report.update(check(atlas,city,info))
    if os.getenv('NIF_WRITER'):
        report['SSE']=transfer(folder,city)
    f=Fabric(KEY,profile='source')
    stock.crane(f)
    report['masterTriangles']=sum(len(p)//3 for p in f.pack(meta,detail='master').values())
    del f
    for name,view,level,grey in [('near','main',0,False),('grey','main',0,True),('mid','main',1,False),
                                 ('winch','winch',0,False),('shoe','shoe',0,False),
                                 ('shoe-mid','shoe',1,False),
                                 ('walk','walk',0,False)]:
        path=dest/(name+'.jpg')
        pic,log=thorn_lens.render(atlas,VIEWS[view],936,level,grey,mats,6,10,sea=0.,
                                  soiled=not grey,sun_direction=(-.56,.14 if view=="winch" else -.9,.72))
        pic.save(path,quality=91,optimize=True,subsampling=0)
        report['renders'][name]=dict(log,image=thorn_lens.digest(path))
        print(name,counts,log['reverse'],log['covered'],log['missing'],flush=True)
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
    (dest/'report.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE/'trial')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp:
        trial(Path(tmp),args.materials.resolve(),args.out)
