"""Build a small public feed from the same tested register that gates the workshop."""
from pathlib import Path
import json,sys,hashlib
here=Path(__file__).resolve().parent
city=here.parent
root=city.parents[1]
sys.path.insert(0,str(root/'review'))
import work
def load(p):return json.loads(p.read_text())
def build(site):
    doc=load(city/'work.json')
    if doc!=load(site/'plans/work.json'):raise ValueError('Prepare the current plan before publishing.')
    work.check_archive(site,doc)
    checked=work.analyse(doc,site)
    rows=checked['items']
    events=[json.loads(l) for l in (here/'history.jsonl').read_text().splitlines() if l.strip()]
    assert events and sorted(set(e['at'] for e in events))==[e['at'] for e in events]
    for e in events:
        assert e['subject'] in [r['id'] for r in rows]
        for src in [e['report'],*[a[0] for a in e['images']]]:
            if 'revision' in e:
                import re
                assert re.fullmatch('[a-f0-9]{40}',e['revision'])
            else:
                assert (city/src).resolve().is_relative_to(city) and (city/src).is_file(),src
    marks={r['id']:dict(score=r['score'],earned=r['earned'],recheck='recheck' in r) for r in rows}
    done=[r for r in rows if (r['score'] or 0)>=90 and 'recheck' not in r and r['status'] not in ('blocked','retest')]
    digest=hashlib.sha256((city/'work.json').read_bytes()).hexdigest()
    return {'schema':1,'register':digest,'current':[r['id'] for r in done],'marks':marks,'history':events}
if __name__=='__main__':
    result=build(root/'work/Tsonac')
    p=here/'live.json'
    if '--check' in sys.argv:
        if load(p)!=result: raise SystemExit('Dashboard is stale')
    else:p.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    print(len(result['current']),'of',len(result['marks']),'currently at 90%')
