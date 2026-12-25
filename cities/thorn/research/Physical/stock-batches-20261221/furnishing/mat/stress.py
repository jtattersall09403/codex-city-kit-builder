"""Check each finished mat skin before buried cuts across independent hosts."""
import preflight as pf
import os,sys,json
from pathlib import Path


def test(out):
    os.environ['KEEP_BURIED']='1'
    key=pf.KEY
    rows={}
    for i in range(20):
        pf.KEY=f'DresTallyControl{i:02}'
        for version in (pf.pivot,pf.pinned):
            m=pf.stock(version,'game',0)
            r=pf.audit(m)
            rows[pf.KEY+'/'+version.__name__]={k:r[k] for k in ('unmatched','flipped','minAreaMM2')}
    del os.environ['KEEP_BURIED']
    pf.KEY=key
    out.write_text(json.dumps(rows,indent=1)+'\n')
    for v in ('pivot','pinned'):
        failures=[k for k,x in rows.items() if k.endswith(v) and (x['unmatched'] or x['flipped'])]
        print(v,'controls with defects',failures,flush=True)
    return rows
