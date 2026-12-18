"""Record one stage review of a tracker row from a lane worktree.

Run from anywhere inside the lane checkout:
    python tools/lanes/lane_record.py L3-23 review.json [--work work/Gideon] [--site cities/gideon]

review.json:
{
 "reviewer": "Claude site review <lane>",
 "score": 90,                      # integer 0..99, be honest; <90 is allowed and useful
 "result": "stage readiness",
 "majorOpen": false,
 "measurement": "...numbers with units...",
 "comparison": "...what was compared with what, before/after, what the images show...",
 "remaining": "...named remaining polish and checks...",
 "inputs": ["src/land.py", "plans/spaces.json"],      # relative to the work folder: the generators and data that own this result
 "evidence": ["/abs/or/relative/file.json", "x.jpg"], # originals; attached by digest. >=2, measured AND visual
 "row": {                           # optional edits to the plan row BEFORE scoping
   "status": "active", "tested": true,
   "finding": "...", "next": "...",
   "evidence_add": ["one line per new tested finding"],
   "link_labels": {"x.jpg": "Stair head"}   # jpg evidence to show on the public work page
 }
}
Writes SITE/work.json (same formatting) and WORK/plans/work.json, copies evidence into
SITE/research/Physical/<ID>/ and audits the archive. Paths are relative to the checkout root.
"""
import argparse,json,shutil,subprocess,sys,hashlib
from pathlib import Path
cli=argparse.ArgumentParser(description=__doc__.split('\n')[0])
cli.add_argument('item');cli.add_argument('review',type=Path)
cli.add_argument('--work',default='work/Gideon',help='prepared work folder, relative to the checkout root')
cli.add_argument('--site',default='cities/gideon',help='tracked site folder, relative to the checkout root')
args=cli.parse_args()
top=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip())
site=top/args.work;city=top/args.site
sys.path.insert(0,str(site/'src'))
import work
item,spec=args.item,json.loads(args.review.read_text())
authored=city/'work.json'
doc=json.loads(authored.read_bytes())
row=next(r for r in doc['items'] if r['id']==item)
edits=spec.pop('row',{})
for k in ('status','tested','finding','next'):
    if k in edits:row[k]=edits[k]
for line in edits.get('evidence_add',[]):
    if line not in row['evidence']:row['evidence'].append(line)
labels=edits.get('link_labels',{})
evidence={}
for f in spec.pop('evidence'):
    rel=work.attach(site,row,f)
    evidence[rel]=Path(rel).name.split('-',1)[0]
    dest=city/'research/Physical'/item/Path(rel).name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(site/rel,dest)
    name=Path(f).name
    if name.endswith('.jpg'):
        alias=item.replace('-','')+evidence[rel][:12]+'.jpg'
        shutil.copyfile(site/rel,site/'atlas'/alias)
        if name in labels and not any(l['href']==alias for l in row['links']):
            row['links'].append(dict(label=labels[name],href=alias))
inputs={}
for rel in spec.pop('inputs'):
    inputs[rel]=hashlib.sha256((site/rel).read_bytes()).hexdigest()
review=dict(spec,scope=work.key(row),inputs=inputs,evidence=evidence)
work.record(site,row,review)
raw=json.dumps(doc,indent=2,ensure_ascii=False)+'\n'
authored.write_text(raw,encoding='utf-8')
(site/'plans/work.json').write_text(raw,encoding='utf-8')
print(work.check_archive(site,doc),'evidence files verified')
report=work.publish(site)
r=next(r for r in report['items'] if r['id']==item)
print(item,'score',r['score'],'earned',r['earned'],'status',r['status'],'recheck',r.get('recheck'))
