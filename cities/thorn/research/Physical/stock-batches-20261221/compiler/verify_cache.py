"""Run in a trusted private directory. Never pre-populate a shared cache."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,shutil,statistics
from tempfile import TemporaryDirectory

here=Path(__file__).resolve().parent
probe=here/'probe.py'

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check(original,trial,base):
    tmp=base/'cache'
    out={}
    def job(src,root):
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',TMPDIR=str(base),
                 PYTHONPATH=str(src),KIT_SAMPLING_CACHE=str(root or ''))
        return subprocess.Popen([sys.executable,'-B',str(probe)],cwd=base,env=env,
                                text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    def wait(job,invalid=False):
        stdout,stderr=job.communicate(timeout=240)
        if invalid:
            assert job.returncode and not stdout
            return stderr.splitlines()[-1]
        assert job.returncode==0,(job.returncode,stderr)
        return json.loads(stdout)

    out['inputs']={'original':digest(original/'tooling.py'),'candidate':digest(trial/'tooling.py'),
                   'source':digest(original/'sampling.cpp'),'probe':digest(probe)}
    assert digest(trial/'sampling.cpp')==out['inputs']['source']
    for k in ('shared','link','real'):
        if k!='link':(base/k).mkdir(mode=0o700)
    (base/'link').symlink_to(base/'real',target_is_directory=True)
    (base/'shared').chmod(0o755)
    for root in ('shared','link','../relative'):
        out[root]=wait(job(trial,base/root),True)
    assert not list((base/'real').iterdir()) and not list((base/'shared').iterdir())
    out['uncached']=wait(job(original,None))
    race=[job(trial,tmp) for i in range(4)]
    samples=[wait(p) for p in race]
    assert sum(x['compiles'] for x in samples)==1 and all(x['cached'] for x in samples)
    out['race']=[dict(compiles=x['compiles'],seconds=x['seconds']) for x in samples]
    out['hits']=[]
    for i in range(4):
        x=wait(job(trial,tmp))
        assert x['compiles']==0 and x['cached']
        samples.append(x)
        out['hits'].append(x['seconds'])
    out['hitMedian']=statistics.median(out['hits'])
    lib,=tmp.glob('*.so')
    receipt,=tmp.glob('*.sha256')
    assert receipt.read_text()==digest(lib)
    out['binary']=digest(lib)
    # Simulate a truncated file in the private directory after a cold build.
    lib.chmod(0o600)
    lib.write_bytes(b'partial')
    x=wait(job(trial,tmp))
    assert x['compiles']==1 and digest(lib)==receipt.read_text()
    samples.append(x)
    out['repairSeconds']=x['seconds']
    # The temporary test copy is not part of the kit. Keep the path fixed.
    src=trial/'sampling.cpp'
    src.write_bytes(src.read_bytes()+b'\nextern "C" int revision_check(){return 2;}\n')
    x=wait(job(trial,tmp))
    assert x['compiles']==1 and len(list(tmp.glob('*.so')))==2
    samples.append(x)
    out['sourceChangeSeconds']=x['seconds']
    assert all(x['hashes']==out['uncached']['hashes'] and
               x['selftest']==out['uncached']['selftest'] for x in samples)
    out['matchingProcesses']=len(samples)
    return out

if __name__=='__main__':
    old,new,parent=[Path(x).resolve() for x in sys.argv[1:]]
    if not __debug__:raise RuntimeError('Enable assertions')
    with TemporaryDirectory(dir=parent) as scratch:
        root=Path(scratch)
        trial=root/'trial'
        trial.mkdir()
        for f in ('tooling.py','sampling.cpp'):shutil.copyfile(new/f,trial/f)
        result=check(old,trial,root)
    print(json.dumps(result,indent=2))
