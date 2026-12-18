"""Cabin and hold shells against the packed exterior of their own vessel, in vessel coordinates."""
import argparse,json,math
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def turn(a):
 c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def verts(folder,key,level=0):
 city=json.loads((folder/'city.json').read_text())
 data=np.memmap(folder/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
 return np.concatenate([data[o//32:o//32+n,:3] for _,o,n in city['pieces'][key][str(level)] if n]).astype(float)
def audit(atlas,rooms):
 atlas,rooms=Path(atlas),Path(rooms)
 city=json.loads((atlas/'city.json').read_text());index=json.loads((rooms/'index.json').read_text())
 report={}
 for name,room in index.items():
  if room.get('operator')!='hold' and room.get('kind') not in ('barrel','woven','cargo','salt'):continue
  door=city['layout'][room['exteriorOrdinal']];pose=room['exteriorPose'];t=room['transform']
  # The room frame is fixed to its door socket. Take both to the survey frame.
  R=turn(pose[3]-t[3]);origin=np.array(pose[:3])-R@t[:3]
  inside=verts(rooms/room['shell']/'atlas',room['shell'])@R.T+origin
  own=[r for r in city['layout'] if r[5]==room['exterior'] and r[0] in ('Coaster','Lighter','Cabin','ReedCabin','TwinDeck','Float')]
  shell=np.concatenate([(verts(atlas,r[0])*r[6:])@turn(r[4]).T+r[1:4] for r in own]).reshape(-1,3,3)
  scene=EmbreeScene();TriangleMesh(scene,np.ascontiguousarray(shell,dtype='f'))
  lo,hi=shell.reshape(-1,3).min(0),shell.reshape(-1,3).max(0)
  out=np.maximum(lo-inside,inside-hi).max(1)
  # Compare the two envelopes on a 250 x 100 mm station grid. The outer skin is found from
  # abeam on each side, so lattice, hatch and door openings cannot hide a protruding lining.
  hull=next(r for r in own if r[0] in ('Coaster','Lighter','TwinDeck'))
  Q=turn(-hull[4]);c=np.array(hull[1:4]);local=(inside-c)@Q.T
  ix=np.floor(local[:,0]/.25).astype(int);iz=np.floor(local[:,2]/.1).astype(int)
  least=np.inf;bare=0;bins=0;proud=[]
  for side in (-1,1):
   cells={}
   for i,k,y in zip(ix,iz,local[:,1]*side):
    if y>0:cells[i,k]=max(cells.get((i,k),0.),y)
   if not cells:continue
   keys=np.array(list(cells));reach=np.array(list(cells.values()))
   o=np.column_stack([(keys[:,0]+.5)*.25,np.full(len(keys),side*12.),(keys[:,1]+.5)*.1])@Q+c
   d=Q.T@[0,-side,0]
   r=scene.run(np.ascontiguousarray(o,dtype='f'),np.ascontiguousarray(np.tile(d,(len(o),1)),dtype='f'),output=1)
   skin=np.where(r['geomID']>=0,12.-r['tfar'],np.nan);seen=np.isfinite(skin)&(skin>0)
   bins+=len(keys);bare+=int((~seen).sum())
   if seen.any():least=min(least,float((skin-reach)[seen].min()))
   proud+=[[float(round((i+.5)*.25,2)),side,float(round((k+.5)*.1,2)),round(float(g-q)*1000)] for (i,k),g,q,ok in zip(keys,skin,reach,seen) if ok and g<q]
  sill=np.array(door[1:4]);arrive=R@[*room['arrival'][:2],room['arrival'][2]]+origin
  report[name]=dict(vessel=room['exterior'],shell=room['shell'],slot=room['slot'],door=door[0],
   doorPoseErrorMm=round(float(np.linalg.norm(sill-pose[:3]))*1000,2),
   outsideBoundsMm=round(float(max(out.max(),0))*1000,1),stationCells=bins,cellsWithoutSkin=bare,
   leastSkinMm=round(least*1000,1),proudCells=len(proud),proud=sorted(proud,key=lambda v:v[3])[:12],
   floorAboveKeelM=round(float(inside[:,2].min()-lo[2]),3),arrival=[round(float(v),3) for v in arrive],
   arrivalDropM=round(float(sill[2]-arrive[2]),3))
 return report
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('--atlas',default='atlas');cli.add_argument('--rooms',default='atlas/rooms');cli.add_argument('--out',default='Review/vesselfit.json')
 a=cli.parse_args();report=audit(a.atlas,a.rooms)
 for k,v in report.items():print(k,v)
 Path(a.out).write_text(json.dumps(report,indent=1))
