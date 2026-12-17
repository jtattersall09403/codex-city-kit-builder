"""The durable work list lives in plans/work.json. Tests never close an issue.

Run from a built site. Print one item with --item L1-05. Refresh the public
projection with --publish. Private proof paths stay in the working copy.
"""
import argparse,hashlib,json,os,re
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

STATES={'queued','active','retest','blocked','verified'}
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
            need(set(link)=={'label','href'} and re.fullmatch(r'(?:[a-z]+\.html|[A-Za-z0-9]+\.jpg|\./)(?:[?#][a-zA-Z0-9_./?=&%-]+)?',link['href']),k+' invalid link')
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
        rows[k]=row
        visiting.remove(k)
        return row
    items=[visit(k) for k in by]
    totals={level:dict(Counter(i['status'] for i in items if str(i['level'])==level)) for level in doc['levels']}
    return dict(schema=1,levels=doc['levels'],items=items,counts=totals)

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
    args=cli.parse_args()
    doc=publish(Path.cwd(),write=args.publish)
    if args.item:
        src=json.loads(Path('plans/work.json').read_bytes())
        rows=[r for r in doc['items'] if r['id']==args.item]
        if not rows:cli.error('Unknown work item')
        print(json.dumps(rows[0],indent=2))
        print('Scope',key(next(r for r in src['items'] if r['id']==args.item)))
    else:
        print(doc['counts'])
        for r in doc['items']:
            if not args.level or r['level']==args.level:print(r['id'],r['status'],r['title'])
