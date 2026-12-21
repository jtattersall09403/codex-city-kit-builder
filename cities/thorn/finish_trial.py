"""Emit private DDS pairs for Thorn, or audit them against the original maps.

From work/Thorn run python src/finish_trial.py SCRATCH --emit then
python src/finish_trial.py SCRATCH --audit. SCRATCH must be a private
directory. Use --part 0 2 and --part 1 2 for disjoint parallel batches.
"""
import argparse
from contextlib import chdir
import json
from pathlib import Path

from PIL import Image

import bc3_audit
import colour_audit
import finish


def check(folder,dds,k):
    colour=colour_audit.material(folder,dds,k)
    data=bc3_audit.material(folder,dds,k,finish.profiles[k],12)
    motion=[]
    for a,b in zip(colour['mips'],data['mips'],strict=True):
        if a['width']!=b['width'] or a['level']!=b['level']:
            raise ValueError(('different chains',k))
        sweeps=b['motion']
        peak=lambda name:max(sweeps[d][name] for d in ('alongX','alongY'))
        motion.append([a['width'],a['overall'],b['overall']['p95'],b['overall']['maskRMS'],
                       b['expectedMeanAmplitude'],b['decodedMeanAmplitude'],
                       peak('differenceRMS'),peak('stepDifferenceRMS'),sweeps['texels']])
    return dict(files={**colour['sha256'],**data['sha256']},profile=data['profile'],levels=motion)


def run(root,temp,emit,start,step):
    if not 0<=start<step:
        raise ValueError('bad partition')
    folder=root/'materials'
    keys={finish.substrate(k) for d in [root/'atlas',*(root/'atlas/rooms').glob('*/atlas')]
          for p in json.loads((d/'city.json').read_bytes())['pieces'].values()
          for cut in ('0','1') for k,o,n in p[cut] if n}
    def size(k):
        with Image.open(folder/(k+'.png')) as im:
            return im.width,k
    temp.mkdir(parents=True,exist_ok=True)
    output=temp/'results'
    output.mkdir(exist_ok=True)
    with chdir(temp):
        if (temp/'materials').resolve()!=folder:
            try:
                (temp/'materials').symlink_to(folder,target_is_directory=True)
            except FileExistsError:
                if (temp/'materials').resolve()!=folder:
                    raise
        import dds
        for k in sorted(keys,key=size)[start::step]:
            if emit:
                for normal in (False,True):
                    dds.emit(k,normal)
            else:
                data=check(folder,dds.out,k)
                (output/(k+'.json')).write_text(json.dumps(data,allow_nan=False))
                print(k,data['levels'][0],flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('scratch',type=Path)
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument('--emit',action='store_true')
    group.add_argument('--audit',action='store_true')
    cli.add_argument('--part',type=int,nargs=2,default=(0,1))
    args=cli.parse_args()
    run(Path.cwd(),args.scratch.resolve(),args.emit,*args.part)
