"""Preserve the original overflow experiment code and reproduce its receipts.

Keep this script and its helper files in the published evidence directory. The
live stock paths are deliberately verified before staging them under the
historical import names. Run from the initialized workshop's root in game
profile. --out must be a new external directory; nothing in the repo is changed.
"""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PROOF=HERE/'results'
RECEIPT=json.loads((PROOF/'coupon.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--out',type=Path,required=True);a.add_argument('--images',action='store_true');a.add_argument('--repo',type=Path,help='Explicit initialized repo root if replaying from an external evidence directory')
    a.add_argument('--sections',action='store_true');a.add_argument('--integrated',action='store_true')
    a.add_argument('--compare',action='store_true',help='Replay two compact correspondence archives from published source images')
    opts=a.parse_args();out=opts.out.resolve()
    ROOT=opts.repo.resolve() if opts.repo else next(p for p in [HERE,*HERE.parents] if (p/'AGENTS.md').is_file() and (p/'kits/thornmarsh').is_dir())
    KIT=ROOT/'kits/thornmarsh';WORK=ROOT/'work/Thorn';MKT=ROOT/'cities/thorn/workshop/market';DESIGN=ROOT/'cities/thorn'
    assert (ROOT/'AGENTS.md').is_file()
    out.mkdir(parents=True,exist_ok=False)
    if not opts.compare:
        for file in ('market_cistern.py','market_overflow.py','cistern_court.py','market_flags.py'):
            f=KIT/file
            if file in RECEIPT['sources']:assert sha(f)==RECEIPT['sources'][file],f'Current stock differs: {file}; use checkpoint sources for historical reproduction'
            shutil.copyfile(f,out/file)
    for file in ('probe_overflow.py','section.py','add_views.py','seal.py','match.py','validate.py','default_court.py','replay.py','matches.json','study.jpg'):
        shutil.copyfile(HERE/file,out/file)
    assert sha(out/'probe_overflow.py')==RECEIPT['sources']['probe_overflow.py']
    result=out/'results';result.mkdir()
    env={**os.environ,'KIT_PROFILE':'game','SOIL_PLAN':str(DESIGN/'soil.json')}
    env['PYTHONPATH']=os.pathsep.join(str(p) for p in [out,MKT,WORK/'src',KIT,ROOT/'kits/core',ROOT/'review',*env.get('PYTHONPATH','').split(os.pathsep)] if p)
    def run(file,*args):
        subprocess.run([sys.executable,str(out/file),*map(str,args)],cwd=ROOT,env=env,check=True)
    if opts.compare:
        for file in ('integrated.json','detail.json'):
            shutil.copyfile(PROOF/file,result/file)
        for file in PROOF.glob('*.jpg'):shutil.copyfile(file,result/file.name)
        run('match.py')
    else:
        for args in ([],['--alternate']):
            run('probe_overflow.py','--out',result,*args)
        run('seal.py')
        if opts.sections:run('section.py')
        if opts.integrated:
            run('probe_overflow.py','--out',result,'--integrated',*(['--images'] if opts.images else []))
            if opts.images:run('add_views.py')
        print('Measured outputs in',result)
if __name__=='__main__':main()
