"""python cities/show-stilt-reed/pairs.py [name ...]     Each study beside our own render of the same view, in one picture: progress/pairs/<name>.jpg. Draw first: draw.py."""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
STUDY, DRAWN, OUT = ROOT/"docs/identities/stilt-reed/studies", ROOT/"work/draw", Path(__file__).resolve().parent/"progress/pairs"
OF = dict(weir="weir-house-1", WeirHouse="weir-house-6", PostHouse="weir-house-8", skull="bone-post-5", HutLow="bone-post-6", HutHigh="bone-post-7", ClayCellar="bone-post-8", SkullRoom="bone-post-9",
          steps="drowned-steps-1", StiltHall="drowned-steps-6", RoseHouse="drowned-steps-8", harbour="two-harbours-1", Vault="two-harbours-6", RoofHouse="two-harbours-8", HullHouse="two-harbours-9", gallery="burnt-gallery-1", BurntRoom="burnt-gallery-6")

OF.update(lake="lake-table-1", SaltHouse="lake-table-7", InkHouse="lake-table-8", SailHouse="lake-table-9", ReedHouse="lake-table-10", PearlHouse="lake-table-11", CraneHouse="lake-table-12", AleHouse="lake-table-13")

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for k in sys.argv[1:] or OF:
        a, b = (Image.open(p).convert("RGB").resize((1000, 562), Image.LANCZOS) for p in (STUDY/f"{k}.jpg", DRAWN/f"{OF[k]}.jpg"))
        s = Image.new("RGB", (2008, 562), (20, 20, 20))
        s.paste(a, (0, 0))
        s.paste(b, (1008, 0))
        s.save(OUT/f"{k}.jpg", quality=84)
