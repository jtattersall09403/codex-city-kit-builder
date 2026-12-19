"""Assemble a hosted copy of the field register or the 3D explorer from a built atlas.

    python tools/publish_bundle.py register --explorer-url https://…
    python tools/publish_bundle.py explorer --register-url https://… [--maps 2048]

Each bundle is a plain static folder under work/Artifacts/<name>. The host allows
only the bundle's own files, of text, script and image types, 32 MiB a file,
64 MiB or 256 files a publish and 256 MiB a version. Binary streams are therefore
served as base64 text, which the explorer decodes in transit, and the far stream
is cut into parts. The version takes what every visit needs: pages, data,
distant geometry, colour maps, then the smallest near chunks and relief maps
that fit. The rest goes to the artifact's asset store, 25 files an upload.
manifest.json lists both sets of calls. After uploading assets, save the
artifact's asset list as JSON and build again with --assets <list> to record
each address and to skip files the store already holds.
Build to a folder the publishing session may read, with --out.
Pass --since <earlier manifest.json> after a rebuild to list only changed files.
Room shells stay with the local atlas. Their raw near streams exceed the host.
"""
import argparse,base64,hashlib,json,re,shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MiB=1024*1024
FILE,BATCH,COUNT,VERSION,STORE=32*MiB,60*MiB,256,244*MiB,25
ENTRIES=500 # one version holds at most 512 files
PLAIN=re.compile(r'[A-Za-z0-9-]+')
PAGES={'register':['inspection.html','work.html','materials.html'],'explorer':['index.html']}
SEARCH={
 'register':'Field register for the Gideon city survey. It lists every survey subject and camera with its render, review and pass state, and rates each Level 1 to 3 work item against the 90% stage review. Search, filter and open a row to read its evidence. A dark table with linked work, material and stock registers.',
 'explorer':'Interactive 3D explorer of the Gideon city survey. Orbit, pan and walk the district, jump between named viewpoints, isolate kit pieces, follow sampled walking routes and check loaded texture widths. A dark full-screen WebGL scene that streams near geometry and surface maps as the camera moves.'}

def need(ok,msg):
    if not ok:raise SystemExit(msg)

def swap(text,old,new,count=None):
    """Fail loudly if a page no longer has the expected link."""
    need(text.count(old)==count if count else old in text,'Expected '+old)
    return text.replace(old,new)

def page(text,kind,links):
    """Give the hosted page its search summary and its links to the other bundle."""
    need(text.count('</title>')==1,'One title expected')
    text=text.replace('</title>','</title>\n<meta name="claude:search" content="'+SEARCH[kind]+'">')
    other=links.get('explorer')
    if kind=='register' and 'href="./"' in text:
        text=swap(text,'<a href="./">Explore the city</a>',
                  f'<a href="{other}" target="_blank" rel="noopener">Explore the city ↗</a>' if other else '',1)
    return text

def available(atlas,kind,links,extra):
    """Describe only what this bundle serves, so no control opens a missing file."""
    text=(atlas/'available.js').read_text()
    need(text.startswith('window.available=') and text.rstrip().endswith(';'),'Unexpected available.js')
    data=json.loads(text.strip()[len('window.available='):-1])
    data.update(rooms=False,roomReviews=kind=='register',gallery=False,studies=[],links=links,**extra)
    if kind=='register':data.update(stills=[],paths=False)
    return 'window.available='+json.dumps(data)+';\n'

def hosted_work(doc,links,served):
    """Point 3D links at the hosted explorer. Only a plain #name survives the host."""
    explorer=links.get('explorer')
    for row in doc['items']:
        kept=[]
        for link in row.get('links',[]):
            href=link['href']
            if href.startswith('./'):
                if not explorer:continue
                name=href[2:].lstrip('#')
                href=explorer+('#'+name if href[2:].startswith('#') and PLAIN.fullmatch(name) else '')
            elif not re.match(r'https?:',href) and re.sub(r'[?#].*','',href) not in served:continue
            kept.append(dict(link,href=href))
        row['links']=kept
    return doc

def cap(src,dest,limit):
    """Halve an oversized map in its own coding. Smaller maps are copied unchanged."""
    from PIL import Image
    with Image.open(src) as im:
        if max(im.size)<=limit:return False
        lossless=src.read_bytes()[12:16]==b'VP8L'
        im.resize((limit,limit),Image.LANCZOS).save(dest,'WEBP',lossless=lossless,quality=100 if lossless else 92,method=4,exact=True)
    return True

def text(src,dest):
    """Serve a binary file as base64 text beside its original name."""
    data=src if isinstance(src,bytes) else src.read_bytes()
    Path(str(dest)+'.txt').write_bytes(base64.b64encode(data))

def register(atlas,out,links,stock,work=None):
    if stock:PAGES['register'].append('stock.html')
    served=set(PAGES['register'])|{'index.html','work.json','scrutiny.json','room-reviews.json','materials.json','available.js'}
    # A live work record can stand in for the built one, for example while lanes are still unmerged.
    work=json.loads((work or atlas/'work.json').read_bytes())
    images=sorted({re.sub(r'[?#].*','',l['href']) for row in work['items'] for l in row.get('links',[])
                   if re.fullmatch(r'[\w.-]+\.(jpg|png)',l['href'])})
    images=[name for name in images if (atlas/name).is_file()]
    for name in PAGES['register']:
        text=page((atlas/name).read_text(),'register',links)
        (out/name).write_text(text)
        if name=='inspection.html':(out/'index.html').write_text(text)
    (out/'available.js').write_text(available(atlas,'register',links,{}))
    (out/'work.json').write_text(json.dumps(hosted_work(work,links,served|set(images)),separators=(',',':')))
    for name in ['scrutiny.json','room-reviews.json','materials.json',*images]:
        if (atlas/name).is_file():shutil.copyfile(atlas/name,out/name)
    for folder in ['stock']*stock+['previews','room-tiles']:
        if (atlas/folder).is_dir():shutil.copytree(atlas/folder,out/folder)
    first=['index.html',*PAGES['register'],'available.js','work.json','scrutiny.json','room-reviews.json','materials.json']
    return [[name for name in first if (out/name).is_file()]]

def explorer(atlas,out,links,limit):
    index=json.loads((atlas/'geometry/index.json').read_bytes())
    response=json.loads((atlas/'response.json').read_bytes())
    data=json.loads(available(atlas,'explorer',links,{})[len('window.available='):-2])
    scenes=set(re.findall(r"[{,]\"?(\w+)\"?:\s?['\"]",re.search(r'const scenes=\{.*?\};',(atlas/'main.js').read_text()).group()))
    need(len(scenes)>20,'Destination list not found')
    stills=[k for k in data['stills'] if k in scenes]
    parts={}
    far=(atlas/'city1.bin').read_bytes()
    step=21*MiB
    if len(far)>step:
        parts['city1.bin']=-(-len(far)//step)
        for i in range(parts['city1.bin']):text(far[i*step:(i+1)*step],out/f'city1.{i}.bin')
    else:text(far,out/'city1.bin')
    core=['index.html','available.js','main.js','geometry-stream.js','texture-stream.js','room-explorer.js','soil.js',
          'three.module.min.js','three.core.min.js','OrbitControls.js','RGBELoader.js','THREE-LICENSE.txt',
          'city.json','views.json','response.json','soil.json','sky.hdr','nav-collision.json','nav-render.json']
    for name in core:
        if name=='index.html':(out/name).write_text(page((atlas/name).read_text(),'explorer',links))
        elif name=='sky.hdr':text(atlas/name,out/name)
        elif name!='available.js' and (atlas/name).is_file():shutil.copyfile(atlas/name,out/name)
    data['paths']=data['paths'] and (out/'nav-render.json').is_file()
    data.update(stills=stills,parts=parts,encoding='base64',register=bool(links.get('register')))
    for name in stills:shutil.copyfile(atlas/(name+'.jpg'),out/(name+'.jpg'))
    # Short served names keep each publish list small. A content prefix stays
    # stable across rebuilds, so an unchanged chunk is never uploaded again.
    chunks=sorted({item['id'] for item in index['pieces'].values()})
    need(len({c[:8] for c in chunks})==len(chunks),'Chunk prefix collision')
    for item in index['pieces'].values():item['path']='g/'+item['id'][:8]
    for folder in ['g','geometry']:(out/folder).mkdir()
    (out/'geometry/index.json').write_text(json.dumps(index,separators=(',',':')))
    for name in chunks:text(atlas/'geometry'/(name+'.bin'),out/'g'/name[:8])
    maps=sorted({file for item in response.values() for file in item.get('mapSizes',{})})
    capped=0
    for name in maps:
        need((atlas/name).is_file(),'Missing map '+name)
        if limit and cap(atlas/name,out/name,limit):capped+=1
        else:shutil.copyfile(atlas/name,out/name)
    if capped:
        # The stream plans a cold view from these widths before it reads a header.
        for item in response.values():
            for file,width in item.get('mapSizes',{}).items():item['mapSizes'][file]=min(width,limit)
        (out/'response.json').write_text(json.dumps(response))
        data['mapLimit']=limit
    colour=[m for m in maps if not re.search(r'_[nr]\.webp$',m)]
    # Pieces lacking a distant proxy first. The district is whole before detail arrives.
    city=json.loads((atlas/'city.json').read_bytes())['pieces']
    chunks.sort(key=lambda c:min(bool(city[k]['1']) for k,item in index['pieces'].items() if item['id']==c))
    bare=sum(not all(city[k]['1'] for k,item in index['pieces'].items() if item['id']==c) for c in chunks)
    size=lambda name:(out/name).stat().st_size
    first=[n for n in [*core,'sky.hdr.txt'] if n!='available.js' and (out/n).is_file()]+sorted(p.name for p in out.glob('city1*.txt'))+['geometry/index.json']+[s+'.jpg' for s in stills]
    # Colour before relief. Then the most chunks the version can hold, pieces
    # lacking a distant proxy first. A lost asset then costs detail, not a surface.
    rest=sorted(['g/'+c[:8]+'.txt' for c in chunks],key=lambda n:(chunks.index(next(c for c in chunks if c[:8]==n[2:10]))>=bare,size(n)))
    rest+=sorted([m for m in maps if m not in colour],key=size)
    held,store,used=[],[],sum(map(size,first+colour))+64*1024
    need(used<=VERSION,'Core files exceed one version')
    room=ENTRIES-len(first)-len(colour)-1
    for name in rest:
        if used+size(name)<=VERSION and len(held)<room:held.append(name);used+=size(name)
        else:store.append(name)
    return [['available.js',*first],colour,held],store,data

def calls(names,files,limit,key):
    out,size=[[]],0
    for name in names:
        n=files[name].stat().st_size
        need(n<=FILE,f'{name} exceeds the host file limit')
        if out[-1] and (size+n>BATCH or len(out[-1])==limit):out.append([]);size=0
        out[-1].append({key:name,'path':str(files[name].resolve())});size+=n
    return [c for c in out if c]

def batches(out,order,store,since):
    """Cut the visitor's order into publish calls and list what an earlier upload lacks."""
    files={p.relative_to(out).as_posix():p for p in sorted(out.rglob('*')) if p.is_file() and p.name!='manifest.json'}
    listed=[name for group in order for name in group]
    need(len(set(listed))==len(listed) and not set(listed)&set(store),'File listed twice')
    listed+=[name for name in files if name not in set(listed)|set(store)]
    need(set(listed)|set(store)==set(files),'Listed file missing from bundle')
    digest={name:hashlib.sha256(files[name].read_bytes()).hexdigest() for name in files}
    old=since['files'] if since else {}
    fresh=[name for name in listed if old.get(name,{}).get('sha256')!=digest[name]]
    return {'files':{name:{'bytes':files[name].stat().st_size,'sha256':digest[name],'store':name in store} for name in [*listed,*store]},
            'batches':calls(fresh,files,COUNT,'as'),'remove':sorted({n for n,f in old.items() if not f.get('store')}-set(listed))}

def stored(out,store,held):
    """Match stored assets by content. Return their addresses and the uploads still due."""
    urls={a['sha256']:a['url'] for a in held}
    address,due={},[]
    for name in store:
        url=urls.get(hashlib.sha256((out/name).read_bytes()).hexdigest())
        if url:address[name]=url
        else:due.append(name)
    return address,due

def main():
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('kind',choices=sorted(PAGES))
    cli.add_argument('--atlas',type=Path,default=ROOT/'work/Gideon/atlas')
    cli.add_argument('--out',type=Path,help='Defaults to work/Artifacts/<kind>')
    cli.add_argument('--explorer-url',help='Hosted explorer, linked from the register')
    cli.add_argument('--register-url',help='Hosted register, linked from the explorer')
    cli.add_argument('--maps',type=int,default=0,help='Largest map width to serve. 0 keeps the native maps')
    cli.add_argument('--work',type=Path,help='Published work.json to serve in place of the atlas copy (register)')
    cli.add_argument('--stock',action='store_true',help='Add the Level 1 stock sheets to the register')
    cli.add_argument('--assets',type=Path,help="The artifact's saved asset list. Record addresses, skip stored files")
    cli.add_argument('--since',type=Path,help='Earlier manifest.json. Batch only new or changed files')
    args=cli.parse_args()
    need(args.maps==0 or args.maps>=256 and args.maps&args.maps-1==0,'Map limit must be a power of two')
    out=args.out or ROOT/'work/Artifacts'/args.kind
    since=json.loads(args.since.read_bytes()) if args.since else None
    if out.exists():shutil.rmtree(out)
    out.mkdir(parents=True)
    links={k:v for k,v in (('explorer',args.explorer_url),('register',args.register_url)) if v}
    held=json.loads(args.assets.read_bytes())['assets'] if args.assets else []
    store,due=[],[]
    if args.kind=='register':order=register(args.atlas,out,links,args.stock,args.work)
    else:
        order,store,data=explorer(args.atlas,out,links,args.maps)
        address,due=stored(out,store,held)
        # Until a file is stored the page asks for it beside the others, and shows distant detail.
        data['assets']=address
        (out/'available.js').write_text('window.available='+json.dumps(data)+';\n')
    report=batches(out,order,store,since)
    report['assets']=calls(due,{name:out/name for name in due},STORE,'name')
    (out/'manifest.json').write_text(json.dumps(report,indent=1))
    total=sum(f['bytes'] for f in report['files'].values())
    for name,f in report['files'].items():print(f"{f['bytes']:>10} {name}")
    print(f"{len(report['files'])} files · {total/MiB:.1f} MiB in {out}")
    for key,word in (('batches','publish'),('assets','store')):
        for i,call in enumerate(report[key]):
            print(f"{word} {i}: {len(call)} files · {sum(report['files'][f.get('as') or f['name']]['bytes'] for f in call)/MiB:.1f} MiB")
    print(f"version {sum(f['bytes'] for f in report['files'].values() if not f['store'])/MiB:.1f} MiB · store {sum(f['bytes'] for f in report['files'].values() if f['store'])/MiB:.1f} MiB, {len(due)} files due")
    if report['remove']:print('remove:',' '.join(report['remove']))

if __name__=='__main__':main()
