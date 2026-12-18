"""Check blade-sign bearings against the packed city, independently of player clearance."""
import argparse, json, math
from pathlib import Path
import numpy as np
from heraldry import boards


def rotation(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])


def depth(triangles,x,z,owners=None):
    """First surface in the bracket footprint, from the street along +Y."""
    p=triangles[:,0]
    u=triangles[:,1]-p
    v=triangles[:,2]-p
    d=u[:,0]*v[:,2]-v[:,0]*u[:,2]
    dx,dz=x-p[:,0],z-p[:,2]
    with np.errstate(divide='ignore',invalid='ignore'):
        a=(dx*v[:,2]-dz*v[:,0])/d
        b=(dz*u[:,0]-dx*u[:,2])/d
        y=p[:,1]+a*u[:,1]+b*v[:,1]
        hit=(abs(d)>1e-12)&(a>=-1e-8)&(b>=-1e-8)&(a+b<1+1e-8)&(y>=-1.20)&(y<=.32)
    if owners is None:return float(y[hit].min()) if hit.any() else None
    if not hit.any():return None,None
    j=int(np.argmin(np.where(hit,y,np.inf)))
    return float(y[j]),int(owners[j])


def measure(atlas,level=0,*,owners=None):
    """Supply an owner table to enforce substrate ownership.
    An empty table requires the sign host throughout. Give an alternate
    section by sign host when a rented board sits on a shared wall.
    """
    city=json.loads((atlas/'city.json').read_bytes())
    buf=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    def vertices(k):
        for _,offset,n in city['pieces'][k][str(level)]:
            yield buf[offset//32:offset//32+n,:3]
    bounds={}
    for k in city['pieces']:
        groups=list(vertices(k))
        if not groups:continue
        lo=np.min([p.min(0)for p in groups],axis=0)
        hi=np.max([p.max(0)for p in groups],axis=0)
        bounds[k]=((lo+hi)/2,(hi-lo)/2)
    fittings=[]
    for ordinal,row in enumerate(city['layout']):
        name,X,Y,Z,a,host,*scale=row
        if name not in boards.values():continue
        if scale!=[1,1,1]:raise ValueError('Resized sign mounting')
        own=[i for i,(k,*pose) in enumerate(city['layout']) if k.startswith('Mark') and pose==row[1:]]
        if len(own)!=1:raise ValueError('Expected a unique paired emblem')
        samples=[];carriers=[]
        lo=np.array([-.16,-1.20,-1.16]);hi=np.array([.16,.32,.064])
        for i,(k,x,y,z,b,h,*size) in enumerate(city['layout']):
            if i in (ordinal,own[0]) or k not in bounds:continue
            # Cull whole instances, never by distance to the origin of a long wall.
            q=rotation(b).T@rotation(a)
            t=np.array([x-X,y-Y,z-Z])@rotation(a)
            c,r=bounds[k]
            center=(c*size)@q+t
            radius=(r*np.abs(size))@np.abs(q)
            if np.any(center-radius>hi) or np.any(center+radius<lo):continue
            for p in vertices(k):
                v=((p*size)@q+t).reshape(-1,3,3)
                keep=(v.min(1)<=hi).all(1)&(v.max(1)>=lo).all(1)
                if keep.any():samples.append(v[keep]);carriers.extend([i]*int(keep.sum()))
        tri=np.concatenate(samples) if samples else np.empty((0,3,3))
        bolts=[(x,z) for role,x,y,z,b in city['pieces'][name]['sockets'] if role=='through-bolt']
        stations=bolts+[(x,z) for z in (-.037,0,.037) for x in (-.123,-.059,0,.059,.123)]
        readings=[depth(tri,x,z,carriers)for x,z in stations]
        offsets=[r[0] for r in readings]
        supports=[dict(ordinal=i,piece=city['layout'][i][0],host=city['layout'][i][5])
                  for i in sorted({i for _,i in readings if i is not None})]
        owned=owners is None or all(p['host']==owners.get(host,host) for p in supports)
        gaps=[None if v is None else round(v*1000,3) for v in offsets]
        # Check the air around the arm and the board separately. The substrate
        # can be behind the blade but must not project through its street face.
        obstruction=[]
        for x in (-.07,0,.07):
            for z in np.arange(-.10,-.91,-.04):
                y=depth(tri,x,z)
                if y is not None and y<-.193:
                    obstruction.append([x,round(float(z),3),round(y,4)])
        fittings.append(dict(host=host,ordinal=ordinal,emblemOrdinal=own[0],piece=name,bolts=len(bolts),
            supports=supports,faceOffsetsMM=gaps,possibleObstructions=obstruction,
            ok=owned and len(bolts)==4 and all(x is not None and abs(x)<=.006 for x in offsets) and not obstruction))
    paired=[r['emblemOrdinal'] for r in fittings]
    expected=[i for i,r in enumerate(city['layout']) if r[0].startswith('Mark')]
    if sorted(paired)!=expected:raise ValueError('Orphan or shared sign emblem')
    return fittings

def index(db,positions,atlas=Path('atlas'),*,owners=None):
    """Re-measure both packed LODs and retain signed offsets in mounting order."""
    db.execute("""create table sign_fit(
        board references placement(id),mark references sign(placement),
        detail text check(detail in ('near','far')),bolts integer,
        worst_mm real,valid integer,offsets_mm_json text,obstructions_json text,
        primary key(board,detail),unique(mark,detail))""")
    for level,label in enumerate(('near','far')):
        for row in measure(atlas,level,owners=owners):
            readings=row['faceOffsetsMM']
            worst=max(map(abs,readings)) if None not in readings else None
            db.execute('insert into sign_fit values (?,?,?,?,?,?,?,?)',(
                positions[row['ordinal']],positions[row['emblemOrdinal']],label,
                row['bolts'],worst,int(row['ok']),json.dumps(readings),
                json.dumps(row['possibleObstructions'])))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('atlas',type=Path,nargs='?',default=Path('atlas'))
    p.add_argument('--output',type=Path,default=Path('Review/signfit.json'))
    p.add_argument('--owners',type=Path,help='JSON object of host to permitted support section. Empty object requires own host throughout.')
    args=p.parse_args()
    owners=json.loads(args.owners.read_text()) if args.owners else None
    result={k:measure(args.atlas,i,owners=owners) for i,k in enumerate(['near','far'])}
    args.output.write_text(json.dumps(result,indent=1)+'\n')
    for mode,rows in result.items():
        print(mode,len(rows),'fittings',[(r['host'],r['ordinal'])for r in rows if not r['ok']])
    if not all(row['ok'] for rows in result.values() for row in rows):raise SystemExit(1)
