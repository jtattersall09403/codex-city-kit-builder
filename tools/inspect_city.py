"""Read the portable survey without installing modelling tools or rebuilding Skyrim data."""
import argparse,gzip,hashlib,json,sqlite3
from pathlib import Path
INDEX=Path(__file__).resolve().parents[1]/'cities/gideon/index'
def connect(index):
    info=json.loads((index/'summary.json').read_text())
    raw=(index/'city.sqlite.gz').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=info['sha256']:raise ValueError('index checksum mismatch')
    db=sqlite3.connect(':memory:')
    db.deserialize(gzip.decompress(raw))
    db.row_factory=sqlite3.Row
    db.execute('pragma query_only=on')
    if db.execute("select v from meta where k='build'").fetchone()[0]!=info['revision']:raise ValueError('mixed index revisions')
    return db
def rows(db,sql,*args):
    return [dict(r) for r in db.execute(sql,args)]
def daylight(db,key=None,host=None):
    """Reassemble the generated survey, or select one room by shell or entry slot."""
    meta=db.execute("select v from meta where k='daylight'").fetchone()
    if not meta:
        if key:raise SystemExit('No daylight survey in this index.')
        return None
    sql=('select d.shell,d.details_json from daylight_room d '
         'join interior_trial t on t.slot=d.slot and t.shell=d.shell '
         'join interior_brief b on b.id=t.brief')
    params=()
    if key:
        sql+=' where d.shell=? or d.slot=?'
        params=(key,key)
    elif host:
        sql+=' where b.host=?'
        params=(host,)
    rooms={shell:json.loads(raw) for shell,raw in db.execute(sql,params)}
    for shell,room in rooms.items():
        room['openings']=[json.loads(r[0]) for r in db.execute(
            'select details_json from daylight_opening where shell=? order by seq',(shell,))]
    if key:
        if len(rooms)!=1:raise SystemExit('Unknown or ambiguous daylight shell or entry slot.')
        return next(iter(rooms.values()))
    if host:return rooms
    data=json.loads(meta[0])
    if 'pieces' in data:
        data['pieces']={k:json.loads(v) for k,v in db.execute('select piece,details_json from daylight_piece')}
    data['rooms']=rooms
    return data

def motifs(db,host=None):
    if not db.execute("select 1 from sqlite_master where type='table' and name='motif'").fetchone():
        return None
    marks={m['id']:m for m in rows(db,'select * from motif order by id')}
    for data in marks.values():
        data.update(evidence=json.loads(data.pop('sources_json')),placements=[],rooms=[],attachments=[])
    for r in rows(db,'select a.motif,p.host,p.id,p.piece,p.x,p.y,p.z,p.yaw from motif_placement a join placement p on p.id=a.placement'):
        if host is None or r['host']==host:marks[r.pop('motif')]['placements'].append(r)
    for r in rows(db,'select a.motif,a.shell,b.host,t.slot from motif_room a left join interior_trial t on t.shell=a.shell left join interior_brief b on b.id=t.brief'):
        if host is None or r['host']==host:marks[r.pop('motif')]['rooms'].append(r)
    for r in rows(db,'select a.*,p.host from motif_attachment a join placement p on p.id=a.placement'):
        if host is None or r['host']==host:
            r.update(json.loads(r.pop('details_json')))
            marks[r.pop('motif')]['attachments'].append(r)
    return {k:v for k,v in marks.items() if any(v[i] for i in ('placements','rooms','attachments'))}

def banners(db,host=None):
    """Return each physical panel once. Proposals and bare mounts stay separate."""
    from collections import Counter
    if not db.execute("select 1 from sqlite_master where type='table' and name='banner'").fetchone():
        return None
    sql="""select a.*,coalesce(p.host,b.host) as host from banner a
           left join placement p on p.id=a.placement
           left join interior_trial t on t.slot=a.slot and t.shell=a.shell
           left join interior_brief b on b.id=t.brief"""
    data=rows(db,sql+' order by a.id')
    if len({r['id'] for r in data})!=len(data):raise ValueError('Ambiguous banner attribution')
    if host is not None:data=[r for r in data if r['host']==host]
    for r in data:
        r['details']=json.loads(r.pop('details_json'))
    installed=[r for r in data if r['state']=='installed' and r['kind'] not in ('striped awning','draper swatch')]
    mounts=[r for r in data if r['state']!='installed']
    return dict(units='metres, yaw in radians. Rail centre in survey space outside and cell space inside.',
                installed=len(installed),byKind=dict(Counter(r['kind'] for r in installed)),
                byAttachment=dict(Counter(r['attachment'] for r in installed)),
                byLocation=dict(Counter(r['shell'] or r['section'] for r in installed)),
                otherCloth=len(data)-len(installed)-len(mounts),
                unoccupied=dict(Counter(r['state'] for r in mounts)),entries=data)

def report(db,label):
    h=rows(db,'select * from host where id=? or label=? collate nocase',label,label)
    if not h:raise SystemExit('Unknown host. List labels with --list or use a key from hosts.tsv.')
    info=h[0];key=info['id']
    info['description']=json.loads(info.pop('description_json'))
    for field,query in {
        'neighbours':'select * from neighbourhood where host=?',
        'access':'select * from access where host=?',
        'services':'select * from service where host=?',
        'signs':'select * from sign where host=?',
        'fixtures':'select * from fixture where host=?',
        'possible_uses':'select * from candidate where host=?',
        'interior_connections':'select * from interior where host=?',
        'parts':'select piece,count(*) as copies,sum(triangles) as near_tris from placement join piece on piece.name=placement.piece where host=? group by piece order by near_tris desc',
        'reviews':'select distinct s.id,s.kind,s.approved from subject s join membership m on s.id=m.subject join placement p on p.id=m.placement where p.host=?',
    }.items():info[field]=rows(db,query,key)
    if db.execute('pragma user_version').fetchone()[0]>=2:
        info['reservations']=rows(db,'select r.* from reservation r join placement p on p.id=r.placement where p.host=?',key)
        info['enclosed']=rows(db,'select * from enclosed_programme where host=?',key)
        info['briefs']=rows(db,'select * from interior_brief where host=?',key)
    if db.execute("select 1 from sqlite_master where type='table' and name='sign_fit'").fetchone():
        info['sign_supports']=rows(db,"select f.* from sign_fit f join sign s on s.placement=f.mark where s.host=? order by f.board,f.detail",key)
    cloth=banners(db,key)
    if cloth is not None:info['banners']=cloth
    history=motifs(db,key)
    if history is not None:info['motifs']=history
    linked=daylight(db,host=key)
    if linked is not None:info['daylight']=linked
    info['nearby_destinations']=rows(db,'select name,mode,walkable,x,y,z,error,metres from destination order by (x-?)*(x-?)+(y-?)*(y-?)+(z-?)*(z-?) limit 10',info['x'],info['x'],info['y'],info['y'],info['z'],info['z'])
    return info
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label',nargs='?')
    cli.add_argument('--index',type=Path,default=INDEX)
    cli.add_argument('--sql')
    cli.add_argument('--banners',action='store_true',help='list cloth by position, mounting type and placement state')
    cli.add_argument('--motifs',action='store_true',help='show patronage, citations and placements')
    cli.add_argument('--daylight',nargs='?',const='',metavar='SHELL_OR_SLOT',
                     help='show all daylight evidence or one room in local metres')
    cli.add_argument('--list',action='store_true')
    cli.add_argument('--schema',action='store_true')
    cli.add_argument('--near',type=float,nargs=3,metavar=('E','N','RADIUS'))
    a=cli.parse_args()
    db=connect(a.index)
    if a.sql:result=rows(db,a.sql)
    elif a.banners:result=banners(db) if not a.label else report(db,a.label).get('banners')
    elif a.motifs:result=motifs(db) if not a.label else report(db,a.label).get('motifs')
    elif a.daylight is not None:
        result=daylight(db,key=a.daylight)
        if result is None:result=dict(available=False,rooms={})
    elif a.schema:result=[r[0] for r in db.execute('select sql from sqlite_master where sql is not null')]
    elif a.near:
        x,y,r=a.near
        result=rows(db,'select id,section,piece,x,y,z from placement where hi_x>=? and hi_y>=? and lo_x<=? and lo_y<=? order by z',x-r,y-r,x+r,y+r)
    elif a.list:result=rows(db,'select id,label,x,y,z from host order by id')
    elif a.label:result=report(db,a.label)
    else:result=json.loads((a.index/'summary.json').read_text())
    print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
