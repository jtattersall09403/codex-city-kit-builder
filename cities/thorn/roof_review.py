"""Pair two registered street captures. Run from work/Thorn with CONTROL_ATLAS OUTPUT."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,argparse
import numpy as np
from PIL import Image,ImageDraw

import roof_street
from roof_street import samples,compare,capture,digest


def difference(a,b):
    # Roof-only common samples for luminance and depth. Keep gains and losses
    # at both the outer edge and interior gaps in the rush and straw batches.
    prior,current=a['mask'],b['mask']
    row=samples(a['rgb'],b['rgb'],a['depth'],b['depth'])
    row['reed']=compare(prior,current)
    row['reed']['lost']=int((prior&~current).sum())
    row['reed']['gained']=int((~prior&current).sum())
    return row


def pair(old,new,out):
    out.mkdir(parents=True,exist_ok=True)
    a,b=[json.loads((d/'index.json').read_bytes()) for d in (old,new)]
    if a['script']!=b['script'] or a['script']!=digest(Path(roof_street.__file__)):
        raise ValueError('Different capture methods')
    report=dict(script=digest(Path(__file__)),capture=a['script'],control=a['model'],
                current=b['model'],views={})
    if a['views'].keys()!=b['views'].keys():
        raise ValueError('Different camera lists')
    for i,title in enumerate(a['views']):
        before,after=a['views'][title],b['views'][title]
        if before['placements']!=after['placements']:
            raise ValueError('Edited roof locations')
        row=report['views'][title]=dict(site=before['site'],placements=before['placements'],
                                      frames={},differences={})
        pieces=[]
        for j,(name,root,info,k) in enumerate([
                ('Prior near',old,before,0),('Current near',new,after,0),
                ('Prior far',old,before,1),('Current far',new,after,1)]):
            frame=info['frames'][k]
            if not i and not j:
                w,h=frame['width'],frame['height']
                sheet=Image.new('RGB',(4*w,len(a['views'])*(h+22)),'#172624')
                pen=ImageDraw.Draw(sheet)
            if (frame['width'],frame['height'])!=(w,h) or any(
                    frame[n]!=before['frames'][0][n] for n in ('view','sunDirection','renderer')):
                raise ValueError('Camera or renderer changed')
            row['frames'][name]=frame
            with np.load(root/(title+str(k)+'.npz')) as file:
                pic=dict(file)
            pieces.append(pic)
            pen.text((j*w+6,i*(h+22)+4),title+' / '+name)
            sheet.paste(Image.fromarray(pic['rgb']),(j*w,i*(h+22)+22))
        for m,n,name in [(0,1,'nearEdit'),(2,3,'farEdit'),(0,2,'priorSwitch'),(1,3,'currentSwitch')]:
            row['differences'][name]=difference(pieces[m],pieces[n])
    sheet.save(out/'roof-street.jpg',quality=93,subsampling=0)
    report['image']=digest(out/'roof-street.jpg')
    (out/'roof-street.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with TemporaryDirectory() as tmp:
        old,new=Path(tmp)/'old',Path(tmp)/'new'
        capture(args.control,old)
        capture(Path('atlas'),new)
        pair(old,new,args.output)
