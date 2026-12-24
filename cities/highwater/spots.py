"""The spots the quests need, and those of the people: rows of (id, kind, x, y, z, turn, what for). A turned person looks along its own +y."""
import math

import numpy as np

import leaves
import plan


def face(a, b):
    return math.atan2(b[1]-a[1], b[0]-a[0])-math.pi/2


def low(off=0., side=0., z=None):
    """By leaf 9's low rim: off metres out from it, side metres to the south."""
    a = math.radians(leaves.LEAN[9][0])
    p = leaves.rim(9, leaves.LEAN[9][0])[:2]+np.array([math.cos(a), math.sin(a)])*off+np.array([math.sin(a), -math.cos(a)])*side
    return (float(p[0]), float(p[1]), plan.ground(*p) if z is None else z)


def rows():
    g = plan.ground
    out = []

    def put(i, kind, p, at, why):
        p = tuple(float(v) for v in p)
        out.append((i, kind, *p, at if isinstance(at, float) else face(p, at), why))
    fl = plan.FLOWER
    p = (-42., 15.)
    put("arrive.road", "stand", (*p, g(*p)), (-33, -12), "the player comes off the road here: flower, boat and the line of leaves in one look")
    p = (-51., 28.)
    put("road.clear", "area", (*p, g(*p)), (-42, 15), "from (-60, 40) to (-42, 15) nothing of the kit's stands: the road")
    a = math.radians(leaves.LEAN[9][0]-9)
    q = leaves.rim(9, leaves.LEAN[9][0]-9)
    hank = (q[0]+.13*math.cos(a), q[1]+.13*math.sin(a), q[2]-.10)
    put("thing.mn02.sithis-beard", "thing", hank, (hank[0]+math.cos(a), hank[1]+math.sin(a)), "the one hank that is picked: the held grey moss, hung by its top from the low rim in the gap of the curtain")
    c1 = low(2., 2.)
    put("npc.mn02.crocodile-1", "beast", c1, low(9, 3), "main quest 2: in the shallows by the low rim, its back to the rim")
    c2 = low(6., .2)
    put("npc.mn02.crocodile-2", "beast", c2, (c2[0]+5, c2[1]), "main quest 2: further out, looking east")
    for n, m in ((1, (102.6, 9.6)), (2, (105.2, 6.2))):
        put(f"npc.mn02.mudcrab-{n}", "beast", (*m, g(*m)), (94, 4), "main quest 2: on the grass of the north-east bank")
    b = leaves.rim(8, -30, .88)
    put("bow.leaf8", "stand", b, c1, "the archer's place: a clear line to both crocodiles and both mudcrabs")
    w = leaves.rim(1, 62, .84)
    put("watch.zee-nassa", "work", w, (-50, 27), "Zee-nassa's watch place: the road from end to end")
    s = leaves.rim(1, -78, .93)
    put("line.nur-daro", "work", s, (s[0]+.6, s[1]-5), "Nur-daro sits on the torn rim with his feet over and a long line down to the pool")
    d = (-38.75, 1.05)
    put("gut.dee-kai", "work", (*d, g(*d)), (-38.6, 1.9), "Dee-kai's gutting stone at the foot of the ramp")
    e = low(-1.2, -9.5)
    e = (e[0], e[1], g(e[0], e[1]))
    put("leavings.dee-kai", "work", e, low(3, 0), "where Dee-kai brings the leavings, on the grass north of the broken leaf")
    f = (-28.45, 1.68)
    put("shrine", "thing", (*f, g(*f)), (-33, 6), "the cut shoot of a Hist bound to a post: held, not made")
    import home
    out.extend(home.spots(face))
    import throat
    k = np.add(plan.HOLE[:2], throat.STAKE)+(.15, -.75)
    put("basket.line", "work", (*k, g(*k)), plan.HOLE[:2], "beside the mouth of the hole: Zee-nassa lets the basket down from here at dusk")
    import cave_spots
    out.extend(cave_spots.outside())
    return out
