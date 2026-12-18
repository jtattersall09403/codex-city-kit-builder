"""Retest prior local lenses on the exact scale of a current stock_sight carrier.

    stream = sight.replay_frames(args)
    header = next(stream)
    todo, rejected = index_notes(followup, delta, header['packSHA256'])
    for row, packed, ids, stats, alpha in stream:
        notes = todo.pop(row['variantIndex'], [])
        if notes:
            scene = sight.Carrier(packed, len(ids), alpha)
            results.extend(replay(scene, row, ids, notes))
    if todo:
        raise ValueError('Unvisited variants')

Use stock_delta.compare(old, current). The old index locates an exact scale,
never a replacement scale or another piece. Geometry, ordinal and copy count
can change. No previous finding transfers. Cameras are isolated local views
even if explicitly selected from another note category.
"""
from collections import defaultdict
import numpy as np


def index_notes(followup, delta, current_pack_sha256, *, changed_only=True, statuses=('local',)):
    """Return (notes by current index, rejected notes), bound to both pack receipts."""
    if followup['source']['game.db']!=delta['before']['sha256']:
        raise ValueError('Notes belong to another source pack')
    if current_pack_sha256!=delta['after']['sha256']:
        raise ValueError('Different current stock pack')
    changes = {(r['before'],r['after']):r for r in delta['changes']}
    variants = {}
    for state, rows in delta['variants'].items():
        for zone,piece,lod,scale,i,j,*_ in rows:
            if i is None:
                continue
            if i in variants:
                raise ValueError('Duplicate old variant')
            variants[i] = (state,zone,piece,lod,scale,j)
    groups = defaultdict(list)
    rejected, seen = [], set()
    for r in followup['rows']:
        if r['status'] not in statuses:
            continue
        i,family = key = r['index'],r['family']
        if key in seen:
            raise ValueError('Duplicate source note')
        seen.add(key)
        note = dict(before=i,family=family,priorStatus=r['status'],oldGeometry=r['geometry'],
                    piece=r['piece'],zone=r['zone'],lod=r['lod'],camera=r.get('camera'))
        reason = None
        if i not in variants:
            reason = 'unknown source variant'
        else:
            state,zone,piece,lod,scale,j = variants[i]
            note.update(index=j,scale=scale,delta=state,geometry=r['geometry'])
            if (zone,piece,lod)!=(r['zone'],r['piece'],r['lod']):
                reason = 'source key mismatch'
            elif j is None:
                reason = 'removed piece or scale'
            elif state=='changed':
                change = changes[i,j]
                if r['geometry']!=change['old'][2]:
                    reason = 'source geometry mismatch'
                mesh,owners,geometry = change['new']
                note.update(mesh=mesh,owners=owners,geometry=geometry)
            elif state!='reusable':
                reason = 'unmatched variant'
            elif changed_only and i==j:
                continue
        cam = note['camera']
        if not reason:
            try:
                points = np.asarray([cam['eye'],cam['aim']],dtype='f')
                if points.shape!=(2,3) or not np.isfinite(points).all() or np.array_equal(*points):
                    reason = 'invalid camera'
            except (TypeError,KeyError,ValueError,OverflowError):
                reason = 'invalid camera'
        if reason:
            rejected.append(dict(note,status='rejected',reason=reason))
        else:
            groups[j].append(note)
    return dict(groups),rejected


def replay(scene, row, ids, notes):
    """Return one local observation or explicit rejection per requested note.

    first is the centre ray's nearest accepted hit. targetSample is the first
    target front pixel in scanline order, even if the centre hits something
    else. Masked counts are subsets. A local miss does not prove occlusion.
    """
    from stock_focus import hits,lens
    if len(ids)!=scene.n or len(set(ids))!=scene.n:
        raise ValueError('Inconsistent carrier family table')
    owners = {id_:i for i,id_ in enumerate(ids)}
    out = []
    for note in notes:
        result = dict(note,status='rejected')
        out.append(result)
        if (note['index']!=row['variantIndex'] or
            any(note[k]!=row[k] for k in ('zone','piece','lod')) or
            tuple(note['scale'])!=tuple(row['scale'])):
            result['reason']='current key mismatch'
            continue
        if any(note[k]!=row[k] for k in ('geometry','mesh','owners') if k in note):
            result['reason']='current signature mismatch'
            continue
        owner = owners.get(note['family'])
        if owner is None or not np.any(scene.owners==owner):
            result['reason']='target family missing or inactive'
            continue
        cam=note['camera']
        eye,aim=cam['eye'],cam['aim']
        rays=lens.camera(eye,aim,54,97,73)
        tri,back=hits(scene,np.tile(eye,(len(rays),1)),rays)
        valid=tri>=0
        match=valid & (scene.owners[tri]==owner)
        masked=scene.marked[tri] if scene.marked is not None else np.zeros_like(match)
        front=match & ~back
        reverse=match & back
        def sample(k):
            if not valid[k]:
                return None
            index=int(tri[k])
            return dict(pixel=[int(k%97),int(k//97)],triangle=index,
                        family=ids[scene.owners[index]],reverse=bool(back[k]),masked=bool(masked[k]))
        result.update(status='front' if front.any() else 'reverse' if reverse.any() else 'miss',
                      first=sample(len(tri)//2),targetSample=sample(np.flatnonzero(front)[0]) if front.any() else None,
                      width=97,height=73,lensMM=54,front=int(front.sum()),reverse=int(reverse.sum()),
                      maskedFront=int((front&masked).sum()),maskedReverse=int((reverse&masked).sum()),
                      otherFront=int((valid&~match&~back).sum()),otherReverse=int((valid&~match&back).sum()),
                      empty=int((~valid).sum()))
    return out


def run(args):
    import stock_sight as sight
    results=list(args.rejected)
    if args.todo:
        stream=sight.replay_frames(args)
        header=next(stream)
        for row,packed,ids,stats,alpha in stream:
            notes=args.todo.pop(row['variantIndex'],[])
            if notes:
                scene=sight.Carrier(packed,len(ids),alpha)
                results.extend(replay(scene,row,ids,notes))
        if args.todo:
            raise ValueError('Unvisited variants')
    return results


def main():
    import argparse,json,sqlite3
    from collections import Counter
    from contextlib import closing
    from pathlib import Path
    from unittest.mock import patch
    import stock_sight as sight
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('database','delta','previous','output'):
        p.add_argument(key,type=Path)
    p.add_argument('--maps',type=Path,default=Path('materials'))
    p.add_argument('--status',action='append')
    p.add_argument('--all',action='store_true',help='Also recheck identical carriers')
    args=p.parse_args()
    if args.output.exists():p.error('Choose a fresh output file')
    args.digest=sight.sha(args.database)
    args.zone=args.lod=args.limit=None
    args.width,args.poses=97,12
    delta=json.loads(args.delta.read_bytes())
    prior=json.loads(args.previous.read_bytes())
    args.todo,args.rejected=index_notes(prior,delta,args.digest,
        changed_only=not args.all,statuses=args.status or ('local',))
    args.piece=sorted({r['piece']for notes in args.todo.values()for r in notes})
    with closing(sqlite3.connect(args.database.resolve().as_uri()+'?mode=ro',uri=True))as args.con:
        args.con.execute('BEGIN')
        args.receipt=json.loads(args.con.execute('SELECT stamp FROM receipt').fetchone()[0])
        args.leafcards=args.receipt['leafcards']
        with patch.object(sight.inv,'run',run):
            rows=sight.inv.with_foliage(args)
    result=dict(packSHA256=args.digest,previousSHA256=sight.sha(args.previous),deltaSHA256=sight.sha(args.delta),
                counts=Counter(r['status'] for r in rows),rows=rows,
                scope='Fresh isolated first-hit observations. No evidence of seating, access or approval.')
    with args.output.open('x')as out:json.dump(result,out,separators=(',',':'),allow_nan=False)
    print(result['counts'])

if __name__=='__main__':main()
