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
    info['nearby_destinations']=rows(db,'select name,mode,walkable,x,y,z,error,metres from destination order by (x-?)*(x-?)+(y-?)*(y-?)+(z-?)*(z-?) limit 10',info['x'],info['x'],info['y'],info['y'],info['z'],info['z'])
    return info
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label',nargs='?')
    cli.add_argument('--index',type=Path,default=INDEX)
    cli.add_argument('--sql')
    cli.add_argument('--list',action='store_true')
    cli.add_argument('--schema',action='store_true')
    cli.add_argument('--near',type=float,nargs=3,metavar=('E','N','RADIUS'))
    a=cli.parse_args()
    db=connect(a.index)
    if a.sql:result=rows(db,a.sql)
    elif a.schema:result=[r[0] for r in db.execute('select sql from sqlite_master where sql is not null')]
    elif a.near:
        x,y,r=a.near
        result=rows(db,'select id,section,piece,x,y,z from placement where hi_x>=? and hi_y>=? and lo_x<=? and lo_y<=? order by z',x-r,y-r,x+r,y+r)
    elif a.list:result=rows(db,'select id,label,x,y,z from host order by id')
    elif a.label:result=report(db,a.label)
    else:result=json.loads((a.index/'summary.json').read_text())
    print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
