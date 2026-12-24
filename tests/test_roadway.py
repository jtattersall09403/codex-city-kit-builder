"""Outbound routes on unseen ground: levels, spans, piers, walls, bends and both streams."""
import itertools, json, math, sys, unittest
from pathlib import Path
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood','kits/materials','cities/gideon','review','targets/skyrim-se','targets/skyrim-argonia'):
    sys.path.append(str(ROOT/path))
import blocks, compose, lanes, paving, roadway, roomcheck, settlement
from fabric import Fabric, frame
meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
cube=np.array(list(itertools.product([-.5,.5],repeat=3)))
sides=[(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,4,5,1),(0,1,3,2),(4,6,7,5)]
faces=np.array([v for a,b,c,d in sides for v in [(a,b,c),(c,d,a)]])

def geometry(lib,rows,only=None):
    streams=[[],[],[]]
    for k in dict.fromkeys(row[0] for row in rows):
        if only and not k.startswith(only):continue
        for lod in (0,1):
            f=Fabric(k,lod,profile='game')
            lib[k](f)
            tri=np.vstack([a[:,:3] for a in f.pack(meta).values()]).reshape(-1,3,3)
            for key,x,y,z,yaw,_,*scale in rows:
                if k!=key:continue
                def apply(v):return (v*scale)@frame(yaw).T+[x,y,z]
                streams[lod].append(apply(tri))
                if lod==0:
                    for h in f.hulls:
                        box=cube*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3]
                        streams[2].append(apply(box[faces]))
    return [np.concatenate(s).astype('f') for s in streams]

def rays(t,p,d=(0,0,-1)):
    scene=roomcheck.EmbreeScene()
    mesh=roomcheck.TriangleMesh(scene,t)
    hit=scene.run(np.asarray(p,'f'),np.tile(d,(len(p),1)).astype('f'),output=1)
    return np.where(hit['geomID']>=0,hit['tfar'],np.inf)

def fen(x,y,hand=1):
    # A 31 m tidal channel across the route, a 7 m creek beyond it and a low left bank.
    x=np.asarray(x,float);y=np.asarray(y,float)*hand
    z=np.where((x>60)&(x<91),-3.1,np.where((x>130)&(x<137),-.5,2.2+.01*x))
    return np.where((x>100)&(x<124)&(y>3.2),z-2.4,z)

def stock(rows):
    lib={'Causeway':paving.causeway};blocks.register(lib)
    lib.update(compose.variants([r for r in rows if r[0].startswith(('RoadPier','RoadPost','RoadWing'))],lib))
    return lib

class Roadway(unittest.TestCase):
    def lay(self,hand=1,width=4.1):
        line=[[0,0],[40,0],[100,0],[150,-12*hand],[190,-12*hand]]
        stations,found=roadway.settle(line,width,lambda x,y:fen(x,y,hand),start=2.35)
        rows=[];lib={}
        def put(*a):rows.append(list(a))
        report=roadway.lay(lib,put,'Fen',stations,width,crossings=found,ground=lambda x,y:fen(x,y,hand))
        return stations,found,rows,lib,report

    def test_levels_and_spans_follow_ground(self):
        stations,found,rows,lib,report=self.lay()
        p=np.array(stations)
        self.assertEqual([(k['kind'],k['count']) for k in found],[('arch',5),('deck',3)])
        self.assertEqual(p[0,2],2.35)
        run=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)
        self.assertLessEqual(np.abs(np.diff(p[:,2])/run).max(),.08+1e-4)
        chain=roadway.chain(p)
        for k in found:
            self.assertTrue(.9-1e-9<=k['stretch']<=1.1+1e-9)
            a,b=[chain[np.argmin(np.linalg.norm(p-k[e],axis=1))] for e in 'ab']
            level=p[(chain>=a-roadway.LANDING-1e-6)&(chain<=b+roadway.LANDING+1e-6),2]
            self.assertLess(np.ptp(level),1e-9)
            self.assertGreaterEqual(level[0],roadway.STOCK[k['kind']]['clear'])
        # Dry stations stay within a short fill of the ground they cross.
        dry=[q for q in p if fen(q[0],0)>0 and not 96<q[0]<128]
        self.assertLess(max(q[2]-fen(q[0],0) for q in dry),1.3)
        # Arch shafts already reach a 3.1 m bed. The slab stands on one fitted pier.
        self.assertEqual([r for r in report['piers'] if 'footing' in r],[])
        slab=[r for r in report['piers'] if 'height' in r]
        self.assertEqual([r['pier'] for r in slab],[1,2])
        for r in slab:self.assertAlmostEqual(r['foot']-r['height'],-.5-.6,delta=.1)
        self.assertEqual(sum(r[0]=='Viaduct' for r in rows),5)
        self.assertEqual(sum(r[0]=='Abutment' for r in rows),4)

    def test_other_hand_and_deeper_bed(self):
        left=self.lay(1);right=self.lay(-1)
        a,b=np.array(left[0]),np.array(right[0])
        np.testing.assert_allclose(a*[1,-1,1],b,atol=1e-6)
        self.assertEqual({s['side'] for s in left[4]['walls'] if s['height']>.8},{1})
        self.assertEqual({s['side'] for s in right[4]['walls'] if s['height']>.8},{-1})
        stations,found=left[:2];rows=[]
        deep=roadway.spans(lambda *a:rows.append(a),'Deep',found,lambda x,y:fen(x,y)-3.)
        feet=[r['footing'] for r in deep if 'footing' in r]
        self.assertGreaterEqual(len(feet),4)
        for r in deep:
            if 'footing' in r:self.assertAlmostEqual(r['foot']+.3-r['footing'],r['bed']-.6,delta=.1)
        for slab,old in zip([r for r in deep if 'height' in r],[r for r in left[4]['piers'] if 'height' in r],strict=True):
            self.assertAlmostEqual(slab['height']-old['height'],3.,delta=.11)
        for key in {r[0] for r in rows if r[0].startswith('RoadPier')}:roadway.fitted(key)

    def test_both_streams_carry_every_flank(self):
        stations,found,rows,lib,report=self.lay(-1,4.6)
        streams=geometry({**stock(rows),**lib},rows)
        walks=roadway.walks(stations,4.6,found)
        self.assertEqual(len(walks),3+4)
        routes={f'{k}/{j}':(v[::j]) for k,v in walks.items() for j in (1,-1)}
        for lod,t in enumerate(streams):
            for key,q in roomcheck.direct(t,routes).items():
                self.assertTrue(q['clear'] and q['supported'],(lod,key,q))
        # No shoulder survives beside a parapet and none closes an open end.
        road=geometry(lib,rows,'Lane')
        for k in found:
            a,b=np.array(k['a']),np.array(k['b']);u=(b-a)/np.linalg.norm(b-a);v=np.array([-u[1],u[0],0])
            beside=[a+t*(b-a)+s*v*3.45+[0,0,1] for t in (.1,.5,.9) for s in (-1,1)]
            for t in road:self.assertTrue(np.isinf(rays(t,beside)).all())
        end=np.array(stations[-1])+[.4,0,1]
        for t in road:self.assertTrue(np.isinf(rays(t,[end+[0,s,0] for s in (-2.6,0,2.6)])).all())

    def test_walls_stand_on_the_sampled_bank(self):
        stations,found,rows,lib,report=self.lay()
        walls=[r for r in rows if r[0].startswith('RoadWall')]
        self.assertTrue(walls and report['walls'])
        # No shoulder is left standing above its 377 mm skirt. The tall wall keeps to the low bank.
        tall=[s for s in report['walls'] if s['height']>.8]
        self.assertTrue(tall and all(s['height']>.4 for s in report['walls']))
        for s in tall:
            self.assertTrue(s['start']<126 and s['end']>102)
            self.assertLess(s['footing'],fen(110,5)-.49)
        for key,x,y,z,*_ in walls:
            for lod in (0,1):
                f=Fabric(key,lod,profile='game');lib[key](f)
                t=np.vstack([a[:,:3] for a in f.pack(meta).values()]).reshape(-1,3,3).astype(float)
                volume=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6
                self.assertGreater(volume,.5,(key,lod))
                self.assertTrue(f.hulls)
        # The dry side and the level route need none.
        self.assertEqual(roadway.revet([[0,0,2.3],[30,0,2.3]],4.1,lambda x,y:np.full(np.shape(x),2.1))[1],[])

    def test_bend_bearing(self):
        roads={'A':[[0.,0.,1.],[14.,0.,1.],[23.,10.7,1.9]]}
        def grade(x,y):
            path=sh.LineString(np.array(roads['A'])[:,:2])
            return sh.distance(sh.points(x,y),path)-2.6,np.interp(sh.line_locate_point(path,sh.points(x,y)),[0,14,27.98],[1,1,1.9])
        outer=[[14.6,-1.38,3.],[14.88,-2.02,3.]]
        # The named route is borne on its bisector. Any other carries its own paving where the straight strips miss it.
        for names in ((),('A',)):
            lib={};rows=[]
            lanes.install(lib,lambda *a:rows.append([*a,1,1,1]),roads,lambda k:5.2,grade,sh.Polygon(),flat=(),bends=names)
            near,far,collision=geometry(lib,rows)
            self.assertTrue(np.isfinite(rays(near,outer)).all())
            hit=rays(collision,outer)
            np.testing.assert_allclose(3-hit,1.02,atol=.06)
        # A cut at the vertex keeps its opening.
        lib={};rows=[]
        lanes.install(lib,lambda *a:rows.append([*a,1,1,1]),roads,lambda k:5.2,grade,sh.Point(14,0).buffer(4),flat=(),bends=('A',))
        self.assertTrue(np.isinf(rays(geometry(lib,rows)[2],outer)).all())

    def test_refusals_leave_nothing(self):
        flat=lambda x,y:np.full(np.shape(x),2.)
        wet=lambda x,y:np.where(np.asarray(x)<6,-2.,2.)
        bent=lambda x,y:np.where((np.asarray(x)>30)&(np.asarray(x)<52),-2.,2.)
        cases=[dict(line=[[0,0],[60,0]],width=4.,ground=wet),
               dict(line=[[0,0],[41,0],[70,29]],width=4.,ground=bent),
               dict(line=[[0,0],[60,0]],width=5.6,ground=lambda x,y:np.where(abs(np.asarray(x)-30)<12,-3.,2.)),
               dict(line=[[0,0],[60,0]],width=2.4,ground=flat),
               dict(line=[[0,0],[60,0]],width=4.,ground=flat,limit=.2),
               dict(line=[[0,0],[60,0]],width=4.,ground=flat,start=2.,end=9.),
               dict(line=[[0,0],[60,0]],width=4.,ground=flat,spans=[{'from':20,'to':75,'kind':'arch'}]),
               dict(line=[[0,0],[60,0]],width=4.,ground=flat,spans=[{'from':20,'to':40,'kind':'rope'}]),
               dict(line=[[0,0],[.2,0]],width=4.,ground=flat)]
        for case in cases:
            with self.assertRaises(ValueError,msg=case):roadway.settle(case.pop('line'),case.pop('width'),case.pop('ground'),**case)
        for a,b,kind in (([0,0,2],[20,0,2.3],'arch'),([0,0,2],[9.5,0,2],'arch'),([0,0,2],[6.6,0,2],'deck'),([0,0,2],[12.8,0,2],'rope')):
            with self.assertRaises(ValueError):roadway.crossing(a,b,kind)
        before=dict(roadway.variants)
        for parameters in (dict(line=[[0,0],[60,0]],ground=[[0,-2],[8,2],[60,2]]),
                           dict(line=[[0,0],[60,0]]),
                           dict(line=[[0,0],[60,0],[20,-20],[20,30]],ground=2.),
                           dict(line=[[0,0,2],[60,0,2]],ground=2.),
                           dict(line=[[0,0,2],[60,0,2.4]],ground=2.,spans=[{'from':20,'to':45.6}]),
                           dict(line=[[0,0],[60,0]],ground=[[0,2],[0,3]])):
            rows=[]
            with self.assertRaises(ValueError,msg=parameters):roadway.article(compose.Group(rows,'Trial'),**parameters)
            self.assertEqual(rows,[])
            self.assertEqual(roadway.variants,before)
        for key in ('RoadPier_70_19_2','RoadPier_70_19_05','RoadPier_x','RoadPier_900_19_20','RoadWing_3_20','RoadWing_12_x','RoadWing_12_02','RoadWing_12_20_1'):
            with self.assertRaises(ValueError):roadway.fitted(key)

    def test_bed_and_flush_wing_at_a_turn(self):
        # A left hand climbing turn of 55 degrees off a level seat, on ground that crests 0.2 m over the road.
        line=np.array([[0,0,2.6],[4,0,2.6],[7.5,5,3.1],[11,10,3.6]])
        x,y=np.meshgrid(np.arange(-2,14,.1),np.arange(-6,14,.1))
        z=roadway.bed(x,y,np.full(x.shape,9.),line,4.4)
        # Inside the turn the level landing wins over the climb; further up the climb holds its own grade.
        self.assertLessEqual(z[np.hypot(x-4,y)<3.5].max(),2.5+1e-9)
        self.assertLessEqual(z[(x>=0)&(x<4)&(abs(y)<3.5)].max(),2.5+1e-9)
        self.assertLessEqual(z[np.hypot(x-11,y-10)<1].max(),3.5+1e-9)
        self.assertGreater(z[np.hypot(x-11,y-10)<1].max(),3.3)
        self.assertEqual(z[np.hypot(x-12,y+5)<1].min(),9.)
        # The flush wing at the far seat of a slab reaches back beside the deck under the turning route.
        rows=[];k=roadway.crossing([0,-20,2.6],[0,0,2.6],'deck',posts=(False,False))
        roadway.spans(lambda *a:rows.append(a),'Turn',[k],lambda x,y:np.zeros(np.shape(x)),width=4.4)
        flush=[r for r in rows if r[0].startswith('RoadWing_') and r[0].endswith('_0') and r[2]>-5]
        self.assertEqual(len(flush),2)
        for r in flush:self.assertLess(r[2]-roadway.WING/2,-1.)

    def test_short_hollow_is_filled_not_followed(self):
        # A diagonal road over two dry rises with a hollow about 8 m across and 1.2 m deep between them.
        line=[[0,0],[30,30]]
        def ground(x,y):
            s=(np.asarray(x)+np.asarray(y))/math.sqrt(2)
            return 3+.02*s-1.2*np.exp(-((s-21)/4)**2)
        stations,found=roadway.settle(line,4.,ground,step=2.)
        z=np.asarray(stations)[:,2]
        self.assertEqual(found,[])
        # The profile never falls on a rising site.
        self.assertTrue((np.diff(z)>=-1e-6).all())
        # Without the fill the profile would follow the hollow.
        stations,_=roadway.settle(line,4.,ground,step=2.,pond=0.)
        self.assertLess(np.diff(np.asarray(stations)[:,2]).min(),-.05)

    def test_plan_and_new_site(self):
        spec=json.loads((ROOT/'examples/fenward-road.json').read_text())
        rows=compose.compile_plan(spec)
        report=roadway.laid['Fenward']
        count={k:sum(r[0]==k for r in rows) for k in ('Viaduct','Causeway','Abutment')}
        self.assertEqual(count,dict(Viaduct=4,Causeway=2,Abutment=4))
        self.assertEqual(sum(r[0].startswith('RoadPier_') for r in rows),1)
        # Every seat closes its parapets with posts and carries both shoulders on wing walls to the bank.
        self.assertEqual(sum(r[0]==roadway.POST for r in rows),8)
        wings=[r for r in rows if r[0].startswith('RoadWing_')]
        self.assertEqual(len(wings),8)
        for r in wings:
            depth=int(r[0].split('_')[2])*.1
            self.assertGreaterEqual(depth,.6);self.assertLess(r[3]-depth,report['crossings'][0]['a'][2]-.6)
        plain=[];bare=dict(report['crossings'][0],posts=[False,True])
        roadway.spans(lambda *a:plain.append(a),'Bare',[bare])
        self.assertEqual(sum(r[0]==roadway.POST for r in plain),2)
        walks=roadway.walks(report['stations'],4.6,report['crossings'])
        stored={w['id']:w['points'] for w in spec['walk']}
        for key,points in walks.items():
            np.testing.assert_allclose(stored[key],points,atol=6e-5)
            np.testing.assert_allclose(stored[key+'-return'],points[::-1],atol=6e-5)
        self.assertEqual({r[5] for r in rows},{'Fenward/'+k for k in ('road','spans','seats','piers','walls')})
        # A surveyed route in a second frame keeps its declared span and level.
        rows=[]
        roadway.article(compose.Group(rows,'Ford',(40,-7,.5),math.radians(-28)),line=[[0,0,2],[10,0,2],[40,0,2],[52,5,2.6]],
                        ground=[[0,1.8],[14,1.7],[16,-.9],[32,-1.],[34,1.9],[60,2.4]],spans=[{'from':14,'to':34,'kind':'deck'}],width=5.6)
        self.assertEqual(sum(r[0]=='Causeway' for r in rows),5)
        self.assertEqual({round(r[3],3) for r in rows if r[0]=='Causeway'},{2.5})
        self.assertEqual({r[0] for r in rows if r[0].startswith('RoadPier')},{'RoadPier_65_10_26','RoadPier_65_10_27'})
        site=dict(name='Ferry',datum=2.,streets=[dict(id='Strand',axis=[[0,0],[30,0]],width=4.6)],
                  site=[dict(id='Dyke',recipe='roadway',pose=[32.3,0,0,0],parameters=dict(line=[[0,0],[30,0],[60,-9]],width=4.6,ground=[[0,1.9],[34,2.],[36,-1.],[44,-1.],[46,2.2],[62,2.3]],start=2.))])
        rows,plan,data,views=settlement.design(site)
        self.assertIn('Dyke',data['routes'])
        self.assertEqual(len([k for k in data['paths'] if k.startswith('Dyke__')]),2*(3+2))
        np.testing.assert_allclose(data['stations']['DykeStart'],[32.36,0,2.],atol=1e-3)

    def test_survey_and_install_two_routes(self):
        # Unseen: a north-running trunk over a creek and a branch leaving its kerb westward over a bank.
        def ground(x,y):
            x=np.asarray(x,float);y=np.asarray(y,float)
            return np.where(((y>40)&(y<52)&(x>-20))|(y<-2),-1.,np.where(x<-14,.6,2.4+.01*y))
        def branch(done):
            trunk=done['Trunk']['stations'];fork=min(trunk,key=lambda p:abs(p[1]-90))
            return dict(line=[[fork[0]-2.2,fork[1]],[-50,95],[-80,95]],width=3.8,start=fork[2])
        done=roadway.survey({'Gate span':dict(span=([0,-20,2.6],[0,-8,2.6],'deck',(False,True))),
                             'Trunk':dict(line=[[0,0],[0,130]],width=4.4,start=2.6),'Branch':branch},ground)
        self.assertEqual(list(done),['Gate span','Trunk','Branch'])
        self.assertIsNone(done['Gate span']['stations'])
        self.assertEqual(len(done['Trunk']['crossings']),1)
        self.assertAlmostEqual(done['Branch']['stations'][0][2],min(done['Trunk']['stations'],key=lambda p:abs(p[1]-90))[2])
        crossings={k:r['crossings'] for k,r in done.items()}
        network={'Trunk':done['Trunk']['stations'],'Branch':done['Branch']['stations'],'Gate':[[0,-20,2.6],[0,-8,2.6]]}
        width=lambda k:{'Trunk':4.4,'Branch':3.8}.get(k,4.4)
        rows=[];lib={}
        works=roadway.install(lib,lambda *a:rows.append(a),crossings,ground,width=width,network=network,
                              retain={'Trunk':{},'Branch':{}},later=True)
        # Spans are placed at once; the walls wait for retain.
        self.assertFalse(any(r[0].startswith('RoadWall') for r in rows))
        self.assertEqual(sum(r[0]=='Abutment' for r in rows),4)
        works['retain']()
        walls=[r for r in rows if r[0].startswith('RoadWall')]
        self.assertTrue(walls);self.assertTrue(all(r[0] in lib for r in walls))
        self.assertTrue(works['walls']['Branch'])
        # The same steps run by hand give the same walls, and none stands in the trunk carriageway.
        made,expect,_=roadway.revet(network['Branch'],3.8,ground,[k for g in crossings.values() for k in g],
                                    skip=[sh.LineString(np.array(network[j])[:,:2]).buffer(width(j)/2+roadway.SHOULDER+.6,cap_style='flat') for j in ('Trunk','Gate')])
        self.assertEqual([tuple(r) for r in expect],[r[:4] for r in walls if r[0] in made])
        self.assertEqual(set(works['walks']['Trunk']),{'centre','left','right','landing1a','landing1b'})
        self.assertTrue(works['cut'].covers(sh.Point(0,46)))
if __name__=='__main__':unittest.main()
