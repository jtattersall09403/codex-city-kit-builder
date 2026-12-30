"""python cities/show-root-canopy/pairs.py     Each study beside this kit's own picture of the same view, into progress/pairs. Run it after tools/explore.py has drawn."""
from PIL import Image

from place import CITY, HERE, ROOT

PAIRS = {"crown-village": "crown-village-4", "tapped-root": "tapped-root-1", "root-inside": "tapped-root-7", "egg-bank": "egg-bank-1", "wardens-camp": "egg-bank-2", "three-caps": "three-caps-1", "fallen-tree": "fallen-tree-1", "trunk-house": "crown-village-5",
         "hung-family": "crown-village-7", "hung-guest": "crown-village-8", "egg-gallery": "egg-bank-6", "sedge-lodge": "egg-bank-7", "minder-lodge": "egg-bank-8", "stem-lodging": "three-caps-4", "gill-hall": "three-caps-6", "trunk-hall": "fallen-tree-7"}

if __name__ == "__main__":
    out = HERE/"progress/pairs"
    out.mkdir(parents=True, exist_ok=True)
    for k, v in PAIRS.items():
        s = Image.new("RGB", (1600, 450))
        for i, f in enumerate((ROOT/f"docs/identities/root-canopy/studies/{k}.jpg", ROOT/f"work/explore/{CITY}/pictures/{v}.jpg")):
            s.paste(Image.open(f).convert("RGB").resize((800, 450), Image.LANCZOS), (800*i, 0))
        s.save(out/f"{k}.jpg", quality=80)
