"""python cities/ysan/inside/look.py OUT [Room/view ...] [grey]     The insides, seen from a standing or swimming eye. Seconds a view. Run paint.py first."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import sheet_deep
import insides  # noqa: E402
from stock import LOOKS, mesh  # noqa: E402
from lite.inside import Inside  # noqa: E402


def main(argv):
    out, *want = argv
    grey = "grey" in want
    torch = "torch" in want       # as someone carrying a light sees it
    want = [w for w in want if w not in ("grey", "torch")]
    hand = None
    sheet_deep.main()
    P, refs, lamps, views = insides.scene(want)
    skins = {k: (1, (.5, .45, .38), v["gloss"], v["spec"]) for k, v in LOOKS.items()}
    skins.update(water=(1, (.02, .045, .035), 400, .6), glow=(1, (1., .8, .5), 10, .1), clay=(1, (.50, .50, .50), 30, .25), plain=(1, (.30, .22, .14), 14, .2))
    S = Inside(skins, HERE.parent/"draft"/"maps", ambient=.55, tone=(.70, .95, .88), grey=grey, lit="glow", glow=3.)
    for k, m in P.items():
        S.piece(k, m.merged())
    for k, at, a in refs:
        o = S.place(k, at, a)
        if k == "Water":
            water = o
    for q in lamps:
        S.lamp(q["at"], q["colour"], q["watts"], q["radius"])
    Path(out).mkdir(parents=True, exist_ok=True)
    for v in want or views:
        eye, aim, lens = views[v]
        if torch:
            if hand:
                S.b.data.objects.remove(hand)
            was = set(S.b.data.objects)
            S.lamp((eye[0]+.2, eye[1]+.2, eye[2]+.15), (1., .72, .42), 60, .08)
            hand = (set(S.b.data.objects)-was).pop()
        water.hide_render = v in insides.DRY
        S.shoot(Path(out)/(v.replace("/", "-")+".jpg"), eye, aim, lens, size=(1100, 690), spp=20, exposure=1.1 if v in ("DrownedHall/chamber", "DrownedHall/round", "HeadHall/in", "HeadHall/back") else .5)


main(sys.argv[1:])
