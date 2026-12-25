"""Independent output and minimal stage replay. Execute with python -B."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site',type=Path,default=Path('cities/thorn'))
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--stage',action='store_true',help='rebuild from the input manifest alone')
    parser.add_argument('--with-stream',action='store_true')
    args=parser.parse_args()
    report=json.loads((args.out/'report.json').read_bytes())
    for path,digest in report['inputs'].items():
        assert sha256((args.site/path).read_bytes()).hexdigest()==digest,path
    here=Path(__file__).resolve().parent
    for path,digest in report['scripts'].items():
        assert sha256((here/path).read_bytes()).hexdigest()==digest,path
    for key,view in report.get('renders',{}).items():
        path=args.out/(key+'.png')
        assert sha256(path.read_bytes()).hexdigest()==view['sha256'],key
        with Image.open(path) as image:
            assert image.size==(view['width'],view['height'])
            image.verify()
    assert len(report['roof'])==27
    assert report['annexes']['roofOverlap']<1.e-7 and len(report['annexes']['joints'])==3
    assert all(abs(v-5.72)<1.e-6 for v in report['annexes']['joints'])
    assert all(abs(r['roofTop']-6.8)<1.e-5 for name,r in report['roof'].items() if name.startswith('deck-'))
    assert report['fort']['centre']==[-245,-35] and report['fort']['separation']>60
    geometry=report['mesh']
    if args.with_stream:
        with np.load(args.out/'district-stream.npz',allow_pickle=False) as stream:
            xyz,rgb=stream['xyz'],stream['rgb']
        assert xyz.shape==(geometry['triangles'],3,3) and xyz.dtype==np.float32
        assert rgb.shape==(geometry['triangles'],3) and rgb.dtype==np.uint8
        assert sha256(xyz.tobytes()).hexdigest()==geometry['positionsSHA']
        assert sha256(rgb.tobytes()).hexdigest()==geometry['colourSHA']
        assert np.isfinite(xyz).all()
        print('stream',xyz.shape,rgb.shape)
        g=report['groups']
        deck=xyz[g['curtain, gates and harbour piers']:g['four deck annexes']].astype(float)
        for y in (-83.7,-77.2,-70.7):
            profiles=[]
            for sign in (-1,1):
                side=deck[(deck[:,:,1].mean(1)-y)*sign>.00001]
                v=side[(abs(side[:,:,1]-y)<.00001)&(side[:,:,2]>4.88001)]
                profiles.append({x:v[v[:,0]==x,2].max() for x in set(v[:,0])})
            assert len(profiles[0])==15 and profiles[0]==profiles[1]
            print('matched annex roof profile',y,len(profiles[0]),'stations')
    if args.stage:
        import expanded
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)/'site'
            for relative in report['inputs']:
                target=root/relative
                target.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(args.site/relative,target)
            assert not (root/'plan.json').exists()
            assert not (root/'atlas').exists()
            xyz,rgb,again=expanded.stream(root,field_cuts=report['fieldDisplayCutM2']>0)
            assert again['mesh']==geometry
            assert again['roof']==report['roof']
            assert again['groups']==report['groups']
            print('isolated stage replay',len(report['inputs']),'files, identical geometry and colours')
    print('verified',geometry['triangles'],'triangles, images',sorted(report.get('renders',{})))


if __name__=='__main__':
    main()
