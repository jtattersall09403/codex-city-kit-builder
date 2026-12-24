"""python cities/tsonac/interior/show.py SHOT.jpg int-name "title" "note"   Put one render in the gallery with its caption."""
import json, sys
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

G = Path(__file__).resolve().parents[1] / 'progress/gallery'


def show(src, name, title, note):
    G.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert('RGB')
    im.thumbnail((1600, 1600))
    im.save(G / f'{name}.jpg', quality=86)
    with open(G / 'captions.jsonl', 'a') as f:
        f.write(json.dumps(dict(file=f'{name}.jpg', at=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), title=title, note=note), ensure_ascii=False) + '\n')


if __name__ == '__main__':
    show(*sys.argv[1:5])
