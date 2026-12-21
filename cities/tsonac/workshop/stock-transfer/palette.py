"""Build and verify complete pairs from the stock's exact material inputs."""
from contextlib import chdir
from tempfile import TemporaryDirectory
from pathlib import Path
import argparse
import json
import hashlib
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/d) for d in ('kits/core','kits/materials','targets/skyrim-se','tools')]
import finish
import sse_readback
from PIL import Image


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def check_pair(base,name):
    receipt={}
    for suffix,codec in [('.dds','DXT1'),('_n.dds','DXT5')]:
        path=base/(name+suffix)
        meta=sse_readback.texture(path)
        size=meta['width']
        if (size not in (2048,4096) or size!=meta['height'] or
                len(meta['mipBytes'])!=size.bit_length() or meta['codec']!=codec):
            raise ValueError(('Wrong map or mip chain',name,suffix,meta))
        if receipt and receipt['size']!=size:
            raise ValueError(('Mismatched pair',name))
        with Image.open(path) as image:
            image.load()
            if image.size!=(size,size):
                raise ValueError('Image dimensions disagree with DDS header')
        receipt['size']=size
        receipt[codec]=digest(path)
    return receipt


def inputs(src,name):
    if not name.isidentifier() or name not in finish.profiles or name.endswith('_n'):
        raise ValueError('Unknown surface '+name)
    return [digest(src/(name+s+'.png')) for s in ('','_n','_r')]


def read(folder,dest):
    src=folder.resolve()/'materials'
    dest=dest.resolve()
    names=json.loads((src/'index.json').read_bytes())
    output={}
    for name in names:
        expected=json.loads((dest/(name+'.json')).read_bytes())
        row=dict(source=inputs(src,name),**check_pair(dest,name))
        if row!=expected:
            raise ValueError(('Changed texture',name))
        output[name]=row
    return output


def build(folder,dest):
    src=folder.resolve()/'materials'
    dest=dest.resolve()
    names=json.loads((src/'index.json').read_bytes())
    dest.mkdir(parents=True,exist_ok=False)
    # dds imports its output directory at module initialisation.
    with TemporaryDirectory(dir=dest.parent) as tmp:
        root=Path(tmp)
        (root/'materials').symlink_to(src.resolve(),target_is_directory=True)
        with chdir(root):
            import dds
            for name in names:
                before=inputs(src,name)
                for normal in (False,True):
                    dds.emit(name,normal)
                result=check_pair(dds.out,name)
                for suffix in ('.dds','_n.dds'):
                    path=dds.out/(name+suffix)
                    path.replace(dest/path.name)
                (dest/(name+'.json')).write_text(json.dumps(dict(source=before,**result)))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('stock',type=Path)
    cli.add_argument('destination',type=Path)
    args=cli.parse_args()
    build(args.stock.resolve(),args.destination.resolve())
