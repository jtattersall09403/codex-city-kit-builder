"""Run with python -B wash_parity.py /path/to/workshop >wash-parity.json.

Compare 512 diagnostic recipes against 33ab6587 in fresh temporary directories.
The baseline must be available through git. The candidate includes local edits.
No prepared site, shared maps, or existing test output is read or overwritten.
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path

BASE = '33ab6587cc3b688c1060ed5ff6cf45c038dffc73'
FILES = ['core/surface_core.py']+['materials/'+s+'.py' for s in
         ('surfaces','base_fields','material_cuts','mossbed','forgeskin','gilt')]
KEYS = ('dreslime','dresochre')


def digest(b):
    return hashlib.sha256(b).hexdigest()


def run(folder):
    # Import the fresh copy of each recipe. Hash arrays before WebP compression.
    os.chdir(folder)
    sys.path.insert(0,str(folder))
    import numpy as np
    import surface_core as core
    import runpy
    from contextlib import redirect_stdout
    hashes, png = {},{}
    emit = core.out
    def output(k,rgb,h,tint,scale=2,spec=34,color=None):
        stamp = hashlib.sha256()
        for field in (rgb,h,tint,scale,spec,color):
            if field is None:
                stamp.update(b'None')
            else:
                a = np.asarray(field)
                stamp.update(str((a.dtype.str,a.shape)).encode())
                stamp.update(a.tobytes())
        hashes[k] = stamp.hexdigest()
        if k in KEYS:
            emit(k,rgb,h,tint,scale,spec,color)
            for suffix in ('','_n'):
                path = Path('materials')/(k+suffix+'.png')
                png[path.name] = digest(path.read_bytes())
    core.out = output
    with redirect_stdout(sys.stderr):
        runpy.run_path('surfaces.py')
    return dict(recipes=hashes,rng=core.rng.bit_generator.state,diagnosticPNG=png,
                diagnosticMetadata=core.meta)


def compare(root):
    def old(file):
        return subprocess.check_output(['git','-C',str(root),'show',BASE+':kits/'+file])
    before = {p:old(p) for p in FILES}
    after = {p:(root/'kits'/p).read_bytes() for p in FILES+['materials/dres_wash.py']}
    report = dict(base=BASE,sourceSHA256={k:{p:digest(b) for p,b in src.items()}
                                        for k,src in [('base',before),('candidate',after)]})
    def call(src,recipes,error=False):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ('plans','materials','atlas'):
                (folder/name).mkdir()
            for name,data in src.items():
                if name in ('core/surface_core.py','materials/material_cuts.py'):
                    if data.count(b'(2048,4096)')!=1:
                        raise ValueError('Review isolated size guard in '+name)
                    data = data.replace(b'(2048,4096)',b'(512,2048,4096)')
                (folder/Path(name).name).write_bytes(data)
            if recipes is not None:
                (folder/'plans/kit.json').write_text(json.dumps({'materialRecipes':recipes}))
            proc = subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--child',str(folder)],
                cwd=folder,env=dict(os.environ,SIZE='512',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'),
                capture_output=True,text=True)
            if error:
                if (proc.returncode==0 or 'invalid optional materialRecipes' not in proc.stderr
                        or any((folder/'materials').iterdir()) or any((folder/'atlas').iterdir())):
                    raise ValueError(('bad material manifest accepted or wrote output',recipes))
                return
            if proc.returncode:
                raise RuntimeError(proc.stderr)
            return json.loads(proc.stdout)
    ref = report['legacyBase'] = call(before,['gilt'])
    for name,recipes in [('Gideon',None),('legacy',['gilt']),('optIn',['gilt',*KEYS])]:
        seen = report[name] = call(after,recipes)
        compare_keys = set(ref['recipes'])-({'gilt'} if recipes is None else set())
        additions = set(KEYS) if name=='optIn' else set()
        if set(seen['recipes'])!=compare_keys|additions or seen['rng']!=ref['rng']:
            raise ValueError((name,'keys or random stream changed'))
        if any(seen['recipes'][k]!=ref['recipes'][k] for k in compare_keys):
            raise ValueError((name,'existing recipe changed'))
        if additions:
            if len(set(seen['diagnosticPNG'].values()))!=4:
                raise ValueError('Expected two independent colour and normal pairs')
            if any(seen['diagnosticMetadata'][k][:2]!=[3.6,38] for k in KEYS):
                raise ValueError('Interior chart changed')
        print(name,len(compare_keys),'common recipe arrays and RNG identical',file=sys.stderr,flush=True)
    for bad in (['dreslime','dreslime'],['dresochre',1],'dreslime'):
        call(after,bad,error=True)
    report['invalidManifestsRejected']=3
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--child',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    print(json.dumps((run if args.child else compare)(args.root.resolve()),indent=1))
