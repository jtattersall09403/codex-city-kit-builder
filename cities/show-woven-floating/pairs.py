"""python cities/show-woven-floating/pairs.py [NAME ...]     Each study beside our own picture of the same view, into progress/pairs. Draw first (round.sh)."""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OF = {"floating-village": "reed-island-1", "moot-longhouse": "reed-island-6", "home-room": "reed-island-8", "book-bells": "book-bells-2", "tower-room": "book-bells-5", "bell-room": "book-bells-6", "rider-room": "book-bells-7",
      "leviathan-camp": "leviathan-camp-3", "rib-hall": "leviathan-camp-7", "hunters-hut": "leviathan-camp-8", "lantern-inn": "lantern-inn-3", "lantern-room": "lantern-inn-5", "hull-store": "lantern-inn-7",
      "tower-and-shell": "tower-and-shell-1", "tower-hall": "tower-and-shell-5", "basket-room": "tower-and-shell-6", "shell-room": "tower-and-shell-7"}

if __name__ == "__main__":
    for k, v in OF.items():
        if sys.argv[1:] and k not in sys.argv[1:]:
            continue
        S = Image.new("RGB", (1806, 506), (20, 20, 20))
        for i, f in enumerate((ROOT/f"docs/identities/woven-floating/studies/{k}.jpg", ROOT/f"work/explore/show-woven-floating/pictures/{v}.jpg")):
            q = Image.open(f).convert("RGB")
            q.thumbnail((900, 506), Image.LANCZOS)
            S.paste(q, (i*906, (506-q.height)//2))
        (HERE/"progress/pairs").mkdir(parents=True, exist_ok=True)
        S.save(HERE/f"progress/pairs/{k}.jpg", quality=84)
