"""Measure one landing fitted to two banks and a water sensitivity range."""
import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'stone'))
import trial as stone_trial
from trial import Fabric, roomkit, thorn_lens, triangles, geometry, EmbreeScene, TriangleMesh
import landing as stock

KEY = 'ArnesianLanding'
TERRAIN = HERE.parents[1]/'terrain/terrain.npz'
EDGE, REACH = stock.EDGE, stock.REACH
VIEWS = {
    'river': ([-5.44,9.38,3.68],[0,2.26,.69],41.),
    'study': ([4.68,9.32,3.43],[0,2.66,.66],52.),
    'bitt': ([2.76,4.45,1.13],[.83,3.09,.45],38.),
    'steps': ([-2.45,-2.85,3.6],[.1,1.15,1.04],32.),
    'bed': ([5.75,3.83,.03],[0,1.65,.28],24.),
    'fender': ([2.23,4.16,-.54],[.95,3.2,.04],34.),
}


@dataclass(frozen=True)
class Bank:
    east: int
    north: int

    def sample(self, terrain, x0, x1, y0, y1):
        # Rotate the local run (+Y) east. +X points south. Bilinear extrema
        # within a grid rectangle occur at its corners, including cut cells.
        def grid(lo,hi):
            return np.unique(np.r_[lo,np.arange(np.ceil(lo),hi),hi])
        east,south = np.meshgrid(grid(y0,y1)+self.east,grid(x0,x1)-self.north)
        axis = terrain['east_m']
        np.testing.assert_array_equal(axis,-terrain['north_m'])
        i,j = np.searchsorted(axis,east)-1,np.searchsorted(axis,south)-1
        a,b = east-axis[i],south-axis[j]
        z = terrain['z_m']
        return ((1-a)*(1-b)*z[j,i]+a*(1-b)*z[j,i+1]
                +(1-a)*b*z[j+1,i]+a*b*z[j+1,i+1])

    def survey(self, terrain):
        def bounds(*box):
            z = self.sample(terrain,*box)
            return [float(z.min()),float(z.max())]
        foundation = bounds(-1.8,1.8,-1.6,EDGE)
        walk = bounds(-1.8,1.8,-1.6,0)
        pile = [bounds(x-.113,x+.113,stock.PILE_Y-.113,stock.PILE_Y+.113)
                for x in (-1.48,1.48)]
        return dict(originEN=[self.east,self.north],foundation=foundation,upperWalk=walk,
                    berth=bounds(-2.1,2.1,EDGE+.03,REACH+.84),pileBeds=pile,
                    bed=float(np.floor((foundation[0]-.55)*100)/100))


def contacts(mesh, box):
    x,y,z,w,d,h = box
    return int(triangles(mesh-[x,y,z+h/2],np.array([w,d,h])/2).sum())


def reservations(water):
    rise = stock.rises(water)
    boxes = {}
    # Region over each tread, including the change of level at its edge.
    for j in range(7):
        start = (j-1)*stock.GOING if j else -1.60
        end = j*stock.GOING if j<6 else EDGE-.17
        boxes[f'stair{j}'] = [0,(start+end)/2,stock.WALK-j*rise+.016,
                             1.80,end-start-.010,2.33]
    for j in range(4):
        y = EDGE-.17+(j+.5)*.187
        boxes[f'shoe{j}'] = [0,y,water+.503-j*.26/3+.015,1.20,.181,2.33]
    boxes['aboard'] = [0,REACH+.18,water+.183,1.20,.83,2.33]
    boxes['pole'] = [.95,REACH+.11,water+.19,.42,.76,4.60]
    return boxes


def cast(scene, points, direction):
    p = np.ascontiguousarray(points,'f')
    rays = np.tile(np.asarray(direction,'f'),(len(p),1))
    result = scene.run(p,rays,output=1)
    misses = result['geomID']<0
    if misses.any():
        raise ValueError(('missed contact', p[misses][:4]))
    return np.array(result['tfar'],float)


def measure(mesh,water,physical=True):
    boxes = reservations(water)
    hits = {name:v for name,box in boxes.items() if (v:=contacts(mesh,box))}
    controls = [contacts(mesh,[1.48,stock.PILE_Y,water+.57,.42,.76,4.6]),
                contacts(mesh,[1.46,.24,1.38,.52,.21,2.33])]
    if hits or not all(controls):
        raise ValueError(('clearance',hits,controls))
    scene = EmbreeScene()
    hold = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    # Three traces over every tread centre, landing, shoe and mat.
    y = [-1.2]+[(i+.5)*stock.GOING for i in range(5)]+[2.12,2.8]
    y += [EDGE-.17+(i+.5)*.187 for i in range(4)]+[REACH+.08,REACH+.51]
    z = 3-cast(scene,[(x,t,3) for x in (-.38,0,.38) for t in y],(0,0,-1)).reshape(3,-1)
    step = np.max(abs(np.diff(z,axis=1)))
    if step>.19 or z.min()-water<.115:
        raise ValueError(('fall',step,z))
    sample = dict(triangles=len(mesh),clearanceHits=hits,positiveControls=controls,
                  treadCentreHeights=z.round(4).tolist(),maxStep=round(float(step),5))
    if physical:
        # Begin inside each solid just behind its face. First hits on the
        # opposite solid give independent measurements of their interference.
        xz = [(s*1.08,water+z) for s in (-1,1) for z in (.004,.02,.037)]
        a = cast(scene,[(x,EDGE+.03,z) for x,z in xz],(0,1,0))
        b = cast(scene,[(x,EDGE+.14,z) for x,z in xz],(0,-1,0))
        overlap = .11-a-b
        sample['rubbingContactMm'] = (overlap*1000).round(3).tolist()
        if not np.all((overlap>.0005)&(overlap<.015)):
            raise ValueError(('rubbing contact',overlap))
    else:
        x,y = np.meshgrid(np.arange(-.55,.56,.11),np.arange(-1.55,REACH+.59,.01))
        p = np.column_stack([x.ravel(),y.ravel(),np.full(x.size,3)])
        h = 3-cast(scene,p,(0,0,-1)).reshape(x.shape)
        if h.min()-water<.15 or abs(np.diff(h,axis=0)).max()>.181:
            raise ValueError('Discontinuous collision')
        sample['collisionFloorRays'] = len(p)
    return sample


def test_fit(folder,mats,bank,water,dest,views,export=False):
    def fixture(f):
        stock.landing(f,bed=bank['bed'],water=water)
    city,counts = roomkit.bake(folder,{KEY:fixture},[[KEY,0,0,0,0,'Tsonac',1,1,1]],
                              roomkit.read(mats/'index.json'),interior=False)
    atlas = folder/'atlas'
    info = city['pieces'][KEY]
    sockets = info['sockets']
    ends = [s[1:4] for s in sockets if s[0]=='eye']
    seats = [s[1:4] for s in sockets if s[0] in ('shoreBitt','bitt') and s[2]<REACH]
    error = np.max(np.min(np.linalg.norm(np.array(ends)[:,None,:]-seats,axis=-1),axis=0))
    if len(ends)!=4 or len(seats)!=4 or error>.001:
        raise ValueError(('loose painter',error))
    report = dict(water=water,bank=bank,pileEmbedMin=min(p[0]-bank['bed'] for p in bank['pileBeds']),
                  triangles=counts,collisionBoxes=len(info['hulls']),maxEyeErrorMm=float(error*1000),
                  sockets=sockets,reservations=reservations(water),cuts={},renders={})
    if export:
        if os.getenv('NIF_WRITER'):
            stone_trial.KEY = KEY
            report['SSE'] = stone_trial.transfer(folder,city)
        master = Fabric(KEY,profile='source')
        fixture(master)
        report['masterTriangles'] = sum(len(v)//3 for v in master.pack(
            roomkit.read(mats/'index.json'),detail='master').values())
    for name,level in [('near',0),('mid',1),('collision',None)]:
        if level is None:
            mesh = geometry(atlas,city,'collision')
        else:
            mesh = np.fromfile(atlas/f'city{level}.bin','<f4').reshape(-1,3,8)[:,:,:3]
        report['cuts'][name] = sample = measure(mesh,water,level is not None)
        # Count the deployed raft, including the lowest turns of cord.
        # The fixed fenders (x=±1.08) sit in their own pockets in this band.
        pocket = ((abs(abs(mesh[:,:,0])-1.08)<.09)&(mesh[:,:,1]<EDGE+.09)).all(axis=1)
        hull = mesh[(mesh[:,:,1].min(axis=1)>EDGE+.03)&~pocket]
        sample['draught'] = float(water-hull[:,:,2].min())
        sample['underKeelMin'] = float(hull[:,:,2].min()-bank['berth'][1])
        if not .10 < sample['draught'] < .16 or sample['underKeelMin']<.20:
            raise ValueError(('bed too high',sample))
    for name,view,level,grey in views:
        path = dest/(name+'.jpg')
        sea = None if view in ('bed','fender') else water
        pic,log = thorn_lens.render(atlas,VIEWS[view],840,level,grey,mats,5,10,sea=sea,
                     soiled=not grey,sun_direction=(.65,.89,.52))
        if log['missing'] or log['reverse']>.01*log['covered']:
            raise ValueError(log)
        pic.save(path,quality=90,optimize=True,subsampling=0)
        report['renders'][name] = dict(log,image=thorn_lens.digest(path))
        print(name,counts,log['reverse'],flush=True)
    return report


def main(mats,dest):
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1')
    dest.mkdir(parents=True,exist_ok=True)
    results = dict(terrain=thorn_lens.digest(TERRAIN),fits={})
    with np.load(TERRAIN) as terrain:
        for label,bank in [('shelf',Bank(37,0)),('bank',Bank(33,-5))]:
            survey = bank.survey(terrain)
            print(label,survey,flush=True)
            for water in (0.,-.045,.05):
                views = []
                primary = label=='shelf' and water==0
                if primary:
                    views = [('near','river',0,False),('grey','river',0,True),
                             ('mid','river',1,False),('tie','bitt',0,False),
                             ('tie-grey','bitt',0,True),('steps','steps',0,False),
                             ('fender','fender',0,True),('bed','bed',0,False),
                             ('study','study',0,False),('study-grey','study',0,True),
                             ('study-mid','study',1,False)]
                if label=='bank' and water:
                    views = [('low' if water<0 else 'high','river',0,False)]
                with TemporaryDirectory() as tmp:
                    results['fits'][f'{label}{water:+.3f}'] = test_fit(
                        Path(tmp),mats,survey,water,dest,views,primary)
    (dest/'report.json').write_text(json.dumps(results,indent=1)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('materials',type=Path)
    parser.add_argument('--out',type=Path,default=HERE)
    args = parser.parse_args()
    main(args.materials.resolve(),args.out)
