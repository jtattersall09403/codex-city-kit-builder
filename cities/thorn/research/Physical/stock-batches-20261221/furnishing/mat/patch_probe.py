"""Test isolated mat cuts in an exact copy of the two measured hosts.
Only replace whole material streams after verifying every prior byte.
No workshop files or baseline meshes are written.
"""
from pathlib import Path
import sys,os,json,hashlib
from importlib import import_module
import numpy as np
from preflight import stock,KEY,third


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def cut(old,out,prior,candidate,profile,level,data):
    name=f'city{level}.bin'
    blob=(old/name).read_bytes()
    replacement=bytearray()
    streams=[]
    for key,piece in data['pieces'].items():
        for entry in piece[str(level)]:
            m,start,count=entry
            streams.append((start,count,key,m,entry))
    edits={}
    cursor=0
    for start,count,key,m,entry in sorted(streams):
        assert start==cursor
        cursor=start+count*32
        buf=blob[start:cursor]
        if key==KEY and m in prior and not np.array_equal(prior[m],candidate[m]):
            a=prior[m].astype('<f4',copy=False).tobytes()
            b=candidate[m].astype('<f4',copy=False).tobytes()
            print(profile,level,m,len(buf)//96,len(a)//96,len(b)//96,buf==a,flush=True)
            assert m in ('cord','lozenge'),m
            assert buf==a,(m,profile,level)
            edits[m]=dict(before=digest(a),after=digest(b),oldCount=len(a)//96,newCount=len(b)//96)
            buf=b
        entry[1:]=[len(replacement),len(buf)//32]
        replacement.extend(buf)
    assert cursor==len(blob)
    (out/name).write_bytes(replacement)
    return dict(before=digest(blob),after=digest(replacement),changed=edits)


if __name__=='__main__':
    baseline=Path(sys.argv[1])
    dest=Path(sys.argv[2])
    version=import_module(sys.argv[3])
    assert os.getenv('KEEP_BURIED')!='1'
    for profile in ('game','source'):
        folder=Path('stock')/KEY/'atlas'
        old=Path(f'{baseline}-{profile}')/folder
        out=dest/profile/folder
        out.mkdir(parents=True,exist_ok=False)
        data=json.loads((old/'city.json').read_bytes())
        report={}
        for level in (0,1):
            prior=stock(third,profile,level)
            candidate=stock(version,profile,level)
            report[str(level)]=cut(old,out,prior,candidate,profile,level,data)
        (out/'city.json').write_text(json.dumps(data,indent=1)+'\n')
        (dest/profile/'substitution.json').write_text(json.dumps(report,indent=1)+'\n')
