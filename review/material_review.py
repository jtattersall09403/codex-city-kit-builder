"""Level 1 physical evidence for stock and material details. Run from a built site.

python src/material_review.py --output Review/material-review
python src/material_review.py --piece Leaf --piece Hatch --scope Exterior --scope Lodge1
python src/material_review.py --record ID --view grey --image path.png --note "Observed joint"

Repeat --grain for additional near or distant CSVs from grain.py --rooms atlas/rooms.
The atlas inventory, including unused stock at unit scale, is authoritative. Geometry
is measured in scaled local metres. A review covers one material group of a role.
It never clears a join, an assembly, a placement, an entire room, or a city.
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import struct
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
if HERE.name == 'review' and (HERE.parent/'kits/core').is_dir():
    sys.path.insert(0, str(HERE.parent/'kits/core'))
import relief
from dependencies import finish_inputs,source_name
from scene_dependencies import digest, file_hash, script_path

VIEWS = ('grey', 'finished', 'grazing', 'underside')
LEVELS = ('near', 'far')
FIELDS = ('faces features longEdges flatDiscs facetCandidates nonManifoldEdges degenerateFaces '
          'straightRuns longestRun largestRegionArea largeJoinedArea area diameter '
          'runAx runAy runAz runBx runBy runBz patchAx patchAy patchAz patchBx patchBy patchBz').split()
BANDS = (31, 82, 221, 690)
PROFILES = [p+str(b) for b in BANDS for p in ('profile','quiet','sumSagMM')]
SCHEMA = 'physical-v1'


def role(key):
    # Remove variant suffixes only for known generated families. Equal material
    # names or analogous silhouettes alone never imply interchangeable roles.
    var = re.fullmatch(r'(Saddle|MarchJoint|Soaker|RimLink|WallLoft|TieFall|TieTile|TieArch|LeanTo|LeanReed|TideSeat)[a-f0-9]{8,}', key)
    roof = re.fullmatch(r'(Hip|Pitch|DormerHip|DormerPitch|DormerPan|Pan|Firebreak)\d+(?:x\d+)?', key)
    yard = re.fullmatch(r'(Lane|Yard)[EW]\d+[NS]\d+', key)
    if var or roof or yard:
        return (var or roof or yard)[1]
    return key


def sources(atlas, scopes):
    paths = {'Exterior':atlas}
    rooms = atlas/'rooms'
    if (rooms/'index.json').is_file():
        for item in json.loads((rooms/'index.json').read_text()).values():
            shell = item['shell']
            if not re.fullmatch('[A-Za-z0-9_-]+', shell) or shell in paths:
                raise ValueError(('Invalid or duplicate shell', shell))
            paths[shell] = rooms/shell/'atlas'
    if set(scopes)-paths.keys():
        raise ValueError(('Unknown scope', sorted(set(scopes)-paths.keys())))
    for name, path in sorted(paths.items()):
        if not scopes or name in scopes:
            yield name, path


def stock_surface(materials, name, common, profiles):
    if not re.fullmatch('[A-Za-z0-9_-]+', name):
        raise ValueError('Invalid material name')
    files = {}
    missing = []
    stem = source_name(name,profiles)
    names = [stem, stem+'_n', stem+'_r']
    if name == 'silt':
        names.append('earth')
    if name=='leafcards':
        names.append('leafcards_a')
    for stem in names:
        path = materials/(stem+'.png')
        if not path.is_file():
            missing.append(path.name)
            continue
        with Image.open(path) as image:
            files[path.name] = dict(size=list(image.size), sha256=file_hash(path))
    if name not in profiles or not common:
        missing.append('surface response')
    # _s is a bake input. Evidence follows the actual baked roughness (_r).
    return dict(files=files, missing=missing, response=profiles.get(name), shader=common,
                revision=digest([files, common, profiles.get(name)]))


def groups(stream, items, scale):
    """Mirror grain.py's whole-variant digest for diagnostics. Evidence uses
    narrower hashes per material group. Whole-variant adjacency affects grain.
    """
    scale_bytes = struct.pack('<3d', *scale)
    variant = hashlib.sha256(scale_bytes)
    result = {}
    for material, offset, count in items:
        if (offset<0 or offset%32 or count<=0 or count%3 or material in result or
                offset+count*32 > os.fstat(stream.fileno()).st_size):
            raise ValueError(('Invalid material range',material,offset,count))
        variant.update(material.encode()+b'\0'+struct.pack('<Q',count))
        physical = hashlib.sha256(scale_bytes)
        uv = hashlib.sha256()
        stream.seek(offset)
        # Stay bounded even for multi-million triangle room shells.
        for start in range(0,count,65536):
            n = min(65536,count-start)
            v = np.fromfile(stream,dtype='<f4',count=n*8).reshape(n,8)
            if scale != (1.,1.,1.):
                v[:,:3] *= scale
                v[:,3:6] /= scale
                v[:,3:6] /= np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
            if not np.isfinite(v).all():
                raise ValueError('Invalid packed values for '+material)
            variant.update(v)
            physical.update(v[:,:6].tobytes())
            uv.update(v[:,6:].tobytes())
        result[material] = (physical.hexdigest(),uv.hexdigest(),count//3)
    return variant.hexdigest(), result


def measurements(paths):
    values = {}
    for path in paths:
        with Path(path).open(newline='') as fp:
            for row in csv.DictReader(fp):
                k = (int(row['level']),row['geometrySHA256'],row['material'])
                nums = {field:float(row[field]) for field in FIELDS}
                for band in map(str,BANDS):
                    n = int(row['profile'+band])
                    quiet = int(row['quiet'+band])
                    if not 0<=quiet<=n:
                        raise ValueError(('Invalid grain profile',k))
                    nums['profile'+band] = n
                    nums['quiet'+band] = quiet
                    nums['sumSagMM'+band] = float(row['sumSagMM'+band])
                if not all(map(math.isfinite, nums.values())):
                    raise ValueError(('Invalid grain measurement',k))
                if values.setdefault(k,nums)!=nums:
                    raise ValueError(('Conflicting grain measurements',k))
    return values


def inventory(atlas, materials, grain=(), scopes=(), pieces=(), source=HERE):
    common, profiles = finish_inputs(script_path(Path(source),'finish.py'),stable=True)
    metrics = measurements(grain)
    surfaces, details, empty = {}, {}, []
    found = set()
    for scope, path in sources(Path(atlas),scopes):
        city = json.loads((path/'city.json').read_text())
        variants = Counter((k,*map(float,row[5:])) for k,*row in city['layout'])
        for key in city['pieces']:
            variants.setdefault((key,1.,1.,1.),0)
        for level,label in enumerate(LEVELS):
            with (path/f'city{level}.bin').open('rb') as stream:
                for (key,*scale),copies in sorted(variants.items()):
                    if pieces and key not in pieces:
                        continue
                    found.add(key)
                    scale = tuple(scale)
                    if len(scale)!=3 or not all(math.isfinite(s) and s>0 for s in scale):
                        raise ValueError(('Invalid scale',scope,key))
                    items = city['pieces'][key][str(level)]
                    binding = dict(scope=scope,piece=key,copies=copies)
                    if not items:
                        empty.append(dict(**binding,scale=scale,level=label))
                        continue
                    variant, rows = groups(stream,items,scale)
                    kind = ('environment' if key in ('Land','Datum','Water') else
                            'proxy' if key in ('Strongbox','StoneSeat') else 'model')
                    for name,(geom,uv,triangles) in rows.items():
                        if name not in surfaces:
                            surfaces[name] = stock_surface(Path(materials),name,common,profiles)
                        family = relief.lookup.get(name,'unclassified')
                        line = [SCHEMA,label,kind,family,role(key),name,scale]
                        physical = digest([line,geom])
                        response = surfaces[name]['revision']
                        signature = digest([physical,uv,response])
                        # The group can match exactly even if its neighbouring
                        # materials differ. Keep grain tied to each carrier.
                        m = metrics.get((level,variant,name))
                        if m and m['faces']!=triangles:
                            raise ValueError(('Grain face mismatch',scope,key,name))
                        item = details.setdefault(signature,dict(
                            id=signature,physical=physical,family=family,role=role(key),kind=kind,
                            material=name,level=label,scale=scale,triangles=triangles,
                            geometry=geom,uv=uv,surface=response,uses=[],copies=0,
                            measurements={}))
                        item['copies'] += copies
                        item['uses'].append(dict(**binding,variant=variant))
                        if m:
                            item['measurements'][variant] = m
    if set(pieces)-found:
        raise ValueError(('Unknown piece',sorted(set(pieces)-found)))
    if not details:
        raise ValueError('No material groups selected')
    # Link changes back to exact carrier keys without depending on row order
    # or transient placement ordinals. Aliases can share a measured detail.
    pieces_by_scope = defaultdict(lambda:defaultdict(list))
    for detail in details.values():
        for use in detail['uses']:
            pieces_by_scope[use['scope']][use['piece']].append(detail['id'])
    return dict(schema=SCHEMA,surfaces=surfaces,details=list(details.values()),emptyVariants=empty,
                pieces={scope:dict(rows) for scope,rows in pieces_by_scope.items()})


def evidence(item, view, image, note, log):
    """Append an observation. Never write to the assembly or scene review."""
    if view not in VIEWS or not note.strip():
        raise ValueError('Expected a view and nonempty observation')
    path = Path(image).resolve()
    with Image.open(path) as im:
        size = list(im.size)
        im.verify()
    log = Path(log)
    log.parent.mkdir(parents=True,exist_ok=True)
    event = dict(schema=SCHEMA,submitted=datetime.now(timezone.utc).isoformat(),
                 view=view,note=note.strip(),image=os.path.relpath(path,log.parent.resolve()),
                 imageSHA256=file_hash(path),size=size,
                 pieces=sorted({u['piece'] for u in item['uses']}))
    for key in ('id','physical','family','role','kind','material','level','scale','surface','uv'):
        event[key] = item[key]
    with log.open('a',encoding='utf-8') as fp:
        fp.write(json.dumps(event,ensure_ascii=False,allow_nan=False)+'\n')
    return event


def lineage(row):
    return (row['family'],row['role'],row['material'],row['level'],row['kind'],tuple(row['scale']))


def report(doc, log, top=8):
    events = defaultdict(list)
    log = Path(log)
    if log.is_file():
        for line in log.read_text().splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            if event['schema']!=SCHEMA or event['view'] not in VIEWS:
                raise ValueError('Unexpected physical evidence schema')
            events[lineage(event)].append(event)
    files = {}
    counts = Counter()
    profile_counts = defaultdict(Counter)
    ranks = defaultdict(list)
    families = defaultdict(Counter)
    for item in doc['details']:
        scope = item['level']
        stats = families[item['family']]
        stats[scope+'Details'] += 1
        stats['uses'] += item['copies']
        keys = {u['piece'] for u in item['uses']}
        current = set()
        history = []
        for e in events[lineage(item)]:
            if e['physical']!=item['physical'] and keys.isdisjoint(e['pieces']):
                continue
            path = log.parent/e['image']
            if path not in files:
                files[path] = file_hash(path) if path.is_file() else None
            if files[path]!=e['imageSHA256']:
                status = 'unverified'
            elif e['physical']!=item['physical']:
                status = 'geometry changed'
            elif e['view']!='grey' and e['id']!=item['id']:
                status = 'finish changed'
            elif e['view']!='grey' and doc['surfaces'][item['material']]['missing']:
                status = 'unverified'
            else:
                current.add(e['view'])
                status = 'retained'
            history.append(dict(**e,status=status))
        item['history'] = history
        item['observed'] = sorted(current)
        item['missingViews'] = [v for v in VIEWS if v not in current]
        counts['details'] += 1
        counts['observedViews'] += len(current)
        counts['missingViews'] += len(item['missingViews'])
        if current:
            stats['withObservations'] += 1
        metrics = item['measurements']
        measured = sum(u['variant'] in metrics for u in item['uses'])
        counts['measuredBindings'] += measured
        counts['bindings'] += len(item['uses'])
        counts['unmeasuredBindings'] += len(item['uses'])-measured
        stats['measuredBindings'] += measured
        if item['kind']!='model' or not item['copies']:
            continue
        for variant in {u['variant'] for u in item['uses'] if u['copies']} & metrics.keys():
            for field in PROFILES:
                profile_counts[scope][field] += metrics[variant][field]
        for field in ('longestRun','largestRegionArea','facetCandidates','degenerateFaces'):
            val = max((metrics[u['variant']][field] for u in item['uses']
                       if u['copies'] and u['variant'] in metrics),default=0)
            if val>0:
                ranks[scope,field].append((val,item['id'],item['material'],sorted(keys)))
    doc.update(log=str(log),summary=dict(counts),families=dict(families),top={},
               profiles={k:dict(v) for k,v in profile_counts.items()})
    lines = [f"Level 1 physical register, {counts['details']} distinct material details",
             f"{counts['measuredBindings']} of {counts['bindings']} piece bindings have matching grain measurements.",
             f"{counts['observedViews']} documented views. {counts['missingViews']} views still need evidence.",
             "Measurements include concealed geometry and intentional cuts. They grant no visual or assembly approval."]
    if doc['emptyVariants']:
        lines.append(f"{len(doc['emptyVariants'])} empty mesh variants are listed separately.")
    for name,s in doc['surfaces'].items():
        if s['missing']:
            lines.append(f"Missing for {name} — "+', '.join(s['missing']))
        for path,record in s['files'].items():
            w,h=record['size']
            if min(w,h)<2048:
                lines.append(f"Below 2K — {path} is {w} × {h}")
    for level in LEVELS:
        m=profile_counts[level]
        if not m:
            continue
        lines.append(f"{level.capitalize()} · Geometric profiles for distinct placed model variants")
        for band in map(str,BANDS):
            n=m['profile'+band]
            if n:
                lines.append(f"  {band} mm — {m['quiet'+band]:,} of {n:,} samples below 0.05 mm sag, "
                             f"mean {m['sumSagMM'+band]/n:.4g} mm")
            else:
                lines.append(f"  {band} mm — no eligible samples")
    labels=dict(longestRun='Longest straight feature in metres',largestRegionArea='Largest planar patch in square metres',
                facetCandidates='Candidate shading breaks',degenerateFaces='Collapsed triangles')
    for (level,field),items in sorted(ranks.items()):
        ranked = sorted(items,reverse=True)[:top]
        doc['top'][level+'/'+field] = ranked
        lines.append(f"{level.capitalize()} · {labels[field]}")
        for val,identity,material,keys in ranked:
            lines.append(f"  {val:.5g}  {', '.join(keys)} / {material}  {identity[:16]}")
    doc['text'] = '\n'.join(lines)+'\n'
    return doc


def csv_rows(doc):
    for entry in doc['details']:
        for use in entry['uses']:
            m=entry['measurements'].get(use['variant'])
            row={k:entry[k] for k in ('id','physical','level','family','role','kind','material','triangles','surface')}
            row.update(use,sx=entry['scale'][0],sy=entry['scale'][1],sz=entry['scale'][2],
                       grain='measured' if m else 'unmeasured',observed=' '.join(entry['observed']),
                       missingViews=' '.join(entry['missingViews']))
            if m:
                row.update(m)
            yield row


def export(doc, directory):
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    for name in ('register.json','bindings.csv','summary.txt'):
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',newline='',dir=directory,delete=False) as fp:
            if name=='register.json':
                json.dump(doc,fp,separators=(',',':'),allow_nan=False)
            elif name=='summary.txt':
                fp.write(doc['text'])
            else:
                cols=list(next(csv_rows(doc)))
                fields=FIELDS+PROFILES
                writer=csv.DictWriter(fp,fieldnames=list(dict.fromkeys(cols+fields)))
                writer.writeheader()
                writer.writerows(csv_rows(doc))
        os.replace(fp.name,directory/name)


def main():
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--atlas',type=Path,default=Path('atlas'))
    cli.add_argument('--materials',type=Path,default=Path('materials'))
    cli.add_argument('--output',type=Path,default=Path('Review/material-review'))
    cli.add_argument('--grain',type=Path,action='append')
    cli.add_argument('--scope',action='append',default=[])
    cli.add_argument('--piece',action='append',default=[])
    cli.add_argument('--log',type=Path)
    cli.add_argument('--top',type=int,default=8)
    cli.add_argument('--record',help='Current register ID or unique prefix of at least 12 digits')
    cli.add_argument('--image',type=Path)
    cli.add_argument('--note')
    cli.add_argument('--view',choices=VIEWS)
    args=cli.parse_args()
    if args.top<1 or bool(args.record)!=all((args.view,args.note,args.image)) or (
            not args.record and any((args.view,args.note,args.image))):
        cli.error('Use a positive --top and supply --record, --image, --note and --view together')
    review=args.atlas.parent/'Review'
    grain=args.grain or [p for p in (review/'grain.csv',review/'grain-far.csv') if p.is_file()]
    log=args.log or args.output/'evidence.jsonl'
    doc=inventory(args.atlas,args.materials,grain,args.scope,args.piece)
    if args.record:
        matches=[r for r in doc['details'] if r['id'].startswith(args.record)]
        if len(args.record)<12 or len(matches)!=1:
            cli.error('Record ID is ambiguous, absent or out of date')
        item=matches[0]
        if args.view!='grey' and doc['surfaces'][item['material']]['missing']:
            cli.error('Finished evidence requires complete source maps and response')
        evidence(item,args.view,args.image,args.note,log)
    export(report(doc,log,args.top),args.output)
    print(doc['text'],end='')


if __name__=='__main__':
    main()
