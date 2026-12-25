"""Rebuild and verify both full archives. Run from the workshop root."""
import json
from pathlib import Path
import sys
from hashlib import sha256
from PIL import Image

sys.path.insert(0, 'review')
import correspondence

here = Path(__file__).parent.resolve()
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
frames = here/'frames'
a = json.loads((frames/'grey.json').read_text())
grey_only = '--grey-only' in sys.argv[2:]
b = {} if grey_only else json.loads((frames/'finish.json').read_text())
for name, receipt in b.items():
    other = a[name.replace('.jpg', '-grey.jpg')]
    for k in ('view','width','height','level','atlas','roomRevision','renderer','sunDirection'):
        assert receipt[k] == other[k], (name, k)
    for f in (name, name.replace('.jpg','-grey.jpg')):
        assert sha256((frames/f).read_bytes()).hexdigest() == (a | b)[f]['image']
modes = ('grey',) if grey_only else ('grey','finish')
if '--finish-only' in sys.argv[2:]:
    modes = ('finish',)
for mode in modes:
    matches = json.loads((here/'matches.json').read_text())
    suffix = '-grey' if mode == 'grey' else ''
    for k, row in matches.items():
        row['image'] = str((frames/(row['image']+suffix+'.jpg')).relative_to(Path.cwd()))
        x, y, w, h = row['rect']
        row['rect'] = [x/1120, y/840, w/1120, h/840]
    path = out/(mode+'.json')
    path.write_text(json.dumps(matches, indent=2)+'\n')
    folder = out/mode
    correspondence.run(here/'study.png', path, folder)
    doc = correspondence.verify(folder)
    print(mode, doc['counts'])
    for cell in correspondence.CELLS:
        # In addition to the full zoom sheets, show exact pixel crops as a
        # lossless pair with neither side reduced.
        ref = Image.open(folder/'reference'/(cell+'.png')).convert('RGB')
        actual = Image.open(folder/'actual'/(cell+'.png')).convert('RGB')
        pair = Image.new('RGB', (ref.width+actual.width+8, max(ref.height,actual.height)), '#142723')
        pair.paste(ref)
        pair.paste(actual, (ref.width+8,0))
        pair.save(out/(mode+'-'+cell+'.png'))
