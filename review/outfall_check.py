"""Every downpipe outfall of a built site needs a drain, a grated channel or open ground.
Run from the site folder after a survey: python src/outfall_check.py [--out Review/outfalls.json]
Reads atlas/city.json and the near visual atlas only. It changes nothing. An outfall passes
with a stock drain or grate within 1.5 m in plan, or where a ray dropped from its shoe meets
the terrain before any paving. Anything else is reported open with the surface it falls on.
"""
from pathlib import Path
import argparse, json, sys
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'kits').exists():
    for part in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se','targets/skyrim-argonia'):
        sys.path.append(str(ROOT/part))
import outfalls

def surfaces(site,city,points,skip=()):
    """The first surface key under each point, from the near visual atlas. The emitting placements, whose
    own shoes stand below the mouth, are left out."""
    if not points:return lambda x,y,z:None
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    import route_walk
    zone=sh.union_all([sh.Point(p[:2]).buffer(1.) for p in points])
    found=route_walk.parts(site/'atlas',city,0,'visual',zone)
    if not found:return lambda x,y,z:None
    scene=EmbreeScene();owners=[]
    for label,tri in found:
        if int(label.split('/',1)[0]) in skip:continue
        TriangleMesh(scene,np.ascontiguousarray(tri,'f'));owners.append(label.rsplit('/',1)[-1])
    def top(x,y,z):
        hit=scene.run(np.array([[x,y,z+.05]],'f'),np.array([[0,0,-1.]],'f'),output=1)
        g=int(hit['geomID'][0])
        return owners[g] if g>=0 else None
    return top

def run(site,reach=1.5):
    city=json.loads((site/'atlas/city.json').read_bytes())
    found=outfalls.sockets(city['layout'],{k:v.get('sockets',()) for k,v in city['pieces'].items()})
    top=surfaces(site,city,[o['position'] for o in found],{o['placement'] for o in found})
    rows=outfalls.audit(found,city['layout'],top,reach=reach)
    for r in rows:r['position']=[round(v,3) for v in r['position']]
    return dict(outfalls=len(rows),open=sum(r['verdict']=='open' for r in rows),reach=reach,
                rows=[{k:r[k] for k in ('placement','key','host','position','verdict','nearest','surface') if k in r} for r in rows])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('site',nargs='?',default='.');ap.add_argument('--out')
    a=ap.parse_args();result=run(Path(a.site))
    text=json.dumps(result,indent=1)
    if a.out:Path(a.out).write_text(text)
    print(text)
