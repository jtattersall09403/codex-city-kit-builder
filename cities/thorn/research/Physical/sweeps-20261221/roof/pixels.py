from hashlib import sha256
from pathlib import Path
from PIL import Image
import json
import numpy as np

def pixels(path):
    with Image.open(path) as img:
        return np.asarray(img.convert('RGB'))

root=Path(__file__).resolve().parent
blocks=root.parents[3]/'blocks'
for key in ['massing','eastern']:
    original=blocks/(key+'.png')
    print(key, 'original',sha256(original.read_bytes()).hexdigest())
    base=pixels(original)
    for variant in ['ordinary','second']:
        image=root/variant/(key+'.png')
        arr=pixels(image)
        assert arr.shape==base.shape
        equal=(arr==base).all(axis=2)
        print(variant,sha256(image.read_bytes()).hexdigest(),arr.shape[:2],f'{equal.sum()}/{equal.size} pixels identical',round(100*equal.mean(),3),'%')
for label in ['first','second']:
    data=(root/'merchant-full'/(label+'.png')).read_bytes()
    assert sha256(data).hexdigest()==json.loads((root/'merchant-full'/'report.json').read_bytes())['sha256'][label]
