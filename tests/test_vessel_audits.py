"""Mooring and vessel fit audits on a packed fleet of another kit, found by sockets and the fleet record alone."""
import json,math,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'review'))
import moorings,vesselfit

def box(lo,hi):
 lo,hi=np.array(lo,float),np.array(hi,float)
 c=np.array([[x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)])*(hi-lo)+lo
 quads=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
 return np.array([c[[q[i] for i in t]] for q in quads for t in ((0,1,2),(0,2,3))])
def tube(p,q,r,n=10):
 p,q=np.array(p,float),np.array(q,float);axis=(q-p)/np.linalg.norm(q-p)
 u=np.cross(axis,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(axis,u)
 ring=[r*(math.cos(a)*u+math.sin(a)*v) for a in np.linspace(0,math.tau,n+1)]
 out=[]
 for k in range(8):
  a,b=p+(q-p)*k/8,p+(q-p)*(k+1)/8
  for i in range(n):out+=[[a+ring[i],b+ring[i],b+ring[i+1]],[a+ring[i],b+ring[i+1],a+ring[i+1]]]
 return np.array(out)

def pack(folder,pieces,layout):
 """The site atlas format: eight floats a vertex, one stream per detail level."""
 data=[];index={};offset=0
 for key,tri in pieces.items():
  v=np.zeros((len(tri)*3,8),'<f4');v[:,:3]=np.reshape(tri,(-1,3))
  index[key]={'0':[['oak',offset*32,len(v)]]};offset+=len(v);data.append(v)
 folder.mkdir(parents=True,exist_ok=True)
 (folder/'city.json').write_text(json.dumps(dict(pieces=index,layout=layout)))
 np.concatenate(data).tofile(folder/'city0.bin')

def fleet(folder,*,miss=0.,wide=0.):
 """A punt at a staithe with two warps and a tread, and a barge with a store below its hatch."""
 atlas,survey,rooms=folder/'atlas',folder/'survey',folder/'atlas/rooms'
 warp=tube((0,0,0),(1.2,0,.15),.022)
 hullsides=np.concatenate([box((-4,-1.6,-1),(4,-1.5,1.2)),box((-4,1.5,-1),(4,1.6,1.2)),box((-4,-1.6,-1),(4,1.6,-.9)),
                           box((-4,-1.6,1.1),(.2,1.6,1.2)),box((1.4,-1.6,1.1),(4,1.6,1.2))])
 pieces=dict(Punt=np.concatenate([box((-2,-.5,-.1),(2,.5,.15)),box((-2,-.5,.15),(2,-.44,.4)),box((-2,.44,.15),(2,.5,.4))]),
             Staithe=box((-3,.75,.3),(3,2,.45)),Tread=box((-.4,.45,.2),(.4,.78,.32)),Warp=warp,
             Barge=hullsides,Lid=box((-.6,-.5,0),(.6,.5,.05)))
 layout=[['Punt',10,20,0,0,'Eel punt',1,1,1],['Staithe',10,20,0,0,'Eel punt',1,1,1],['Tread',10.5,20,0,0,'Eel punt',1,1,1],
         ['Warp',8.3+miss,20.45,.5,math.pi/2,'Eel punt',1,1,1],['Warp',11.7,20.45,.5,math.pi/2,'Eel punt',1,1,1],
         ['Barge',40,5,0,.6,'Corn barge',1,1,1],['Lid',*(np.array([40,5,0])+moorings.turn(.6)@[.8,0,1.2]),.6,'Corn barge',1,1,1]]
 pack(atlas,pieces,layout)
 sockets=dict(Punt=[['bitt',-1.7,.45,.5,0],['bitt',1.7,.45,.5,0]],Staithe=[['bitt',-1.7,1.65,.65,0],['bitt',1.7,1.65,.65,0]],
              Tread=[['step',0,.6,.32,0]],Warp=[['eye',0,0,0,0],['eye',1.2,0,.15,0]],
              Barge=[['bitt',-3.5,1.55,1.2,0],['bitt',3.5,1.55,1.2,0],['trap',.8,0,1.2,0]],Lid=[])
 survey.mkdir()
 (survey/'catalogue.json').write_text(json.dumps({k:dict(sockets=v) for k,v in sockets.items()}))
 (survey/'fleet.json').write_text(json.dumps([
  dict(name='Eel punt',type='Punt',centre=[10,20,0],yaw=0,stage=[10.5,21.2,.45]),
  dict(name='Corn barge',type='grain barge',centre=[40,5,0],yaw=.6)]))
 # The store hangs 2.1 m below its hatch socket, in its own frame.
 pack(rooms/'CornStore/atlas',dict(CornStore=box((-3,-1.42-wide,0),(3,1.42+wide,1.95))),[['CornStore',0,0,0,0,'room',1,1,1]])
 (rooms/'index.json').write_text(json.dumps({'Corn store':dict(exterior='Corn barge',slot='Corn barge/trap.1',shell='CornStore',
  exteriorOrdinal=6,exteriorPose=[*layout[6][1:4],.6],transform=[.8,0,2.1,0],arrival=[.8,.3,.03,0])}))
 return atlas,survey,rooms

class VesselAudits(unittest.TestCase):
 def test_moorings(self):
  with TemporaryDirectory() as td:
   atlas,survey,_=fleet(Path(td))
   report=moorings.audit(atlas,survey)
   punt=report['Eel punt']
   self.assertEqual([l['key'] for l in punt['lines']],['Warp','Warp'])
   for l in punt['lines']:
    self.assertGreater(l['round'],.95);self.assertLess(max(l['endToBittMm']),1);self.assertEqual(l['crossings'],0)
   self.assertTrue(punt['boarding']['shoe']);self.assertLessEqual(punt['boarding']['openWaterMm'],120)
   # The barge has no warps yet. Only that is reported.
   self.assertEqual(moorings.failures(report),[('Corn barge','lines')])
  with TemporaryDirectory() as td:
   atlas,survey,_=fleet(Path(td),miss=.25)
   report=moorings.audit(atlas,survey)
   self.assertAlmostEqual(max(report['Eel punt']['lines'][0]['endToBittMm']),250,delta=1)
   self.assertIn(('Eel punt','Warp'),moorings.failures(report))
 def test_vessel_fit(self):
  with TemporaryDirectory() as td:
   atlas,survey,rooms=fleet(Path(td))
   report=vesselfit.audit(atlas,rooms,survey)
   row=report['Corn store']
   self.assertEqual((row['hull'],row['against'],row['proudCells'],row['doorPoseErrorMm']),('Barge',['Barge'],0,0.))
   self.assertAlmostEqual(row['leastSkinMm'],180,delta=2)
   self.assertEqual(vesselfit.failures(report),[])
  with TemporaryDirectory() as td:
   atlas,survey,rooms=fleet(Path(td),wide=.25)
   report=vesselfit.audit(atlas,rooms,survey)
   self.assertGreater(report['Corn store']['proudCells'],0)
   self.assertAlmostEqual(report['Corn store']['proud'][0][3],-70,delta=2)
   self.assertEqual(vesselfit.failures(report),['Corn store'])

 def test_runs_with_rooms(self):
  # The review and the room install both stop on a lining outside its hull.
  self.assertIn('vesselfit.py --strict',(ROOT/'review/review.sh').read_text())
  self.assertIn("'src/vesselfit.py','--rooms',str(stage),'--strict'",(ROOT/'tools/city.py').read_text())

if __name__=='__main__':unittest.main()
