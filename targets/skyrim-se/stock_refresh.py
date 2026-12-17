"""Rebuild selected base material recipes in isolation, through full DDS readback.

Run from a prepared site's root. Default output retains only audit records.
Supply --keep to retain the new maps, metadata and game files as a separate
overlay. The command never replaces the original site.
"""
from pathlib import Path
from contextlib import chdir
from tempfile import TemporaryDirectory
import argparse,json,os,hashlib
from PIL import Image
import finish,native_maps,surface_bake
CHOICES=('freestone','ivory','basalt','leaf','amber','glaze','madder','shadow','moss','ashlar','flags')

def run(out,names,keep=False):
    out=Path(out).resolve()
    keys=set(names or CHOICES)
    if not keys.issubset(CHOICES):raise ValueError(sorted(keys-set(CHOICES)))
    if out.exists():raise FileExistsError(out)
    if int(os.getenv('SIZE',2048))!=2048:raise ValueError('These registered fields use 2048')
    import base_fields
    if base_fields.meta or base_fields.N!=2048:raise ValueError('Use a fresh process with 2K base sheets')
    out.mkdir(parents=True)
    results={}
    normals={}
    original=json.loads(Path('materials/index.json').read_bytes())
    for k in sorted(set(original)-keys):
        with Image.open('materials/'+k+'_n.png') as im:
            normals[k]=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
    def consume(k,*args):
        if k in results:raise ValueError('Duplicate material '+k)
        with TemporaryDirectory(dir=out) as path,chdir(out if keep else path):
            for d in ['materials','atlas','Review']:Path(d).mkdir(exist_ok=True)
            base_fields.out(k,*args)
            finish.bake(k)
            if k in original and original[k][0]!=base_fields.meta[k][0]:
                raise ValueError('Changed physical repeat '+k)
            with Image.open('materials/'+k+'_n.png') as im:
                normals[k]=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
            proof=surface_bake.ensure([k])
            channels={}
            for suffix in ('','_n','_r'):
                for d,ext in [('materials','.png'),('atlas','.webp')]:
                    file=Path(d)/(k+suffix+ext)
                    with Image.open(file) as im:
                        im.load()
                        if im.size!=(2048,2048):raise ValueError((file,im.size))
                    channels[str(file)]=surface_bake._digest(file)
            (out/(k+'.json')).write_text(json.dumps(proof,indent=1)+'\n')
            results[k]=dict(profile=base_fields.meta[k],files=channels,bytes=proof['mipBytes'])
    base_fields.generate(keys,consume)
    if set(results)!=keys:raise ValueError('Missing recipe')
    shared=native_maps.check_shared_relief(normals)
    if keep:
        (out/'materials/index.json').write_text(json.dumps({**original,**base_fields.meta},indent=1)+'\n')
    result=dict(keys=results,shared=shared,normalHashes=normals,kept=keep)
    (out/'complete.json').write_text(json.dumps(result,indent=1)+'\n')
    return result

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    cli.add_argument('keys',nargs='*')
    cli.add_argument('--keep',action='store_true')
    args=cli.parse_args()
    run(args.out,args.keys,args.keep)
