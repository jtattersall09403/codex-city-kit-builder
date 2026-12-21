"""Fixed prison grille. Compare two isolated NIF exports and replay occupied locks."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image, ImageDraw

SHELL='HomeThorn_MothBond'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def grid(sign,side):
    # Face the long screen from the patrol aisle and the end from intake.
    along=np.arange(1.3325,4.65,.005) if side=='aisle' else np.arange(-3.0525,-.54,.005)
    high=np.arange(3.2575,.05,-.005)
    a,z=np.meshgrid(along,high)
    if side=='aisle':
        plane=np.stack((sign*a,np.full_like(a,-.494),z),axis=-1)
        ray=np.array([0,-1,0])
    else:
        plane=np.stack((sign*1.34*np.ones_like(a),a,z),axis=-1)
        ray=np.array([sign,0,0])
    return plane,ray


def mask(scene,plane,ray,depth=.10):
    # A 100 mm half-band covers the 183 mm plate without counting ceiling braces.
    start=(plane-depth*ray).reshape(-1,3).astype('f')
    rays=np.broadcast_to(ray,start.shape).astype('f')
    result=scene.run(start,rays,output=1)
    return ((result['geomID']>=0)&(result['tfar']<2*depth)).reshape(plane.shape[:2])


def compare(visible,solid):
    if visible.shape!=solid.shape:
        raise ValueError('mismatched grids')
    return dict(samples=visible.size,commonSolid=int((visible&solid).sum()),
                commonOpen=int((~visible&~solid).sum()),invisibleBlock=int((~visible&solid).sum()),
                missingBlock=int((visible&~solid).sum()))


def panel(visible,solid):
    palette=np.array([[31,41,46],[50,192,216],[255,184,55],[208,204,189]],'u1')
    return Image.fromarray(palette[visible.astype(int)*2+solid])


def locks(directory,tri):
    import roomcheck,room_occupancy
    room=roomcheck.read((directory/'atlas').resolve().parent/'room.json')
    model=roomcheck.read(directory/'atlas/city.json')
    gates=room['programme']['locks']
    result=dict(revision=room['revision'],states={})
    with tempfile.TemporaryDirectory() as tmp:
        result['driver'],driver=roomcheck.recast(Path(tmp))
        for closed in (None,*gates,'all'):
            pose=dict(room,reserves=[s for s in room['reserves']
                      if s['role'] not in gates or closed=='all' or s['role']==closed])
            data=room_occupancy.claims(pose,model)
            row=result['states'][closed or 'open']={}
            for mode,mesh in tri.items():
                occupied=np.concatenate([mesh,data['solids']])
                scan=roomcheck.validate(occupied,driver,4,data['markers'],data['paths'],SHELL)
                links={gate:scan['routes'][target]['connected'] for gate,target in gates.items()}
                row[mode]=dict(connected=links,issues=scan['issues'])
                if (closed is None and not scan['ok']) or any(
                        links[g]!=(closed not in (g,'all')) for g in gates):
                    raise ValueError((mode,closed,links,scan['issues']))
    return result


def run(before,after,out):
    import mesh_audit,packcheck,watchproof
    out.mkdir(exist_ok=True,parents=True)
    receipt={'script':digest(Path(__file__)),'stepMM':5,'halfBandMM':100,'files':{},'tests':{}}
    scenes={}
    for label,d in [('before',before/SHELL),('after',after/SHELL)]:
        site=packcheck.Site(d)
        tri={mode:mesh_audit.placed(site,mode) for mode in ('render','collision')}
        refs={}
        for ref in site.refs.values():
            file=site.root/(ref['mesh']+'.nif')
            refs[file.name]=digest(file)
        receipt['files'][label]=dict(nif=refs,placements=digest(d/'survey/placements.json'),
                                     triangles={k:len(v) for k,v in tri.items()})
        if label=='before':
            original=tri['render']
        else:
            if not np.array_equal(original,tri['render']):
                raise ValueError('Different visible geometry')
            receipt['locks']=locks(d,tri)
        scenes[label]=watchproof.scene(tri['collision'])
    scenes['visual']=watchproof.scene(original)
    chart=Image.new('RGB',(4*330,4*344),'#172024')
    draw=ImageDraw.Draw(chart)
    for j,(side,sign) in enumerate((('aisle',-1),('aisle',1),('intake',-1),('intake',1))):
        name=('West' if sign<0 else 'East')+' '+side
        plane,ray=grid(sign,side)
        seen,old,new=[mask(scenes[key][0],plane,ray) for key in ('visual','before','after')]
        record=receipt['tests'][name]=dict(before=compare(seen,old),after=compare(seen,new))
        wide=[mask(scenes[key][0],plane,ray,.25) for key in ('visual','after')]
        record['after250mmHalfBand']=compare(*wide)
        if side=='intake':
            opening=(abs(plane[:,:,1]+1.78)<.66)&(plane[:,:,2]<2.335)
            record['gateSamples']=int(opening.sum())
            if (opening&(seen|new)).any():
                raise ValueError(('Obstructed gate',name))
        for i,(desc,img) in enumerate([('render',panel(seen,seen)),('prior hull',panel(old,old)),
                                       ('new hull',panel(new,new)),('remaining difference',panel(seen,new))]):
            img.thumbnail((326,315),Image.Resampling.LANCZOS)
            draw.text((330*i+5,344*j+4),name+' / '+desc)
            chart.paste(img,(330*i+(330-img.width)//2,344*j+24))
    chart.save(out/'grille.jpg',quality=94,subsampling=0)
    receipt['sheet']=digest(out/'grille.jpg')
    (out/'grille.json').write_text(json.dumps(receipt,indent=1)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for name in ('before','after','out'):
        cli.add_argument(name,type=Path)
    args=cli.parse_args()
    run(**vars(args))
