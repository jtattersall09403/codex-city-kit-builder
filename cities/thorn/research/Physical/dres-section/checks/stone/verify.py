"""Measure the second pavement and the exact party-wall planes in the room frame.

Run in the staged site. The room and control must be baked with the same
profile. A nonzero exit leaves the failure measurements on disk.
"""
import argparse
from pathlib import Path
import sys
import json
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import ledges
import shoulders
import seam

check = ledges.check


def profile(tri, mode, city, key):
    body = tri.reshape(-1,3)
    planes = np.abs(body[:,:2])-[4.8,3.2]
    outside = (planes>1.e-6).any(axis=1)
    high = body[:,2]>2.1
    collision = mode.endswith('Collision')
    shoulders_fit = shoulders.measure(tri,mode,city,3.076)
    front = seam.test(tri,collision)
    corbels = ledges.measure(tri,city,key)
    edges = np.roll(tri,-1,axis=1)-tri
    area2 = np.linalg.norm(np.cross(edges[:,0].astype(float),edges[:,1]),axis=1)
    return dict(triangles=len(tri),degenerate=int((area2==0).sum()),
                above2100mmOutside=int((outside&high).sum()),
                outsideOneMicrometre=int(outside.sum()),
                worstXYmm=(planes.max(axis=0)*1000).round(6).tolist(),
                ribContacts=shoulders_fit,ribSeams=front,ledges=corbels)


def run(control, folder):
    report = check.run(control,folder,None)
    room, city = check.read(folder)
    check.require(room['revision']==report['revision'], 'changed room')
    report['replayScripts']={p.name:check.digest(p) for p in
        [Path(__file__),*[Path(m.__file__) for m in (check,shoulders,ledges,seam)]]}
    issues = []
    for k,tri in check.source_meshes(folder, city).items():
        s = report['scans'][k]
        check.require(s['sha256']==check.sha256(tri.tobytes()).hexdigest(),'stale mesh')
        m = s['physical'] = profile(tri,k,city,room['shell'])
        print(k, m['triangles'], m['worstXYmm'], flush=True)
        if s['blocked'] or any(not v['ok'] for v in s['routes'].values()):
            issues.append(k+'/circulation')
        if m['degenerate'] or m['outsideOneMicrometre']:
            issues.append(k+'/mesh')
        if any(r['beyond15mm'] or r['ceilingM']['missed'] for r in m['ribSeams'].values()):
            issues.append(k+'/slot')
        l = m['ledges']
        if l['unsupported'] or l['struts']!=198 or l['sills']!=198:
            issues.append(k+'/sill')
        for x,r in m['ribContacts'].items():
            gap = r['endGapMm']
            if gap['missed'] or gap['range'][1]>0:
                issues.append(k+'/capital/'+x)
            if r['positiveOver1mm'] or (r['fieldGapMm']['missed'] and not k.endswith('Near')):
                issues.append(k+'/vault/'+x)
    report['issues'] = issues
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ('control','room','out'):
        cli.add_argument('--'+flag,type=Path,required=True)
    args = cli.parse_args()
    report = run(args.control,args.room)
    with args.out.open('x') as dest:
        json.dump(report,dest,indent=1,allow_nan=False)
        dest.write('\n')
    if report['issues']:
        raise SystemExit(report['issues'])
