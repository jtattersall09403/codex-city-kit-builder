"""python cities/ysan/inside/open.py     How dressed the giant's mouth looks to somebody standing in it (tools/open_space.py).

The drowned hall is a cell of its own and has no ground under the sky. The home in the giant's head is roofed, but it stands in the open world with its mouth to
the shore, so it is held to the bar of a yard. Dressing here is the furniture, by its measured outline, and what the divers have hung up (drying.py, and the net and lines
of headroom.frame): sails, kelp, rope. The timbers count as built."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2]/"tools")]
import headroom  # noqa: E402
import insides  # noqa: E402
import open_space  # noqa: E402
from stock import CLOTH, FIBRE  # noqa: E402

OUTLINE = [(-2.5, -5.1), (2.5, -5.1), (2.5, -.3), (1.6, -.3), (1.6, 1.6), (-1.6, 1.6), (-1.6, -.3), (-2.5, -.3)]       # the room and the way in over the tongue


def soup():
    """What is built, and what dresses it."""
    P, *_ = insides.head_scene()
    out = ([], [])
    for k, m in P.items():
        for mat, q in m.merged().items():
            if k != "Water":
                out[k == "Standins" or mat in (CLOTH, FIBRE)].append(np.asarray(q[0] if isinstance(q, (tuple, list)) else q, float).reshape(-1, 3, 3))
    return [np.concatenate(q) for q in out]


def main():
    B, D = soup()
    for shift in ((.5, .5), (.25, .5), (.5, .25), (.25, .25)):       # few people fit in so small a room: where the grid starts must not decide it
        r = open_space.measure(B, D, OUTLINE, headroom.DECK+2.2, shift=shift)
        print(f"HeadHall, {len(r['stands'])} stands: dressed {r['dressed']:.3f} (at least .058), blank {r['blank']:.2f} (at most .33):", "passes" if open_space.passes(r) else "UNDER THE BAR")


if __name__ == "__main__":
    main()
