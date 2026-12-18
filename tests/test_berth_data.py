"""Large hulls, their pile stations and the reed slips follow the site mooring plan."""
import copy,json,os,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):sys.path.insert(0,str(ROOT/part))
import boats,marshboats

class BerthData(unittest.TestCase):
 def test_another_harbour(self):
  plan=json.loads((ROOT/'cities/gideon/moorings.json').read_text());moved=copy.deepcopy(plan)
  moved['hulls']['Soulrest coaster'].update(centre=[40.5,12.25],pier=[16.7,1.1],piles=[31.4,46.1])
  moved['slips']=[[7,-3,.25,'TailRaft']]
  calls=[];here=os.getcwd();keep=boats.site_plan,marshboats.site_plan
  def at(*a):return lambda *b:calls.append((a,b))
  with TemporaryDirectory() as td:
   try:
    os.chdir(td);os.mkdir('survey')
    boats.site_plan=marshboats.site_plan=lambda name:moved
    boats.launch({},lambda *a:calls.append(a),at)
    fleet=json.loads(Path('survey/fleet.json').read_text())
   finally:
    os.chdir(here);boats.site_plan,marshboats.site_plan=keep
  self.assertEqual([b['name'] for b in fleet],['Soulrest coaster','Salt lighter','Tide-Born visitor','Reed mooring 1'])
  self.assertEqual(fleet[0]['centre'],[40.5,12.25,0]);self.assertEqual(fleet[3]['type'],'TailRaft')
  self.assertIn(((40.5,12.25,0,'Soulrest coaster',0),('Coaster',)),calls)
  self.assertEqual(sum(1 for c in calls if c[0]=='Slip'),1)

if __name__=='__main__':unittest.main()
