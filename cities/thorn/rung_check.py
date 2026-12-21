"""Shoot through the cargo ladders at the actual exported shell and hatch."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

from grille_trial import digest
from hold_trial import depth,errors


def grid(foot,exit,arrival):
    """Horizontal rays starting on the arrival plane, between the pin centres."""
    x,y,h=exit
    sign=np.sign(foot[1]-arrival[1])
    if not sign or not np.isclose(foot[0],x) or h<1.5:
        raise ValueError('Unexpected ladder axes')
    centres=np.linspace(.221,h-.280,7)
    # Use the nominal timber edge to partition the full grid. Repeat the
    # counts at a 5 mm inset to distinguish sustained blockage from bevels.
    edges=np.column_stack((centres-.0465,centres+.0465)).ravel()
    z=np.arange(edges[0]+.001,edges[-1],.002)[::-1]
    u,w=np.meshgrid(x+sign*np.arange(-239,240,2)/1000,z)
    eye=np.stack((u,np.full_like(u,arrival[1]),w),axis=2).astype('f')
    # 120 mm behind the sloping centre line, past the back of a 131 mm rung.
    limit=sign*(foot[1]+(y+sign*.791-foot[1])*w/h-arrival[1])+.120
    return eye,np.array([0,sign,0],'f'),limit,edges


def compare(visual,solid,limit):
    if limit.shape!=visual.shape or not np.all(np.isfinite(limit)):
        raise ValueError('Invalid ladder band')
    result=errors(visual,solid)
    visible=visual<limit
    blocked=solid<limit
    result.update(visible=int(visible.sum()),blocked=int(blocked.sum()),
                  solidOnly=int((blocked & ~visible).sum()),
                  visualOnly=int((visible & ~blocked).sum()))
    return result


def sections(eye,edges,visual,solid,limit):
    rows=[]
    z=eye[:,0,2]
    for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
        row=dict(member=('rung' if i%2==0 else 'gap')+str(i//2+1),
                 limitsMM=np.round([lo*1000,hi*1000],3).tolist())
        for name,inset in [('whole',0),('inset5mm',.005)]:
            mask=(z>=lo+inset)&(z<hi-inset)
            row[name]=compare(visual[mask],solid[mask],limit[mask])
        rows.append(row)
    if sum(r['whole']['samples'] for r in rows)!=visual.size:
        raise ValueError('Unassigned ray')
    return rows


def run(old,current,out):
    import mesh_audit,packcheck
    out.mkdir(parents=True,exist_ok=True)
    chart=Image.new('RGB',(1500,930),'#13232a')
    pen=ImageDraw.Draw(chart)
    pen.text((12,12),'Cargo ladders     /     2 mm orthographic samples     /     Pale = blocked at ladder     /     Dark = clear to hold side')
    report=dict(script=digest(Path(__file__)),pitchMM=2,widthMM=480,rooms={})
    for j,name in enumerate(('QueenHold','PacketHold')):
        sites=[packcheck.Site(p/name) for p in (old,current)]
        def anchors(site):
            sockets=dict(site.sockets(0))
            return {k:sockets[k][:3].tolist() for k in ('ladder','exit','arrival')}
        a=anchors(sites[0])
        if a!=anchors(sites[1]):
            raise ValueError('Ladder or arrival moved')
        eye,ray,limit,edges=grid(a['ladder'],a['exit'],a['arrival'])
        row=report['rooms'][name]=dict(anchors=a,direction=ray.tolist())
        visual=depth(mesh_audit.placed(sites[0],'render'),eye,ray)
        if not np.array_equal(visual,depth(mesh_audit.placed(sites[1],'render'),eye,ray)):
            raise ValueError('Visible ladder transect changed')
        panels=[('Visible',visual)]
        for key,site in zip(('prior','current'),sites):
            files={r['mesh']:digest(site.root/(r['mesh']+'.nif')) for r in site.refs.values()}
            solid=depth(mesh_audit.placed(site,'collision'),eye,ray)
            row[key]=dict(meshes=files,placements=digest(site.path/'survey/placements.json'),
                          all=compare(visual,solid,limit),
                          sections=sections(eye,edges,visual,solid,limit))
            panels.append((key.capitalize()+' collision',solid))
            print(name,key,row[key]['all'])
        for i,(title,distance) in enumerate(panels):
            x=12+j*748+i*246
            pen.text((x,40),name+' / '+title)
            pixels=np.where((distance<limit)[...,None],[245,206,144],[30,64,79])
            chart.paste(Image.fromarray(pixels.astype('uint8')),(x,62))
    path=out/'rungs.png'
    chart.save(path)
    report['image']=digest(path)
    (out/'rungs.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('old','current','out'):
        cli.add_argument(arg,type=Path)
    args=cli.parse_args()
    run(args.old,args.current,args.out)
