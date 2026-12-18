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
def proud(skin,lining,full=False):
 """Station cells where a lining stands outside its hull. Both in vessel coordinates, keel along X.

 Every lining vertex is sighted from abeam on its own side at its own height, so lattice,
 hatch and door openings cannot hide a protruding lining and a steep bilge is not averaged.
 Results are gathered on a 250 x 100 mm grid. Returns the count of cells and the twelve
 worst as [x, side, z, millimetres].
 """
 scene=EmbreeScene();TriangleMesh(scene,np.ascontiguousarray(np.reshape(skin,(-1,3,3)),dtype='f'))
 lining=np.unique(np.round(np.reshape(lining,(-1,3)),3),axis=0);lining=lining[abs(lining[:,1])>.02]
 side=np.sign(lining[:,1]);o=lining.copy();o[:,1]=side*12.
 # Three sight lines a millimetre apart. One alone can slip through a shared edge of the packed skin.
 way=np.ascontiguousarray(np.column_stack([0*side,-side,0*side]),dtype='f');far=np.full(len(o),np.inf)
 for dx,dz in ((0,0),(.0013,.0011),(-.0011,.0017)):
  r=scene.run(np.ascontiguousarray(o+[dx,0,dz],dtype='f'),way,output=1)
  far=np.minimum(far,np.where(r['geomID']>=0,r['tfar'],np.inf))
 # A sight line through a lattice, port or boarding break ends on the far side. That is no skin.
 seen=far<12.;gap=12.-far-abs(lining[:,1])
 cells={}
 for x,s,z,g in zip(lining[seen,0],side[seen],lining[seen,2],gap[seen]):
  k=(float(np.floor(x/.25)*.25+.125),int(s),float(round(np.floor(z/.1)*.1+.05,2)))
  cells[k]=min(cells.get(k,np.inf),float(g))
 out=sorted(([*k,round(g*1000)] for k,g in cells.items() if g<0),key=lambda v:v[3])
 least=min(cells.values(),default=np.inf)
 return (len(out),out[:12],len(lining),int((~seen).sum()),least) if full else (len(out),out[:12])
def audit(atlas,rooms,survey='survey'):
 """Every room whose exterior is a vessel of the fleet record. Pieces are found by their sockets.

 The hull carries the bitts and gives the keel axis. A room behind a hatch is sighted against the
 piece with the trap socket, a deckhouse room against the piece with the load socket.
 """
 atlas,rooms,survey=Path(atlas),Path(rooms),Path(survey)
 city=json.loads((atlas/'city.json').read_text());index=json.loads((rooms/'index.json').read_text())
 parts=json.loads((survey/'catalogue.json').read_text());parts=parts.get('pieces',parts)
 fleet={b['name'] for b in json.loads((survey/'fleet.json').read_text())}
 def has(row,label):return any(q[0]==label for q in parts.get(row[0],{}).get('sockets',()))
 report={}
 for name,room in index.items():
  if room['exterior'] not in fleet:continue
  door=city['layout'][room['exteriorOrdinal']];pose=room['exteriorPose'];t=room['transform']
  # The room frame is fixed to its door socket. Take both to the survey frame.
  # A wall door is seen from opposite sides by the two cells. A deck hatch is not.
  kind=room['slot'].rsplit('/',1)[1].split('.')[0]
  R=turn(pose[3]-t[3]+(0 if kind=='trap' else math.pi));origin=np.array(pose[:3])-R@t[:3]
  inside=verts(rooms/room['shell']/'atlas',room['shell'])@R.T+origin
  own=[r for r in city['layout'] if r[5]==room['exterior']]
  hull=next(r for r in own if has(r,'bitt'))
  cover=[r for r in own if has(r,'trap' if kind=='trap' else 'load')] or [hull]
  # Bounds take every fixed piece of the vessel except its lines and door leaves.
  own=[r for r in own if r is not door and not sum(q[0]=='eye' for q in parts.get(r[0],{}).get('sockets',()))==2]
  def world(rows):return np.concatenate([(verts(atlas,r[0])*r[6:])@turn(r[4]).T+r[1:4] for r in rows]).reshape(-1,3,3)
  shell=world(own)
  lo,hi=shell.reshape(-1,3).min(0),shell.reshape(-1,3).max(0)
  out=np.maximum(lo-inside,inside-hi).max(1)
  Q=turn(-hull[4]);c=np.array(hull[1:4])
  # The door wall of a deckhouse room stands in the thickness of the exterior wall. Abeam of it
  # there is only the porch and trim, so leave out the 300 mm either side of the door plane.
  fitted=inside if kind=='trap' else inside[abs((inside-pose[:3])@(turn(pose[3])@[0,-1,0]))>.3]
  cells,worst,bins,bare,least=proud((world(cover).reshape(-1,3)-c)@Q.T,(fitted-c)@Q.T,True)
  sill=np.array(door[1:4]);arrive=R@[*room['arrival'][:2],room['arrival'][2]]+origin
  report[name]=dict(vessel=room['exterior'],shell=room['shell'],slot=room['slot'],door=door[0],hull=hull[0],against=[r[0] for r in cover],
   doorPoseErrorMm=round(float(np.linalg.norm(sill-pose[:3]))*1000,2),
   outsideBoundsMm=round(float(max(out.max(),0))*1000,1),vertices=bins,verticesWithoutSkin=bare,
   leastSkinMm=round(least*1000,1),proudCells=cells,proud=worst,
   floorAboveKeelM=round(float(inside[:,2].min()-lo[2]),3),arrival=[round(float(v),3) for v in arrive],
   arrivalDropM=round(float(sill[2]-arrive[2]),3))
 return report
def failures(report):
 """A lining outside its vessel, a door off its socket, or a closed hold that cannot find its hull. An open deckhouse may."""
 return [k for k,v in report.items() if v['proudCells'] or v['doorPoseErrorMm']>1 or v['outsideBoundsMm']>0
         or v['slot'].rsplit('/',1)[1].startswith('trap') and v['verticesWithoutSkin']>.02*v['vertices']]
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('--strict',action='store_true',help='return nonzero for a lining outside its hull or a door off its socket')
 cli.add_argument('--atlas',default='atlas');cli.add_argument('--survey',default='survey');cli.add_argument('--rooms',default='atlas/rooms');cli.add_argument('--out',default='Review/vesselfit.json')
 a=cli.parse_args();report=audit(a.atlas,a.rooms,a.survey)
 for k,v in report.items():print(k,v)
 Path(a.out).write_text(json.dumps(report,indent=1))
 bad=failures(report)
 print(len(report),'shells',len(bad),'failed',bad)
 if a.strict and bad:raise SystemExit(1)
