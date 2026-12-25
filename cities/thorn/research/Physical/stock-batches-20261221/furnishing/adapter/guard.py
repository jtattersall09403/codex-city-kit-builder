"""Offline shelf cache guard. Publish a fresh file only with measured exports.
The archive remains the authority. Never regenerate the sidecar to validate a cache.
"""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
import json,argparse


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def snapshot(handoff,readback):
    records={}
    for host,fixture in handoff.items():
        room='HomeThorn_'+host
        rows=[r for r in readback['meshes'].values() if r['room']==room]
        near,=[r for r in rows if r['collisionTriangles']]
        mid,=[r for r in rows if not r['collisionTriangles']]
        if near['roomRevision']!=mid['roomRevision'] or near['piece']!=mid['piece']:
            raise ValueError('mismatched stock pair')
        for s in fixture['surfaces']:
            for mode,p in s['overheadRayRanges'].items():
                native=near['measuredClearHeightsByMode'][mode][s['id']]
                if not abs(native-p['minClearHeight'])<1e-6:
                    raise ValueError('different measured headroom')
        records[room+'/'+fixture['id']]=dict(piece=near['piece'],revision=near['roomRevision'],
            fixtureSHA256=digest(fixture),near=near['sha256'],mid=mid['sha256'])
    return dict(schema=1,readbackSHA256=digest(readback),fixtures=records)


def verify(authority,handoff,readback):
    if snapshot(handoff,readback)!=authority:raise ValueError('stale support records')


def run(path,old=None,publish=False):
    read=lambda p:json.loads(p.read_bytes())
    stock=read(path/'stock-readback.json')
    handoff=read(path/'handoff.json')
    file=path/'guard.json'
    if publish:
        with file.open('x') as stream:json.dump(snapshot(handoff,stock),stream,indent=2);stream.write('\n')
    authority=read(file)
    verify(authority,handoff,stock)
    def refuse(h,s):
        try:verify(authority,h,s)
        except ValueError:return
        raise AssertionError('accepted stale support records')
    for host in handoff:
        for field in ('pose','edge','near'):
            h,s=deepcopy((handoff,stock))
            if field=='pose':h[host]['pose'][3]*=-1
            if field=='edge':h[host]['surfaces'][0]['polygons'][0][0][0]-=.018
            if field=='near':
                for row in s['meshes'].values():
                    if row['room']=='HomeThorn_'+host and row['collisionTriangles']:row['sha256']='0'*64
            refuse(h,s)
    if old:
        prior=read(old/'handoff.json')
        refuse(prior,stock)
        refuse(handoff,read(old/'stock-readback.json'))
    print('Guard refused altered edge, orientation and mesh' + (', and earlier receipts' if old else ''))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('old',type=Path,nargs='?')
    parser.add_argument('--publish',action='store_true')
    args=parser.parse_args()
    run(Path(__file__).parent,args.old,args.publish)
