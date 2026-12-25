"""YsaDeep: the old temple's stone inside, where no sun has been. The point's strokes are nearly rubbed away, silt lies in the hollows, thin runs of lime come down. 4 m to a repeat.
Tried first: YsaSea, the outside's stone back from the sea; its thumb-wide holes read as spots at arm's length."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2]/"kits"/"core")]
from sheets import field  # noqa: E402
from sheets.field import N, develop, ease, grain, mix, noise  # noqa: E402

OUT = HERE.parent/"draft"/"maps"


def deep(seed=71):
    det, hd = grain("rock_05")
    d2, h2 = grain("white_plaster_rough_01")
    k = ease(noise(seed, 2, 10), -.5, .7)
    det, hd = det*(1-k)+d2*k, hd*(1-k)+h2*k
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    broad = noise(seed+1, 2, 16, 1.6)
    h = .0046*hd+.0060*broad
    c = np.array([.300, .282, .222], "f4")*np.clip(det, .5, 1.5)[..., None]**1.15
    for s, (u, v) in enumerate(((52, 30), (-44, 37))):       # the point's strokes, worn low
        w = np.sin(2*np.pi*(x*u+y*v)+2.6*noise(seed+4+s, 3, 24))
        cut = ease(w, .45, 1.)*ease(noise(seed+8+s, 10, 50, .8), -.3, .9)*ease(noise(seed+12+s, 2, 9), .1, 1.1)
        h -= .0016*cut
        c *= (1-.13*cut)[..., None]
    pit = ease(-noise(seed+3, 26, 120, .8), 1.5, 2.5)
    h -= .0050*pit
    c *= (1-.22*pit)[..., None]
    c = mix(c, np.array([.150, .160, .098], "f4"), .62*ease(noise(seed+5, 2, 20, 1.3), .0, 1.8))        # silt and film
    c = mix(c, np.array([.190, .140, .088], "f4"), .42*ease(noise(seed+6, 2, 14, 1.3), .6, 2.1))        # rust
    run = ease(noise(seed+40, 5, 70, 1., stretch=.12), 1.35, 2.6)                                      # lime that has run down
    c = mix(c, np.array([.47, .45, .37], "f4"), .50*run)
    h += .0012*run
    s = np.clip(.30+.16*ease(noise(seed+11, 2, 16), -.3, 1.4)-.12*run, 0, 1).astype("f4")
    return develop(c.clip(0, 1).astype("f4"), h.astype("f4"), s, 4., "stone", .6)


def main(again=False):
    if again or not (OUT/"YsaDeep_d.png").exists() or (OUT/"YsaDeep_d.png").stat().st_mtime < Path(__file__).stat().st_mtime:
        OUT.mkdir(parents=True, exist_ok=True)
        field.save(OUT, "YsaDeep", *deep(), 4.)
        (OUT/"YsaDeep.png").write_bytes((OUT/"YsaDeep_d.png").read_bytes())
        print("painted YsaDeep")


if __name__ == "__main__":
    main(True)
