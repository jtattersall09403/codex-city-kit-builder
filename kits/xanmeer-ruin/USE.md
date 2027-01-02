# Xanmeer ruin: the wild and broken places

What the Argonians built before the Duskfall, as it stands now: bleached stone with traces of paint, high dry-laid courses, no mortar. Tier, flight, paving, walls and stones come from `kits/xanmeer-stone`; add both folders to the path. Call those with `who='old'` and `state='whole'`, `'worn'` or `'broken'`.

## The pieces

| File | Pieces |
| --- | --- |
| `ruins.py` | breach (a run of tier that has fallen in), tumble, portal, drum, claw, roots (over a step with `trunk=True`, down a wall without, `bole` for one great trunk), lianas, curtain of moss, flight_damp, parapet_damp, trail, coping_roots, moss_skin (moss grown over an edge, a step, a wall or a floor: give it the line of the stone), beard, trail (a root that went to look for water), cut_fall, grit (chips on a floor), ragged (the torn edge of an opening in a roof), fallen (one block: lay a heap of them each on what lies under it, as `Place.heap` in `cities/show-xanmeer/place.py` does) |
| `halls.py` | vault (closed, or open as a light well, `lined` if it is walled up to the day; `worn`: how far its stones have crept), architrave, gable, passage (level or in steps), shaft_floor (shut, fallen, ragged, hung) |
| `carved.py` | head (feathered reptile, or a crocodile as long as a house with a way in), serpent pier, rearing (the cobra alone), idol in four poses, leaning at any angle (thrown down, the underside of its block is carved), little (a figure, a head, a turtle or a lizard to stand on a shelf, each an item), faces (jade masks on the back of a niche) |
| `sculpts.py` | the sculpts those are laid from, written in code: `python kits/xanmeer-ruin/sculpts.py [gods beasts earth votive panels]` carves them into `made/` (sheets XanGods, XanBeasts, XanEarth, XanVotive and the panel depth grids); needed only when a shape changes |
| `relics.py` | altar, offering_shelf, star_table, vakka (a ball of light in a carved cup; stand four `rearing` round it), niche_god (a green-stone god set in a niche for good), bier, great_lamp, sun_disc, slab_door, jaw_bar; the thieves' tripod, sledge, saw, saw_left, hoist (`down`: to its load), cargo; sun_bay (the stepped frame a sun hangs in), stele (a carved slab, standing, leaning or lying), rubble (a mound of earth and broken stone; lay `scree` over it) |
| `furnish.json` | what the priests left in rows, and what smugglers and robbers bring |

## How it joins

- A `breach` has the length and height of the tier it replaces. Put a `tumble` at its foot and `roots` over its edge.
- `roots` stands on the edge of a step, and looks out of its wall as the tier does (a pool wall that faces -x takes a turn of -90 degrees, never +90): the game's tree goes at (0, 0.7, h), and the piece is its foot.
- Use `ruins.flight_damp` and `ruins.parapet_damp` with the named arguments of the stone kit’s flight and parapet. They keep the tread collision and stain the stone itself. Use `moss_skin(..., ragged=True)` for a patch down a wall where it has depth.
- For a close landing, lay `ruins.split_flags(w, d, seed=1, size=1.15)` from its lower left corner. Keep each run near four modules by three to leave room for the fracture marks.
- `carved.serpent_stack(h=4.6, w=.85, coils=4.2, seed=1, rear=1.15, low=1.30)` stands on the centre of its foot and looks towards negative y. Allow 1.65 m in front for the projecting snout. Keep space for at least 1.45 m of turns between the foot and throat.
- Stand `coping_roots(width=.58, height=.46, drop=1.4, spread=1.6)` on the inner edge of the pathway, at the foot of the parapet. The stone extends from y = 0 towards negative y. Match width and height to the parapet. Spread runs along x and drop is measured below the path. For a trunk crossing more than one surface, give `trail(path, r=.14, forks=5)` the local xyz points from its start to its buried tip.
- Set `strangler(height=4.6, reach=2.74, lip=.46, width=.64, drop=1.8)` at the back of the pool coping. The wall stands at positive x by reach. Set lip and width to the height and depth of the parapet. The trunk arches over the walk to stand on the coping. Check headroom at the chosen height and reach.
- For a level `halls.passage` through a wall at each end, `reveal=(1.3, .5)` joins a 1.3 m opening through half a metre of masonry to a wider tunnel. Measure the length between the two outer door faces. Both walls need the same opening. Use `worn=True` to face the lower courses and the shoulders with individual stones.
- A hall is walls, then `vault` lengths along it over their heads, then a `gable` at each end. Give one length `open_=True` for the light.
- `curtain` and `lianas` hang from z 0. Keep them off the line from the door to what the room is for.
- For a seated offering figure use `idol(pose='votive')`. It sits on its own seat, looks down the negative y axis and carries the bowl against a pendant. For a close look from behind use `cut=True` on an idol or stele. Allow 12 cm outside the face for the relief. The patterns are keeper, tree, serpent and maze. A stele has its foot at zero even when tilted.
- Set `straw(w=1.26, L=2.04)` on the floor at the sledge origin. Its long direction is y. This loose packing has no collision.
- A thrown god is `idol(lean=-1.5)` on its back or `idol(roll=1.5)` on its side, its face to whoever comes in, sunk 10 cm; stand a `tripod` over one and it tells who is here now.
- A room stands at a slope when every piece of it is turned as one about a corner. `Place.put` turns a piece about the upright alone, so a tilted hall needs a turn of its own there, and its walks measured by hand.

## Six outlines

1. **The drowned temple** (shown): five steps, one corner torn open by a fig, beast heads low on the stair.
2. **The crocodile light** (shown): a head on a round landing in open sea.
3. **The idol pit** (shown): five leaning gods over a pyramid turned inside out.
4. **Stone Claws**: four `claw` round a low cap, `shaft_floor` rooms under it.
5. **Tarak Shan**: `tier` with half its runs `breach`, a ramp of wreckage against it and a shut `portal`.
6. **Bucalos**: one side of the pyramid left off, `chamber` rooms open to the air behind it, `tumble` before.

## Who can borrow

Any place with something older under it: Hixinoag's sunk head, Sunken Grove's round chamber with its lintel of heads, Ninth Shaft's small xanmeer, Leaning Idols. The passages and vaults serve any old Argonian delve.

## Left for the place

A turtle as large as a house, the hands and bearers of The Open Hands, wraxu reliefs, siege ramps, the onyx bath, and all puzzles: the slab's sockets, the jaw bar and the floors that drop are shapes without a working.

## Picture stones

`pictures.tablet(subject, w, h, t=.18, wet=True)` stands on its lower centre, the carved face at y=0 looking towards negative y. Give it a name from `pictures.SUBJECTS`, `tree`, `serpent`, `river` (a wide lintel with a toothed jaw and reeds) or a list of (pigment name, stroke width, points). Points run from (0,0) at lower left to (100,100) at upper right. A zero width closes and fills an outline. Use the palette in `pictures.PIGMENT`. Use separate stones for very detailed scenes. The six examples take both finishes.

Choose `wet=False` for the grey twin. Enable only one twin at the same origin. For a wall set `count` to the number of courses and place `course=i` at i*h/count for i from 0 to count less one. Use `invert=True` for the bottom half of a reflection and `mirror=True` for the other leaf of a gate. Leave a real gap for a submerged door by splitting the wall into panels on either side. `pictures.cut` lays the raised work directly into another mesh.

## Moving stone and bronze

Each call to `engines` makes a separate model. Use metres, right-handed rotations and the same transform on the solid. Rest is zero unless specified. Scripts, activation volumes and harm belong to the place.

| Model | Pivot and end pose |
|---|---|
| wheel | Hub at zero on y. Turn +90 degrees for each rise and reverse to drain. Keep the bearing fixed, its positive y end in the wall. |
| pulley | Centre on y. For each metre paid out turn by 1/r radians with the sign of travel. Fix a bearing behind it. |
| load | Foot at zero. Raise to z=1.2 for a counterweight or z=4 for a large ram. Size the guides for the two or four eyes, leaving .15 around the sides. Keep the path clear before dropping. |
| tackle, chain_run | Hang from the axle or the upper pin. Keep the top fixed and swap to a run shorter by exactly the rise. Allow .1 of overlap with the eye and leave at least .25 of straight chain. For a pull station translate a separate free run down .22 and return. |
| lever | Transverse pin at zero, fit into socket at the same point. Push to −38 degrees about x or pull to +38. The socket stays put. Use the far-side handle to release a shortcut. |
| marker | Centre of foot about z, four faces at successive +90 degree stops. Leave clearance for the diagonal. Test the whole set before opening the gate. |
| gate_leaf | Vertical hinge at zero. Place hinges at ±w. Open left leaf to +90 and right to −90 about z. Keep the arc clear. Use ports for a trapped or false front. |
| plate | Top edge on x, runs along positive y. Tip to −88 degrees about x and return. For a split floor turn the opposite half by 180 around z before tipping. A plain one with subject=None can instead slide back by d. A falling block uses the same model with greater h, translated down to the floor. |
| spikes | Bar on x. Place upright inside a recess and swing to +90 degrees towards negative y. Angle the bar for a rising row. The game supplies the hit volume. |

`gauge` stands by its foot. Put the weight centres at the marks, (i+.5)*h/marks. `port` is a bronze socket for a game projectile marker. Leave the shot line clear. Use one tablet per figure for a procession or repeated stations, replacing some with blank slabs. Use the same stroke data scaled to adjoining corridor widths for branching trails.

For a wall seen from across a hall use `mural.panel(row=i,column=j)`. Put all 32 faces at the same lower centre, with `mural.backing(t=.25)` at the foot of each pair of rows. For the grove alone, add eight `mural.foliage(group=i)` pieces at the same lower centre, i from 0 to 7. Match width, height and seed to the grove. The vertical joints are continuous across column splits. Each of four courses has a horizontal bevel. A custom field(x,z,seed) accepts two arrays of fractions of the full extent, returning the depth in metres above the backing, optionally paired with a field of incised lines. Leave room in front of the relief. Collision belongs to the backing alone.

`alternates.py` in show-xanmeer writes the names in draft/alternates.json. They are loose stock with no placements in the test scene. The rising stone has four separate runs of 1.51 m under the upper flight. At +1.2 m use four raised-chain runs of .31 m. The roof plates park on the shoulders with their outside hinges at x=±8. Translate each four metres towards the centre to close. In GateRoom the long and short tackles trade places when the two weights exchange heights (2.15 m). The barred shortcut over the low threshold has 2.42 m of travel.

Cut a real way through any picture with `pictures.picture_gate`. Place left, right and lintel together at the lower centre. Omit the leaf for a through passage. For a working door put the leaf at x=−opening/2, painting aligned at rest. Swing towards the viewer by −90° about z, keeping the quarter circle of radius opening + t clear. The jambs use the same drawing and bounds as the leaf. The finish of each part is independent. Use invert on all four for a reflection.

For a guided ram use four-eye-ram in a shaft at least 6.5 m square. Fix four pins at (±2.501, ±2.501, 7.82) from its resting foot. Use ram-chain-low with the ram down, ram-chain-high with it raised four metres. Their lower ends run into the lifting eyes by about seven centimetres. Keep the travelling space free at all intermediate heights. The place controls changes of water and which models are active.

`marks.palm(left=True,missing=None,hole=False,wet=True)` places a press sign beside any opening. Count thumb as 0, index as 1 through little finger as 4. A missing digit changes the outline as well as the nail. Choose either side, use hole for a dark projectile port or use wet=False for a blank twin. The game shoots from a point just in front. A separate `marks.threshold` takes scratches on its upper face. Put the top flush with the floor.

Line up `marks.figure` bays at 1.4 m centres. They can be standing, carrying, fallen or left clear. Set an independent pull chain in an empty bay. A damp print can use the separate flush mark on any sound floor or the print-painted tread at the origin of print-plain. The smaller four-course tree in alternates.json takes an independent finish for each course, spaced at 1.8 m.
