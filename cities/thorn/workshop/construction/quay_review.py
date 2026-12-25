"""Detached exact-plan quay and joined dry-bank warehouse front proof."""
from pathlib import Path
from functools import partial
from math import pi,cos,sin
from tempfile import TemporaryDirectory
import argparse,hashlib,json,os,sys
import numpy as np
from shapely.geometry import box,shape
from shapely.ops import unary_union
ROOT=Path(os.environ.get('THORN_REPO','.')).resolve();CITY=ROOT/'cities/thorn'
sys.path.insert(0,str(CITY))
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','review','viewer','tests','targets/skyrim-se'):sys.path.append(str(ROOT/folder))
os.environ.setdefault('KIT_PROFILE','game')
from terrain.revision.relief import Relief
from fabric import Fabric,frame
from quay_stock import deck,stations,bay,roof,bank_head,valley
from stilt_links import end_lock
from settled_flags import floor
from test_reed_stilt import stream,cast
import headroom,roomkit,thorn_lens
MATS=Path(os.environ.get('REED_MATS',str(ROOT/'work/Thorn/materials')))
META=roomkit.read(MATS/'index.json')
PLAN=roomkit.read(CITY/'blocks/district.json');SITE=Relief();ORIGIN=np.array([53.2,-68.2]);Z=2.4;WATER=-2.4
VIEWS={
 'walk':[[5.8,.57,1.67],[.70,8.8,1.13],61.],
 'axis':[[2.2,.49,1.63],[2.55,8.5,1.35],85.],
 'join':[[3.3,10.9,1.62],[-.2,4.37,1.05],47.],
 'bank':[[12.65,-.85,-.83],[5.9,4.85,.10],55.],
 'court':[[-14.5,-4.5,1.66],[-11.57,-.17,1.18],56.],
 'aerial':[[13,-10,18],[-4.7,5.3,.85],50.],
}
def corners(x,y,r):
    X,Y=ORIGIN+[x,y]
    i0=np.searchsorted(SITE.east,X-r,side='right')-1;i1=np.searchsorted(SITE.east,X+r,side='left')
    j0=np.searchsorted(-SITE.north,-Y-r,side='right')-1;j1=np.searchsorted(-SITE.north,-Y+r,side='left')
    z=SITE.z[j0:j1+1,i0:i1+1]/70-Z
    return float(z.min()),float(z.max())
def survey(pts,cx,cy,a):
    c,s=cos(a),sin(a)
    return [{'x':cx+c*x-s*y,'y':cy+s*x+c*y,'local':[x,y],
             'bed':corners(cx+c*x-s*y,cy+s*x+c*y,.34)} for x,y in pts]
def land(f):
    X,Y=ORIGIN
    ix=np.where((SITE.east>=X-20)&(SITE.east<=X+22))[0]
    jy=np.where((SITE.north>=Y-15)&(SITE.north<=Y+20))[0]
    for j in jy[:-1]:
        for i in ix[:-1]:
            p=[(SITE.east[a]-X,SITE.north[b]-Y,SITE.z[b,a]/70-Z)
               for a,b in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
            for k in ((0,1,2),(0,2,3)):f.face('earth',[p[n] for n in k])
def yard(f,*,width,length,bed):
    h=bed-.35
    f.box('splash',0,0,(h-.14)/2,width,length,-.14-h,.013,True)
    floor(f,width,length,.19,stone='basalt',pitch=(.72,.57),seed='quay-yard')
    f.hulls[-1][3]+=.012;f.hulls[-1][4]+=.012
    end_lock(f,width,length,.19,('flags','basalt'))
def gable(f,*,depth=8.2):
    # Only the visible roof infill, continued from actual seated wall top.
    p=[(-depth/2,3.25),(0,4.57),(depth/2,3.25)]
    f.slab('ochre',p,.06,.15)
    for s in (-1,1):
        f.beam('drift',(0,0,4.56),(s*depth/2,0,3.25),.14,.16,.012,True)
    f.box('drift',0,0,3.31,depth,.185,.17,.01)
def fixture():
    lib={'Bed':land};rows=[['Bed',0,0,0,0,'Terrain context',1,1,1]]
    supports={};parts={};domains={}
    def add(k,fn,x,y,a=0,group='Quay',native=False):
        lib[k]=fn
        rows.append([k,x,y,0,a,group,1,1,1]);parts[k]=[x,y,a]
    def platform(k,x,y,w,l,g,guard=None,work=False):
        pts=stations(w,l,max(3,int(np.ceil((w-.64)/3.15))+1))
        sv=survey(pts,x,y,0)
        # None of current exact samples is above 0.19m under deck.
        rs=len(set(v[0] for v in pts));beds=[v['bed'] for v in sv]
        add(k,partial(deck,width=w,length=l,beds=beds,guard=guard,rows=rs,work=work,lap=('north',) if guard else ('north','east')),x,y,group=g)
        supports[k]=sv
        domains[k]=box(x-w/2,y-l/2,x+w/2,y+l/2)
    for i in (0,1):
        y=(i+.5)*6.1
        platform('QuayDeck'+str(i),3.4,y,6.8,6.1,'Quay','east',i==0)
        platform('Canal28Deck'+str(i),-4.1,y,8.2,6.1,'Canal28')
        platform('HideStoreDeck'+str(i),-12.2,y,8.,6.1,'HideStore')
    # Held-back southern module uses exact ShipQuay footprint, no projection
    # into separate dock tavern. Build only for independent source inspection.
    # Main fixture has no geometry on this distinct contextual station.
    def mkbay(k,w,kind,m,x,y,a,group):
        add(k,partial(bay,width=w,kind=kind,material=m),x,y,a,group)
    for i in range(4):
        y=(i+.5)*3.05
        mkbay('Canal28East'+str(i),3.05,'door' if i==1 else 'screen','ochre',0,y,pi/2,'Canal28')
        mkbay('HideStoreWest'+str(i),3.05,'solid','wicker',-16.2,y,-pi/2,'HideStore')
        mkbay('Party'+str(i),3.05,'solid','ochre',-8.2,y,-pi/2,'Canal28 and HideStore')
    # South and north walls align actual parcel boundaries (not house
    # ownership across the shared party). 3 bays per depth, 2.67–2.73m.
    for group,W,x,mat in (('HideStore',8.,-12.2,'wicker'),('Canal28',8.2,-4.1,'ochre')):
        for s in (0,1):
            for j in range(3):
                u=x+(j-1)*W/3
                kind='cargo' if group=='HideStore' and s==0 and j==1 else 'solid'
                mkbay(f'{group}End{s}{j}',W/3,kind,mat,u,12.2*s,pi*s,group)
            add(group+'Gable'+str(s),partial(gable,depth=W),x,12.2*s,pi*s,group)
        for i in (0,1):
            add(group+'Roof'+str(i),partial(roof,width=6.1,depth=W,party='north' if group=='Canal28' else 'south'),
                x,(i+.5)*6.1,pi/2,group)
    for i in (0,1):
        add('PartyValley'+str(i),partial(valley,length=6.1,start_z=3.292+6.1*.01*i),
            -8.2,(i+.5)*6.1,0,'Canal28 and HideStore')
    # Exact rectangle portion of YardCut. Shared south frontage approach.
    for k,x,y,w,l in [('YardWest',-14.3,-1.8,3.8,3.6),('YardEast',-7.3,-.8,10.2,1.6)]:
        # West rectangle ends 40.8, east begins 40.8 and ends 51.
        q=box(x-w/2,y-l/2,x+w/2,y+l/2)
        x0,y0,x1,y1=q.bounds
        # Minimum conservative native corners at a 0.3m sample grid.
        bed=min(corners(xx,yy,.02)[0] for xx in np.linspace(x0,x1,17) for yy in np.linspace(y0,y1,9))
        add(k,partial(yard,width=w,length=l,bed=bed),x,y,group='Paving')
        domains[k]=q
    # Canal28 return is an authored portico/entry pad, not shared yard.
    # Source support_stations min width 3; retain the 3.52m2 exact return as
    # future small supported porch, explicit unfinished scope.
    return lib,rows,supports,domains
def meshes(lib,rows,lod):
    allparts=[];hulls=[];individual={}
    for k,x,y,z,a,*etc in rows:
        if k=='Bed':continue
        q=stream(lib[k],lod,k);M=frame(a).T;p=[x,y,z]
        q=(q[0]@M+p,q[1]@M+p)
        individual[k]=q
        allparts.append(q[0]);hulls.append(q[1])
    return [np.concatenate(x) for x in (allparts,hulls)],individual
def measure(lib,rows,supports,domains):
    # Exact local polygon allocation — bearing toes inside deck boundaries.
    from shapely.affinity import translate
    for k,q in domains.items():
        host='ShipQuay' if k.startswith('Quay') else 'YardCut' if k.startswith('Yard') else 'Canal28' if k.startswith('Canal28') else 'HideStore'
        category='spaces' if host in ('ShipQuay','YardCut') else 'plots'
        p=shape(PLAN[category][host]['footprint'])
        assert translate(q,*ORIGIN).difference(p).area<1.e-8,k
    out={}
    paths={'outer':[(1.15,.48,0),(1.15,11.72,0)],
           'inner':[(2.20,.48,0),(2.20,11.72,0)],
           'Canal28Entry':[(2.2,4.575,.016),(1.15,4.575,.016),(-1.25,4.575,.016)],
           'HideStoreEntry':[(-14.0,-2.95,0),(-14,-.78,0),(-12.2,-.78,0),(-12.2,1.08,.016)]}
    for lod in (0,1):
        streams,ind=meshes(lib,rows,lod);result={}
        for idx,(name,m) in enumerate(zip(('render','collision'),streams)):
            r={}
            for key,pts in paths.items():
                rec=[]
                for a,b in zip(pts,pts[1:]):
                    a=np.array(a);b=np.array(b)
                    hit=headroom.test(m,a,b,bottom=.065,top=headroom.HEIGHT+.20)
                    # Downward tread centerline sample; no arbitrary scalar
                    # slope or z guesses; declared local grade.
                    ps=np.linspace(a,b,max(8,int(np.linalg.norm(a[:2]-b[:2])/.025+1)))
                    ps[:,2]=.32
                    z=cast(m,ps,[0,0,-1])
                    rec.append({'a':a.tolist(),'b':b.tolist(),'clear':hit is None,'hit':None if hit is None else str(hit),
                                'floorMinMax':[float(z.min()),float(z.max())],'floorRays':len(z)})
                r[key]=rec
                if not all(v['clear'] and v['floorMinMax'][0]>=-.04 and v['floorMinMax'][1]<=.06 for v in rec):
                    raise ValueError((lod,name,key,rec))
            probes=np.array([(x,y+d,.32) for x in np.linspace(.7,2.65,71) for y in (6.1,) for d in np.linspace(-.014,.014,55)]+[(d,y,.32) for d in np.linspace(-.014,.014,55) for y in np.linspace(4.575-.60,4.575+.60,71)])
            zz=cast(m,probes,[0,0,-1])
            r['seam']={'rays':len(zz),'missing':int((~np.isfinite(zz)).sum()),'range':[float(zz.min()),float(zz.max())]}
            assert np.isfinite(zz).all() and zz.min()>=-.04 and zz.max()<=.06,(lod,name,r['seam'])
            embed={}
            for k,sv in supports.items():
                a=[]
                for v in sv:
                    low,high=v['bed'];x,y=v['x'],v['y']
                    z=cast(ind[k][idx],[(x,y,low-.8)],[0,0,1])[0]
                    a.append(float(low-z))
                assert min(a)>=.33 and max(a)<=.39,(lod,k,a)
                embed[k]=[min(a),max(a)]
            r['embed']=embed
            result[name]=r
        out[str(lod)]=result
    return out
def heldback():
    # Same section on actual southern quay footprint, alongside tavern,
    # surveying each foundation conservatively. No proposed tavern wall,
    # no terrain relocation.
    x,y=3.4,-18.75;w,l=6.8,6.1;n=3
    # Our station spacing must stay below 3.15m; shifted toes give 3.08.
    sv=survey(stations(w,l,n),x,y,0)
    fn=partial(deck,width=w,length=l,beds=[v['bed'] for v in sv],rows=n,guard='east')
    check={}
    for level in (0,1):
        for tag,m in zip(('render','collision'),stream(fn,level,'HeldbackSouth')):
            embed=[]
            for v in sv:
                xx,yy=v['local'];lo,hi=v['bed']
                z=cast(m,[(xx,yy,lo-.8)],[0,0,1])[0]
                embed.append(float(lo-z))
            assert min(embed)>.33 and max(embed)<.39
            p=np.array([(xx,yy,.27) for xx in np.linspace(-2.8,1.5,65) for yy in np.linspace(-2.9,2.9,47)])
            h=cast(m,p,[0,0,-1]);assert np.isfinite(h).all()
            for xx in (-2.25,-1.2):
                assert headroom.test(m,np.array([xx,-2.54,0]),np.array([xx,2.54,0]),bottom=.065,top=headroom.HEIGHT+.2) is None
            check[f'{level}:{tag}']={'embed_m':[min(embed),max(embed)],'treadCount':len(h),'treadRange_m':[float(h.min()),float(h.max())]}
    return {'worldCentre':[x+ORIGIN[0],y+ORIGIN[1],Z],'survey':sv,'checks':check}
def render(out,views=None,only=False):
    out.mkdir(parents=True,exist_ok=True)
    lib,rows,sup,dom=fixture()
    report={'scope':'Detached exact central island frontage/party proof, no registered interiors, no game terrain, berth or runtime claim.',
            'origin':ORIGIN.tolist()+[Z],'planSha256':hashlib.sha256((CITY/'blocks/district.json').read_bytes()).hexdigest(),
            'terrain':SITE.info,'support':sup,'measurements':measure(lib,rows,sup,dom),'heldbackSouth':heldback(),'views':{}}
    (out/'measure.json').write_text(json.dumps(report,indent=1)+'\n')
    if only:return
    with TemporaryDirectory() as temp:
        d=Path(temp);_,counts=roomkit.bake(d,lib,rows,META,interior=False);report['counts']=counts
        for name,v in VIEWS.items():
            if views and name not in views:continue
            passes=[('near',0,False),('grey',0,True),('mid',1,False)] if name in ('walk','join','court','axis','bank') else [('near',0,False),('grey',0,True)]
            for tag,lev,grey in passes:
                img,r=thorn_lens.render(d/'atlas',v,1050 if tag!='mid' else 1050,lev,grey,MATS,3,20.,sea=WATER,soiled=not grey,sun_direction=(.62,-.51,.83))
                p=out/f'{name}-{tag}.jpg';img.save(p,quality=92,subsampling=0);r['sha256']=thorn_lens.digest(p);report['views'][p.name]=r
    (out/'receipt.json').write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--view',action='append',choices=VIEWS);p.add_argument('--measure-only',action='store_true');a=p.parse_args();render(a.out,a.view,a.measure_only)
