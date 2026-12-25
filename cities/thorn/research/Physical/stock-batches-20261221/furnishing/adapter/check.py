"""Consistency checks on the measured two-room shelf and adapter archive."""
from pathlib import Path
import json,hashlib,sys
root=Path(__file__).resolve().parent
def read(name):return json.loads((root/(name+'.json')).read_bytes())
def sha(data):return hashlib.sha256(data).hexdigest()
assert __debug__
delta=read('delta')
proof=read('atlas-provenance')
handoff=read('handoff')
adapter=read('actual-supports')
receipt=read('stock-readback')
samples=read('exact-plane-samples')
solves=read('solver')
assert sha((root/'delta.py').read_bytes())==delta['script']
assert sha((root/'native.json').read_bytes())==receipt['nativeReceiptSHA256']
assert delta['nativeSizesEqual']
assert len(receipt['allExportedSizeFiles'])==3
assert proof['sourceSHA256']['dres_ledger_shelf.py']=='6e3a776f8b46cee63e1c0f8040d51f3b6dfeaf6f8b39af844af92267471afbdb'
if len(sys.argv)>1:
    baseline=Path(sys.argv[1])
    for name,expected in delta['control'].items():assert sha((baseline/name).read_bytes())==expected
    previous=json.loads((baseline/'stock-readback.json').read_bytes())
    assert receipt['allExportedSizeFiles']==previous['allExportedSizeFiles']
    prior=json.loads((baseline/'atlas-provenance.json').read_bytes())
    for host,room in proof['rooms'].items():
        old=prior['rooms'][host]
        assert room['baselineAtlas']==old['baselineAtlas']
        assert all(room['roomAtlas'][n]==old['roomAtlas'][n] for n in ['city0.bin','city1.bin'])
for host,n in [('Riana',9),('Ulvarys',15)]:
    f=handoff[host]
    room=proof['rooms'][host]
    changes=delta['rooms'][host]
    name=room['room']
    assert sha(json.dumps(f,sort_keys=True,allow_nan=False,separators=(',',':')).encode())==changes['recordsSHA256'][1]
    assert len(f['surfaces'])==3 and f['actualForm'] is None
    assert room['identicalSockets'] and room['identicalHullCount']==64
    assert room['nativeNear']==receipt['allExportedSizeFiles'][room['stock']]['0']['sha256']
    assert all(s['completeByteComparison'] for s in room['streams'].values())
    for s in f['surfaces']:
        assert all(abs(abs(x)-.322)<1e-8 and -.17<=y<=.157 for x,y,z in s['polygons'][0])
        assert s['clearHeightMetres']>.366
        assert adapter['boards'][host][s['id']]['revision']==room['roomRevision']
    assert len(adapter['boards'][host]['refusals'])==5
    faults=changes['adversarial']
    assert faults['fresh']=='accepted' and faults['staleHandoff']!='accepted' and faults['staleReadback']!='accepted'
    assert faults['simulatedBothMetadataStale']=='accepted'
    route=read('routes')['rooms'][name]
    assert route['stations']==n and route['ok'] and route['revision']==read('occupied')[name]['revision']==room['roomRevision']
    for mode in ['render','collision']:
        rows=samples['rooms'][host][mode]
        assert len(rows)==3 and all(len(v['samples'])==5 and v['maxDeviation']<.000036 for v in rows.values())
    solved=solves[host]
    assert solved['adapterClear'] and solved['verdict']=='clear'
    assert not solved['blocked_users'] and not solved['pairs']
    assert solved['walking']['stations']==n and solved['walking']['status']=='every station reached'
    assert len(solved['things'])==3 and all(t['result']=='PLACED' for t in solved['things'])
    print(host,'three boards,',n,'stations, stale paired metadata still accepted')
