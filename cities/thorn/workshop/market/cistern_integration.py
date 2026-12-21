"""Bake the opt-in carved fixture into the exact widened merchant sample.

Keep all layout rows and all user marks unchanged. Compare actual meshes and
native camera crops with the previous dry fixture. No engine water binding.
"""
import json,hashlib,argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import widen_build as w
import market_cistern as mc
import roomkit,roomcheck
from thorn_lens import render
from cistern_probe import triangles

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main(root,out):
    lib,rows,endpoints,recipe,_=w.construction(weathered=True)
    lib['TsonacCistern']=mc.cistern_carved
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
    atlas=root/'atlas'
    anchors=Path('cities/thorn/research/Physical/merchant/wide/report.json');old=roomkit.read(anchors)
    assert json.loads(json.dumps(rows))==old['layout']
    frames={};views={'water':old['views']['cameras']['water'],'street':old['views']['cameras']['street'],'held':old['views']['cameras']['held'],'mouth':[[9.9,-13.4,1.58],[8.5,-10.7,1.09],28]}
    report=dict(scope='Opt-in cistern relief in full widened sample. No game water, district or grade claims.',source=digest(Path(mc.__file__)),control=digest(anchors),district=digest(Path('cities/thorn/blocks/district.json')),atlasHashes={k:digest(atlas/k) for k in old['atlasHashes']},counts=counts,checks=w.checks(root,city,recipe),views=dict(cameras=views,files=frames))
    for key,view in views.items():
        for level,grey in [(0,False),(0,True)]+([(1,False)] if key in ('water','mouth') else []):
            name=key+('-mid' if level else '-grey' if grey else '')+'.jpg';img,meta=render(atlas,view,1120,level,grey,w.MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88));img.save(out/name,quality=89,optimize=True);frames[name]=dict(meta,image=digest(out/name))
    (out/'integrated.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    for s in report['checks']['streams'].values():
        assert not any(q['blocked'] for q in s['finiteSight'].values()) and not any(s['userBoxHits'].values()) and s['unoccupied']['ok'] and s['occupied']['ok'] and all(q['clear'] and q['supported'] for q in s['entranceTwinTracks'].values())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as r:main(Path(r),a.out)
