"""Placed stock inventory, run from a built site with the kit on PYTHONPATH.

python src/stock_inventory.py Review/stock.db
python src/stock_inventory.py Review/stock.db --trace --limit 20
python src/stock_inventory.py Review/stock.db --pack --piece Leaf --piece WallLamp
python src/stock_inventory.py Review/stock.db --profile game --trace --lod 0

The baseline counts actual placements, including planning proxies. Each job is
one registry, key, profile and LOD. --trace accounts for construction operations
before relief, edits and burial. --pack also replays the packing path and compares
material names and full vertex bytes with each installed mesh. A match binds the
carrier only. It does not prove exposure, individual face survival, game export,
material quality, collision, lighting, performance or acceptance.
"""
import argparse
import csv
import importlib.metadata
from collections import Counter
from contextlib import chdir, redirect_stdout
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import sqlite3
import sys
from tempfile import TemporaryDirectory
import time
from unittest.mock import patch

import numpy as np
from stock_trace import TracedFabric, ROOM_ALIASES, encoded

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (id TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS material_details (
    scope TEXT,piece TEXT,lod INTEGER,scale TEXT,material TEXT,variant TEXT,
    detail TEXT,grain TEXT,PRIMARY KEY(scope,piece,lod,scale,material));
CREATE TABLE IF NOT EXISTS placements (
    scope TEXT, ordinal INTEGER, zone TEXT, piece TEXT, section TEXT, pose TEXT,
    scale TEXT, PRIMARY KEY(scope,ordinal));
CREATE TABLE IF NOT EXISTS carriers (
    scope TEXT, zone TEXT, piece TEXT, lod INTEGER, copies INTEGER,
    triangles INTEGER, materials TEXT, mesh TEXT, PRIMARY KEY(scope,piece,lod));
CREATE TABLE IF NOT EXISTS jobs (
    job INTEGER PRIMARY KEY, profile TEXT, zone TEXT, piece TEXT, lod INTEGER,
    recipe TEXT, polygons INTEGER, raw TEXT, packed TEXT, generatedTriangles INTEGER,
    seconds REAL, error TEXT, UNIQUE(profile,zone,piece,lod));
CREATE TABLE IF NOT EXISTS families (
    id TEXT PRIMARY KEY, kind TEXT, operator TEXT, joint TEXT, exposure TEXT,
    profileMM TEXT, materials TEXT, lod INTEGER);
CREATE TABLE IF NOT EXISTS raw_sources (
    job INTEGER, material TEXT, operator TEXT, generator TEXT, caller TEXT,
    triangles INTEGER, PRIMARY KEY(job,material));
CREATE TABLE IF NOT EXISTS operations (
    job INTEGER, family TEXT, occurrences INTEGER, polygons TEXT, cutsMM TEXT,
    generators TEXT, callers TEXT, PRIMARY KEY(job,family));
CREATE INDEX IF NOT EXISTS placements_piece ON placements(scope,piece);
CREATE INDEX IF NOT EXISTS by_family ON operations(family);
CREATE VIEW IF NOT EXISTS coverage AS
SELECT c.*, p.value AS profile, j.job, j.polygons, j.raw, j.generatedTriangles,
       j.seconds, j.error,
       CASE WHEN j.error IS NOT NULL THEN 'error'
            WHEN j.job IS NULL THEN 'pending'
            WHEN j.packed IS NULL THEN 'traced'
            WHEN c.mesh IS NULL THEN 'unchecked'
            WHEN c.mesh!=j.packed THEN 'different'
            WHEN c.triangles=0 THEN 'empty'
            ELSE 'matched' END AS state
FROM carriers c CROSS JOIN meta p
LEFT JOIN jobs j ON j.zone=c.zone AND j.piece=c.piece AND j.lod=c.lod
                AND j.profile=p.value AND j.recipe=(SELECT value FROM meta WHERE id='recipe')
WHERE p.id IN ('source','game');
CREATE VIEW IF NOT EXISTS placed_stock AS
SELECT c.profile,c.zone,c.scope,c.piece,c.lod,c.state,c.copies,
       f.id,f.kind,f.operator,f.joint,f.exposure,f.profileMM,f.materials,
       o.occurrences,o.occurrences*c.copies AS placed,o.polygons,o.cutsMM,
       o.generators,o.callers
FROM coverage c JOIN operations o USING(job) JOIN families f ON o.family=f.id;
CREATE VIEW IF NOT EXISTS ranked_stock AS
SELECT profile,lod,id,operator,joint,exposure,profileMM,materials,
       COUNT(DISTINCT piece) AS keys, SUM(placed) AS placed,
       SUM(CASE WHEN state='matched' THEN placed ELSE 0 END) AS bound
FROM placed_stock WHERE kind!='facet' GROUP BY profile,lod,id;
-- Only join matching scaled material geometry on carriers that also replay
-- byte-for-byte. Several constructors can share one material group.
CREATE VIEW IF NOT EXISTS material_candidates AS
SELECT m.*,s.id AS family,s.kind,s.operator,s.profile,s.occurrences
FROM material_details m JOIN placed_stock s USING(scope,piece,lod)
JOIN json_each(s.materials) names ON names.value=m.material
WHERE s.state='matched';
CREATE VIEW IF NOT EXISTS stock_placements AS
SELECT p.scope,p.ordinal,p.piece,p.section,p.pose,p.scale,
       s.profile,s.lod,s.id,s.kind,s.operator,s.occurrences,s.state
FROM placements p JOIN placed_stock s ON p.scope=s.scope AND p.piece=s.piece;
"""


def database(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version not in (0,1) or (not version and db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table'").fetchone()):
        raise ValueError('Expected a stock inventory or a fresh database')
    db.executescript(SCHEMA)
    db.execute('PRAGMA user_version=1')
    return db


def sha(data):
    return hashlib.sha256(data).hexdigest()


def recipe(root):
    # A changed source kit merits another trace even if the meshes are
    # coincident. The atlas itself is checked separately on every resumption.
    import fabric,stock_trace,stock_surfaces,finish
    src = Path(fabric.__file__).resolve().parent
    files = [*sorted(src.glob('*.py')),*sorted(src.glob('*.cpp')),Path(__file__).resolve(),
             *sorted((root/'plans').glob('*.json')),root/'survey/plan.json',
             root/'materials/index.json']
    # In a checkout Fabric sees only kits/core. Include the constructors,
    # material choices, placement registries and game paths that are siblings
    # in a prepared src. Keep generated outputs and other sites out of the key.
    if src.name=='core' and src.parent.name=='kits':
        checkout=src.parent.parent
        for folder in ('kits/blackwood','kits/materials','cities/gideon',
                       'targets/skyrim-se','targets/skyrim-argonia'):
            for pattern in ('*.py','*.cpp'):
                files.extend(sorted((checkout/folder).glob(pattern)))
    # Packaged review modules can live outside the Fabric source tree.
    # Do not reuse a report across changes to the attribution definitions.
    for module in (stock_trace,stock_surfaces):
        path=Path(module.__file__).resolve()
        if path not in files:
            files.append(path)
    controls = ('SURFACE_DETAIL','MASTER','KEEP_BURIED','TEST_SHIFT','MAP_PIN','PROJECT_SITE')
    inputs = [(p.name,sha(p.read_bytes())) for p in files
              if p.name!='work.json' and p.is_file()]
    versions = [importlib.metadata.version(name) for name in ('numpy','scipy','shapely')]
    if 'leafcards' in finish.profiles:
        import leafcards,leafsheet
        for module in (leafcards,leafsheet):
            path=Path(module.__file__).resolve()
            if path not in files:
                inputs.append((path.name,sha(path.read_bytes())))
        inputs.append(('option:leafcards',True))
    return sha(encoded([inputs,sys.version,versions,
                        {k:os.getenv(k) for k in controls}]).encode())


def targets(atlas):
    yield 'Exterior',atlas
    index = atlas/'rooms/index.json'
    if index.is_file():
        import re
        seen = {'Exterior'}
        for j in json.loads(index.read_bytes()).values():
            shell = j['shell']
            if shell in seen or not re.fullmatch(r'[a-zA-Z0-9_-]+',shell):
                raise ValueError(('invalid room',shell))
            seen.add(shell)
            yield shell,atlas/'rooms'/shell/'atlas'


def scan(db,atlas,stamp,profile):
    """Reset the placement snapshot atomically. Never copy installed counts
    from the unseated draft layout or the unplaced library."""
    if profile not in ('source','game'):
        raise ValueError(profile)
    paths = {}
    with db:
        db.execute("DELETE FROM material_details")
        db.execute("DELETE FROM meta WHERE id='materialCSV'")
        db.execute("DELETE FROM placements")
        db.execute("DELETE FROM carriers")
        db.executemany("INSERT OR REPLACE INTO meta VALUES(?,?)",
                       [('recipe',stamp),(profile,profile)])
        for scope,path in targets(atlas):
            city = json.loads((path/'city.json').read_bytes())
            zone = 'exterior' if scope=='Exterior' else 'room'
            counts = Counter()
            for i,(key,x,y,z,a,section,sx,sy,sz) in enumerate(city['layout']):
                if not all(math.isfinite(s) and s>0 for s in (sx,sy,sz)):
                    raise ValueError(('invalid scale',scope,i))
                db.execute("INSERT INTO placements VALUES(?,?,?,?,?,?,?)",
                           (scope,i,zone,key,section,encoded([x,y,z,a]),
                            encoded(list(map(float,(sx,sy,sz))))))
                counts[key] += 1
            for lod in (0,1):
                stream = path/f'city{lod}.bin'
                size = stream.stat().st_size
                for key,copies in counts.items():
                    parts = city['pieces'][key][str(lod)]
                    names = []
                    for m,start,n in parts:
                        if (start<0 or start%32 or n<=0 or n%3 or n*32+start>size
                                or m in names):
                            raise ValueError(('invalid group',scope,key,m))
                        names.append(m)
                    paths.setdefault((zone,key,lod),[]).append((scope,stream,parts))
                    db.execute("INSERT INTO carriers VALUES(?,?,?,?,?,?,?,NULL)",
                               (scope,zone,key,lod,copies,sum(n//3 for _,_,n in parts),
                                encoded(names)))
    return paths


def hash_mesh(parts):
    # Material offsets, group order, sibling pieces and atlas placement order
    # do not change the local carrier. Keep every vertex attribute and winding.
    return sha(encoded(sorted(parts)).encode())


def installed(path,parts):
    rows = []
    with path.open('rb') as src:
        for m,start,n in parts:
            src.seek(start)
            h = hashlib.sha256()
            remaining = 32*n
            while remaining:
                block = src.read(min(remaining,1024*1024))
                if not block:
                    raise ValueError(('short mesh',path,m))
                h.update(block)
                remaining -= len(block)
            rows.append((m,n,h.hexdigest()))
    return hash_mesh(rows)


def refresh(db,paths,keys):
    with db:
        for zone,key,lod in keys:
            for scope,path,parts in paths[zone,key,lod]:
                h = installed(path,parts)
                db.execute("UPDATE carriers SET mesh=? WHERE scope=? AND piece=? AND lod=?",
                           (h,scope,key,lod))


def link_materials(db,paths,bindings):
    """Resolve scaled geometry aliases from a specific material register.
    The result is a shortlist for face inspection. Texture receipts and
    review decisions remain with that register and are never imported."""
    from material_review import groups
    by_variant = {}
    with bindings.open(newline='') as stream:
        for row in csv.DictReader(stream):
            if int(row['copies'])<=0:
                continue
            scale = encoded([float(row[s]) for s in ('sx','sy','sz')])
            key = row['scope'],row['piece'],('near','far').index(row['level']),scale
            by_variant.setdefault(key,[]).append(row)
    matched = list(db.execute("""
        SELECT DISTINCT c.zone,c.scope,c.piece,c.lod,p.scale
        FROM coverage c JOIN placements p USING(scope,piece)
        WHERE state='matched'"""))
    with db:
        db.execute("DELETE FROM material_details")
        db.execute("INSERT OR REPLACE INTO meta VALUES('materialCSV',?)",
                   (sha(bindings.read_bytes()),))
        for zone,scope,key,lod,scale in matched:
            idx = scope,key,lod,scale
            if idx not in by_variant:
                continue
            target = paths[zone,key,lod]
            path,parts = next((p,r) for s,p,r in target if s==scope)
            with path.open('rb') as stream:
                variant,meshes = groups(stream,parts,tuple(json.loads(scale)))
            for r in by_variant[idx]:
                m = r['material']
                if r['variant']==variant and m in meshes and int(r['triangles'])==meshes[m][2]:
                    db.execute("INSERT INTO material_details VALUES(?,?,?,?,?,?,?,?)",
                               (*idx,m,variant,r['id'],r['grain']))


def registry(root,temp,zone):
    """Build setup writes district reports. Isolate them even for read-only
    audits. No texture generation, atlas packing, ground dressing or export."""
    if zone=='room':
        import roomset
        lib = {}
        roomset.rooms(lib=lib)
        return lib
    import build,district,ground
    if build.scene:
        raise RuntimeError('Use a fresh process for district registration')
    with TemporaryDirectory(dir=temp) as tmp, chdir(tmp), redirect_stdout(sys.stderr):
        Path('survey').mkdir()
        Path('materials').mkdir()
        shutil.copyfile(root/'materials/index.json','materials/index.json')
        shutil.copytree(root/'plans','plans')
        with patch.object(ground,'surface',lambda *args:None):
            district.build(build.lib,build.put)
    return build.lib


def emit(fn,zone,key,lod,profile,meta,finishes,pack):
    import build,finish_choice,grey_oak
    if zone=='room':
        aliases = ROOM_ALIASES
    else:
        # Match the final lookup without relabelling oak before relief.
        aliases = {}
        if key in finishes.get(finish_choice.SIDES,()) or key in finishes.get(finish_choice.ENDS,()):
            aliases['oak'] = grey_oak.KEY
            if key in finishes.get(finish_choice.ENDS,()):
                aliases['endgrain'] = grey_oak.CUT
    f = TracedFabric(key,lod,environment=zone,aliases=aliases)
    f.profile = profile
    fn(f)
    report = f.finish()
    if not pack:
        return report,None,None
    if zone=='room':
        for old,new in ROOM_ALIASES.items():
            if old in f.faces:
                f.faces[new].extend(f.faces.pop(old))
    else:
        build.fit_defences(key,f)
    mesh = f.pack(meta,seal=zone=='room' and key.startswith('Home'))
    if zone=='exterior':
        mesh = finish_choice.apply(key,mesh,finishes)
    rows = []
    for m,v in mesh.items():
        if v.shape[1]!=8 or len(v)%3 or not np.isfinite(v).all():
            raise ValueError(('invalid emitted group',key,m))
        rows.append((m,len(v),sha(np.ascontiguousarray(v,dtype='<f4'))))
    return report,hash_mesh(rows),sum(n//3 for _,n,_ in rows)


def record(db,job,stamp,result,elapsed,error=None):
    report,packed,tri = result if result else ({'rows':[]},None,None)
    with db:
        db.execute("""INSERT INTO jobs(profile,zone,piece,lod,recipe,polygons,raw,
                      packed,generatedTriangles,seconds,error) VALUES(?,?,?,?,?,?,?,?,?,?,?)
                      ON CONFLICT(profile,zone,piece,lod) DO UPDATE SET
                      recipe=excluded.recipe,polygons=excluded.polygons,raw=excluded.raw,
                      packed=excluded.packed,generatedTriangles=excluded.generatedTriangles,
                      seconds=excluded.seconds,error=excluded.error""",
                   (*job,stamp,report.get('polygons'),encoded(report.get('rawTriangles',{})),
                    packed,tri,elapsed,error))
        n = db.execute("SELECT job FROM jobs WHERE profile=? AND zone=? AND piece=? AND lod=?",
                       job).fetchone()[0]
        db.execute("DELETE FROM operations WHERE job=?",(n,))
        db.execute("DELETE FROM raw_sources WHERE job=?",(n,))
        for material,src in report.get('rawSources',{}).items():
            if src['triangles']!=report['rawTriangles'].get(material):
                raise ValueError('Raw triangle count mismatch for '+material)
            db.execute("INSERT INTO raw_sources VALUES(?,?,?,?,?,?)",
                       (n,material,src['operator'],src['generator'],src['caller'],src['triangles']))
        for row in report['rows']:
            fields = (row['id'],row['kind'],row['operator'],row['join'],row['exposure'],
                      encoded(row['profile']),encoded(row['materials']),row['lod'])
            db.execute("INSERT OR IGNORE INTO families VALUES(?,?,?,?,?,?,?,?)",fields)
            db.execute("INSERT INTO operations VALUES(?,?,?,?,?,?,?)",
                       (n,row['id'],row['occurrences'],encoded(row['polygons']),
                        encoded(row['cuts']),encoded(row['generators']),encoded(row['callers'])))


def queue(db,profile,keys,levels,pack):
    # Weight jobs by reuse. Near first on ties. Shells have separate registries.
    rows = db.execute("""SELECT zone,piece,lod,state,SUM(copies) AS uses FROM coverage
                         WHERE profile=? GROUP BY zone,piece,lod
                         ORDER BY uses DESC,lod,zone,piece""",(profile,))
    for zone,key,lod,state,_ in rows:
        if (not keys or key in keys) and (not levels or lod in levels):
            if state in ('pending','error') or (pack and state=='traced'):
                yield zone,key,lod


def summary(db):
    return [dict(row) for row in db.execute("""
        SELECT profile,zone,lod,state,COUNT(DISTINCT piece) AS keys,
               SUM(copies) AS placements,SUM(copies*triangles) AS installedTriangles
        FROM coverage GROUP BY profile,zone,lod,state ORDER BY profile,zone,lod,state""")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('db',type=Path)
    parser.add_argument('--atlas',type=Path,default=Path('atlas'))
    parser.add_argument('--profile',choices=('source','game'),default='source')
    parser.add_argument('--leafcards',action='store_true',
                        help='Trace optional masked game foliage without baking textures')
    parser.add_argument('--trace',action='store_true')
    parser.add_argument('--pack',action='store_true')
    parser.add_argument('--bindings',type=Path,help='Optional material-review/bindings.csv')
    parser.add_argument('--piece',action='append')
    parser.add_argument('--lod',type=int,choices=(0,1),action='append')
    parser.add_argument('--limit',type=int)
    args = parser.parse_args()
    if args.limit is not None and args.limit<=0:
        parser.error('--limit must be positive')
    if args.leafcards and args.profile!='game':
        parser.error('--leafcards requires --profile game')
    return with_foliage(args)


def with_foliage(args):
    # Scope activation to this inventory. Also isolate a clean trace if
    # a caller has previously enabled leaf cards in the same interpreter.
    import finish,relief,soiling
    tables=finish.profiles,relief.lookup,soiling.MATERIALS
    if not args.leafcards and all('leafcards' not in t for t in tables):
        return run(args)
    with patch.dict(tables[0]),patch.dict(tables[1]),patch.dict(tables[2]):
        if args.leafcards:
            import leafsheet
            leafsheet.enable()
        else:
            for t in tables:
                t.pop('leafcards',None)
        return run(args)


def run(args):
    root = Path.cwd()
    stamp = recipe(root)
    db = database(args.db)
    paths = scan(db,args.atlas.resolve(),stamp,args.profile)
    missing = set(args.piece or [])-{key for _,key,_ in paths}
    if missing:
        parser.error('Unknown placed keys '+str(sorted(missing)))
    # Check already-bound carriers against today's byte ranges, including
    # unrelated keys when a partial audit is resumed. Leave others unchecked.
    bound = list(db.execute("SELECT DISTINCT zone,piece,lod FROM coverage WHERE state='unchecked'"))
    refresh(db,paths,bound)
    todo = list(queue(db,args.profile,args.piece,args.lod,args.pack))[:args.limit]
    failed = False
    if (args.trace or args.pack) and todo:
        libs = {}
        meta = json.loads((root/'materials/index.json').read_bytes())
        if args.leafcards:
            meta.setdefault('leafcards',[1.])
        finish_path = root/'plans/finishes.json'
        finishes = json.loads(finish_path.read_bytes()) if finish_path.is_file() else {}
        for zone,key,lod in todo:
            if zone not in libs:
                libs[zone] = registry(root,args.db.resolve().parent,zone)
            start = time.monotonic()
            job = (args.profile,zone,key,lod)
            try:
                result = emit(libs[zone][key],zone,key,lod,args.profile,meta,finishes,args.pack)
            except Exception as exc:
                error = type(exc).__name__+' '+str(exc)
                record(db,job,stamp,None,time.monotonic()-start,error)
                print(job,error,file=sys.stderr,flush=True)
                failed = True
                continue
            elapsed = time.monotonic()-start
            record(db,job,stamp,result,elapsed)
            if args.pack:
                refresh(db,paths,[(zone,key,lod)])
            print(*job,round(elapsed,3),'s',len(result[0]['rows']),'families',file=sys.stderr,flush=True)
    if args.bindings:
        link_materials(db,paths,args.bindings)
    after = recipe(root)
    if after!=stamp:
        with db:
            db.execute("UPDATE meta SET value=? WHERE id='recipe'",(after,))
            db.execute("DELETE FROM material_details")
        raise RuntimeError('Kit inputs changed during trace. Rerun to refresh.')
    print(json.dumps(summary(db),indent=1))
    db.close()
    return int(failed)


if __name__=='__main__':
    raise SystemExit(main())
