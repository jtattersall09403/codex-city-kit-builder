"""Independent projection and camera checks of emitted room collision."""
import argparse
from pathlib import Path
import json

import numpy as np
from PIL import Image,ImageDraw

from grille_trial import mask,compare,panel,digest

PITCH=.005


def sections(depth):
    # The two-storey local section in the surveyed Thorn plans. Measure
    # relative to floor and rear wall, never the fitted collision boxes.
    origin=np.array([-4.727/2,1.6*depth-2.297,0])
    for label,start,end in (
        ('Flight',(.123,.004,3.4/19+.123*.711),(4.017,.004,2.86)),
        ('Landing',(0,.015,3.4),(4.174,.015,3.4)),
        ('Return',(0,.015,3.4),(0,2.099,3.4))):
        a,b=origin+start,origin+end
        span=np.linalg.norm((b-a)[:2])
        dx,dy,_=(b-a)/span
        ray=np.array([-dy,dx,0])
        along=np.arange(PITCH/2,span,PITCH)
        high=np.arange(1.1525,-.01,-PITCH)
        grid=a+along[None,:,None]*(b-a)/span+high[:,None,None]*np.array([0,0,1])
        yield label,grid,ray,high


def longest_gap(solid):
    # Count consecutive open samples separately on each scanline.
    barrier=np.pad(solid,((0,0),(1,1)),constant_values=True)
    return int(np.diff(np.flatnonzero(barrier)).max()-1)*PITCH


def assess(render,old,new,high):
    belt=(high>.28)&(high<.71)
    section=new[belt]
    stats=dict(before=compare(render,old),after=compare(render,new),
               widestOpening=longest_gap(section),openRays=int((~section).sum()))
    if stats['widestOpening']>.155 or not stats['openRays']:
        raise ValueError(('Spindle spacing',stats))
    for name,z in [('grip',.915),('foot',.089)]:
        line=new[np.argmin(abs(high-z))]
        if not line.all():
            raise ValueError(('Broken guard',name,int((~line).sum())))
    return stats


def check_files(old,new,allowed):
    import packcheck
    from bay_change import exports
    report=exports((old,new))
    changed={}
    for name in report['changed']:
        path=Path(name)
        shell=path.parts[0]
        if shell not in allowed or path.name!='ARGGid'+shell+'.nif':
            raise ValueError(('Unexpected mesh revision',name))
        a,b=[packcheck.decode(d/path) for d in (old,new)]
        if a[0].keys()!=b[0].keys() or any(a[0][m].tobytes()!=b[0][m].tobytes() for m in a[0]):
            raise ValueError(('Changed rendered vertices',name))
        changed[shell]=dict(collisionTriangles=[len(x[1]) for x in (a,b)],
                            byteDelta=(new/path).stat().st_size-(old/path).stat().st_size)
    if changed.keys()!=allowed:
        raise ValueError(('Wrong subjects',changed.keys()^allowed))
    report['scopes']=changed
    return report


def run(old,new,plan,data,out):
    import mesh_lens,packcheck
    from mesh_audit import placed
    from watchproof import scene
    out.mkdir(parents=True,exist_ok=True)
    rooms={'HomeThorn_'+r['id']:r for r in json.loads(plan.read_bytes())['buildings'] if r['levels']>1}
    if not all(b['levels']==2 and b['w']>2 and b['d'] in (2,3) for b in rooms.values()):
        raise ValueError('Review the new stair section')
    result=dict(script=digest(Path(__file__)),plan=digest(plan),pitch=PITCH,halfBand=.10,
                exports=check_files(old,new,set(rooms)|{'PacketHold','QueenHold'}),rooms={})
    survey=Image.new('RGB',(4*428,3*164),'#192627')
    pen=ImageDraw.Draw(survey)
    for name,b in rooms.items():
        info=result['rooms'][name]={}
        a,c=[packcheck.Site(d/name) for d in (old,new)]
        visual=placed(c,'render')
        if not np.array_equal(visual,placed(a,'render')):
            raise ValueError(('Changed placement',name))
        models=[scene(t) for t in (visual,placed(a,'collision'),placed(c,'collision'))]
        for j,(label,grid,ray,high) in enumerate(sections(b['d'])):
            visible,before,after=[mask(m[0],grid,ray) for m in models]
            info[label]=assess(visible,before,after,high)
            if b['id']=='Canal05':
                for i,(kind,x,y) in enumerate([('Visual',visible,visible),('Control',before,before),
                                               ('Fitted',after,after),('Errors',visible,after)]):
                    tile=panel(x,y)
                    tile.thumbnail((424,136),Image.Resampling.LANCZOS)
                    pen.text((428*i+6,164*j+4),label+' / '+kind)
                    survey.paste(tile,(428*i+(428-tile.width)//2,164*j+23))
        print(name,flush=True)
    survey.save(out/'sections.png')
    result['sections']=digest(out/'sections.png')
    views=[('Canal05',None),('ThornPalace',([.1,.50,4.93],[-.35,2.51,3.91],24)),
           ('MothBarracks',([-3.90,1.83,4.87],[-2.36,1.71,3.97],25)),
           ('MothBond',([.35,-1.02,1.56],[-.37,.89,2.12],26))]
    w,h=mesh_lens.W,mesh_lens.H
    sheet=Image.new('RGB',(4*w,(h+21)*len(views)),'#192627')
    draw=ImageDraw.Draw(sheet)
    result['views']={}
    for j,(host,pose) in enumerate(views):
        shell='HomeThorn_'+host
        if pose is None:
            pose=json.loads((new/shell/'atlas/views.json').read_bytes())['Rise']
        (a,u),(b,v)=[mesh_lens.render(packcheck.Site(d/shell),pose,data/'textures/Argonia/Gideon')
                     for d in (old,new)]
        if not all(np.array_equal(a[i],b[i]) for i in range(2)):
            raise ValueError('Changed visual samples')
        result['views'][host]=dict(before=u,after=v)
        for i,(title,frame) in enumerate(zip(('Diffuse','Neutral','Control hull','Fitted hull'),
                                              (b[0],b[1],a[2],b[2]))):
            draw.text((i*w+4,j*(h+21)+3),host+' / '+title)
            sheet.paste(Image.fromarray(frame.reshape(h,w,3)),(i*w,j*(h+21)+21))
    sheet.save(out/'guards.jpg',quality=92,subsampling=0)
    result['image']=digest(out/'guards.jpg')
    (out/'guards.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('old','new','plan','data','out'):
        parser.add_argument(key,type=Path)
    run(**vars(parser.parse_args()))
