#!/usr/bin/env python3
"""Compare a city's own landform with the downstream world's heightmap, in the city frame.

    python tools/terrain_delta.py HEIGHTMAP.npy --origin WEST NORTH --anchor X Y [--out DIR]

HEIGHTMAP is float32 game units, north-up, row 0 the north edge, one sample every 128 units, as the
skyrim-argonia terrain build writes it (its terrain_build row gives the origin). The city field is
work/Gideon/survey/height.npy in metres above water, two samples a metre. Registration is the staging
transform: world = anchor + 70 * (east, north) metres, water at the world's own level. Nothing is written
to either project. Positive difference means the world must be raised to meet the city (fill)."""
import argparse,json
from pathlib import Path
import numpy as np
UNITS,STEP=70.,128.

def register(world,origin,anchor,east,north,water=0.):
    """World heights in metres above water at city points (metres from the anchor), bilinear."""
    from scipy.ndimage import map_coordinates
    col=np.atleast_1d((anchor[0]+UNITS*np.asarray(east,float)-origin[0])/STEP)
    row=np.atleast_1d((origin[1]-anchor[1]-UNITS*np.asarray(north,float))/STEP)
    if col.min()<0 or row.min()<0 or col.max()>world.shape[1]-1 or row.max()>world.shape[0]-1:
        raise ValueError('The city reaches past the heightmap')
    return (map_coordinates(world,[row,col],order=1,mode='nearest').reshape(np.shape(east))-water)/UNITS

def grid(anchor,west,north,size):
    """City points on the world's own LAND samples inside a square, row zero north."""
    xs=np.arange(np.ceil((anchor[0]+UNITS*west)/STEP),np.floor((anchor[0]+UNITS*(west+size))/STEP)+1)*STEP
    ys=np.arange(np.floor((anchor[1]+UNITS*north)/STEP),np.ceil((anchor[1]+UNITS*(north-size))/STEP)-1,-1)*STEP
    return np.meshgrid((xs-anchor[0])/UNITS,(ys-anchor[1])/UNITS)

def compare(city,world,mask=None,tolerance=.5,level=0.):
    """Both in metres above water on the same samples. Volumes use one LAND sample of area per point."""
    m=np.ones(city.shape,bool) if mask is None else np.asarray(mask,bool)
    if not m.any():raise ValueError('Empty region')
    a=(STEP/UNITS)**2;d=(city-world)[m];c,w=city[m],world[m];q=np.abs(d)
    return dict(area=round(float(m.sum()*a),1),change=round(float((q>tolerance).sum()*a),1),share=round(float((q>tolerance).mean()),3),
        over1=round(float((q>1).mean()),3),over2=round(float((q>2).mean()),3),mean=round(float(q.mean()),2),median=round(float(np.median(q)),2),
        p95=round(float(np.percentile(q,95)),2),max=round(float(q.max()),2),bias=round(float(d.mean()),2),
        fill=round(float(d[d>0].sum()*a),0),cut=round(float(-d[d<0].sum()*a),0),
        cityDryWorldWet=round(float(((c>level)&(w<=level)).sum()*a),1),cityWetWorldDry=round(float(((c<=level)&(w>level)).sum()*a),1),
        cityMedian=round(float(np.median(c)),2),worldMedian=round(float(np.median(w)),2),worldLow=round(float(w.min()),2),worldHigh=round(float(w.max()),2))

def disc(x,y,centre,radius):return np.hypot(x-centre[0],y-centre[1])<=radius

def corridor(x,y,line,half):
    """Points within half a width of a polyline."""
    out=np.zeros(x.shape,bool);p=np.asarray(line,float)[:,:2]
    for a,b in zip(p,p[1:]):
        d=b-a;L=d@d
        t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/L,0,1) if L>1e-9 else 0
        out|=np.hypot(x-a[0]-t*d[0],y-a[1]-t*d[1])<=half
    return out

def inside(x,y,ring):
    from PIL import Image,ImageDraw
    r=np.asarray(ring,float);x0,y1=x.min(),y.max();s=(x.shape[1]-1)/(x.max()-x0)
    im=Image.new('L',(x.shape[1],x.shape[0]));ImageDraw.Draw(im).polygon([((u-x0)*s,(y1-v)*s) for u,v in r],fill=1)
    return np.asarray(im).astype(bool)

def colour(d,limit=10.):
    """Blue where the world must be cut, red where it must be filled, pale within half a metre."""
    t=np.clip(d/limit,-1,1)[...,None];pale=np.array([244,241,234.]);red=np.array([170,40,30.]);blue=np.array([30,70,150.])
    return (pale+(red-pale)*np.clip(t,0,1)**.6+(blue-pale)*np.clip(-t,0,1)**.6).astype(np.uint8)

def sheet(panels,path,scale=2,lines=(),labels=()):
    """panels: [(title,rgb array)] side by side with shared outlines, one array sample per `scale` pixels."""
    from PIL import Image,ImageDraw
    h,w=panels[0][1].shape[:2];im=Image.new('RGB',(len(panels)*(w*scale+8)-8,h*scale+22),(255,255,255));d=ImageDraw.Draw(im)
    for i,(title,a) in enumerate(panels):
        ox=i*(w*scale+8);im.paste(Image.fromarray(a).resize((w*scale,h*scale),Image.NEAREST),(ox,22));d.text((ox+4,5),title,fill=(20,18,16))
        for line in lines:d.line([(ox+u*scale,22+v*scale) for u,v in line],fill=(20,18,16),width=1)
        for (u,v),text in labels:d.text((ox+u*scale+3,22+v*scale-5),text,fill=(20,18,16))
    im.save(path,quality=90)

def shade(z,water=0.):
    """Hypsometric tint with a hillshade, metres above water."""
    gy,gx=np.gradient(z,STEP/UNITS);light=np.clip(.72+.5*(gx-gy)/np.sqrt(1+gx*gx+gy*gy),.35,1.15)[...,None]
    t=np.clip(z/20,0,1)[...,None];land=np.array([96,120,74.])+(np.array([214,200,160.])-np.array([96,120,74.]))*t
    sea=np.array([70,110,128.])+(np.array([28,52,74.])-np.array([70,110,128.]))*np.clip(-z/5,0,1)[...,None]
    return np.clip(np.where((z>water)[...,None],land*light,sea),0,255).astype(np.uint8)

def main():
    cli=argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('heightmap');cli.add_argument('--origin',nargs=2,type=float,required=True);cli.add_argument('--anchor',nargs=2,type=float,required=True)
    cli.add_argument('--site',default='work/Gideon');cli.add_argument('--out',default='work/Gideon/Review');cli.add_argument('--water',type=float,default=0.)
    cli.add_argument('--watch',nargs=2,type=float,help='project pin of the watch in metres from the anchor, if it differs from the survey')
    a=cli.parse_args();site=Path(a.site);out=Path(a.out)
    import sys;sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'));import macro
    from scipy.ndimage import map_coordinates
    plan=json.loads((site/'survey/plan.json').read_text());field=np.load(site/'survey/height.npy');x0,y1=macro.loc(plan,[0,0])
    world=np.load(a.heightmap,mmap_mode='r')
    x,y=grid(a.anchor,x0,y1,plan['metres'][0]);ok=(x>=x0)&(x<=x0+600)&(y<=y1)&(y>=y1-600)
    x,y=x[ok.any(1)][:,ok.any(0)],y[ok.any(1)][:,ok.any(0)]
    city=map_coordinates(field,[(y1-y)*2,(x-x0)*2],order=1,mode='nearest');real=register(world,a.origin,a.anchor,x,y,a.water)
    import gzip,sqlite3
    db=sqlite3.connect(':memory:');db.deserialize(gzip.decompress((site/'survey/index/city.sqlite.gz').read_bytes()))
    routes={}
    for r,ax,ay,bx,by in db.execute("select route,ax,ay,bx,by from segment where route like 'road/%' order by route,step"):
        routes.setdefault(r,[]).append((ax,ay));routes[r].append((bx,by))
    castle=db.execute("select avg((lo_x+hi_x)/2),avg((lo_y+hi_y)/2) from placement p join host h on h.id=p.host where h.label='Giovesse'").fetchone()
    watch=db.execute("select x,y from host where label='Watch'").fetchone()
    ring=macro.solved(plan,{l:(u,v) for l,u,v in db.execute('select label,x,y from host')})
    wall=inside(x,y,ring);outer=np.zeros(x.shape,bool)
    for k in ('road/route-east','road/route-south','road/route-castle-road','road/route-giovesse'):outer|=corridor(x,y,routes[k],6.)
    outer&=~wall
    regions={'Whole 600 m survey':np.ones(x.shape,bool),'Inside the curtain':wall,'Civic hill terrace':wall&(city>9),
        'Lower town inside the curtain':wall&(city<=9),'Curtain band, 12 m either side':corridor(x,y,ring+ring[:1],12.),
        'Quay and Saxhleel water, west':(x<-80)&(x>-180)&(y>-52)&(y<77),'Giovesse mound and hamlet, 80 m':disc(x,y,castle,80.),
        'South Watch, 40 m':disc(x,y,watch,40.),'Roads beyond the gates, 6 m either side':outer,
        'Twyllbek gardens':disc(x,y,(19.3,-99.),22.)}
    report=dict(heightmap=str(a.heightmap),origin=a.origin,anchor=a.anchor,water=a.water,sampleMetres=round(STEP/UNITS,3),
        regions={k:compare(city,real,m) for k,m in regions.items() if m.any()})
    if a.watch:
        dx,dy=a.watch[0]-watch[0],a.watch[1]-watch[1];m=disc(x,y,watch,40.)
        moved=register(world,a.origin,a.anchor,x[m]+dx,y[m]+dy,a.water)
        report['regions']['South Watch at the project pin, 40 m']=compare(city[m],moved)
    P=lambda u,v:((u-x[0,0])/(STEP/UNITS),(y[0,0]-v)/(STEP/UNITS))
    lines=[[P(*p) for p in ring+ring[:1]]]+[[P(*p) for p in l] for l in routes.values()]
    labels=[(P(0,0),'Gideon'),(P(*castle),'Giovesse'),(P(*watch),'South Watch')]
    d=city-real
    sheet([('City landform, m above water',shade(city)),('World heightmap, m above water',shade(real)),
           ('City minus world: red fill, blue cut, full colour at 10 m',colour(d))],out/'terrain-delta.jpg',2,lines,labels)
    wet=np.zeros(d.shape+(3,),np.uint8)+np.array([236,232,222],np.uint8)
    wet[(city<=0)&(real<=0)]=(120,160,180);wet[(city>0)&(real<=0)]=(190,60,40);wet[(city<=0)&(real>0)]=(40,80,160)
    sheet([('Water: grey-blue both wet, red city dry on world water, blue city water on world land',wet)],out/'terrain-water.jpg',3,lines,labels)
    (out/'terrain-delta.json').write_text(json.dumps(report,indent=1))
    for k,v in report['regions'].items():print(f"{k}: {v['area']:.0f} m2, change {v['share']:.0%}, |dz| mean {v['mean']} median {v['median']} p95 {v['p95']} max {v['max']} m, fill {v['fill']:.0f} cut {v['cut']:.0f} m3")

if __name__=='__main__':main()
