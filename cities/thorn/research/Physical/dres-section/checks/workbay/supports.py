"""Verify append-only ledger sockets and replay the exposed joins."""
from pathlib import Path
import argparse
import sys
import json
from tempfile import TemporaryDirectory
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import ledges
import shoulders
import seam

check = shoulders.check


def run(folder,proof,writer):
    ref = check.nav.read(proof)
    room = check.nav.read(folder/'room.json')
    city = check.nav.read(folder/'atlas/city.json')
    check.require(ref['fitted']==room['revision']==check.nav.digest([folder/'atlas'/n for n in
                  ('city.json','city0.bin','city1.bin')]), 'stale room')
    with TemporaryDirectory() as temp:
        receipt, meshes = check.decode(folder,city,Path(temp),writer)
        check.require(ref['native']==receipt,'native replay changed')
    key = room['shell']
    counter,x,y,z,yaw,*_ = city['layout'][-1]
    item, = room['fixedFurnishings']
    placed = {}
    for tag,u,v,w,_ in city['pieces'][counter]['sockets']:
        placed.setdefault(tag,[]).append((check.nav.frame(yaw)@[u,v,w]+[x,y,z]).tolist())
    check.require(len(placed['stone-foot'])==2 and
            np.allclose(placed['standing-approach'][0],item['approachProbe']['position'][:3]) and
            np.allclose(placed['support-writing-top'][0],[x,y,item['surface']['roomSupportZ']]),
            'stock socket mismatch')
    # Preserve the material grouping and triangle order. Identify the
    # dedicated new soffit for the original geometry-only bearing check.
    wall = city['pieces'][key]
    for level in ('0','1'):
        check.require([m for m,_,_ in wall[level] if m in ('plaster','dreslime')]==['dreslime'],
                      'expected one dedicated lime vault')
        wall[level]=[['plaster' if m=='dreslime' else m,i,n] for m,i,n in wall[level]]
    scans = {}
    for name,t in meshes.items():
        collision = name.endswith('Collision')
        scan = scans[name] = dict(sills=ledges.measure(t,city,key),
                    ribSupports=shoulders.measure(t,name,city,3.076),
                    seams=seam.test(t,collision))
        check.require(scan['sills']['columns']==88,'four window pairs required')
    return dict(proof=check.digest(proof),script=check.digest(Path(__file__)),placed=placed,scans=scans)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('fitted','writer','proof','out'):
        cli.add_argument('--'+arg,type=Path,required=True)
    a = cli.parse_args()
    report = run(a.fitted,a.proof,a.writer)
    with a.out.open('x') as f:
        json.dump(report,f,indent=1,allow_nan=False)
        f.write('\n')
