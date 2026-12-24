"""Run from any working directory. Work products live outside the authored source tree.

Every task builds one site folder (default cities/gideon) into one work folder (default work/Gideon).
A second city passes --site cities/NAME [--out work/NAME]: its folder supplies the site modules and data."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
OUT=WORK/'Gideon'
CACHE=WORK/'scratch'
SITE=ROOT/'cities/gideon'
def kit_config(site):
    """A site selects zero or more local construction libraries and an optional driver."""
    import re
    manifest=site/'kit.json'
    cfg=json.loads(manifest.read_text()) if manifest.exists() else {'libraries':['blackwood']}
    libs=cfg.get('libraries')
    if not isinstance(libs,list) or any(not isinstance(k,str) or not re.fullmatch('[a-z][a-z0-9_-]*',k)
            or k in ('core','materials') or not (ROOT/'kits'/k).is_dir()
            or (ROOT/'kits'/k).resolve().parent!=ROOT/'kits' for k in libs) or len(set(libs))!=len(libs):
        raise ValueError(f'{manifest}: expected distinct library names under kits/')
    folders=cfg.get('sourceFolders',[])
    if (not isinstance(folders,list) or any(
            not isinstance(folder,str) or not re.fullmatch(r'[a-z][a-z0-9_-]*(?:/[a-z][a-z0-9_-]*)*',folder)
            or not (site/folder).is_dir() or (site/folder).resolve()!=site.resolve()/folder
            for folder in folders) or len(set(folders))!=len(folders)):
        raise ValueError(f'{manifest}: expected distinct sourceFolders inside the site')
    driver=cfg.get('driver')
    if driver is not None and (not isinstance(driver,str) or not re.fullmatch('[a-z][a-z0-9_]*',driver)
            or not any((site/path/(driver+'.py')).is_file() for path in ['',*folders])):
        raise ValueError(f'{manifest}: missing site driver')
    return cfg

def source_folders(site):
    config=kit_config(site)
    local=site.relative_to(ROOT).as_posix()
    return ['kits/core',*('kits/'+k for k in config['libraries']),'kits/materials',
            'targets/skyrim-se','targets/skyrim-argonia',local,
            *(local+'/'+folder for folder in config.get('sourceFolders',[])),
            'review','viewer','skills/authoring']

FOLDERS=source_folders(SITE)
def configure(site=None,out=None):
    """Select afresh even when multiple sites are built by the same process."""
    global SITE,OUT
    site=Path(site) if site is not None else ROOT/'cities/gideon'
    if not site.is_absolute():site=(ROOT/site) if (ROOT/site).is_dir() else ROOT/'cities'/site
    site=site.resolve()
    if not (site/'plan.json').is_file():raise SystemExit(f'{site} has no plan.json: not a site folder')
    if ROOT not in site.parents:raise SystemExit(f'{site} must be a tracked folder of this repository')
    FOLDERS[:]=source_folders(site)
    SITE=site
    OUT=Path(out).resolve() if out is not None else WORK/site.name.capitalize()
    return SITE,OUT
def namespace(site=None):
    """The site's transfer namespace: plan.json "namespace", else the site folder name, lower case.

    It names the downstream place whose anchor the transfer uses, the reservation IDs and the mesh
    folder Data/meshes/Argonia/<Namespace>. cities/gideon gives gideon."""
    import re
    site=Path(site or SITE)
    plan=json.loads((site/'plan.json').read_text())
    name=str(plan.get('namespace',site.name) if isinstance(plan,dict) else site.name).lower()
    if not re.fullmatch('[a-z][a-z0-9-]*',name):raise SystemExit(f'{site}: namespace {name!r} must be letters, digits and hyphens')
    return name
def run(*args,where=None,**extra):
    if where is None:where=OUT
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',**extra)
    env.pop('PROJECT_SITE',None)
    # fabric.site_plan falls back to this folder in a source checkout.
    env['CITY_SITE']=str(SITE)
    print('+',*args,flush=True)
    subprocess.run(args,cwd=where,check=True,env=env)
def when(data,*args):
    """Run a site check only when the work folder holds the data it measures, and say so when it does not."""
    if (OUT/data).exists():return run(*args)
    print('skip',Path(args[1]).stem+':','this site has no',data,flush=True)
def work_images(archive):
    """Use work.attach digest aliases at every level and keep earlier public names."""
    images={}
    for file in sorted(archive.glob('L[123]-??/*.jpg')):
        prefix=file.parent.name.replace('-','')
        digest,separator,_=file.name.partition('-')
        hashed=separator and len(digest)==64 and all(c in '0123456789abcdef' for c in digest)
        alias=prefix+(digest[:12]+'.jpg' if hashed else file.name)
        if alias in images and images[alias].read_bytes()!=file.read_bytes():
            raise ValueError(f'Conflicting review images for {alias}')
        images[alias]=file
    return images
def prepare():
    owner=OUT/'sources.json'
    if owner.is_file():
        # Staged paths identify the original site even after a workshop reorganisation.
        owners={Path(f).parent for f in json.loads(owner.read_text()).values() if f.startswith('cities/')}
        if any(not path.is_relative_to(SITE.relative_to(ROOT)) for path in owners):
            raise ValueError(f'{OUT} already belongs to {sorted(owners)}')
    CACHE.mkdir(parents=True,exist_ok=True)
    for d in ('atlas','survey','src','materials','Review','plans','Data'):
        (OUT/d).mkdir(parents=True,exist_ok=True)
    files={}
    for folder in FOLDERS:
        for source in sorted((ROOT/folder).iterdir()):
            if source.suffix not in ('.py','.cpp','.sh','.md') or source.name=='README.md':continue
            if source.name in files:raise RuntimeError('source name collision '+source.name)
            files[source.name]=str(source.relative_to(ROOT))
            shutil.copyfile(source,OUT/'src'/source.name)
    # The light kit is a package: a site's own code asks it for floors under drawn ground and for the walk checks.
    shutil.copytree(ROOT/'kits/core/lite',OUT/'src/lite',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    # So are the shared sheet recipes, which paint this kit's plaster.
    shutil.copytree(ROOT/'kits/core/sheets',OUT/'src/sheets',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('bc3_audit.py','colour_audit.py'):
        files[name]='tools/'+name
        shutil.copyfile(ROOT/files[name],OUT/'src'/name)
    if owner.exists():
        for old in json.loads(owner.read_text()).keys()-files.keys():
            if Path(old).name==old:(OUT/'src'/old).unlink(missing_ok=True)
    (OUT/'sources.json').write_text(json.dumps(files,indent=2))
    for src,dest in [(ROOT/'examples','plans'),(SITE/'research','Review'),(ROOT/'viewer/web','atlas')]:
        # A new site may have no research archive yet.
        if src.is_dir():shutil.copytree(src,OUT/dest,dirs_exist_ok=True)
    if (SITE/'terrain').is_dir():
        shutil.copytree(SITE/'terrain',OUT/'survey/terrain',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    # Expose just the linked public images. The archive also holds local measurement logs.
    for alias,file in work_images(OUT/'Review/Physical').items():
        shutil.copyfile(file,OUT/'atlas'/alias)
    for asset in SITE.glob('*.json'):
        if asset.name not in ('plan.json','views.json'):shutil.copyfile(asset,OUT/'plans'/asset.name)
    for name in ('plan.json','views.json'):shutil.copyfile(SITE/name,OUT/'survey'/name)
    if (OUT/"plans/work.json").is_file():run(sys.executable,"src/work.py","--publish")
def plan(path):
    sys.path.insert(0,str(OUT/'src'))
    from compose import compile_plan
    from collections import Counter
    rows=compile_plan(json.loads(Path(path).read_text()))
    counts=Counter(r[0] for r in rows)
    print(json.dumps({'placements':len(rows),'parts':counts},indent=2))
    return rows
def sources():
    table=json.loads((ROOT/'tools/dependencies.json').read_text())
    for name,spec in table.items():
        file=OUT/'atlas'/name
        if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest()!=spec['sha256']:
            tmp=file.with_suffix('.part')
            run('curl','--fail','--location','--retry','2','--output',str(tmp),spec['url'])
            if hashlib.sha256(tmp.read_bytes()).hexdigest()!=spec['sha256']:raise ValueError(name)
            tmp.replace(file)
    shutil.copyfile(OUT/'atlas/sky.hdr',OUT/'materials/sky.hdr')
def checkout(name,url,rev):
    path=CACHE/name
    if not path.exists():
        # A standalone walk can be the first operation in a new checkout.
        CACHE.mkdir(parents=True,exist_ok=True)
        run('git','init',str(path),where=CACHE)
        run('git','fetch','--depth','1',url,rev,where=path)
        run('git','checkout','--detach','FETCH_HEAD',where=path)
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=path,text=True).strip()!=rev:
        raise ValueError(f'Unexpected revision of {path}. Preserve it and provide the pinned dependency.')
def site_sources(root=ROOT):
    """Use the identical portable source set for a build and its handoff."""
    names=set()
    for folder in FOLDERS:
        if folder.startswith('cities/'):continue
        for source in sorted((root/folder).iterdir()):
            if source.suffix not in ('.py','.cpp'):continue
            if source.name in names:raise ValueError('duplicate source '+source.name)
            names.add(source.name)
            yield source

def new_site(args):
    import tempfile
    if not args.output or not args.input:
        raise SystemExit('new-site requires --input PLAN and --output NEW_FOLDER')
    destination=args.output.resolve()
    if destination.exists():raise FileExistsError(destination)
    if args.reference:
        import reference
        reference.verify(args.reference.resolve())
    if args.walk and not os.environ.get('RECAST'):
        checkout('recast','https://github.com/recastnavigation/recastnavigation.git','6dc1667f580357e8a2154c28b7867bea7e8ad3a7')
    # Stage pure source only. No prepared plans, district geometry, world
    # coordinates, survey, or prior city's textures are needed to make a mesh.
    CACHE.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as work:
        stage=Path(work)
        (stage/'src').mkdir()
        (stage/'materials').mkdir()
        for source in site_sources():
            shutil.copyfile(source,stage/'src'/source.name)
        shutil.copyfile(args.scales or ROOT/'kits/materials/scales.json',stage/'materials/index.json')
        flags=['--walk'] if args.walk else []
        if args.interiors:flags+=['--interiors']
        if getattr(args,'fired_roofs',False):flags+=['--fired-roofs']
        if args.reference:flags+=['--reference',str(args.reference.resolve())]
        run(sys.executable,'src/settlement.py',str(args.input.resolve()),str(destination),*flags,where=stage)
        # The same packing plan and budget gate as a city review, with kit defaults or the site's own plans/pack.json.
        run(sys.executable,str(stage/'src/pack.py'),'--check','--anchor','0','0',where=destination)
        # Door pairs, route walks, seating, curtain, open band and water checks, each when the site holds its data.
        run(sys.executable,str(stage/'src/site_checks.py'),'.',where=destination)
def stream_exterior():
    """Install a verified manifest last so open tabs can finish previous requests."""
    import tempfile
    folder=OUT/'atlas/geometry'
    with tempfile.TemporaryDirectory(dir=CACHE) as temp:
        trial=Path(temp)/'geometry'
        run(sys.executable,'src/web_geometry.py','atlas','--output',str(trial))
        run(sys.executable,'src/web_geometry.py','atlas','--output',str(trial),'--verify')
        folder.mkdir(exist_ok=True)
        for piece in trial.glob('*.bin'):
            os.replace(piece,folder/piece.name)
        os.replace(trial/'index.json',folder/'index.json')

def run_task(args):
    if args.task=='new-site':return new_site(args)
    if kit_config(SITE).get('driver')=='thorn_district':
        if args.task=='transfer':
            raise SystemExit('Thorn is an offline district study. No accepted game placement set exists.')
        # Never overlay a new district on a staged city, game tree or viewer.
        from itertools import chain
        retired=('atlas/city*.bin','atlas/city.json','atlas/rooms','atlas/geometry',
                 'atlas/views.json','atlas/nav-*.json','atlas/response.json','atlas/available.js',
                 'Data/meshes/*','packed','ProjectDraft','LOD','burial.json','survey/claims.json',
                 'survey/roads.json','survey/fleet.json','survey/layout.json','survey/placements.json',
                 'Review/registration.json')
        stale=next(chain.from_iterable(OUT.glob(pattern) for pattern in retired),None)
        if stale is not None:
            raise SystemExit(f'Existing site output at {stale}. Use a clean --out for the new district.')
    prepare()
    if args.task=='prepare':return
    driver=kit_config(SITE).get('driver')
    if driver and args.task in ('plan','build','survey','interiors','review'):
        if args.input:raise SystemExit('A site driver uses its own survey/plan.json')
        if not (OUT/'materials/index.json').exists():
            shutil.copyfile(ROOT/'kits/materials/scales.json',OUT/'materials/index.json')
        return run(sys.executable,'src/'+driver+'.py',args.task,SITE_NAMESPACE=namespace())
    if args.task=='plan':return plan(args.input or ROOT/'examples/trades.json')
    if args.task=='assets':return sources()
    if args.task in ('build','maps'):
        for m in ('ancient','fibre','cobbles','exposure','glazier','heartwood','kiln','native_large','plasterwork','signpaint','finish'):
            if m=='finish':run(sys.executable,'src/grey_oak.py','--ends')
            run(sys.executable,'src/'+m+'.py')
        if args.task=='maps':return
    if args.task in ('build','survey'):
        for m in ('build','surveycams','craftcams','quality','signfit'):
            run(sys.executable,'src/'+m+'.py')
        when('survey/fleet.json',sys.executable,'src/waterline.py')
        for m in ('fit_test','recipes','verify_recipes'):
            run(sys.executable,'src/'+m+'.py')
        when('plans/toll-walk.json',sys.executable,'src/aproncheck.py','plans/toll-walk.json')
        shutil.copyfile(OUT/'survey/views.json',OUT/'atlas/views.json')
        run(sys.executable,'src/finish.py')
        run(sys.executable,'src/native_maps.py')
        stream_exterior()
        if (OUT/'atlas/rooms/index.json').exists():run(sys.executable,'src/daylight.py')
        run(sys.executable,'src/soiling.py')
        run(sys.executable,'src/viewer_manifest.py')
    if args.task=='interiors':
        checkout('recast','https://github.com/recastnavigation/recastnavigation.git','6dc1667f580357e8a2154c28b7867bea7e8ad3a7')
        run(sys.executable,'src/interiors.py')
        folder=OUT/'atlas/rooms'
        import tempfile
        with tempfile.TemporaryDirectory(dir=CACHE) as td:
            stage=Path(td)/'rooms'
            run(sys.executable,'src/roomset.py',str(stage))
            run(sys.executable,'src/roomcheck.py',str(stage),'--out','Review/roomcheck','--strict')
            run(sys.executable,'src/clearance.py',str(stage),'--strict','--base-mm','3','--out','Review/clearance.json')
            # Every load door, hatch and gallery casement walked from the street and from the room.
            run(sys.executable,'src/door_pairs.py',str(stage),'--out','Review/door-pairs.json','--strict')
            states=OUT/'plans/occupancy-states.json'
            if states.is_file():
                # Report only: the extra gate, seat and actor conditions each named shell records.
                run(sys.executable,'src/room_occupancy.py',str(stage),'--only',*json.loads(states.read_text()),
                    '--states',str(states),'--output','Review/occupancy-states.json')
            # A sight proof belongs only to a shell whose record gives a quiet and a direct route.
            if any('stealth' in json.loads(r.read_text()).get('routes',{}) for r in stage.glob('*/room.json')):
                run(sys.executable,'src/watchproof.py',str(stage),'--terrain','atlas','--out','Review/WatchProof.json')
            when('survey/fleet.json',sys.executable,'src/vesselfit.py','--rooms',str(stage),'--strict')
            previous=None
            if folder.exists():
                run(sys.executable,'src/room_review.py')
                previous=Path(tempfile.mkdtemp(prefix='previous-',dir=CACHE))/'rooms'
                folder.rename(previous)
            try:stage.rename(folder)
            except Exception:
                if previous:previous.rename(folder)
                raise
            run(sys.executable,'src/daylight.py')
            run(sys.executable,'src/room_review.py')
            run(sys.executable,'src/soiling.py')
            run(sys.executable,'src/viewer_manifest.py')
    if args.task=='review':
        checkout('recast','https://github.com/recastnavigation/recastnavigation.git','6dc1667f580357e8a2154c28b7867bea7e8ad3a7')
        run('bash','src/recast.sh')
        run('bash','src/review.sh')
        stream_exterior()
    if args.task=='transfer':
        if not (WORK/'project/newworld/story/data/db/place.jsonl').is_file():raise SystemExit('See docs/argonia.md for the downstream project path.')
        checkout('nifly','https://github.com/ousnius/nifly.git','108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515')
        run('bash','src/compile.sh')
        run(sys.executable,'src/dds.py')
        # --site cities/NAME stages under NAME: the anchor, reservation IDs and mesh folder follow it.
        run('bash','src/transfer.sh',PACK='0' if args.modular else '1',SITE_NAMESPACE=namespace())
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--site',type=Path,help='site folder, a name under cities/ or a path (default cities/gideon)')
    cli.add_argument('--out',type=Path,help='work folder (default work/<Site>, work/Gideon for Gideon)')
    cli.add_argument('task',choices=['prepare','plan','new-site','assets','maps','build','survey','interiors','review','transfer'])
    cli.add_argument('--input',type=Path)
    cli.add_argument('--output',type=Path)
    cli.add_argument('--reference',type=Path)
    cli.add_argument('--scales',type=Path)
    cli.add_argument('--walk',action='store_true')
    cli.add_argument('--interiors',action='store_true')
    cli.add_argument('--modular',action='store_true',
                     help='transfer only. Keep one mesh per piece for editing and skip packing.')
    cli.add_argument('--fired-roofs',action='store_true',
                     help='new-site with KIT_PROFILE=game only. Use fired ceramic on supported distant roofs.')
    args=cli.parse_args()
    if args.fired_roofs and args.task!='new-site':cli.error('--fired-roofs requires new-site')
    if args.modular and args.task!='transfer':cli.error('--modular requires transfer')
    configure(args.site,args.out)
    run_task(args)
