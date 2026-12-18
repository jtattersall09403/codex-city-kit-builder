"""Contact and body checks using the packed wall faces, fittings, door and hulls."""
import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for name in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/name))
import bearing, housing, roomcheck, roomkit, settlement
from fabric import Fabric

class TradeBays(unittest.TestCase):
    def test_work_and_stair_access(self):
        path=ROOT/'kits/materials/scales.json'
        meta=json.loads((path if path.is_file() else Path('materials/index.json')).read_text())
        cases=[('dyer',2,1,1,1),('dyer',2,2,1,-1),('dyer',3,2,1,1),
               ('weaver',2,1,1,1),('home',2,1,3,1),('trader-apothecary',3,2,2,-1)]
        for trade,width,depth,levels,side in cases:
            with self.subTest(trade=trade,width=width,depth=depth), tempfile.TemporaryDirectory() as temp:
                shop=dict(name='Cloth',width=width,levels=levels,entry=width//2,chimney=trade!='dyer')
                if trade!='home':shop['shop']=dict(service=trade)
                adjacent=dict(name='Stone',width=2,levels=1,chimney=False)
                run=dict(id='North',side=side,depth=depth,plots=[shop,adjacent])
                street=dict(id='Fore',axis=[[-8,-6],[8,6]],width=4.6,runs=[run])
                rows,_,site,_=settlement.design(dict(name='MintReach',datum=1.12,streets=[street]))
                jobs,lib=housing.assemble(rows,site)
                room=jobs['North/Cloth']
                name=room['shell']
                layout=[[name,0,0,0,0,'North/Cloth',1,1,1],['Leaf',*room['transform'],'North/Cloth',1,1,1]]
                with patch.dict(os.environ,KIT_PROFILE='game',SURFACE_DETAIL='assembly'):
                    city,_=roomkit.bake(Path(temp),lib,layout,meta)
                atlas=Path(temp)/'atlas'
                bearing.fit(atlas,city,room)
                verdict=bearing.verify(atlas,city,room)
                self.assertEqual(verdict['status'],'clear',verdict)
                points,lines=roomcheck.programme(room,city)
                if trade=='weaver':lines['loom approach']=[points['arrival'],points['weaver']]
                if trade=='home':
                    lines['stair approach']=[points['arrival'],[-.629,-.800,.014],[-2.286,-.629,.014]]
                for mode in ('render','collision'):
                    geometry=roomcheck.geometry(atlas,city,mode)
                    for key,v in roomcheck.direct(geometry,lines).items():
                        self.assertTrue(v['clear'] and v['supported'],(key,mode,v))
                if trade!='dyer':continue
                slots={s['role']:s for s in room['reserves']}
                self.assertEqual(slots['dyer']['extent'],[.916,.916,1.846])
                np.testing.assert_allclose(room['checks']['dyer'],slots['dyer']['position'][:3])
                sockets=city['pieces'][name]['sockets']
                pot=next(v for k,*v in sockets if k=='kettle')
                np.testing.assert_allclose(pot,slots['kettle']['position'],atol=.003)
                for lod in (0,1):
                    f=Fabric(name,lod,profile='game')
                    lib[name](f)
                    shade=np.vstack([v for v,_,_ in f.faces['shadow']])
                    trough=shade[shade[:,2]<.06]
                    self.assertGreater(len(trough),7)
                    self.assertLess(np.abs(trough[:,0]).max(),1.6*width-.15)
