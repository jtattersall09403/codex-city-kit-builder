# Grown root

Root that has grown into a shape: a crocodile's hide, a figure, an egg one can live in, the wall of a chamber. It was made for Teel-Fen and is
for every place that needs something alive and wooden. All sizes are metres.

| Part | Where | What it gives |
|---|---|---|
| Bundle | `grown.Body.sinew`, `.hollow` | roots of true thickness laid side by side over a thin mass, joined narrowly, and the shade that belongs in the valleys between them. This is how the figures, the crocodile, the egg and the walls of the room are made: begin with it |
| Strand | `grown.Body.strand`, `grown.tube` | a root that lies on a body, half sunk in it, or one that hangs free |
| Join | `grown.Body.limb` | two or more roots that flow into one another, with the bark laid along each of them |
| Chamber wall | `chamber.Chamber.wall`, `.vein`, `.ribs` | the inside of a tunnel or a room, along a winding line, with roots over it |
| Floor | `chamber.Chamber.floor` | level mud from wall to wall |
| Opening | `chamber.Chamber.opening` | an end wall with a way through it under two roots that lean together, 1.46 wide and 2.34 high |
| Sheet | `sheets.py` | four: running root, closed skin with scales of bark, wet mud with root in it, amber. Moss that hangs is the library's, `lite/cover.py` `moss` |
| Test | `ends.py` | the open ends of roots that lie in no other part and not in the mud: a model with none has no root that hangs in the air |

## A body

Give it plain masses, then ask for a mesh with the number of faces your limit allows. No bake is needed: the largest body at Teel-Fen takes
less than a minute.

```python
from grown import Body, STRAND
B = Body(seed)
B.limb([(0, 0, 0), (0, .3, 1.2), (.2, .5, 2.4)], [.30, .22, .10], .12)     # a root: points, thicknesses, how softly it joins
B.add(lambda Q: ..., .2)                                                    # or any mass, as a distance
B.cut(lambda Q: ..., .05)                                                   # and what is taken out of it
T, N = B.solid(.05, 1800)                                                   # corners .05 apart, thinned to 1,800 faces
M.tris(STRAND, T, B.bark(T, STRAND), .9, N)
```

A body of bundles: thin masses first, then `B.sinew(points, thicknesses, .01)` for every root, then

```python
T, N = B.solid(.0125, 5000)
C = B.hollow(T.reshape(-1, 3), N.reshape(-1, 3))                            # from .12 in a valley to 1 on a ridge
M.tris(STRAND, T, B.bark(T, STRAND, B.roots), C[:, None].repeat(3, 1), N)
```

Give `hollow` a longer `reach` on something large: (.04, .09, .20) for a wall.

## A chamber

```python
from chamber import Chamber
C = Chamber([(0, 0), (1, 4), (-1, 9)], lambda s: (1.8+0*s, 2.6+0*s))       # a line on the floor; half its width and its height along it
C.wall(M, 0, C.end); C.floor(M, 0, C.end); C.ribs(M, 0, C.end); C.solids(M, 0, C.end); C.opening(M)
p, n = C.skin(3.2, .6), C.inward(3.2, .6)                                   # a point of the wall and the way it faces, to set something on it
```

Twenty-nine metres of it cost 2,800 triangles. For a wall that is seen from a step away, make it flat as a body of bundles and bend it into the chamber, as
`braid` and `walls` do in `cities/teel-fen/room.py`: 92,000 triangles, in eight models.

## Look

- Bark runs along the root. A sheet turned across it is the first thing an eye finds wrong.
- Two or three thick strands and many thin ones. Strands of one thickness look like rope.
- Moss belongs on the upper side and on what is oldest: `lite.weather` puts it there by height and by the way a face points.
- Vertex colour carries the shade in corners (`lite.shade`). It goes from 0 to 1 and no higher in the game.
- The amber sheet glows. A little of it, thin and deep in the wood, is enough for a room.

Used by: [Teel-Fen](../../cities/teel-fen).
