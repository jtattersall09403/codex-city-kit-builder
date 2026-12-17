"""Compare every decoded Skyrim diffuse mip with a linear-light source pyramid.

    python tools/colour_audit.py work/Gideon --only setts wash --with-spec --out paving.json
    python src/colour_audit.py . --dds Data/textures/MyKit --only leafcards

RGB errors include all channels. On a cutout the visible subset follows the
actual GREATER 127 test. Report coverage changes separately because artists may
deliberately preserve thin features as coverage falls. No engine filtering.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
if __package__:
    from . import bc3_audit as bc
else:
    import bc3_audit as bc


# IEC 61966-2-1. Never import a generator or reduce a decoded or rounded mip.
_x=np.arange(256)/255
LINEAR=np.where(_x<=.04045,_x/12.92,((_x+.055)/1.055)**2.4).astype('f')


def srgb(field):
    return 255*np.where(field<=.0031308,12.92*field,1.055*field**(1/2.4)-.055)


class Errors:
    def __init__(self):
        self.hist=np.zeros(256,'i8')
        self.srgb=self.linear=0.

    def add(self,display,light):
        self.hist+=np.bincount(np.rint(np.abs(display)).astype('u1').ravel(),minlength=256)
        self.srgb+=np.sum(display*display,dtype='d')
        self.linear+=np.sum(light*light,dtype='d')

    def report(self):
        n=int(self.hist.sum())
        if not n:
            return dict(texels=0)
        return dict(texels=n//3,srgbRMS=bc.rounded(np.sqrt(self.srgb/n)),
                    linearRMS=bc.rounded(np.sqrt(self.linear/n)),
                    p95Byte=int(np.searchsorted(self.hist.cumsum(),.95*n)))


def measure(image,mips,mask=None):
    """Stream native rows in bands and retain only the next linear reference."""
    if image.width!=image.height or (mask is not None and mask.size!=image.size):
        raise ValueError('Expected square source and matching optional alpha')
    for level,decoded in enumerate(mips):
        w=image.width>>level
        if w<1 or decoded.shape!=(w,w,4):
            raise ValueError('Unexpected decoded dimensions')
        if w>1:
            target=np.empty((w//2,w//2,3),'f')
            if mask is not None:
                coverage=np.empty((w//2,w//2),'f')
        overall=Errors()
        visible=Errors()
        lost=gained=0
        for i in range(0,w,128):
            j=min(w,i+128)
            rect=0,i,w,j
            if not level:
                native=np.asarray(image.crop(rect).convert('RGB'))
                ideal=LINEAR[native]
            else:
                ideal=field[i:j]
                native=srgb(ideal)
            if w>1:
                target[i//2:j//2]=bc.halve(ideal)
            rgb=decoded[i:j,:,:3]
            display=rgb.astype('f')-native
            light=LINEAR[rgb]-ideal
            overall.add(display,light)
            alpha=decoded[i:j,:,3]
            if mask is None:
                if np.any(alpha!=255):
                    raise ValueError(f'Unexpected BC1 transparency at mip {level}')
                continue
            raw=np.asarray(mask.crop(rect).convert('L'),dtype='f') if not level else base[i:j]
            if w>1:
                coverage[i//2:j//2]=bc.halve(raw)
            passed=alpha>127
            reference=raw>=127.5
            lost+=np.count_nonzero(reference & ~passed)
            gained+=np.count_nonzero(passed & ~reference)
            visible.add(display[passed],light[passed])
        if w>1:
            field=target
            if mask is not None:
                base=coverage
        row=dict(level=level,width=w,overall=overall.report())
        if mask is not None:
            row.update(visible=visible.report(),lost=int(lost),gained=int(gained))
        yield row


def material(folder,dds,key):
    if Path(key).name!=key or key in ('','.','..'):
        raise ValueError('Expected material name')
    src=folder/(key+'.png')
    mask=folder/(key+'_a.png')
    path=dds/(key+'.dds')
    cut=mask.is_file()
    with Image.open(src) as image:
        chain=bc.unpack(path,image.width,b'DXT5' if cut else b'DXT1')
        if cut:
            with Image.open(mask) as matte:
                rows=list(measure(image,chain,matte))
        else:
            rows=list(measure(image,chain))
    files=[src,path]+([mask] if cut else [])
    return dict(format='BC3' if cut else 'BC1',sha256={p.name:bc.digest(p) for p in files},mips=rows)


def audit(root,dds=None,only=None,with_spec=False):
    folder=root/'materials'
    dds=dds or root/'Data/textures/Argonia/Gideon'
    keys=only or json.loads((folder/'index.json').read_bytes())
    profiles=bc.profiles() if with_spec else {}
    data={}
    skipped=[]
    for key in sorted(set(keys)):
        if key=='silt' and not only and not (dds/'silt.dds').exists():
            skipped.append(key)
            continue
        row=material(folder,dds,key)
        if with_spec:
            row['normalSpec']=bc.material(folder,dds,key,profiles[key],32)
        data[key]=row
        print(key,row['mips'][0]['overall'],file=sys.stderr,flush=True)
    return dict(schema=1,source=str(folder.resolve()),dds=str(dds.resolve()),skipped=skipped,
                notes=['RMS per RGB component versus unrounded linear-light mip averages. Linear range 0–1 and sRGB range 0–255. p95Byte uses nearest rank on rounded absolute sRGB errors.',
                       'Cutouts report decoded alpha >127 and pixels lost or gained versus raw box-filtered alpha >=127.5, including deliberate coverage adjustments.',
                       'Optional normalSpec uses bc3_audit with 32 sampled blocks per axis for motion. Angles in degrees and specular mask errors in byte codes.'],
                materials=data)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path,nargs='?',default=Path('.'))
    cli.add_argument('--dds',type=Path)
    cli.add_argument('--only',nargs='+')
    cli.add_argument('--with-spec',action='store_true',help='Include the companion BC3 normal and specular audit')
    cli.add_argument('--out',type=Path,help='new JSON file, default stdout')
    args=cli.parse_args()
    if args.out and args.out.exists():
        cli.error('Output file already exists')
    result=json.dumps(audit(args.root,args.dds,args.only,args.with_spec),separators=(',',':'),allow_nan=False)
    if args.out:
        with args.out.open('x') as stream:
            stream.write(result+'\n')
    else:
        print(result)
