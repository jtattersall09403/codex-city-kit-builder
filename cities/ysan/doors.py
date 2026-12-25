"""Ysan's two doors, each with its partner in the drowned hall. Slots never change once they are out."""
import math

import giant
from works import ARCH, HALF


def DOORS(world):
    import plan
    x = plan.JX+30+ARCH["x"]
    w, _h = ARCH["door"]
    y = plan.JY+HALF-ARCH["deep"]+.13
    lx, ly, lz = plan.at(plan.GIANT, *giant.LID)
    return [dict(id="ysan/last-arch", slot="DrownedHall", building="ysan/jetty", kind="entry", key="ARGYsaArchDoor", pos=world(x-w/2, y, ARCH["floor"]), turn=0., middle=world(x, y, ARCH["floor"]), arrival=world(x, y+1.2, ARCH["floor"]),
                 facing=round(math.pi/2, 4), what="the slab in the last arch, waist deep", partner="ysan/hall/slab"),
            dict(id="ysan/seat-lid", slot="DrownedHall", building="ysan/giant", kind="trap", key="ARGYsaSeatLid", pos=world(lx, ly, lz), turn=round(-plan.GIANT[2], 6), middle=world(lx, ly, lz),
                 arrival=world(*plan.at(plan.GIANT, giant.LID[0], giant.LID[1]-1.9, 0)), opens="from below only", what="the lid of the shaft at the giant's seat", partner="ysan/hall/shaft")]
