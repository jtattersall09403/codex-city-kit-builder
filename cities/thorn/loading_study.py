"""Rebuild both loading ends in isolation at their actual site transforms.

From a staged Thorn folder run python src/loading_study.py Review/Loading.
The XY checks use the city's road reservations, plot envelopes and survey.
"""
import thorn_site,house,roomkit,json
import numpy as np
from fabric import frame
from pathlib import Path
import shapely as sh
import thorn_lens as lens
from PIL import Image,ImageDraw
import argparse
import os


def study(folder, scales):
    os.environ['KIT_PROFILE']='game'
    p,s,l=thorn_site.inputs()

    folder.mkdir(parents=True,exist_ok=False)
    report={}
    lib={};scene=[];views={}
    for b in p['buildings']:
        name=b['id']
        if name not in ('GuildGranary','Ulvarys'):continue
        xyz=np.array([b['x'],b['y'],b['z']])
        rot=frame(b['a'])
        def put(k,u,v,z,a):scene.append([k,*(rot@[u,v,z]+xyz),a+b['a'],name,1,1,1])
        house.assemble(lib,put,b['style'],b['w'],b['d'],b['levels'])
        house.warehouse(lib,put,b['w'],b['d'],b['levels'])
        def view(tag,eye,aim,focal):views[name+tag]=[(rot@eye+xyz).tolist(),(rot@aim+xyz).tolist(),focal]
        view('Work',[-b['w']*3.37,6*b['w'],7.45],[0,1.63*b['d'],3.952],35)
        view('Landing',[4.,b['d']*1.6+7.,2.63],[0,b['d']*1.6+1.,1.871],37)
    if len(views)!=4:
        raise ValueError('Expected both warehouse hosts')
    model,counts=roomkit.bake(folder,lib,scene,json.loads(scales.read_text()),interior=False)
    meta=roomkit.read(folder/'atlas'/'city.json')
    paths=thorn_site.routes(p,s)
    roads=sh.union_all([sh.LineString(pts).buffer(w*.5+1.38) for w,pts in paths.values()])
    curtain=sh.LinearRing(p['curtain']).buffer(1.3)
    for b in p['buildings']:
        name=b['id']
        if name not in ('GuildGranary','Ulvarys'):continue
        xyz=np.array([b['x'],b['y'],b['z']]);r=frame(b['a'])
        plots=sh.union_all([thorn_site.footprint(x) for x in p['buildings'] if x['id']!=name])
        for level in (0,1):
            verts=np.memmap(folder/f'atlas/city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
            polys=[];st={}
            for k,x,y,z,a,host,*_ in scene:
                if host!=name or k not in ('TmHood','TmGrille','TmDrying','TmWalk'):continue
                info=meta['pieces'][k]
                world=np.concatenate([verts[start//32:start//32+n,:3] for mat,start,n in info[str(level)]])@frame(a).T+[x,y,z]
                local=(world-xyz)@r
                if k!='TmWalk':polys.append(sh.MultiPoint(world[:,:2]).convex_hull)
                if k not in st:st[k]=dict(triangles=len(world)//3,hulls=len(info['hulls']),instances=0,extents=[])
                st[k]['instances']+=1
                st[k]['extents'].append(np.round([local.min(0),local.max(0)],4).tolist())
            q=sh.union_all(polys)
            row=report[name+str(level)]={'parts':st,'road':q.distance(roads),'wall':q.distance(curtain),'dry':l.covers(q),'next':q.distance(plots),'coast':q.distance(l.boundary)}
            print(name,level,{k:v for k,v in row.items() if k!='parts'},flush=True)
            if not row['dry'] or min(row[k] for k in ('road','wall','next','coast'))<=0:
                raise ValueError((name,level,'warehouse clearance failed',row))
    (folder/'views.json').write_text(json.dumps(views,indent=1))
    (folder/'metrics.json').write_text(json.dumps(report,indent=1))
    sheet=Image.new('RGB',(3*512,4*406),(28,35,39))
    draw=ImageDraw.Draw(sheet)
    for y,(key,view) in enumerate(views.items()):
        for i,(level,grey,label) in enumerate(((0,False,'near'),(0,True,'near clay'),(1,False,'far'))):
            title=key+' '+label
            print(title,flush=True)
            im,stats=lens.render(folder/'atlas',view,512,level,grey,Path('materials'),5,8.)
            draw.text((i*512+6,y*406+3),title,fill='white');sheet.paste(im,(i*512,406*y+22))
            im.save(folder/(title+'.png'))
            report[title]=stats
    sheet.save(folder/'loading.jpg',quality=94,subsampling=0)
    report['sheet']=lens.digest(folder/'loading.jpg')
    for path in ('house','drying','thorn_lens'):
        report[path]=lens.digest(Path(__file__).with_name(path+'.py'))
    (folder/'loading.json').write_text(json.dumps(report,indent=1))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    cli.add_argument('--scales',type=Path,default=Path('materials/index.json'))
    args=cli.parse_args()
    study(args.folder,args.scales)
