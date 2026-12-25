"""Isolate the two current-source Thorn room baselines, with no active-site edits.

Run from the prepared workshop repository root. Read-only site plan, exterior
and material index required. Generated room atlases and review in --out only.
"""
import argparse,json,hashlib
from contextlib import chdir
from pathlib import Path
import roomkit,thorn_rooms,homestead
from paving_freshness import audit
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rebuild(site,out,archive):
    site,out=site.resolve(),out.resolve()
    out.mkdir(parents=True)
    source={}
    for rel in ('atlas/city.json','materials/index.json','survey/plan.json'):
        p=site/rel;assert p.is_file()
        q=out/rel;q.parent.mkdir(exist_ok=True,parents=True);q.symlink_to(p)
        source[rel]=sha(p)
    with chdir(site):
        jobs=thorn_rooms.generate(roomkit.read(out/'survey/plan.json')['buildings'],out,
              only=['Ulvarys','Riana'],walk=True,workers=1)
    folder=out/'Review/room-trial'
    checks=[audit(folder/f'HomeThorn_{name}') for name in ('Ulvarys','Riana')]
    assert all(v['clear'] for v in checks)
    source_after={rel:sha(site/rel) for rel in source};assert source_after==source
    receipt={'scope':'Current source replay of two earlier provisional rooms. No current district placement or runtime approval.',
             'readOnlyInputs':source,
             'sourceHashes':{p.__name__:sha(p.__file__) for p in (roomkit,thorn_rooms,homestead)},
             'checks':checks,'roomBuildSiteUnchanged':source_after==source,
             'rooms':{k:dict(revision=v['revision'],triangles=v['triangles'],reserves=len(v['reserves'])) for k,v in jobs.items()}}
    if archive:
        prior=roomkit.read(archive)['rooms']
        receipt['archivedEvidence']=sha(archive)
        receipt['exactPriorAtlasEquality']={v['shell']:{f:prior[v['shell'].removeprefix('HomeThorn_')]['hashes'][f]==s for f,s in v['atlas'].items()} for v in checks}
        # A future deliberate room source change may produce valid differing
        # hashes; review it afresh, do not assert equality to earlier evidence.
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return folder
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--site',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--archive',type=Path);a=p.parse_args();print(rebuild(a.site,a.out,a.archive))
