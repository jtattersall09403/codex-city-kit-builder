"""Reopen one complete comparison from this evidence folder without stored duplicates.

Run from the workshop root. Supply review-20261221 or fit-20261221 and a new
output directory. The triptychs keep every reference and actual pixel.
"""
from pathlib import Path
import argparse
import json
import sys
from PIL import Image

sys.path.insert(0, str(Path('work/Thorn/src').resolve()))
import correspondence


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('review',choices=['review-20261221','fit-20261221','stone-20261221','stone-20261221/hook','bay-20261221','tally-20261221'])
    cli.add_argument('destination',type=Path)
    args = cli.parse_args()
    folder = Path(__file__).resolve().parent/args.review
    study = (folder.parent if args.review.startswith('review') or args.review.endswith('/hook') else folder)/'study.png'
    dest = args.destination
    dest.mkdir(exist_ok=False,parents=True)
    cases = {}
    for key in ('grey','finish'):
        matches = folder/('matches-grey.json' if key=='grey' else 'matches.json')
        rows = correspondence.parse(matches.read_text())
        for row in rows.values():
            row['image']=str(folder/row['image'])
        manifest = dest/(key+'.json')
        manifest.write_text(json.dumps(rows,indent=2))
        correspondence.run(study,manifest,dest/key)
        cases[key]=correspondence.verify(dest/key)['cells']
    for cell in correspondence.CELLS:
        grey,finish = (cases[k][cell] for k in ('grey','finish'))
        for field in ('feature','studyBox','actualBox'):
            if grey[field] != finish[field]:
                raise ValueError((cell,field))
        tiles = [dest/'grey'/grey['referenceTile']['file'],
                 dest/'grey'/grey['actualTile']['file'],
                 dest/'finish'/finish['actualTile']['file']]
        images = [Image.open(p).convert('RGB') for p in tiles]
        line = Image.new('RGB',(sum(im.width+4 for im in images),max(im.height for im in images)))
        x=0
        for im in images:
            line.paste(im,(x,0))
            x+=im.width+4
        line.save(dest/(cell+'.png'))
    print('Twelve native triptychs prepared. Inspect every pair before review.')


if __name__=='__main__':
    main()
