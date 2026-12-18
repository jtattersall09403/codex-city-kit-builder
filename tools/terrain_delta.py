#!/usr/bin/env python3
"""Compare a city's own landform with the downstream world's heightmap, in the city frame.

    python tools/terrain_delta.py HEIGHTMAP.npy --origin WEST NORTH --anchor X Y [--out DIR]

HEIGHTMAP is float32 game units, north-up, row 0 the north edge, one sample every 128 units, as the
skyrim-argonia terrain build writes it (its terrain_build row gives the origin). The city field is
SITE/survey/height.npy (default work/Gideon) in metres above water, two samples a metre. The report
regions, the named sites and the ground and water the built work requires come from the site's
plans/terrain-delta.json (cities/gideon/terrain-delta.json). Registration is the staging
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

def cover(x,y,boxes,pad=0.):
    """Samples inside any axis-aligned box [(lo_x,lo_y,hi_x,hi_y)] grown by a pad."""
    out=np.zeros(x.shape,bool)
    for ax,ay,bx,by in boxes:out|=(x>=ax-pad)&(x<=bx+pad)&(y>=ay-pad)&(y<=by+pad)
    return out

RULE=dict(perMetre=6.,floor=8.,cap=60.,span=500.,spit=16.,bed=.5)
def patch(city,world,land,water,rule=RULE,level=0.,tolerance=.5):
    """The ground built work needs and the skirt that eases it into the world. Metres, same samples.
    land: the city height is required either way. water: the bed may be deeper than the city's but not
    shallower, so only cut counts. The skirt reaches perMetre times the difference at the nearest edge,
    floor to cap, from every edge sample. Inside it the ground is a weighted blend of the required height
    and the world's, the weight a membrane from one at the footprint to none at the outer line, so two
    works closer than their skirts ramp into each other. The mean gradient across a skirt is 1 / perMetre
    until the cap. A piece of required ground of no more than span square metres that stands on world
    water and touches required water is left as water, a crossing to span and not a dam to fill, and
    the skirt beside it may not raise the water it joins. Skirt ground narrower than spit metres between
    waters, or between the footprint and water, is taken to bed metres under water, so the patched shore keeps no spit or point."""
    from scipy.ndimage import distance_transform_edt,gaussian_filter,binary_dilation
    from scipy.sparse import coo_matrix,identity
    from scipy.sparse.linalg import spsolve
    land=np.asarray(land,bool);water=np.asarray(water,bool)&~land;foot=land|water
    if not foot.any():raise ValueError('Empty footprint')
    m=STEP/UNITS;a=m*m
    from scipy.ndimage import label
    eight=np.ones((3,3),bool);pieces,count=label(land&(world<=level),eight);beside=binary_dilation(water,eight);spanned=np.zeros(foot.shape,bool)
    for k in range(1,count+1):
        q=pieces==k
        if q.sum()*a<=rule.get('span',0.) and (q&beside).any():spanned|=q
    land=land&~spanned;water=water|spanned
    d=np.where(land,city-world,np.where(water,np.minimum(city-world,0.),0.))
    rim=foot&binary_dilation(~foot);reach=np.clip(rule['perMetre']*np.abs(gaussian_filter(np.where(foot,d,0.),1.)/np.maximum(gaussian_filter(foot*1.,1.),1e-6)),rule['floor'],rule['cap'])
    dist=distance_transform_edt(~foot)*m;skirt=np.zeros(foot.shape,bool);width=np.zeros(foot.shape)
    for w in np.arange(rule['floor'],rule['cap']+1e-6,m):
        near=distance_transform_edt(~(rim&(reach>=w)))*m<w if (rim&(reach>=w)).any() else skirt&False
        near&=~foot;width[near]=w;skirt|=near
    # Blend heights, not differences: the skirt is weight * required + (1 - weight) * world. The weight is the
    # membrane from one at the footprint to none at the outer line. The required height is the membrane of
    # the footprint's heights carried outward. A cliff of the world's own then fades toward the footprint
    # and is never cut twice, as a blend of differences would cut a river along with its bank.
    from scipy.sparse import diags
    applied=d.copy();applied[~foot]=0.;free=skirt.copy();pinned=np.zeros(foot.shape,bool);trimmed=np.zeros(foot.shape,bool)
    def membrane(field,reflect):
        """Each free sample is the mean of its neighbours. Held samples keep the field's value. Beyond the skirt is none, or left out."""
        n=int(free.sum());out=field.copy()
        if not n:return out
        index=-np.ones(foot.shape,int);index[free]=np.arange(n);fixed=np.pad(foot|pinned,1);held=np.pad(field,1);ix=np.pad(index,1,constant_values=-1)
        i,j=np.nonzero(free);rows,cols,vals=[],[],[];b=np.zeros(n);weight=np.zeros(n)
        for di,dj in((1,0),(-1,0),(0,1),(0,-1)):
            k=ix[i+1+di,j+1+dj];loose=k>=0;hold=fixed[i+1+di,j+1+dj]
            weight+=(loose|hold) if reflect else 1.;rows.append(index[i,j][loose]);cols.append(k[loose]);vals.append(-np.ones(loose.sum()))
            b[hold]+=held[i+1+di,j+1+dj][hold]
        out[free]=spsolve((diags(np.maximum(weight,1))+coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n))).tocsc(),b)
        return out
    def blend():
        # footprint that needs no change, such as water already deep enough, pulls nothing with it
        weight=membrane(np.where(foot,np.clip(np.abs(applied)/.25,0,1),pinned*1.),False)
        for _ in range(2):weight[free]=gaussian_filter(weight,1.5,mode='nearest')[free]
        need=membrane(np.where(foot|pinned,world+applied,0.),True)
        applied[free]=(np.clip(weight,0,1)*(need-world))[free]
    blend()
    if spanned.any():
        # the water a spanned crossing joins stays water: no skirt fill on world water within the cap of it
        keep=skirt&(world<=level)&(applied>0)&(distance_transform_edt(~spanned)*m<rule['cap'])
        open_,_=label(((world<=level)&~land)|water,eight);keep&=np.isin(open_,np.unique(open_[spanned]))
        applied[keep]=0.;free&=~keep;pinned|=keep
    radius=rule.get('spit',0.)/2/m
    if radius>=1:
        # no spits: skirt ground narrower than the spit width with water on both sides goes under, and the
        # blend is laid again round it. Opening by a disc also rounds the points off the patched shore.
        r=int(np.ceil(radius));v,u=np.mgrid[-r:r+1,-r:r+1];disc=u*u+v*v<=radius*radius
        from scipy.ndimage import binary_opening,binary_closing
        for _ in range(8):
            dry=world+applied>level;thin=skirt&dry&~binary_opening(np.pad(dry,r,mode='edge'),disc)[r:-r,r:-r]
            thin&=binary_dilation(~dry,disc)   # only beside water
            # nor a fringe: skirt ground as narrow as that between the footprint and water goes under too
            # unless it joins two pieces of required ground, as the bank between the wall and a bridge seat does
            joins=binary_closing(np.pad(land,4*r),disc,iterations=2)[4*r:-4*r,4*r:-4*r]
            thin|=skirt&dry&~joins&~binary_opening(np.pad(dry&~land,r,mode='edge'),disc)[r:-r,r:-r]&binary_dilation(~dry,disc,iterations=2)
            # a nib of required ground smaller than a spit-width square left between waters goes with them
            nibs,count=label(land&dry&~binary_opening(np.pad(dry,r,mode='edge'),disc)[r:-r,r:-r],eight)
            for k in range(1,count+1):
                q=nibs==k
                if q.sum()*a<=rule['spit']**2 and not (binary_dilation(q,eight)&land&~q).any():
                    land=land&~q;water=water|q;spanned|=q;thin|=q
            if not thin.any():break
            applied[thin]=np.minimum(level-rule.get('bed',.5)-world[thin],applied[thin]);free&=~thin;pinned|=thin&~foot;trimmed|=thin&skirt;blend()
    skirt&=np.abs(applied)>.02;applied=np.where(foot|skirt,applied,0.);after=world+applied
    gy,gx=np.gradient(after,m);slope=np.hypot(gx,gy);gy,gx=np.gradient(world,m);before=np.hypot(gx,gy)
    def part(mask):
        if not mask.any():return dict(area=0.)
        q=applied[mask];w,z=world[mask],after[mask]
        return dict(area=round(float(mask.sum()*a),0),change=round(float((np.abs(q)>tolerance).sum()*a),0),mean=round(float(np.abs(q).mean()),2),
            p95=round(float(np.percentile(np.abs(q),95)),2),max=round(float(np.abs(q).max()),2),fill=round(float(q[q>0].sum()*a),0),cut=round(float(-q[q<0].sum()*a),0),
            waterAdded=round(float(((w>level)&(z<=level)).sum()*a),0),waterRemoved=round(float(((w<=level)&(z>level)).sum()*a),0))
    report=dict(rule=dict(rule,meanSlope=round(1/rule['perMetre'],3)),land=part(land),water=part(water),skirt=part(skirt))
    report['water']['spanned']=round(float(spanned.sum()*a),0)
    report['skirt']['trimmed']=round(float(trimmed.sum()*a),0)
    if skirt.any():
        clear=skirt&(dist>2*m);q=np.percentile(slope[skirt],[50,95])
        report['skirt'].update(widthMean=round(float(width[skirt].mean()),1),widthMax=round(float(width[skirt].max()),1),
            slopeMedian=round(float(q[0]),3),slopeP95=round(float(q[1]),3),maxSlope=round(float(slope[skirt].max()),3),
            maxSlopeClear=round(float(slope[clear].max()),3) if clear.any() else 0.,overThird=round(float((slope[skirt]>1/3).mean()),4),
            worldSlopeP95=round(float(np.percentile(before[skirt],95)),3),worldMaxSlope=round(float(before[skirt].max()),3),worldOverThird=round(float((before[skirt]>1/3).mean()),4))
    return report,dict(land=land,water=water,skirt=skirt,applied=applied,after=after,spanned=spanned,trimmed=trimmed)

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

def rect(x,y,bounds):
    """Samples strictly inside [west, south, east, north]."""
    w,s,e,n=bounds;return (x>w)&(x<e)&(y>s)&(y<n)

def area(term,x,y,city,wall,ring,routes,sites,hosts):
    """One site-file term: every key it names must hold (AND). Keys: all, wall, outside (not inside the
    curtain), above / atMost (city height), curtain (half width of a band on the ring), rect, disc with
    radius (a named site or [x, y]), roads with half (corridors along index routes), hosts (boxes of
    surveyed placements: labels, prefix, kinds, pad)."""
    m=np.ones(x.shape,bool)
    if term.get('wall'):m&=wall
    if term.get('outside'):m&=~wall
    if 'above' in term:m&=city>term['above']
    if 'atMost' in term:m&=city<=term['atMost']
    if 'curtain' in term:m&=corridor(x,y,ring+ring[:1],term['curtain'])
    if 'rect' in term:m&=rect(x,y,term['rect'])
    if 'disc' in term:
        c=term['disc'];m&=disc(x,y,sites[c] if isinstance(c,str) else c,term['radius'])
    if 'roads' in term:
        ways=np.zeros(x.shape,bool)
        for k in term['roads']:
            if k in routes:ways|=corridor(x,y,routes[k],term['half'])
        m&=ways
    if 'hosts' in term:m&=cover(x,y,hosts(term['hosts']),term['hosts'].get('pad',0.))
    return m

def any_of(terms,*args):
    out=np.zeros(args[0].shape,bool)
    for t in terms:out|=area(t,*args)
    return out

def missing(spec,routes):
    """Route names the site file asks for that the survey index does not hold. Reported, never ignored."""
    named={k for t in spec.get('regions',[])+spec['required']['land']+spec['required']['water'] for k in t.get('roads',[])}
    return sorted(named-set(routes))

def main():
    cli=argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('heightmap');cli.add_argument('--origin',nargs=2,type=float,required=True);cli.add_argument('--anchor',nargs=2,type=float,required=True)
    cli.add_argument('--site',default='work/Gideon');cli.add_argument('--out',default=None,help='default SITE/Review');cli.add_argument('--water',type=float,default=0.)
    cli.add_argument('--spec',help='regions and required ground, default SITE/plans/terrain-delta.json')
    cli.add_argument('--watch',nargs=2,type=float,help='project pin of the moved site in metres from the anchor, if it differs from the survey')
    a=cli.parse_args();site=Path(a.site);out=Path(a.out) if a.out else site/'Review'
    spec=json.loads(Path(a.spec or site/'plans/terrain-delta.json').read_text())
    import sys;sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'));import macro
    from scipy.ndimage import map_coordinates
    plan=json.loads((site/'survey/plan.json').read_text());field=np.load(site/'survey/height.npy');x0,y1=macro.loc(plan,[0,0])
    world=np.load(a.heightmap,mmap_mode='r');W,H=plan['metres']
    x,y=grid(a.anchor,x0,y1,W);ok=(x>=x0)&(x<=x0+W)&(y<=y1)&(y>=y1-H)
    x,y=x[ok.any(1)][:,ok.any(0)],y[ok.any(1)][:,ok.any(0)]
    city=map_coordinates(field,[(y1-y)*2,(x-x0)*2],order=1,mode='nearest');real=register(world,a.origin,a.anchor,x,y,a.water)
    import gzip,sqlite3
    db=sqlite3.connect(':memory:');db.deserialize(gzip.decompress((site/'survey/index/city.sqlite.gz').read_bytes()))
    routes={}
    for r,ax,ay,bx,by in db.execute("select route,ax,ay,bx,by from segment where route like 'road/%' order by route,step"):
        routes.setdefault(r,[]).append((ax,ay));routes[r].append((bx,by))
    host={l:(u,v) for l,u,v in db.execute('select label,x,y from host')}
    sites={k:macro.where(db,v,host) for k,v in spec.get('sites',{}).items()}
    ring=macro.solved(plan,host)
    def hosts(q):
        """Boxes of placements whose host has one of the labels, label prefixes (case as SQL LIKE) or kinds."""
        terms=[('h.label=?',v) for v in q.get('labels',[])]+[('h.label like ?',v+'%') for v in q.get('prefix',[])]+[('h.kind=?',v) for v in q.get('kinds',[])]
        if not terms:return []
        return db.execute("select lo_x,lo_y,hi_x,hi_y from placement p join host h on h.id=p.host where "+' or '.join(t for t,_ in terms),[v for _,v in terms]).fetchall()
    wall=inside(x,y,ring);args=(x,y,city,wall,ring,routes,sites,hosts)
    report=dict(heightmap=str(a.heightmap),origin=a.origin,anchor=a.anchor,water=a.water,sampleMetres=round(STEP/UNITS,3),missingRoutes=missing(spec,routes),
        regions={t['name']:compare(city,real,m) for t in spec.get('regions',[]) if (m:=area(t,*args)).any()})
    if report['missingRoutes']:print('Routes named in the site file but not in the survey index:',report['missingRoutes'])
    if a.watch:
        moved=spec['moved'];c=sites[moved['site']]
        dx,dy=a.watch[0]-c[0],a.watch[1]-c[1];m=disc(x,y,c,moved['radius'])
        report['regions'][moved['name']]=compare(city[m],register(world,a.origin,a.anchor,x[m]+dx,y[m]+dy,a.water))
    P=lambda u,v:((u-x[0,0])/(STEP/UNITS),(y[0,0]-v)/(STEP/UNITS))
    lines=[[P(*p) for p in ring+ring[:1]]]+[[P(*p) for p in l] for l in routes.values()]
    labels=[(P(*(sites[at] if isinstance(at,str) else at)),text) for text,at in spec.get('labels',[])]
    d=city-real
    sheet([('City landform, m above water',shade(city)),('World heightmap, m above water',shade(real)),
           ('City minus world: red fill, blue cut, full colour at 10 m',colour(d))],out/'terrain-delta.jpg',2,lines,labels)
    wet=np.zeros(d.shape+(3,),np.uint8)+np.array([236,232,222],np.uint8)
    wet[(city<=0)&(real<=0)]=(120,160,180);wet[(city>0)&(real<=0)]=(190,60,40);wet[(city<=0)&(real>0)]=(40,80,160)
    sheet([('Water: grey-blue both wet, red city dry on world water, blue city water on world land',wet)],out/'terrain-water.jpg',3,lines,labels)
    # what the built work needs: ground under it, water under the floating and stilted work, and the ways out
    built=any_of(spec['required']['land'],*args);afloat=any_of(spec['required']['water'],*args)
    land=built&(city>0);water=(afloat|built)&(city<=0)
    need,f=patch(city,real,land,water)
    report['required']=need
    mark=shade(real).astype(float);mark[f['land']]=mark[f['land']]*.4+np.array([200,120,60.])*.6;mark[f['water']]=mark[f['water']]*.4+np.array([60,140,220.])*.6;mark[f['skirt']]=mark[f['skirt']]*.5+np.array([250,210,60.])*.5
    sheet([('Required: brown ground, blue water, yellow blend skirt, over the world',mark.astype(np.uint8)),('World after the patch and blend',shade(f['after'])),
           ('Change applied: red fill, blue cut, full colour at 10 m',colour(f['applied']))],out/'terrain-required.jpg',2,lines,labels)
    for k in ('land','water','skirt'):print('Required',k+':',', '.join(f'{u} {v:g}' for u,v in need[k].items()))
    (out/'terrain-delta.json').write_text(json.dumps(report,indent=1))
    for k,v in report['regions'].items():print(f"{k}: {v['area']:.0f} m2, change {v['share']:.0%}, |dz| mean {v['mean']} median {v['median']} p95 {v['p95']} max {v['max']} m, fill {v['fill']:.0f} cut {v['cut']:.0f} m3")

if __name__=='__main__':main()
