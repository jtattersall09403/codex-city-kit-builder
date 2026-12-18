from pathlib import Path
import json,math
import numpy as np
import sys,unittest
root=Path(__file__).resolve().parents[1]
for name in ['kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia']:
 sys.path.insert(0,str(root/name))
import settlement,housing,compose
from fabric import frame
def bend(degrees,reach,yaw=0,openway=False,depth=2,levels=2,right=False,reverse=False):
 a=math.radians(degrees);S=23
 m=frame(math.radians(yaw))[:2,:2].T
 at=lambda xy:(np.array(xy)@m+[9.4,4.12]).tolist()
 roads=[]
 for first in [True,False]:
  u,v=([-S,0],[0,0]) if first else ([0,0],[S*math.cos(a),S*math.sin(a)])
  plots=[dict(name='Host',width=3,levels=levels,chimney=not right),dict(name='Row',width=2,levels=2)]
  if first:plots.reverse()
  start=S-16-reach if first else reach
  if reverse:u,v=v,u;start=S-16-start
  roads.append(dict(id='S'+str(len(roads)),axis=[at(u),at(v)],width=6.4,runs=[dict(id='North' if first else 'East',side=-1 if reverse else 1,depth=depth,plots=plots,offset=start)]))
 # align outer endpoints when the approach requires a longer street
 for road in roads:
  run=road['runs'][0];p,q=road['axis']
  if reach>7:
   d=(np.array(q)-p)/S
   first=road==roads[0]
   if first!=reverse:
    road['axis'][0]=(p-d*(reach-6)).tolist();run['offset']=1
   else:road['axis'][1]=(q+d*(reach-6)).tolist()
 return dict(name='Trial',datum=1.9,streets=roads,turns=[{'id':'Fold','from':'North/Host','to':'East/Host','owner':'East/Host' if right else 'North/Host','face':'ochre','passage':openway}])

class StreetTurn(unittest.TestCase):
 def test_both_flanks(self):
  for angle,span,opened,depth,n,right in [(90,13.33,False,2,2,False),(-90,-2.5,False,2,2,True),
      (90,16.7,True,2,2,False),(-90,-2.25,True,2,2,False),(38,9.35,False,3,3,True),(-65,-1.6,False,2,2,False)]:
   keys=set()
   for yaw in (0,17,70,140,219):
    for reverse in (False,True):
     with self.subTest(angle=angle,passage=opened,yaw=yaw,reverse=reverse):
      spec=bend(angle,span,yaw,opened,depth,n,right,reverse)
      rows,plan,data,_=settlement.design(spec)
      self.assertEqual(compose.compile_plan(json.loads(json.dumps(plan))),rows)
      jobs,lib=housing.assemble(rows,data)
      t=data['turns']['Fold'];owner=t['owner']
      self.assertIn(jobs[owner]['shell'],lib)
      self.assertEqual(sum(k=='Leaf' for k,*_ in rows),4)
      self.assertGreater(t['usable'],18)
      self.assertEqual(opened,'Fold' in data['paths'])
      self.assertEqual(t['counts'],plan['site'][-1]['parameters']['turn']['counts'])
      for i,host in zip((1,3),t['hosts']):
       for level in jobs[host]['programme']['walls']:
        self.assertEqual(level[i],'S'*depth)
      for j in range(n):
       self.assertEqual('return'+str(j)+' access' in jobs[owner]['checks'],j>=opened)
      keys.update(row[0] for row in rows if row[0].startswith('Saddle'))
   self.assertEqual(len(keys),1)
 def test_reject(self):
  for case in ('party','duplicate','sight','one-level','flue','wrong field','traffic','end mismatch'):
   spec=bend(90,13.33)
   turn=spec['turns'][0]
   if case=='party': turn['from']='North/Row'
   if case=='duplicate': spec['turns'].append(dict(turn,id='Second'))
   if case=='sight': turn['shades']=[0]
   if case=='one-level': spec=bend(90,16.7,openway=True,levels=1)
   if case=='flue': turn['owner']='East/Host'
   if case=='wrong field': turn['balcony']=[0]
   if case=='traffic': spec=bend(-90,-1.6)
   if case=='end mismatch': spec['streets'][1]['runs'][0]['plots'][0]['levels']=1
   with self.subTest(case=case),self.assertRaises(ValueError):settlement.design(spec)

if __name__=='__main__':
 unittest.main()
