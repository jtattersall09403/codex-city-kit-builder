"""python cities/show-lilmothiit/pairs.py FOLDER     Each study beside our own picture of the same thing (shots.py's or one.py's, in FOLDER), in progress/pairs."""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parents[1]/"docs/identities/lilmothiit/studies"
PAIRS = {"den-village": "den-village--from-the-path", "warren": "den-village--at-the-hearth", "kite-hill": "kite-hall--from-the-hollow-way", "kite-hall": "kite-hall--from-the-ramp's-head", "school": "kite-hall--the-school", "sickroom": "kite-hall--the-sickroom",
         "shell-bank": "shell-pits--the-broken-pit", "shell-pit": "shell-pits--the-great-pit", "lake-landing": "lake-tavern--from-the-landing", "lake-tavern": "lake-tavern--along-the-room", "half-shop": "lake-tavern--from-the-door", "drowned-room": "lake-tavern--in-the-drowned-room",
         "mould-hall": "mould-halls--the-coast-on-the-wall", "bone-hill": "mould-halls--among-the-plates", "backbone": "mould-halls--under-the-backbone"}

if __name__ == "__main__":
    out = HERE/"progress/pairs"
    out.mkdir(parents=True, exist_ok=True)
    for k, v in PAIRS.items():
        f = Path(sys.argv[1])/f"{v}.jpg"
        if f.exists():
            W = Image.new("RGB", (1800, 506))
            for i, q in enumerate((STUDIES/f"{k}.jpg", f)):
                W.paste(Image.open(q).convert("RGB").resize((900, 506), Image.LANCZOS), (i*900, 0))
            W.save(out/f"{k}.jpg", quality=84)
            print(k)
