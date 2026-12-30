"""python cities/show-red-clay/seen.py     Takes the explorer's pictures into progress/gallery and into draft/seen.json for the reader."""
import json
import subprocess
import sys

from PIL import Image

from base import HERE
ROOT = HERE.parents[1]
for s in json.loads((HERE/'scenes.json').read_text())['scenes']:
    for i, v in enumerate(s['views'], 1):
        src = ROOT/f'work/explore/show-red-clay/pictures/{s["id"]}-{i}.jpg'; dst = HERE/f'progress/gallery/{s["id"]}-{i}.jpg'; Image.open(src).convert('RGB').save(dst, quality=84); say = lambda p: ','.join(str(q) for q in p)
        where = ['--room', v['room'], '--kind', json.loads((HERE/f'draft/rooms/{v["room"]}/furnish.json').read_text())['kind']] if v.get('room') else [f'--eye={say(v["eye"])}', f'--look={say(v["look"])}', '--origin=0,0']
        subprocess.run([sys.executable, ROOT/'tools/handover.py', 'add', 'show-red-clay', '--picture', dst.relative_to(ROOT), *where, '--what', f'{s["title"]}: {v["name"]}'], check=True, stdout=subprocess.DEVNULL)
