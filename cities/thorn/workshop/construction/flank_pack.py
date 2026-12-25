"""Detached native packing, camera cost and world object LOD proof."""
from pathlib import Path
from contextlib import chdir,redirect_stdout
import argparse,json,sys,hashlib
import fitted_readback,pack,packcheck,roomcheck
from flank_review import VIEWS
def run(root,out):
    root=root.resolve();out=out.resolve()
    city=roomcheck.read(root/'atlas/city.json')
    rules=pack.policy(Path('cities/gideon/pack.json'));rules['lights']['roles']={'VelothiLamp':'light'};rules['separate']+=['VelothiLamp','VelothiLedge']
    with chdir(root):
        (root/'survey').mkdir(exist_ok=True);(root/'Review').mkdir(exist_ok=True)
        (root/'survey/views.json').write_text(json.dumps(VIEWS))
        fitted_readback.write_nifs(root)
        target=root/'packed'
        try:
            with redirect_stdout(sys.stderr):
                report=pack.stage(target,[0,0],rules,namespace='thorn',meshes=pack.mesh_folder('gideon'),exporter=fitted_readback.write_nifs)
        except (SystemExit,ValueError,AssertionError) as err:
            failure={'error':str(err),'scope':'Failed detached physical coupon packing'}
            if (root/'Review/pack.json').is_file():
                failure['report']=json.loads((root/'Review/pack.json').read_text())
            out.with_name('packed-failure.json').write_text(json.dumps(failure,indent=2)+'\n');raise
        original,packed=packcheck.Site(root),packcheck.Site(target)
        lamps=json.loads((target/'Review/lamps.json').read_text())['lamps']
        collision=len(roomcheck.geometry(root/'atlas',city,'collision'))
        assert len(lamps)==1
        decoded={k:fitted_readback.inspect(site,lamps,report[k],collision) for k,site in [('modular',original),('packed',packed)]}
    proof=dict(scope='Detached physical sample native export and world object LOD, no game runtime check',
        writer=hashlib.sha256(Path(__import__('export').writer).read_bytes()).hexdigest(),
        atlas={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'atlas').glob('city*') if p.is_file()},
        decoded=decoded,readback=report['readback'],metrics=report['metrics'],cameras=report['cameras'],
        lod=report['objectLod']['staged'],rules=rules,lamps=lamps)
    out.write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.root,a.out)
