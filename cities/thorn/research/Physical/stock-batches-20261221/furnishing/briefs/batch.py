"""Build or validate a proposal ledger. The default mode checks the existing file."""
import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CITY = 'cities/thorn/'
BRIEF = CITY+'research/Physical/wall-use-20261221/README.md'
SOURCES = [BRIEF, CITY+'blocks/district.json', CITY+'authority/assignments.json',
           CITY+'integration/native-inventory.json', CITY+'items.json', CITY+'plan.json']

# Methods describe reusable construction, not fully fitted wall objects.
BASIS = {
    'peg': ('adapt', 'blackwood/homestead.rack', 'Change bracket pitch and root depth to match measured posts.'),
    'board': ('adapt', 'core/worked.timber', 'Bed replaceable strips on framing and measure the loaded aisle.'),
    'hook': ('adapt', 'blackwood/smithy.hook_rail', 'Test exposed tips, extraction and reach from the permitted side.'),
    'rail': ('adapt', 'core/worked.handrail', 'Check end bearing, free span and wet or moving loads.'),
    'cleat': ('missing', 'blackwood/fittings.bitt', 'Develop wall cleat and test line path and pull direction.'),
    'ledge': ('adapt', 'blackwood/homestead.craft', 'Fit knees and profile. Probe support strips, overhead and pickup path.'),
    'incision': ('missing', 'core/fabric.Fabric.slab', 'Design shallow relief in the host surface and compare grazing light.'),
    'finish': ('adapt', 'materials/dres_wash.recipe', 'Check substrate, loss and maintained wash. No projecting stock.'),
    'lining': ('missing', 'core/fabric.Fabric.loft', 'Profile lining to the curve. Prove drainage or heat separation.'),
    'case': ('missing', 'thornmarsh/dres_ledger_shelf.stock', 'Match opening angle and insertion path. No inert inventory surrogate.'),
    'niche': ('missing', 'core/worked.arc', 'Measure residual masonry and avoid cutting through party walls.'),
    'basin': ('missing', 'core/metalstock.cast', 'Prove bed, drain, material limits and removable tray clearance.'),
    'back': ('missing', 'core/worked.timber', 'Backs stay separate from native use and wake volumes.'),
    'slat': ('adapt', 'core/worked.timber', 'Prove air gap, framing contacts and intended visibility.'),
    'comb': ('missing', 'blackwood/fibre_stock.strand', 'Test tine attachment, removal cone and snag clearance.'),
    'strap': ('adapt', 'core/metalstock.strap', 'Match bearing hardware. Textile ties need their own tension test.'),
    'cloth': ('adapt', 'blackwood/fibre_stock.woven_drop', 'Check back face, tension, framed support and routes at maximum sag.'),
    'vent': ('missing', 'core/fabric.Fabric.loft', 'Measure actual light and privacy through the high opening.'),
    'shutter': ('missing', 'core/metalstock.pin', 'Hold fixed until hinge, stops, swing, clearance and native state are proven.'),
    'mirror': ('missing', 'core/metalstock.pin', 'Verify both mounts, reflection response and glare.'),
    'net': ('missing', 'blackwood/fibre_stock.strand', 'Test full loaded envelope over the standing and sleeping routes.'),
    'tally': ('stock', 'thornmarsh/dres_tally.tally', 'DresTallyMat. Verify plate and turn contact, sill, cord and approach.'),
}
# One fitted context and one unseen use or variation. No substitution rights.
BATCH = {
 'DockCupRail': ('DockTavern','Canal24Return1','Compare cup removal with a basket at full wet depth.'),
 'CanalWrapRail': ('Canal01','MothBarracks','Check a wet threshold wrap against a bunk-end equipment load.'),
 'KeepBeltRail': ('OldKeepReturn1','TwoLanterns','Short spool board as a domestic alternative, without guard marks.'),
 'HideDryingBar': ('HideStore','Canal03Return1','Compare batten-backed hides with a free span between returns.'),
 'UlvarysSkid': ('Ulvarys','MothBond','Check patrolled stack edges against guard-only confiscation storage.'),
 'GrainRubBoard': ('GuildGranary','Canal18','Compare dry aisle abrasion with a wet, removable splash course.'),
}
CONTEXT = {
 'Riana': ['DresReadingCounter','DresLedgerShelf'],
 'Ulvarys': ['DresLedgerCounter','DresLedgerShelfNarrow','DresLedgerShelfCompact'],
 'Canal25': ['DresLedgerCounter','DresTallyMat'],
}

def require(ok, why):
    if not ok: raise ValueError(why)

def unique(rows,key):
    q={r[key]:r for r in rows}
    require(len(q)==len(rows),'duplicate '+key)
    return q

def decode(p):
    def pairs(items):
        d=dict(items)
        require(len(d)==len(items),'duplicate JSON key')
        return d
    return json.loads(p.read_bytes(),object_pairs_hook=pairs)

def sha(p):return sha256(p.read_bytes()).hexdigest()

def functions(root):
    result={}
    parsed={}
    for family,(state,spec,need) in BASIS.items():
        stem,*names=spec.split('.')
        path='kits/'+stem+'.py'
        if path not in parsed:
            text=(root/path).read_text()
            parsed[path]=(text.splitlines(),ast.parse(text))
        lines,obj=parsed[path]
        for name in names:
            hits=[n for n in obj.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name]
            require(len(hits)==1,'unknown operator '+spec)
            obj=hits[0]
        result[family]=dict(state=state,operator=path+'#'+'.'.join(names),
                            methodDigest=sha256('\n'.join(lines[obj.lineno-1:obj.end_lineno]).encode()).hexdigest(),test=need)
    return result

def stock_context(root):
    """Read dimensions from source constants without importing or generating geometry."""
    out={}
    for file in ('dres_fittings','dres_ledger_shelf','dres_tally'):
        path='kits/thornmarsh/'+file+'.py'
        tree=ast.parse((root/path).read_bytes())
        attrs={n.targets[0].id:n.value for n in tree.body
               if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
        def literal(n):
            return ast.literal_eval(attrs[n.id] if isinstance(n,ast.Name) else n)
        def put(key,**fields):
            require(key not in out,'duplicate stock')
            out[key]=dict(source=path,digest=sha(root/path),**fields)
        require(any(isinstance(n,ast.FunctionDef) and n.name=='makers' for n in tree.body),'missing stock provider')
        if file=='dres_tally':
            put(literal(attrs['KEY']),plateDatums=literal(attrs['PLATES']),attachment='wall')
        else:
            sizes=attrs['SIZES']
            for k,v in zip(sizes.keys,sizes.values):
                dims=literal(v) if file=='dres_fittings' else (literal(v),literal(attrs['DEPTH']),literal(attrs['TOP']))
                put(literal(k),nominalMetres=list(dims),attachment='floor')
    require(set(out)=={k for row in CONTEXT.values() for k in row},'unclassified stock')
    return json.loads(json.dumps(out))

def assemble(root):
    require(decode(HERE/'sources.json')=={p:sha(root/p) for p in SOURCES} | {'directions.txt':sha(HERE/'directions.txt')},
            'source drift, review the changed inputs and reconcile the mapping')
    district,authority,inventory,items,plan=[decode(root/p) for p in SOURCES[1:]]
    roles=unique(authority['records'],'id')
    portals=unique(inventory['portals'],'host')
    references=unique(inventory['references'],'id')
    plots=district['plots']
    require(authority['source']==inventory['gameMain'],'authority revision')
    require(len(references)==159 and len(portals)==53,'native scope')
    require(plan['schema']=='thorn-district-v1' and 'buildings' not in plan,'district only')
    require({t['fills'] for t in items['spaces']['HomeThorn_Ulvarys']['things']}=={'letter chest','factor strongbox'},'Ulvarys containers')
    require(all(r['binding']['status']=='unresolved' and r['runtime']=='outstanding' for r in references.values()),'binding changes')
    walls={}
    for line in (root/BRIEF).read_text().splitlines():
        if not line.startswith('| `'):continue
        key,desc,exclusion=(v.strip() for v in line.strip('|').split('|'))
        key=key.strip('`')
        require(key not in walls and desc and exclusion,'wall line '+key)
        walls[key]=(desc,exclusion)
    expected=(set(plots)|set(portals)|{'SaltriceQueen'})-{'GatePier'}
    require(set(walls)==expected and len(walls)==68,'brief coverage')
    proposals={v[0]:k for k,v in BATCH.items()}
    held={v[1]:k for k,v in BATCH.items()}
    require(len(held)==len(proposals)==6 and not (held.keys()&proposals.keys()),'test split')
    require((proposals.keys()|held.keys())<=expected,'unknown context')
    cases={}
    for line in (HERE/'directions.txt').read_text().splitlines():
        key,labels,variant,*proposed=line.split('|')
        require(key in walls and key not in cases and variant,'bad direction '+key)
        require(proposed==([proposals[key]] if key in proposals else []),'proposed key '+key)
        families=labels.split(',')
        require(len(families)==len(set(families)) and set(families)<=BASIS.keys(),'unknown family '+key)
        host=plots[key]['role'] if key in plots else key
        require(host in roles and host!='GatePier','unknown host '+host)
        if key in plots:require(key in portals[host]['plotParts'],'wrong parent '+key)
        cases[key]=dict(host=host,part='conditional return' if key!=host else 'host',
                        style=plots[key]['style'] if key in plots else 'vessel' if key=='SaltriceQueen' else 'fort',
                        families=families,variant=variant,brief=walls[key][0],exclusion=walls[key][1],
                        proposal=proposals.get(key),heldBackFor=held.get(key))
    require(set(cases)==expected,'missing part')
    hosts={}
    for host in sorted({v['host'] for v in cases.values()}):
        role=roles[host]
        refs=[r for r in references.values() if r['target']['host']==host]
        hint='QueenHold' if host=='SaltriceQueen' else portals[host]['intendedRoom']
        require(all(r['site']==role['site'] and r['target']['roomHint'] in (None,hint) for r in refs),'target drift '+host)
        hosts[host]=dict(site=role['site'],roomHint=hint,scope=role['scope'],operator=role['operator'],
                         contextOnly=CONTEXT.get(host,[]),nativeExclusions={r['id']:r['kind'] for r in refs})
    require(len(hosts)==53 and len(cases)==68,'host coverage')
    require(set(CONTEXT)<=hosts.keys(),'unknown stock context')
    return dict(schema=1,stockContext=stock_context(root),scope='Proposed wall variants. No room, native selection, ownership, occupied pose or acceptance granted.',
                source=decode(HERE/'sources.json'),gameMain=inventory['gameMain'],families=functions(root),
                proposals={k:dict(context=a,heldBack=b,comparison=t,state='proposed only') for k,(a,b,t) in BATCH.items()},
                hosts=hosts,cases=cases)

def verify(root,manifest):
    expected=assemble(root)
    same(manifest,expected)
    return expected

def same(manifest,expected):
    # Keep false, zero, strings and null distinct.
    require(json.dumps(manifest,sort_keys=True,allow_nan=False)==json.dumps(expected,sort_keys=True,allow_nan=False),
            'manifest disagrees with resolved sources or test split')

if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('root',type=Path)
    cmd.add_argument('--write',action='store_true')
    args=cmd.parse_args()
    out=HERE/'batch.json'
    if args.write:out.write_text(json.dumps(assemble(args.root),ensure_ascii=False,indent=1)+'\n')
    result=verify(args.root,decode(out))
    print(len(result['hosts']),'hosts,',len(result['cases']),'directions,',len(result['proposals']),'proposed trials')
    print(Counter(f['state'] for f in result['families'].values()))
    print(Counter(k for h in result['hosts'].values() for k in h['nativeExclusions'].values()))
