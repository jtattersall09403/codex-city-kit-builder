"""Run on the evidence directory. Optional --build points to a fresh tally bake."""
from pathlib import Path
from hashlib import sha256
import argparse
import json

root=Path(__file__).resolve().parent

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def receipts(base):
    atlas=base/'stock/HomeThorn_Canal25/atlas'
    assert (base/'stock/index.json').is_file()
    pieces=json.loads((atlas/'city.json').read_text())
    assert [r[0] for r in pieces['layout']]==['HomeThorn_Canal25','Leaf','DresLedgerCounter']
    return {k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')}

def check(folder, views, cuts):
    files=json.loads((folder/'buffers.json').read_text())
    for view,levels in cuts.items():
        for level in levels:
            pair=[]
            for suffix in ('-grey',''):
                name=folder/(view+'-'+str(level)+suffix)
                row=json.loads(name.with_suffix('.json').read_text())
                assert row['image']==digest(name.with_suffix('.jpg'))
                assert row['atlas']==files['city.json']
                assert row['mesh']==files[f'city{level}.bin']
                assert row['placed']==3 and row['level']==level
                assert row['view']==views[view] and row['grey']==bool(suffix)
                assert not row['missing']
                if row['reverse']:
                    print('OPEN reverse pixels',name,row['reverse'])
                pair.append(row)
            for k in ('triangles','width','height','renderer','sunDirection','covered'):
                assert pair[0][k]==pair[1][k]
            print(folder.name,view,level,row['triangles'],row['mesh'][:12])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build',type=Path)
    opt=parser.parse_args()
    if opt.build:
        print(json.dumps(receipts(opt.build),indent=1))
    else:
        views=json.loads((root/'views.json').read_text())
        check(root/'game',views,dict(Bay=[0,1],Tally=[0,1],Return=[0]))
        check(root/'source',views,dict(Bay=[0,1]))
