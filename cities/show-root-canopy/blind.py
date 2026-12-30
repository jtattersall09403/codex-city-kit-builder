"""python cities/show-root-canopy/blind.py OUT     The pairs for a fresh reader: study and render one over the other, in an order drawn by lot, under names that say nothing. key.json in OUT's parent says which is which."""
import json
import random
import sys
from pathlib import Path

from PIL import Image

from pairs import PAIRS
from place import CITY, ROOT

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
key, g = {}, random.Random(len(str(out))*7+3)
rows = list(PAIRS.items())
g.shuffle(rows)
for i, (k, v) in enumerate(rows):
    F = [ROOT/f"docs/identities/root-canopy/studies/{k}.jpg", ROOT/f"work/explore/{CITY}/pictures/{v}.jpg"]
    up = g.random() < .5
    s = Image.new("RGB", (1280, 1450), (128, 128, 128))
    for j, f in enumerate(F if up else F[::-1]):
        s.paste(Image.open(f).convert("RGB").resize((1280, 720), Image.LANCZOS), (0, 730*j))
    s.save(out/f"pair-{i+1:02d}.jpg", quality=88)
    key[f"pair-{i+1:02d}"] = dict(study=k, render="lower" if up else "upper")
(out.parent/"key.json").write_text(json.dumps(key, indent=1))
