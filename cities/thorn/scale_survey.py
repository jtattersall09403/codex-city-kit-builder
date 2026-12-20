"""Measure both cuts of a reference set in a staged Thorn atlas, in metres."""
import json
from pathlib import Path
import numpy as np
from fabric import frame
from roomcheck import digest, read, save

def span(folder,layout=None):
    m=read(folder/'city.json')
    result=[]
    for cut in ('0','1'):
        source=folder/('city'+cut+'.bin')
        xyz=np.memmap(source,dtype='<f4',mode='r').reshape(-1,8)[:,:3]
        count=0
        lo=np.full(3,np.inf)
        hi=-lo
        for key,x,y,z,a,_,sx,sy,sz in layout if layout is not None else m['layout']:
            for material,start,n in m['pieces'][key][cut]:
                if not n:continue
                points=(xyz[start//32:start//32+n]*[sx,sy,sz])@frame(a).T+[x,y,z]
                count+=len(points)//3
                lo=np.minimum(lo,points.min(0))
                hi=np.maximum(hi,points.max(0))
        if not count:raise ValueError('empty sample')
        result.append(dict(dimensions=(hi-lo).round(3).tolist(),low=lo.round(3).tolist(),
                           high=hi.round(3).tolist(),triangles=count))
    return result

def main(root):
    atlas=root/'atlas'
    model=read(atlas/'city.json')
    jobs=read(atlas/'rooms/index.json')
    layout=model['layout']
    samples={}
    for b in read(root/'survey/plan.json')['buildings']:
        name=b['id']
        rows=[row for row in layout if row[5]==name]
        if not rows:raise ValueError(name)
        job=jobs[name]
        room=atlas/'rooms'/job['shell']/'atlas'
        samples[name]=dict(style=b['style'],bays=[b['w'],b['d']],levels=b['levels'],
            grid=[round(b['w']*3.2,2),round(b['d']*3.2,2)],door=job['slot'],
            exterior=span(atlas,rows),interior=span(room),escape=job['enclosure']['escaped'])
    for name,j in jobs.items():
        if name not in samples:
            samples[name]=dict(interior=span(atlas/'rooms'/j['shell']/'atlas'),door=j['slot'],
                               escape=j['enclosure']['escaped'])
    parts={}
    for key in ('OldNiche','MothWatch','ThornHist','ThornSluice','ThornLift','ThornSaltrice',
                'GrainSale','GrainBent','ThornQuay','WatchWherry','Coaster','Lighter','Leaf','Hatch'):
        parts[key]=span(atlas,[[key,0,0,0,0,'',1,1,1]])
    save(root/'Review/scale.json',dict(
        scope='World-axis box of packed section and room triangles, metres. Exterior includes section fittings. Interior uses the room frame. Cuts ordered near then far. Grid is nominal. Vessel names refer to interior cells.',
        digest=digest([atlas/'city.json',atlas/'city0.bin',atlas/'city1.bin',atlas/'rooms/index.json']),
        rooms=samples,details=parts))

if __name__=='__main__':main(Path.cwd())
