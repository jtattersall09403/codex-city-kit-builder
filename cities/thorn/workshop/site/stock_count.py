"""Find the minimum exact packed stock for a fixed plan, including room-local assets.

From a prepared working folder run python src/stock_count.py. A definition is
interchangeable only if materials, ordered draw batches, both binary cuts,
collision and sockets match. Placement, context and source key are independent.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

def read(path):
    return json.loads(path.read_bytes())

def fingerprint(part, streams):
    # Byte offsets are packer details. Include batch identities and sizes so two
    # coincident surfaces with different shaders or draw breaks never alias.
    h=sha256()
    h.update(json.dumps([part['hulls'],part['sockets']],sort_keys=True,separators=(',',':')).encode())
    for level,stream in enumerate(streams):
        batches=part[str(level)]
        h.update(json.dumps([[m,n] for m,_,n in batches],separators=(',',':')).encode())
        for material,start,n in batches:
            if start%32 or n%3 or n<0 or start<0:raise ValueError('invalid batch')
            stream.seek(start)
            data=stream.read(n*32)
            if len(data)!=n*32:raise ValueError('short batch')
            h.update(data)
    return h.hexdigest()

def category(k):
    for prefix,name in [('ReedBank','bank batch'),('MarshCrown','woodland'),('LaneW','paving cut'),('Painter_','mooring cut'),('GrainCut','curtain cut'),
                        ('TmFort','fort facing'),('TmMoth','fort facing'),('TmGaol','fort facing'),
                        ('Moth','fort shell and yard'),('Tm','house and warehouse'),('Land','survey')]:
        if k.startswith(prefix):return name
    return 'other exterior'

def measure(root):
    atlas=root/'atlas'
    rooms=read(atlas/'rooms/index.json')
    table={'outside':atlas}
    for room in rooms.values():
        table[room['shell']]=atlas/'rooms'/room['shell']/'atlas'
    used=Counter()
    classes=defaultdict(list)
    exterior=set()
    types=Counter()
    for cell,folder in table.items():
        model=read(folder/'city.json')
        count=Counter(r[0] for r in model['layout'])
        if set(count)!=set(model['pieces']):raise ValueError('dead or missing key',cell)
        with (folder/'city0.bin').open('rb') as near,(folder/'city1.bin').open('rb') as far:
            for key,part in model['pieces'].items():
                fp=fingerprint(part,(near,far))
                classes[fp].append([cell,key,count[key]])
                used[fp]+=count[key]
                if cell=='outside':
                    exterior.add(fp)
                    types[category(key)]+=1
    # Each class needs a representative. These witnesses give a lower bound
    # equal to the constructive upper bound of keeping one member per class.
    return dict(scope='Exact packed assets in this plan. Draw order and local frame fixed. No redesign, material substitution, mesh merging, scale or approximate fitting.',
                includesSurveyLand=True,roomAtlases=len(table)-1,exteriorKeysByType=dict(types),
                exteriorMinimum=len(exterior),additionalInteriorMinimum=len(set(used)-exterior),
                totalMinimum=len(classes),rawDefinitions=sum(map(len,classes.values())),
                placements=used.total(),singletonClasses=sum(n==1 for n in used.values()),
                witnesses={k:dict(placementsLostIfRemoved=used[k],members=v) for k,v in sorted(classes.items())})

if __name__=='__main__':
    report=measure(Path.cwd())
    print({k:v for k,v in report.items() if k!='witnesses'})
    Path('Review/stock-count.json').write_text(json.dumps(report,indent=1)+'\n')
