"""Return finish comparison with the original market, fixed cameras and exposure."""
from functools import partial
import argparse
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'returns'
sys.path.insert(0,str(BASE))
import fit
from fit import probe,roomkit,thorn_lens,contact
import contact_fit
import return_finish
import soil_sources
import stone

SIDES=((-1,'WallLeft'),(1,'WallRight'))
VIEWS={key:fit.VIEWS[key] for key in ('front','rear')}
VIEWS['service']=([.09,.48,1.28],[-.1,3.23,1.23],27.)


def assemble(folder):
    probe.soil(folder)
    os.environ['SOIL_STRENGTH']='1.42'
    library={k:v for k,v in fit.LIB.items() if k!='MarketWall'}
    layout=[row for row in fit.layout() if row[0]!='MarketWall']
    library['MarketCeiling']=return_finish.ceiling
    library['WallCap']=partial(contact_fit.fitted(stone.cornice),seed=6,weathered=True)
    doc=roomkit.read(folder/'soil-sources.json')
    sources=doc['sources']
    for hand,name in SIDES:
        library[name]=partial(return_finish.flank,hand=hand)
        sources[name]=return_finish.runoff(hand)
        layout.extend([[name,3.6*hand,0,0,0,'Tsonac',1,1,1],
                       ['WallCap',3.6*hand,0,2.418,0,'Tsonac',1,1,1]])
    sources['MarketCeiling']=return_finish.shelter()
    cap=probe.surface.runoff(3.6,.75,0.,seed=6)
    cap['plumes']=cap['plumes'][:4]
    sources['WallCap']=cap
    roomkit.write(folder/'soil-sources.json',doc)
    return library,layout


def separation(atlas,model,level):
    meshes=contact.pieces(atlas,model,level)
    x,z=contact.grid(np.arange(-1.788,1.80,.012),np.arange(-.238,2.409,.012))
    points=np.column_stack((x,x*0-.85,z))
    depths=[]
    fields=[]
    for hand,name in SIDES:
        y=contact.first(meshes[name],points+[hand*3.6,0,0],1,1)
        depths.append(y)
        fields.append(soil_sources.attenuation(name,'patina',np.column_stack((x,y,z))))
    def compare(ys,ks):
        depth=np.abs(ys[0]-ys[1])*1000
        sources=np.abs(ks[0]-ks[1])
        if np.mean(depth)<1 or np.mean(sources)<.1:
            raise ValueError('Repeated bond or deposit')
        return dict(samples=len(depth),meanDepthChangeMm=round(float(np.mean(depth)),3),
                    meanFieldChange=round(float(np.mean(sources)),3),
                    differingDepth5mm=int((depth>5).sum()),differingFieldHalf=int((sources>.5).sum()))
    rejections=[]
    for ys,ks in [(depths[:1]*2,fields),(depths,fields[:1]*2)]:
        try:
            compare(ys,ks)
        except ValueError:
            rejections.append(True)
        else:
            raise ValueError('Undetected duplicate')
    # Check the joint through the entire width including the capital bed.
    x,z=contact.grid(np.arange(-1.705,1.715,.01),np.arange(2.37,2.49,.001))
    for hand,name in SIDES:
        p=np.column_stack((x+hand*3.6,x*0-.8,z))
        contact.first(np.concatenate((meshes[name],meshes['WallCap'])),p,1,1)
    return dict(compare(depths,fields),rejected=rejections,seatRays=2*len(x))


def contrast(path):
    # Fixed regions in metres at a common reference plane. Evaluate the
    # saved 8-bit views with no automatic exposure or lens adjustment.
    img=np.asarray(Image.open(path)).reshape(-1,3)
    eye,aim,lens=VIEWS['front']
    rays=thorn_lens.camera(eye,aim,lens,880,660)
    x,_,z=(eye+rays*((3.067-eye[1])/rays[:,1:2])).T
    patches={'left':(-1.087,-1.020,.52,1.98),'right':(.622,.678,.52,1.98),
             'head':(-.85,.43,2.267,2.316),'opening':(-.85,.43,.52,1.98)}
    values={}
    for name,(l,r,b,t) in patches.items():
        choose=(x>l)&(x<r)&(z>b)&(z<t)
        rgb=img[choose]
        values[name]=dict(pixels=len(rgb),median=round(float(np.median(rgb@[.2126,.7152,.0722])),2))
    values['difference']=round(np.mean([values[k]['median'] for k in ('left','right','head')])
                             -values['opening']['median'],2)
    return values


def cost(stock,layout):
    return {level:dict(shapes=sum(stock[row[0]][level]['shapes'] for row in layout),
                       triangles=sum(stock[row[0]][level]['triangles'] for row in layout),
                       bytes=sum(piece[level]['bytes'] for piece in stock.values()))
            for level in ('near','mid')}


def run(folder,materials,patina,dest):
    library,layout=assemble(folder)
    maps,meta=fit.overlay(materials,patina,folder)
    model,counts=roomkit.bake(folder,library,layout,meta,interior=False)
    atlas=folder/'atlas'
    baseline=roomkit.read(BASE/'report.json')
    report=dict(layout=layout,triangles=counts,checks=contact.audit(folder,model),
                SSE=contact.transfer(folder,model),renders={},contrast={})
    report['cost']={'previous':cost(baseline['SSE']['stock'],baseline['layout']),
                    'current':cost(report['SSE']['stock'],layout)}
    report['separation']={name:separation(atlas,model,i) for i,name in enumerate(('near','mid'))}
    files=[Path(p.__file__) for p in (return_finish,contact_fit,fit,fit.wall,probe,probe.surface,
                                       stone,contact,soil_sources)]
    files.extend([Path(__file__),folder/'soil.json',folder/'soil-sources.json',maps/'index.json',
                  BASE/'report.json',HERE.parent/'studies/MarketReturn.png'])
    report['sources']={file.name:thorn_lens.digest(file) for file in files}
    print(report['cost'],report['separation'],flush=True)
    for key,view in VIEWS.items():
        for label,level,grey in [('near',0,False),('grey',0,True),('mid',1,False)]:
            if key=='service' and label!='near':
                continue
            name=key+'-'+label
            path=dest/(name+'.jpg')
            image,log=thorn_lens.render(atlas,view,880,level,grey,maps,8,10,
                                        soiled=not grey,sun_direction=(-.29,-.96,.395))
            if log['missing'] or log['reverse']>.001*log['covered']:
                raise ValueError(log)
            image.save(path,quality=90,optimize=True,subsampling=0)
            report['renders'][name]=dict(log,image=thorn_lens.digest(path))
            if key=='front' and not grey:
                old=BASE/path.name
                if baseline['renders'][name]['image']!=thorn_lens.digest(old):
                    raise ValueError('Stale baseline')
                report['contrast'][label]=dict(previous=contrast(old),current=contrast(path))
                print(report['contrast'][label],flush=True)
            print(name,log['reverse'],flush=True)
    roomkit.write(dest/'report.json',report)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ('materials','patina','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp:
        run(Path(tmp),args.materials,args.patina,args.out)
