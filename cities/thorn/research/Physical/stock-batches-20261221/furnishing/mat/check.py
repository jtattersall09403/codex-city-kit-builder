"""Quick check of the packaged offline measurements, no geometry build."""
import json
from pathlib import Path
from hashlib import sha256

root=Path(__file__).resolve().parent

def read(name):
    return json.loads((root/name).read_bytes())

def sha(name):
    return sha256((root/name).read_bytes()).hexdigest()

def verify():
    if not __debug__:
        raise RuntimeError('enable assertions')
    for line in (root/'files.sha256').read_text().splitlines():
        digest,path=line.split('  ',1)
        assert digest==sha(path),path
    assert read('standalone/camera.json')['source']==sha('pinned.py')
    for file,record in read('standalone/camera.json')['frames'].items():
        assert sha('standalone/'+file)==record['image'] and not record['missing']
    for level,row in read('standalone/native.json').items():
        link=read('standalone/connections.json')[level]
        edges=read('nif-edges.json')[level]
        assert edges['sha256']==row['sha256']
        assert link['triangles']==row['triangles'] and link['groups']==1
        assert all(c['rear']==4==c['cord'] and c['registered'] for c in edges['checks'])
        assert row['shapes']==5 and row['collisionTriangles']==0
        assert row['cornerErrorGameUnits']==0 and row['uvRepeatError']<.001
    stress=read('stress.json')
    assert len(stress)==40 and all(not (s['flipped'] or s['unmatched']) for s in stress.values())
    trial=read('preflight.json')
    for profile in ('game','source'):
        assert trial[profile+'-0-third']['unmatched']==(10 if profile=='game' else 8)
        after=read(profile+'-sweep.json')
        before=read('third/'+profile+'-third-sweep.json')
        assert after['views']==read('views.json')==before['views']
        for lod,level in after['levels'].items():
            body=trial[profile+'-'+lod+'-pinned']
            assert not (body['unmatched'] or body['flipped'])
            change=read(profile+'-streams.json')[lod]
            assert before['levels'][lod]['mesh']==change['before']
            assert level['mesh']==change['after']
            fit=read(profile+'-pixels.json')['levels'][lod]
            assert fit['mesh']==level['mesh'] and fit['matchingReturns'] and not fit['priorStillReverse']
            assert set(level['frames'])=={'Bay','Tally','Return'}
            for key,f in level['frames'].items():
                assert f['covered']==960*720 and f['reverseInFloat64']==0
                assert len(f['pixels'])==f['reverse']==int(lod=='1' and key=='Return')
                for pixel in f['pixels']:
                    front,back=pixel['float64'][:2]
                    assert front['front'] and not back['front']
                    assert front['material']==back['material']=='cord'
                    assert pixel['pixel']==[477,370] and 0<back['distance']-front['distance']<pixel['spacing']
    print('Verified the archived camera sweeps, shared edge checks and standalone readback.')
    print('Both mid Return frames retain one float32 reversal. Float64 orders the cord front first.')

if __name__=='__main__':
    verify()
