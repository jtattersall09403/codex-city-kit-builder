"""Review the dated native receipts without re-exporting the rigs."""
from hashlib import sha256
import json
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):return json.loads((root/name).read_bytes())
def sha(name):return sha256((root/name).read_bytes()).hexdigest()
assert __debug__
before=read('before.json')
after=read('readback.json')
walls=read('walls.json')
assert sha('prism.py')==before['prism']==after['prism']
assert sha('read_furniture.py')==before['script']==after['script']
assert sha('walls.py')==walls['script'] and sha('readback.json')==walls['readback']
assert before['declaredInsetM']==.20 and after['declaredInsetM']==.218
assert before['writer']==after['writer']
assert len(after['pieces'])==13 and len(before['pieces'])==6
positions=feet=bad=anchors=0
for key,p in before['pieces'].items():
    r=after['pieces'][key]
    assert p['native']==r['native'] and p['sockets']==r['sockets']
    if 'support' not in p:continue
    shelf='Shelf' in key
    sup=r['support']
    assert sup['passed'] and p['support']['passed']==(not shelf)
    if shelf:
        assert p['proposal']['passed']
        for item in p['support']['polygons']:
            assert all(v['clippedTriangles'] for v in item['streams'].values())
            bad+=1
    assert sup['standingToFrontGapMM']>38
    for item in sup['polygons']:
        positions+=item['samplesPerCut']*3
        assert set(item['streams'])=={'near','mid','collision'}
        for stream in item['streams'].values():
            assert stream['passed'] and not stream['clippedTriangles'] and not stream['outOfTolerance']
            if shelf:assert stream['overheadMetres'][0]>.3664
            else:assert stream['overheadHits']==0
    for stream in sup['footSamples'].values():
        feet+=stream['samples']
        assert not stream['aboveDatum'] and not stream['missing']
    assert walls['positions'][key]['gapToNominalWallMM']>25
assert not walls['overlaps']
for key,r in walls['positions'].items():
    if '0' not in r:continue
    for lod in ['0','1']:
        for pin in r[lod]['pins']:
            for stream in ['visible','collision'] if lod=='0' else ['visible']:
                assert pin[stream]['seated']==pin['samples']
                anchors+=pin['samples']
assert (positions,feet,bad,anchors)==(23175,5850,9,6045)
print('native support probes',positions,'underside probes',feet,'pins and plate probes',anchors)
print('old clipped shelf polygons',bad,'current 0')
print('DockCupRail cord rear inset mm',walls['positions']['DockCupRail']['0']['insetIntoNominalWallMM'].get('cord',0))
