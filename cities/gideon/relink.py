"""Move existing room links across a pure exterior placement renumbering.

From the project directory, preview with
python src/relink.py atlas/city.json replacement/atlas/city.json --game RoomsGame75
Add --apply only after stopping concurrent builds. Use offline staging directories.
Each file is replaced atomically. A normal failure rolls back the batch. A power
loss can interrupt a multi-file operation, so retain the original directories.
The survey is read only. Generate the new survey separately with interiors.py.
"""
import argparse
from contextlib import ExitStack
import json
import math
import os
from pathlib import Path
import re
import stat
import tempfile

import roomset

ROLES={'Leaf':'entry','Hatch':'trap','Casement':'gallery'}


def require(ok,why):
    if not ok:raise ValueError(why)


def unique(items):
    data=dict(items)
    require(len(data)==len(items),'Duplicate JSON key')
    return data


def doors(source):
    result={}
    counts={}
    for ordinal,row in enumerate(source['layout']):
        piece=row[0]
        if piece not in ROLES:continue
        require(len(row)==9 and isinstance(row[5],str) and row[5],'Invalid door placement')
        key=row[5]+'/'+ROLES[piece]
        counts[key]=counts.get(key,0)+1
        slot=key+'.'+str(counts[key])
        require(all(type(x) in (int,float) and math.isfinite(x) for x in row[1:5]+row[6:])
                and min(row[6:])>0,'Invalid pose or scale for '+slot)
        result[slot]=(ordinal,row)
    return result


def linked(record,entry):
    return (all(record.get(key)==value for key,value in entry.items())
            and ('doorScale' in record)==('doorScale' in entry)
            and all(type(item['exteriorOrdinal']) is int for item in [record,*record['galleries']]))


def check_links(index,old,new,survey):
    original,current=doors(old),doors(new)
    require(original and original.keys()==current.keys(),'Exterior door or gallery slots differ')
    for slot,(_,row) in original.items():
        require(row==current[slot][1],'Exterior piece, host, pose or scale changed for '+slot)
    destinations=survey['loadDestinations']
    require(len(index)==len(destinations) and len(set(destinations.values()))==len(index),
            'Incomplete or duplicate load destinations')
    # The caller may already have regenerated the survey against the replacement.
    # All of its references must belong to a single consistent generation.
    survey_versions={0,1}
    room_versions={0,1}
    used=set()
    access={}
    shells=set()
    for brief in survey['briefs'].values():
        for door in brief['access']:
            slot=door['slot']
            require(slot in original and slot not in access,'Duplicate or unknown access '+slot)
            row=original[slot][1]
            require(door['piece']==row[0] and door['pose']==row[1:5] and door['role']==ROLES[row[0]]
                    and type(door['ordinal']) is int,'Invalid survey access for '+slot)
            access[slot]=door
            survey_versions.intersection_update(i for i,v in enumerate((original,current))
                                                if door['ordinal']==v[slot][0])
    require(access.keys()==original.keys(),'Incomplete survey access list')
    for name,r in index.items():
        shell=roomset.valid(r['shell'])
        require(r['name']==name and shell not in shells,'Invalid or duplicate room '+shell)
        shells.add(shell)
        slot=r['slot']
        brief=survey['briefs'][r['brief']]
        require(destinations[r['brief']]==slot==brief['entrySlot'],'Wrong destination for '+name)
        entries=[roomset.exterior(source,r) for source in (old,new)]
        trial=brief['trial']
        require(all(trial.get(k)==r.get(k) for k in
                    ('shell','exterior','door','transform','galleryHosts','matchExteriorScale')),
                'Different room entrance in survey for '+name)
        survey_versions.intersection_update(i for i,e in enumerate(entries) if linked(trial,e))
        room_versions.intersection_update(i for i,e in enumerate(entries) if linked(r,e))
        for item in [r,*r['galleries']]:
            key=item['slot']
            require(key not in used and access[key]['primarySlot']==slot,'Mismatched access '+key)
            used.add(key)
    require(used==original.keys(),'Incomplete exterior door or gallery coverage')
    require(survey_versions,'Inconsistent original or replacement survey links')
    require(room_versions,'Inconsistent room links, poses, transforms or scales')
    changes={ordinal:current[slot][0] for slot,(ordinal,_) in original.items()
             if ordinal!=current[slot][0]} if 1 not in room_versions else {}
    return changes,len(used)-len(index)


def rewrite(raw,records,changes):
    # Preserve exact formatting, numeric precision and every unrelated byte.
    # Restrict replacements to the known links and verify the parsed result.
    allowed={}
    for record in records:
        for link in [record,*record['galleries']]:
            old=link['exteriorOrdinal']
            if old in changes:allowed[old]=changes[old]
    if not allowed:return raw
    def replace(m):
        i=int(m[2])
        return m[1]+str(allowed.get(i,i)).encode()
    updated=re.sub(rb'("exteriorOrdinal"\s*:\s*)(\d+)',replace,raw)
    expected=json.loads(raw)
    for record in ([expected] if 'shell' in expected and isinstance(expected['shell'],str) else expected.values()):
        for link in [record,*record['galleries']]:
            i=link['exteriorOrdinal']
            link['exteriorOrdinal']=allowed.get(i,i)
    require(json.loads(updated)==expected,'Unexpected exteriorOrdinal fields or formatting')
    return updated


def commit(files,inputs):
    staged=[]
    with ExitStack() as stack:
        for path,raw in files.items():
            folder=Path(stack.enter_context(tempfile.TemporaryDirectory(dir=path.parent,prefix='.relink-')))
            before,after=folder/'original',folder/'updated'
            os.link(path,before)
            after.write_bytes(raw)
            after.chmod(stat.S_IMODE(path.stat().st_mode))
            staged.append((path,before,after))
        for path,raw in inputs.items():
            require(not path.is_symlink() and path.read_bytes()==raw,'Input changed during relink '+str(path))
        done=[]
        try:
            for path,before,after in staged:
                require(path.samefile(before),'File replaced during relink '+str(path))
                os.replace(after,path)
                done.append((path,before))
        except BaseException:
            for path,before in reversed(done):os.replace(before,path)
            raise


def relink(original,replacement,survey='survey/interiors.json',rooms='atlas/rooms',game=None,apply=False):
    inputs={}
    def read(path):
        path=Path(path)
        require(path.is_file() and not path.is_symlink(),'Missing or linked input '+str(path))
        inputs[path]=path.read_bytes()
        return json.loads(inputs[path],object_pairs_hook=unique)
    roots=[Path(rooms)]
    if game is not None:
        roots.append(Path(game))
        require(not roots[0].samefile(roots[1]),'Use separate room and game roots')
    source=read(original)
    target=read(replacement)
    schedule=read(survey)
    index=read(roots[0]/'index.json')
    changes,galleries=check_links(index,source,target,schedule)
    files={}
    for root in roots:
        require(root.is_dir() and not root.is_symlink(),'Invalid room directory '+str(root))
        require({p.parent.name for p in root.glob('*/room.json')}=={r['shell'] for r in index.values()},
                'Mismatched room files in '+str(root))
        for r in index.values():
            path=root/r['shell']/'room.json'
            require(not path.parent.is_symlink() and read(path)==r,'Room differs from index '+str(path))
            result=rewrite(inputs[path],[r],changes)
            if result!=inputs[path]:files[path]=result
    # Switch both indexes after the individual records have been staged.
    for root in roots:
        path=root/'index.json'
        require(read(path)==index,'Different game and web indexes')
        result=rewrite(inputs[path],index.values(),changes)
        if result!=inputs[path]:files[path]=result
    if apply and files:commit(files,inputs)
    return dict(rooms=len(index),galleries=galleries,changedLinks=len(changes),
                changedFiles=len(files),written=len(files) if apply else 0)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('original',type=Path)
    cli.add_argument('replacement',type=Path)
    cli.add_argument('--survey',type=Path,default=Path('survey/interiors.json'))
    cli.add_argument('--rooms',type=Path,default=Path('atlas/rooms'))
    cli.add_argument('--game',type=Path)
    cli.add_argument('--apply',action='store_true',help='write links after all checks pass')
    try:print(json.dumps(relink(**vars(cli.parse_args())),indent=2))
    except (KeyError,IndexError,TypeError,ValueError,OSError) as exc:cli.error(str(exc))
