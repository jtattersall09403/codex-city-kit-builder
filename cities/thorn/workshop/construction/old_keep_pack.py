"""Replay packed/NIF and distance cost gates for the measured Old Keep coupon."""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import chdir,redirect_stdout
import argparse,json,sys
import old_keep_review as trial
import fitted_readback,pack,packcheck,roomcheck
def run(out,scratch):
 receipt=json.loads((out/'report.json').read_text())
 if not receipt.get('sourceStable'):raise ValueError('Finish candidate source stability gate')
 rules=pack.policy(Path('cities/gideon/pack.json'))
 rules['lights']['roles']={'OldKeepLight':None} # window sockets are apertures, no invented emitters
 rules['lights']['pieces']='(?!)'
 views={k:trial.VIEWS[k] for k in ('street','roof','distant','reverse')}
 with TemporaryDirectory(dir=scratch) as td:
  root=Path(td)
  city,c=trial.build(root,True,False)
  assert c==receipt['main']['after'] and trial.hashes(root)==receipt['main']['atlasHashes']
  (root/'survey').mkdir();(root/'Review').mkdir()
  (root/'survey/views.json').write_text(json.dumps(views))
  fitted_readback.write_nifs(root)
  target=root/'packed'
  with chdir(root),redirect_stdout(sys.stderr):
   try:
    report=pack.stage(target,[0,0],rules,namespace='thorn',meshes=pack.mesh_folder('gideon'),exporter=fitted_readback.write_nifs)
   except SystemExit as e:
    failure={'error':str(e),'scope':'Failed packing candidate','report':json.loads((root/'Review/pack.json').read_text())}
    (out/'packed-failure.json').write_text(json.dumps(failure,indent=2)+'\n');raise
  original,packed=packcheck.Site(root),packcheck.Site(target)
  lights=json.loads((target/'Review/lamps.json').read_text())['lamps'];assert lights==[]
  collision=len(roomcheck.geometry(root/'atlas',city,'collision'))
  decoded={k:fitted_readback.inspect(site,lights,report[k],collision) for k,site in [('modular',original),('packed',packed)]}
  proof=dict(scope='Detached coupon offline NIF readback; no placed or functional light claims',hashes=trial.hashes(root),writer=trial.digest(trial.Path(__import__('export').writer)),decoded=decoded,readback=report['readback'],cameras=report['cameras'],lod=report['objectLod']['staged'],rules=rules,lights=lights)
  (out/'packed.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--scratch',type=Path,required=True);args=p.parse_args();run(args.out,args.scratch)
