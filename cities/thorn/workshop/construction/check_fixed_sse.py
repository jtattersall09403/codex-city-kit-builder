"""Read back native SSE stock for the fixed counter trial's exact atlas streams."""
from pathlib import Path
import argparse, importlib.util, json
import numpy as np
from tools.navmesh.nif import collision
import export
from fixed_counter_trial import scene,down,sha,local_grids
import dres_fittings as stock

def check(trials,output,writer,readback):
    spec=importlib.util.spec_from_file_location('sse_readback',readback)
    read=importlib.util.module_from_spec(spec);spec.loader.exec_module(read)
    meshes={};rows=[]
    output.mkdir(parents=True,exist_ok=False)
    for host,key in [('Riana',stock.READING),('Ulvarys',stock.LEDGER)]:
        atlas=trials/f'HomeThorn_{host}/atlas'
        model=json.loads((atlas/'city.json').read_bytes())
        def src(level):
            return np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
        for level in (0,1):
            row=export.bake(key,np.ones(3),level,bundle=(model,src,output,writer))
            rows.append(row)
            p=output/(row[0]+'.nif');raw=p.read_bytes()
            shapes=list(read.shapes(raw))
            tris=np.concatenate([s['verticesLocal'][s['indices']].reshape(-1,3,3) for s in shapes])
            sc,pin=scene(tris);_,top=local_grids(key)
            z=down(sc,top*70,82.6)/70
            delta=float(np.max(np.abs(z-.99)));assert delta<.0015
            c=collision(raw)
            assert bool(len(c.tris)) == (not level)
            meshes[p.name]={'sha256':sha(p),'bytes':len(raw),'triangles':len(tris),
                'shapes':len(shapes),'vertices':sum(s['vertices'] for s in shapes),
                'collisionTriangles':len(c.tris),'materials':[s['mat'] for s in shapes],
                'actualTextures':sorted(set(x for s in shapes for x in s['paths'])),
                'supportSamples':len(top),'maxSupportDeltaMetres':delta,
                'atlas':sha(atlas/'city.json'),'mesh':sha(atlas/f'city{level}.bin')}
    return dict(writerRows=rows,meshes=meshes)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('trial','output','writer','readback','receipt'):p.add_argument(a,type=Path)
    a=p.parse_args();result=check(a.trial,a.output,a.writer,a.readback)
    a.receipt.write_text(json.dumps(result,indent=2)+'\n')
