"""Full-scale frontage trial at the cistern. Local Y grows into the houses.

The five-bay hall uses the original crossed gable on the folded palace roof.
Two three-bay shop roofs run underneath its swept edges. The party section
at x=8 also fits an adjoining arch in place of the right shop.
"""
from math import pi
import house
import high_gable

BAY, RISE = house.BAY, house.RISE
DEPTH, HEIGHT = 3*BAY, 2*RISE
PARTY, SHOP = 2.5*BAY, 4*BAY


def party(f):
    """One plain wall under the raised verge, with a folded weather stop."""
    f.box('plaster',0,0,RISE,.38,DEPTH-.1,HEIGHT+.06,.014,True)
    for end in (-1,1):
        y=end*DEPTH/2
        f.box('oak',0,y,RISE,.214,.304,HEIGHT+.07,.018,True)
        f.box('splash',0,y,.31,.34,.433,.638,.022,True)
        f.box('bronze',0,y,.599,.356,.444,.07,.005)
    # At this join the hall verge rises over the shop field. Follow the
    # common six folded panels from ridge to eave, bedding into both skins.
    run=DEPTH/2+.591
    def panel(i):
        t=i/6
        z=HEIGHT+.094+house._rise(run,False)*(1-t)*(1-.406*t)
        return t*run,z
    for s in (-1,1):
        for i in range(6):
            a,h=panel(i)
            b,H=panel(i+1)
            with f.at(a=pi/2):
                f.slab('patina',[(a*s,h-.142),(b*s,H-.142),
                                  (b*s,H+.202),(a*s,h+.292)][::s],-.067,.215)
            f.hit_beam((.067,a*s,h+.059),(.067,b*s,H+.059),.204,.326)


def section(right=True):
    """Return bakeable stock and rows. The arch option keeps both party stops."""
    stock={'MerchantParty':party}
    rows=[]
    for sign in (0,-1,1):
        owner={0:'MerchantHall',-1:'TileShopWest',1:'TileShopEast'}[sign]
        def put(key,x,y,z=0,a=0):
            if sign==1 and not right:
                if not key.startswith('TmFold'):
                    return
                owner_name='TileArch'
            else:
                owner_name=owner
            if key.endswith('Light') and abs(abs(x+sign*SHOP)-PARTY)<1e-5:
                # No side lights facing each other inside the party wall.
                return
            if sign and key=='TmFold3Stop' and sign*x<0:
                # Keep only the hall stop at each party plane.
                key='TmFold3Run'
                a=0
            rows.append([key,x+sign*SHOP,y+DEPTH/2,z,a,owner_name,1,1,1])
        if sign:
            house.assemble(stock,put,'dres',3,3,2)
        else:
            house.assemble(stock,put,'palace',5,3,2)
            high_gable.dress(stock,put,dict(style='palace',w=5,d=3,levels=2))
            for s in (-1,1):
                put('MerchantParty',s*PARTY,0,0,pi if s<0 else 0)
    return stock,rows


def measure(folder, right=True):
    """Inspect this trial's packed atlas in its local frame, before paving."""
    from pathlib import Path
    import tempfile
    import numpy as np
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    import clearance
    import envelope
    import headroom
    import roomcheck
    import roomkit

    model=roomkit.read(folder/'city.json')
    doors=[r[1] for r in model['layout'] if r[0]=='Leaf']
    if sorted(doors)!=([-SHOP,0,SHOP] if right else [-SHOP,0]):
        raise ValueError(('aimed at the wrong assembly',doors))
    open_model=dict(model,layout=[r for r in model['layout'] if r[0]!='Leaf'])
    def probe(mode,name,selector,xyz,ray,limit):
        # Isolate stock before testing so the front wall cannot mask a
        # missing division or count as the bottom skin of the roof.
        rows=[r for r in model['layout'] if selector(r[0])]
        with tempfile.TemporaryDirectory() as tmp:
            sample=Path(tmp)
            roomkit.write(sample/'city.json',dict(model,layout=rows))
            for level in (0,1):
                path=sample/f'city{level}.bin'
                path.symlink_to((folder/path.name).resolve())
            subset=envelope.geometry(sample,mode)
        scene=EmbreeScene()
        handle=TriangleMesh(scene,np.ascontiguousarray(subset,'f'))
        scans={}
        for sign in (-1,1):
            points=xyz+[sign*PARTY,0,0]
            key,stats=envelope.plane(scene,name+str(sign),points,ray,limit)
            if stats['missed']:
                raise ValueError((mode,key,stats))
            scans[key]=stats
        return scans

    # Cast down through both verges, including millimetre stations at the
    # joints between neighbouring tile sheets.
    u=np.r_[np.arange(-.511,.811,.01),np.arange(-.0142,.014,.001)]
    x,y=np.meshgrid(u,np.arange(-.55,DEPTH+.55,.02))
    roof=np.column_stack((x.ravel(),y.ravel(),np.full(y.size,15.)))
    y,z=np.meshgrid(np.arange(.064,DEPTH-.06,.03),np.arange(.023,HEIGHT,.03))
    wall=np.column_stack((np.full(y.size,-.6),y.ravel(),z.ravel()))
    results={}
    for mode in ('render','far','collision'):
        scans=probe(mode,'tile',lambda k:k.startswith('TmFold'),roof,[0,0,-1],8.55)
        scans.update(probe(mode,'division',lambda k:k=='MerchantParty',wall,[1,0,0],.92))
        mesh=envelope.geometry(folder,mode)
        result=results[mode]=dict(triangles=len(mesh),scans=scans)
        if mode=='far':
            continue
        opened=roomcheck.geometry(folder,open_model,mode)
        for y in (-.9,-2.65):
            a,b=np.array([[-17.15,y,0],[17.15 if right else 7.55,y,0]])
            hit=headroom.test(mesh,a,b,bottom=.055)
            if hit:
                raise ValueError((mode,y,hit))
        result['coveredAndStreetSweepLengthM']=round(b[0]-a[0],2)
        for x in doors:
            a,b=np.array([[x,-3.25,0],[x,-.62,0]])
            hit=headroom.test(mesh,a,b,bottom=.055)
            if hit:
                raise ValueError((mode,x,hit))
            centre=[x,.10,1.155]
            half=np.array([.722,.561,1.097])
            if clearance.triangles(opened-centre,half).any():
                raise ValueError((mode,x,'blocked bore'))
            if not clearance.triangles(mesh-centre,half).any():
                raise ValueError((mode,x,'missing leaf'))
        result.update(approachCount=len(doors),boreWidthHeightM=[1.444,2.194],
                      openAndClosed=True)
    return results


if __name__=='__main__':
    from pathlib import Path
    import json
    import tempfile
    import roomkit

    materials=roomkit.read(Path('work/Thorn/materials/index.json'))
    for right in (True,False):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)
            stock,rows=section(right)
            _,cost=roomkit.bake(p,stock,rows,materials,interior=False)
            print(json.dumps(dict(right=right,instanced=cost,checks=measure(p/'atlas',right))))
