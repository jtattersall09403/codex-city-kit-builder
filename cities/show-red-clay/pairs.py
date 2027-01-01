"""python cities/show-red-clay/pairs.py     Each study beside our own picture of the same view, in progress/pairs, from the explorer's last pictures."""
import json

from PIL import Image

from base import HERE
ROOT = HERE.parents[1]; ST = ROOT/'docs/identities/red-clay/studies'
VIEW = {'mound-village': 'potters-hill-1', 'potters-house-inside': 'potters-hill-5', 'dye-shop': 'potters-hill-6', 'kiln': 'potters-hill-7', 'lake-wall': 'lake-wall-1', 'wall-room': 'lake-wall-6', 'buried-street': 'lake-wall-7', 'mud-mouth': 'mud-mouth-2', 'burrow': 'mud-mouth-6', 'last-room': 'mud-mouth-8', 'stormhold-foot': 'stormhold-foot-1', 'herb-house': 'stormhold-foot-6', 'stone-hall': 'stormhold-foot-7'}
out = HERE/'progress/pairs'; out.mkdir(parents=True, exist_ok=True); rows = json.loads((ST/'studies.json').read_text())
for r in rows:
    k = r['picture'][:-4]; W = Image.new('RGB', (1610, 450), (20, 20, 20))
    for i, p in enumerate((ST/r['picture'], ROOT/f'work/explore/show-red-clay/pictures/{VIEW[k]}.jpg')): W.paste(Image.open(p).convert('RGB').resize((800, 450)), (i*810, 0))
    W.save(out/f'{k}.jpg', quality=84); r['against'] = f'cities/show-red-clay/progress/pairs/{k}.jpg'
(ST/'studies.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False)+'\n')
