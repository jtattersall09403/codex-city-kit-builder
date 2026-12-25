from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys,numpy as np
from palace_tier import tier,pylon,_masonry
from merchant_corner import roomkit,thorn_lens,MATS
from civic_stair import flight,landing
import streets,roomcheck,headroom
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

HERE=Path(sys.argv[sys.argv.index('--out')+1]).resolve() if '--out' in sys.argv else Path(__file__).resolve().parent
HERE.mkdir(parents=True,exist_ok=True)
W=19.2; D=9.6; H=3.4; PY=4.4
G=7.4; GD=5.5; GH=3.6; GX=-5.4; GY=2.90

def build(root):
    lib=dict(PalaceTier=partial(tier,width=W,depth=D,pylon_x=PY,openings=[
        (-7.2,1.03,'door'),(-4.1,1.03,'arcade'),(-1.0,.55,'window'),(4.4,1.28,'arcade')]),
        PalacePylon=pylon,
        PalaceGallery=partial(tier,width=G,depth=GD,height=GH,pylon_x=None,stair=False,gallery=True),
        PalaceLeaf=partial(streets.leaf,detailed=True),
        PalaceStair=flight,Rest=landing,
        HearingApron=lambda f:_masonry(f,-12.,13.,-11.,0.,-1.55,0.,'flags'))
    def r(k,x,y,z,a=0):return [k,x,y,z,a,'ThornPalace',1,1,1]
    rows=[r('HearingApron',0,0,0),r('PalaceStair',0,-20.4,-4.2),r('Rest',0,-12.6,0),
          r('PalaceTier',0,0,0),r('PalacePylon',PY,0,H),
          r('PalaceGallery',GX,GY,H),r('PalaceLeaf',-7.2,.70,0),r('PalaceLeaf',GX-G*.25,GY+.70,H)]
    return roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)

def down(tri,points):
    s=EmbreeScene();m=TriangleMesh(s,np.ascontiguousarray(tri,'f'))
    pts=np.ascontiguousarray(points,'f'); d=np.repeat([[0.,0.,-1.]],len(pts),axis=0).astype('f')
    hit=s.run(pts,d,output=1)
    return pts[:,2]-np.where(hit['geomID']>=0,hit['tfar'],np.inf)

def measure(root,city):
    atlas=root/'atlas'
    opened=dict(city,layout=[r for r in city['layout'] if r[0]!='PalaceLeaf'])
    sites={'arrival':[0,-2,0],'arcade':[-4.1,2,0],'reception':[4.4,7,0],
           'processionalFoot':[0,-19.91,-3.85],'processionalHead':[0,-11.85,0],
           'stairFoot':[W/2+1.25,-.75,0],'stairHead':[W/2+1.25,7.15,H],
           'upperCourt':[4.4,7.45,H],'pylonView':[4.4,1.25,H],
           'galleryDoor':[GX-G*.25,GY-1.1,H],'upperReception':[GX, GY+2.4,H]}
    token,driver=roomcheck.recast(root)
    result={'recast':token,'stations':sites,'modes':{}}
    for mode in ('render','collision'):
        tris=roomcheck.geometry(atlas,opened,mode)
        closed=roomcheck.geometry(atlas,city,mode)
        doors=[]
        for x,y,z in [(-7.2,0,0),(GX-G*.25,GY,H)]:
            a,b=np.array([x,y-.8,z]),np.array([x,y+1.25,z])
            doors.append(dict(openClear=not bool(headroom.test(tris,a,b,bottom=.055)),
                         closedBlocks=bool(headroom.test(closed,a,b,bottom=.055))))
        n,run,head=20,6.5,1.6
        points=[[W/2+1.25,(i+.5)*.325,(i+1)*H/n+.13] for i in range(n)]
        tread=down(tris,points); expected=np.arange(1,n+1)*H/n
        walk=roomcheck.validate(tris,driver,4,sites,{},'PalaceTrial')
        result['modes'][mode]=dict(triangles=len(tris),doors=doors,
            treadError=float(np.abs(tread-expected).max()),walk={k:walk[k] for k in ('ok','issues','spans','direct','corridors','routes') if k in walk})
        print(mode,doors,result['modes'][mode]['treadError'],walk['issues'],flush=True)
    return result

def capture(root,large=False,only=None):
    poses={'hearing':[[-8.,-9.0,1.65],[.7,2.6,7.1],16.],
           'side':[[16.4,10.9,5.1],[4.6,4.1,6.3],20.],
           'roof':[[1.1,8.6,5.05],[3.8,1.85,6.2],22.],
           'arcade':[[0,-2.7,1.65],[0,3.3,2.0],20.],
           'crest':[[4.9,-7.1,16.8],[4.4,2.85,17.4],37.],
           'main-stair':[[-1.8,-18.4,-1.325],[-.9,-11.6,1.1],19.],
           'gallery-close':[[-8.3,.94,5.05],[-5.85,2.95,5.57],18.],
           'lower-left':[[-5.55,-4.30,1.65],[-5.55,1.05,1.65],18.],
           'lower-right':[[6.45,-4.55,1.65],[6.45,1.05,1.65],18.]}
    out={}
    for k,view in poses.items():
        if only and k!=only:continue
        if not large and k not in ('hearing','side'):continue
        for lod,grey in ([(0,True),(0,False),(1,False)] if large and k in ('hearing','crest','side','gallery-close') else [(0,True),(0,False)] if large else [(0,False)]):
            name=k+('-mid' if lod else '-grey' if grey else '')+'.jpg'
            pic,meta=thorn_lens.render(root/'atlas',view,1120 if large else 780,lod,grey,MATS,6 if large else 3,26.,soiled=True,sun_direction=(.39,-.74,.88))
            pic.save(HERE/name,quality=89,optimize=True)
            meta['image']=thorn_lens.digest(HERE/name); out[name]=meta
            print(name,meta['covered'],meta['reverse'],meta['missing'],flush=True)
    return out

if __name__=='__main__':
    large='--full' in sys.argv
    with TemporaryDirectory() as tmp:
        root=Path(tmp);city,counts=build(root)
        print('built',counts,flush=True)
        if '--lower-only' in sys.argv:
            result=json.loads((HERE/'receipt.json').read_text())
            prior=result['hearing.jpg']
            for name in ('lower-left','lower-right'):
                more=capture(root,True,name)
                for v in more.values():
                    assert v['atlas']==prior['atlas'] and v['mesh']==prior['mesh'],'source changed'
                result.update(more)
        elif '--stair-only' in sys.argv:
            result=json.loads((HERE/'receipt.json').read_text())
            prior=result['hearing.jpg']
            more=capture(root,True,'main-stair')
            for v in more.values():
                assert v['atlas']==prior['atlas'] and v['mesh']==prior['mesh'],'source changed'
            result.update(more)
        elif '--measure-only' in sys.argv:
            result=json.loads((HERE/'receipt.json').read_text())
            prior=result['hearing.jpg']
            assert thorn_lens.digest(root/'atlas/city.json')==prior['atlas']
            assert thorn_lens.digest(root/'atlas/city0.bin')==prior['mesh']
            result['measure']=measure(root,city)
        else:
            result=dict(counts=counts,measure=measure(root,city))
            result.update(capture(root,large))
        (HERE/'receipt.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
