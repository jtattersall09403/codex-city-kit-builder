"""Run from any working directory. Work products live outside the authored source tree."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
OUT=WORK/'Gideon'
CACHE=WORK/'scratch'
SITE=ROOT/'cities/gideon'
FOLDERS=['kits/core','kits/blackwood','kits/materials','targets/skyrim-se','targets/skyrim-argonia',
         'cities/gideon','review','viewer','skills/authoring']
def run(*args,where=OUT):
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
    env.pop('PROJECT_SITE',None)
    print('+',*args,flush=True)
    subprocess.run(args,cwd=where,check=True,env=env)
def prepare():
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
    (OUT/'sources.json').write_text(json.dumps(files,indent=2))
    for src,dest in [('examples','plans'),('cities/gideon/research','Review'),('viewer/web','atlas')]:
        shutil.copytree(ROOT/src,OUT/dest,dirs_exist_ok=True)
    for asset in SITE.glob('*.json'):
        if asset.name not in ('plan.json','views.json'):shutil.copyfile(asset,OUT/'plans'/asset.name)
    for name in ('plan.json','views.json'):shutil.copyfile(SITE/name,OUT/'survey'/name)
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
        run('git','init',str(path))
        run('git','fetch','--depth','1',url,rev,where=path)
        run('git','checkout','--detach','FETCH_HEAD',where=path)
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=path,text=True).strip()!=rev:
        raise ValueError(f'Unexpected revision of {path}. Preserve it and provide the pinned dependency.')
def run_task(args):
    prepare()
    if args.task=='prepare':return
    if args.task=='plan':return plan(args.input)
    if args.task=='assets':return sources()
    if args.task in ('build','maps'):
        for m in ('ancient','fibre','cobbles','exposure','glazier','heartwood','finish'):
            run(sys.executable,'src/'+m+'.py')
        if args.task=='maps':return
    if args.task in ('build','survey'):
        for m in ('build','surveycams','craftcams','quality','fit_test','recipes','verify_recipes'):
            run(sys.executable,'src/'+m+'.py')
        shutil.copyfile(OUT/'survey/views.json',OUT/'atlas/views.json')
        run(sys.executable,'src/viewer_manifest.py')
    if args.task=='review':
        checkout('recast','https://github.com/recastnavigation/recastnavigation.git','6dc1667f580357e8a2154c28b7867bea7e8ad3a7')
        run('bash','src/recast.sh')
        run('bash','src/review.sh')
    if args.task=='transfer':
        if not (WORK/'project/newworld/story/data/db/place.jsonl').is_file():raise SystemExit('See docs/argonia.md for the downstream project path.')
        checkout('nifly','https://github.com/ousnius/nifly.git','108d7d6168aae5dbbc4bd7169b70fbdc8fa5f515')
        run('bash','src/compile.sh')
        run(sys.executable,'src/dds.py')
        run('bash','src/transfer.sh')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('task',choices=['prepare','plan','assets','maps','build','survey','review','transfer'])
    cli.add_argument('--input',type=Path,default=ROOT/'examples/trades.json')
    run_task(cli.parse_args())
