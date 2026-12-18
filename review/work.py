"""The durable work list lives in plans/work.json. Tests never close an issue.

Run from a built site. Print one item with --item L1-05. Refresh the public
projection with --publish. Private proof paths stay in the working copy.
"""
import argparse,hashlib,json,os,re
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

STATES={'paused','queued','active','retest','blocked','verified'}
FIELDS='id level status title area finding next accept requires tested evidence links'.split()

def need(ok,msg):
    if not ok:raise ValueError(msg)

def key(row):
    """Bind acceptance to the task and scope, independent of other rows."""
    return hashlib.sha256(json.dumps({k:row[k] for k in ('id','level','title','area','finding','accept','requires','gates')},sort_keys=True).encode()).hexdigest()

def current(root,row):
    proof=row.get('proof',{})
    if not (row['tested'] and proof.get('reviewer') and proof.get('result') and proof.get('scope')==key(row)):return False
    for name in ('inputs','evidence'):
        records=proof.get(name)
        if not isinstance(records,dict) or not records:return False
        for rel,sha in records.items():
            path=(root/rel).resolve()
            if not path.is_relative_to(root) or not path.is_file():return False
            with path.open('rb') as file:
                if hashlib.file_digest(file,'sha256').hexdigest()!=sha:return False
    return True

def receipt(record):
    """Freeze the actual reviewed revision. Rechecks are separate from attainment."""
    return hashlib.sha256(json.dumps(record,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def attach(root,row,file):
    """Keep every observation reproducible even if a later run reuses a basename."""
    root=Path(root).resolve()
    name=row['id']
    need(re.fullmatch(r'L[123]-[0-9]{2,}',name),'Invalid work ID')
    src=Path(file)
    need(re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9._-]*',src.name),'Unsafe observation name')
    data=src.read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    dest=root/'Review'/'Physical'/name/(digest+'-'+src.name)
    need(dest.resolve().is_relative_to(root) and not dest.is_symlink(),'Invalid evidence path')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(dir=dest.parent,delete=False) as stream:
        stream.write(data)
    try:
        try:os.link(stream.name,dest)
        except FileExistsError:need(dest.read_bytes()==data,'Damaged evidence file')
    finally:
        Path(stream.name).unlink()
    return str(dest.relative_to(root))

def check_archive(root,doc):
    """Audit historical evidence independently of current source revisions."""
    root=Path(root).resolve()
    checked=set()
    for row in doc['items']:
        for rec in [row.get('milestone',{}),row.get('proof',{}),*row.get('replays',[]),*row.get('reviewHistory',[])]:
            for rel,digest in rec.get('evidence',{}).items():
                if (rel,digest) in checked:continue
                p=(root/rel).resolve()
                need(p.is_relative_to(root) and p.is_file(),'Missing evidence '+rel)
                with p.open('rb') as stream:
                    need(hashlib.file_digest(stream,'sha256').hexdigest()==digest,'Changed evidence '+rel)
                checked.add((rel,digest))
    return len(checked)

def record(root,source,review):
    """Record a human or agent's explicit review. Never invoke on a rebuild."""
    from copy import deepcopy
    need(source['status']!='verified','Reopen a verified issue before reassessment')
    proposed=dict(source,milestone=review)
    proposed.pop('reviewReceipt',None)
    need(stage_review(Path(root).resolve(),proposed,dict(source)) is not None,
         'Review requires matching input and evidence hashes')
    old=source.get('milestone')
    if old and receipt(old)!=receipt(review) and source.get('reviewReceipt')==receipt(old):
        source.setdefault('reviewHistory',[]).append(deepcopy(old))
    source['milestone']=deepcopy(review)
    source['reviewReceipt']=receipt(review)
    source.pop('reviewReason',None)

def changed_inputs(root,record):
    changed=[]
    for rel,want in record.get('inputs',{}).items():
        path=(root/rel).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            changed.append(rel)
        else:
            with path.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=want:changed.append(rel)
    return changed

def replay(root,source,reviewer,comparison,evidence,*,dependencies=()):
    """Attach a measured equivalence without modifying the original milestone."""
    root=Path(root).resolve()
    record=source['milestone']
    need(source.get('reviewReceipt')==receipt(record),'Missing original review')
    need(reviewer.strip() and comparison.strip() and evidence,'Incomplete comparison')
    # A constructor can move to a new module without changing the reviewed surface.
    # Keep those dependencies through later comparisons of the same milestone.
    original=receipt(record)
    extra={f for trial in source.get('replays',[]) if trial.get('original')==original
           for f in trial.get('inputs',{}) if f not in record['inputs']}
    names=sorted(set(changed_inputs(root,record))|extra|set(dependencies))
    need(names,'No changed inputs to compare')
    def digest(rel):
        path=(root/rel).resolve()
        need(path.is_relative_to(root) and path.is_file(),'Missing replay evidence or input')
        with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    proof=dict(scope=record['scope'],reviewer=reviewer,result=comparison,
               original=receipt(record),inputs={f:digest(f) for f in names},
               evidence={f:digest(f) for f in evidence})
    need(current(root,dict(source,proof=proof)),'Check the scope before replaying')
    source.setdefault('replays',[]).append(proof)

def stage_review(root,source,row):
    # Milestones are assessed judgements. Passing a test only adds evidence.
    if row['status']=='verified':return 100
    proof=source.get('milestone')
    if not proof:return None
    score=proof.get('score')
    need(type(score)==int and 0<=score<100,'Invalid milestone score')
    valid=current(root,dict(source,proof=proof))
    # Only a recorded review can retain an earned mark. Scoped final approval
    # below still checks exact inputs, evidence and prerequisite signatures.
    if source.get('reviewReceipt')==receipt(proof):
        trials=[t for t in reversed(source.get('replays',[])) if t.get('original')==receipt(proof)]
        extra={f for t in trials for f in t['inputs'] if f not in proof['inputs']}
        if not valid or extra:
            baseline=proof['inputs']
            last=next((t for t in trials if extra.issubset(t['inputs'])),None)
            if last and (extra or changed_inputs(root,proof)) and not changed_inputs(root,dict(inputs=last['evidence'])):
                baseline={**baseline,**last['inputs']}
            row['recheck']=changed_inputs(root,dict(inputs=baseline))
            for trial in trials:
                if not extra.issubset(trial['inputs']) or not current(root,dict(source,proof=trial)):continue
                adjusted=dict(proof,inputs={**proof['inputs'],**trial['inputs']})
                if current(root,dict(source,proof=adjusted)):
                    row.pop('recheck')
                    row['replay']=trial['result']
                    break
            if 'recheck' in row:
                row['reviewReason']=((source.get('reviewReason') or '').strip() or 'A generator input changed. Compare the reviewed output before attributing any regression.') if row['recheck'] else 'Review evidence or assignment changed. Verify the original receipt.'
        row['earned']=score
    elif not valid:return None
    if score>=90:
        need(all(isinstance(proof.get(k),str) and proof[k].strip()
                 for k in ('measurement','comparison','remaining')), 'Incomplete phase review')
        need(proof.get('majorOpen') is False,'A major issue prevents handoff')
        need(len(proof['evidence'])>=2,'Include visual and measured evidence')
    return score

def analyse(doc,root,gates=()):
    root=Path(root).resolve()
    need(doc.get('schema')==1 and set(doc['levels'])=={'1','2','3'},'Expected three work levels')
    by={}
    for item in doc['items']:
        k=item['id']
        need(re.fullmatch('L[123]-[0-9]{2,}',k) and k not in by and item['level']==int(k[1]),'Invalid work ID '+k)
        need(item['status'] in STATES and type(item['tested']) is bool,k+' state')
        for attr in ('title','area','finding','next','accept'):
            need(isinstance(item[attr],str) and item[attr].strip(),k+' missing '+attr)
        for attr in ('requires','gates','evidence'):
            a=item[attr]
            need(isinstance(a,list) and all(isinstance(s,str) and s.strip() for s in a) and len(a)==len(set(a)),k+' invalid '+attr)
        need(not item['tested'] or item['evidence'],k+' lacks test findings')
        for link in item['links']:
            need(set(link)=={'label','href'} and re.fullmatch(r'(?:[a-z]+\.html|[A-Za-z0-9_-]+\.jpg|\./)(?:[?#][a-zA-Z0-9_./?=&%-]+)?',link['href']),k+' invalid link')
        by[k]=item
    need({r['level'] for r in by.values()}=={1,2,3},'Missing work level')
    assigned={g for r in by.values() for g in r['gates']}
    if gates:need(assigned==set(gates),'Unmapped requirements '+str(assigned^set(gates)))
    rows={};visiting=set()
    def visit(k):
        if k in rows:return rows[k]
        need(k in by and k not in visiting,'Missing or circular dependency '+k)
        visiting.add(k)
        source=by[k]
        row={field:source[field] for field in FIELDS}
        deps=[visit(parent) for parent in row['requires']]
        if row['status']=='verified':
            if not current(root,source) or any(r['status']!='verified' for r in deps):
                row['status']='retest'
                row['next']='Refresh the scoped proof and prerequisite checks. '+row['next']
        row['score']=stage_review(root,source,row)
        past=[p['score'] for p in source.get('reviewHistory',[]) if isinstance(p.get('score'),int)]
        row['earned']=max([row['score'] or 0,*past]) or None
        if row['score'] not in (100,None):
            row['review']={field:source['milestone'].get(field,'') for field in ('comparison','measurement','remaining')}
        rows[k]=row
        visiting.remove(k)
        return row
    items=[visit(k) for k in by]
    missing={str(i):[r['id'] for r in items if r['level']==i and (r['score'] or 0)<90] for i in range(1,4)}
    phase=next((i for i in range(1,4) if missing[str(i)]),4)
    low=set()
    for row in items:
        # A row waits only for unfinished lower-level work it depends on. Unrelated new rows hold nothing back.
        if any((rows[k]['score'] or 0)<90 and rows[k]['level']<row['level'] or k in low for k in row['requires']):low.add(row['id'])
        row['deferred']=row['id'] in low
        if row['deferred'] and row['status']=='active':row['status']='paused'
        if not row['deferred'] and row['status']=='paused':row['status']='queued'
    totals={level:dict(Counter(i['status'] for i in items if str(i['level'])==level)) for level in doc['levels']}
    achievements={str(i):sum(1 for r in items if r['level']==i and (r['earned'] or 0)>=90) for i in range(1,4)}
    return dict(achievements=achievements,schema=1,levels=doc['levels'],items=items,counts=totals,phase=phase,belowTarget=missing)

def publish(root,gates=(),write=True):
    root=Path(root)
    report=analyse(json.loads((root/'plans/work.json').read_bytes()),root,gates)
    if write:
        path=root/'atlas/work.json'
        raw=(json.dumps(report,indent=1,ensure_ascii=False)+'\n').encode()
        if not path.is_file() or path.read_bytes()!=raw:
            with NamedTemporaryFile(dir=path.parent,delete=False) as f:
                f.write(raw)
            os.replace(f.name,path)
    return report

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--item');cli.add_argument('--publish',action='store_true')
    cli.add_argument('--level',type=int,choices=(1,2,3))
    cli.add_argument('--audit-archive',action='store_true')
    args=cli.parse_args()
    if args.audit_archive:
        count=check_archive(Path.cwd(),json.loads(Path('plans/work.json').read_bytes()))
        print(count,'evidence files verified')
        raise SystemExit
    doc=publish(Path.cwd(),write=args.publish)
    if args.item:
        src=json.loads(Path('plans/work.json').read_bytes())
        rows=[r for r in doc['items'] if r['id']==args.item]
        if not rows:cli.error('Unknown work item')
        print(json.dumps(rows[0],indent=2))
        print('Scope',key(next(r for r in src['items'] if r['id']==args.item)))
    else:
        print('Current phase',doc['phase'],'Remaining by level',doc['belowTarget'])
        print(doc['counts'])
        for r in doc['items']:
            if not args.level or r['level']==args.level:print(r['id'],r['status'],r['title'])
