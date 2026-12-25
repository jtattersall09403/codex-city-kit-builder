"""Actual connected path and direct-route test in rendered fixture."""
from pathlib import Path
import argparse,json
import roomcheck
def run(root,out):
    model=roomcheck.read(root/'atlas/city.json')
    token,driver=roomcheck.recast(root)
    data={'recast':token,'scope':'Detached shrine fixture on flat step approach; native activation remains unbound.'}
    for mode in ('render','collision'):
        tri=roomcheck.geometry(root/'atlas',model,mode)
        targets={'arrival':[0,-3.62,-.34],'threshold':[0,-2.77,0.],'altar stance':[0,.475,0.]}
        lines={'approach':[targets['arrival'],[0,-3.19,-.16],targets['threshold']],
               'altar':[targets['threshold'],targets['altar stance']]}
        q=roomcheck.validate(tri,driver,4,targets,lines,'SaintRoris')
        data[mode]={k:v for k,v in q.items() if k!='points'}
    out.write_text(json.dumps(data,indent=2)+'\n')
    assert all(data[mode]['ok'] for mode in ('render','collision'))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();run(a.root,a.out)
