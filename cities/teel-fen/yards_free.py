"""Where the marsh's own sedge may stand in the pictures: not on a walk, not in a figure, not under water."""
import math

import plan


def tufts(g, n=11000):
    seat = [(x, y, 6. if k == "Beast" else 3.6 if k == "House" else .55) for k, x, y, *_ in plan.seated()]
    out = []
    while len(out) < n:
        x, y = g.uniform(-170, 120), g.uniform(-60, 60)
        z = plan.natural(x, y)
        if z < .25 or math.sin(x*.21+2*math.sin(y*.13))+math.sin(y*.27+1.3*math.sin(x*.17)) < g.uniform(-1.6, 1.2):
            continue
        if any(math.hypot(x-a, y-b) < r+.35 for a, b, r in seat) or math.hypot(x-49.7, y-4.4) < 5.5:
            continue
        if abs(x-plan.GATE[0]) < 3.6 and -9 < y-plan.GATE[1] < 1:
            continue
        if plan.walked(x, y):
            continue
        out.append((x, y, g.uniform(.25, .75) if y > -36 or x > -95 else g.uniform(1.0, 1.5)))
    return out
