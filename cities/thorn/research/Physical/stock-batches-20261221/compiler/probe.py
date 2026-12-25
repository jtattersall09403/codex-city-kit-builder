"""One isolated binding process. Emit a digest of every returned array."""
from time import perf_counter
import contextlib, hashlib,io,json,os,sys
from pathlib import Path
import numpy as np
import tooling

def run():
    builds=[]
    def hook(name,args):
        if name=='subprocess.Popen' and '-o' in args[1]:builds.append(1)
    sys.addaudithook(hook)
    t=perf_counter()
    lib=tooling.library()
    duration=perf_counter()-t
    assert lib is tooling.library()
    with contextlib.redirect_stdout(io.StringIO()) as out:tooling.selftest()
    hashes={}
    def save(tag,v):
        h=hashlib.sha256()
        for item in v:
            x=np.asarray(item)
            h.update(str((x.shape,x.dtype)).encode())
            h.update(x.tobytes())
        hashes[tag]=h.hexdigest()
    p=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,.24]],dtype='f')[[0,1,2,0,2,3]]
    v=np.zeros((len(p),8),'f')
    v[:,:3]=p
    v[:,5]=1
    v[:,6:]=p[:,:2]
    v[3:,6:]+=1.5
    for fn in (tooling.courses,tooling.profiles):
        a=fn(v,.031,.162)
        save(fn.__name__,[a])
    save('ribbons',[tooling.profiles(v,.03,.16,ribbons=True)])
    us,ids=tooling.identify(a)
    save('identify',[us,ids,*tooling.identify(a[:,:3].astype(float))])
    delta=np.zeros_like(us)
    delta[np.argmin(np.linalg.norm(us-[.51,.51,0],axis=1)),2]=.4
    passes=tooling.displace(a,delta[ids],ids)
    save('displace',[passes,a])
    tooling.smooth(a,ids=ids)
    save('smooth',[a])
    print(json.dumps(dict(compiles=len(builds),seconds=round(duration,6),selftest=out.getvalue().strip(),
                          cached=Path(lib._name).is_file(),hashes=hashes,
                          result=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest())))

if __name__=='__main__':run()
