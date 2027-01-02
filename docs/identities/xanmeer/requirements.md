# What the xanmeer kits must make

*Written by `python docs/identities/xanmeer/requirements.py` from its own table. Change that, not this page.*

Read from all 23 places of `places.md` that are still to be built. Loose things, plants and flames are always the game's own. Every part two or more places ask for is here.

| Part | Places | Which | Already held or made | Made here as | Shown in |
| --- | --- | --- | --- | --- | --- |
| **stair**: Stair flight with sloped cheeks, dry or running down into water | 17 | Soulrest, Ayiin, Turtle Gate, Teku-Sul, Stone Claws, Drowned Tree, Sunstone Spire, Crocodile Light, Tarak Shan, Bucalos, Tumbled Xanmeer, Broken Spear Camp, Tselan, The Open Hands, Leaning Idols, Ninth Shaft, Thtithil-Gah | Tsonac's `stair` and `cheek`, redrawn on the shared mesh | `flight` | The drowned temple, The stair street, The crocodile light, The idol pit |
| **tier**: Stepped tier: battered foot, framed band, coping; run, outer and inner corner, any height | 15 | Soulrest, Ayiin, Turtle Gate, Teku-Sul, Zeshul-Tha, Drowned Tree, Sunstone Spire, Va-Seeth, Tarak Shan, Bucalos, Tumbled Xanmeer, Broken Spear Camp, Tselan, Leaning Idols, Ninth Shaft | Tsonac's terrace has no batter and belongs to its streets | `tier` | The drowned temple, The stair street, The idol pit |
| **band**: Carved and painted bands, panels and reliefs | 13 | Soulrest, Ayiin, Turtle Gate, Teku-Sul, Drowned Tree, Sunstone Spire, Crocodile Light, Tarak Shan, Bucalos, Tumbled Xanmeer, Broken Spear Camp, Ninth Shaft, Sunken Grove | Tsonac's sheets, in this age's bleached colours | sheets `XanTrim`, `XanRelief` | The drowned temple, The stair street, The crocodile light, The idol pit |
| **hall**: High hall with piers and a stepped vault | 12 | Teku-Sul, Drowned Tree, Stone Claws, Tarak Shan, Bucalos, The Open Hands, Leaning Idols, Broken Spear Camp, Thtithil-Gah, Ayiin, Tumbled Xanmeer, Sunstone Spire | Tsonac's rooms are one storey | `halls.vault`, `gable` on `inside.wall` | The drowned temple, The idol pit |
| **flood**: Flooded floors, doorways under water, and the line the water leaves | 12 | Teku-Sul, Stone Claws, Zeshul-Tha, Drowned Tree, Crocodile Light, Va-Seeth, Hixinoag, Thtithil-Gah, The Open Hands, Bucalos, Tumbled Xanmeer, Ayiin | nothing | `drowned.drown`, `silt`, `egg_tier` | The drowned temple |
| **ruin**: A breach in any of these, with its core showing and its blocks on the ground | 11 | Teku-Sul, Zeshul-Tha, Drowned Tree, Va-Seeth, Tarak Shan, Bucalos, Tumbled Xanmeer, Crocodile Light, Sunstone Spire, Thtithil-Gah, Ninth Shaft | none held: Nordic rubble is the wrong stone | `ruins.breach`, `tumble` | The drowned temple, The crocodile light, The idol pit |
| **lamp**: Bowl for fire on a foot, and the great lamp | 10 | Crocodile Light, Tumbled Xanmeer, Sunstone Spire, Teku-Sul, Tarak Shan, Bucalos, Stone Claws, Drowned Tree, The Open Hands, Leaning Idols | held braziers are Nordic or Imperial | `fittings.firebowl`, `outside.lamp`, `relics.great_lamp` | The drowned temple, The stair street, The crocodile light, The idol pit |
| **altar**: Altar and offering shelves | 9 | Turtle Gate, Sunstone Spire, Tarak Shan, Tumbled Xanmeer, Drowned Tree, Sunken Grove, Ninth Shaft, Leaning Idols, Stone Claws | the game's altars are Nordic or of the Nine | `relics.altar`, `offering_shelf` | The drowned temple, The idol pit |
| **house**: House of one or two rooms on a tier: walls, door, window, crown, flat roof | 8 | Ayiin, Turtle Gate, Sunstone Spire, Tarak Shan, Ninth Shaft, Tselan, Soulrest, Oxayo | Tsonac's house fronts | `house` | The drowned temple, The stair street, The idol pit |
| **way**: Passage: run, turn, steps, end | 8 | Bucalos, Tarak Shan, Teku-Sul, Ayiin, Drowned Tree, Ninth Shaft, Crocodile Light, Va-Seeth | nothing | `halls.passage` | The drowned temple |
| **paving**: Paved court, road and causeway | 8 | Drowned Tree, Tumbled Xanmeer, Thtithil-Gah, Teku-Sul, Soulrest, Tselan, Sunstone Spire, Stone Claws | nothing | `paving` | The drowned temple, The stair street, The crocodile light, The idol pit |
| **gate**: Carved gateway with a lintel of fangs, a turtle or a reptile | 7 | Turtle Gate, Tumbled Xanmeer, Sunken Grove, Teku-Sul, Tarak Shan, Ayiin, Soulrest | Tsonac's two gates are for streets | `ruins.portal` | The drowned temple |
| **room**: Square rooms one over another on a stair | 7 | Crocodile Light, Stone Claws, Va-Seeth, Zeshul-Tha, Bucalos, Tumbled Xanmeer, Oxayo | nothing | `inside.chamber` | The crocodile light |
| **niche**: Wall niche: for a lamp, an egg, a jar, a body or a sleeper | 7 | Oxayo, Thtithil-Gah, Crocodile Light, Va-Seeth, Turtle Gate, Ayiin, Soulrest | nothing | `inside.wall(niches=...)` | The drowned temple, The stair street, The crocodile light, The idol pit |
| **green**: Roots, creepers and slime on stone | 7 | Teku-Sul, Drowned Tree, Thtithil-Gah, Tarak Shan, Bucalos, Turtle Gate, Zeshul-Tha | roots as thick as houses are root-canopy's | `outside.wall_creeper`, `ruins.roots`, `lianas`, `curtain` | The drowned temple, The stair street, The idol pit |
| **head**: Reptile head, from the size of a post to the size of a house | 6 | Crocodile Light, Hixinoag, Sunken Grove, Turtle Gate, Teku-Sul, Soulrest | mod Argonian heads are statues a metre high | `carved.head` | The drowned temple, The crocodile light |
| **heap**: Heaps: fallen blocks, silt, bones | 6 | Zeshul-Tha, Bucalos, Tumbled Xanmeer, Turtle Gate, Leaning Idols, Tarak Shan | nothing | `ruins.tumble`, `drowned.silt` | The drowned temple, The crocodile light, The idol pit |
| **shaft**: Shaft through floors, a floor that has dropped | 5 | Stone Claws, Va-Seeth, Bucalos, Tumbled Xanmeer, Ayiin | nothing | `halls.shaft_floor` | The crocodile light |
| **seal**: Stone slab that seals a room, with sockets for stones | 5 | Teku-Sul, Bucalos, Ayiin, Stone Claws, Drowned Tree | nothing | `relics.slab_door` | The drowned temple |
| **daylight**: Light well | 5 | Sunstone Spire, Stone Claws, Bucalos, Ninth Shaft, Teku-Sul | nothing | `halls.vault(open_=True)` | The drowned temple, The idol pit |
| **bronze**: Bronze: a disc, chains, a gate | 4 | Ayiin, Sunstone Spire, Va-Seeth, Tarak Shan | nothing | `relics.sun_disc`, `craft.chain` | The drowned temple, The stair street |
| **quarry**: Quarry: sawn benches, wedge holes, ramp, cut blocks | 4 | Undercut Hill, Leaning Idols, Tselan, Oxayo | Tsonac's quarried rock face is one piece | `outside.quarry`, `ramp`, `blocks` | The idol pit |
| **sleeper**: A Stone-Sleeper's furniture: neck-stone, bed ledge, hearth, bench, shelf | 4 | Tselan, Ayiin, Oxayo, Leaning Idols | Tsonac's `bench`, `oven`, `tier` are for a town | `fittings.bed_ledge`, `hearth`, `counter` | The stair street, The idol pit |
| **hollow**: Steps going down round a court or water | 4 | Sunstone Spire, Broken Spear Camp, Thtithil-Gah, Leaning Idols | nothing | `tier(corner="in")`, `quarry(corner="in")` | The idol pit |
| **figure**: Carved stone figure larger than a house door: seated, or bearing | 3 | The Open Hands, Leaning Idols, Soulrest | none held | `carved.idol` | The idol pit |
| **dead**: Benches and shelves for the dead | 3 | Drowned Tree, Va-Seeth, Tarak Shan | held skeletons lie on them | `relics.bier` | The drowned temple |
| **water**: Stone channel, spout and a fall over a step | 3 | Ayiin, Turtle Gate, Tselan | the falling water is the game's | `outside.channel`, `basin`, `crossing` | The stair street |
| **pool**: Sunk stone basin | 3 | Bucalos, Sunken Grove, Teku-Sul | nothing | `halls` round a floor laid lower | The drowned temple |
| **home**: Terrace house whose roof is the street above | 3 | Tselan, Ayiin, Soulrest | nothing | `house` on `tier` | The stair street |
| **quay**: Quay edge with steps, mooring stones and a stone crane | 3 | Tselan, Oxayo, Ayiin | Tsonac's crane; `works.boat` | `quay`, `mooring` | The stair street |
| **cave**: Room cut in living rock | 3 | Leaning Idols, Oxayo, Ayiin | Tsonac's cut-rock wall panels | `inside.wall(kind="rock")` | The idol pit |
| **jars**: Oil and store jars as tall as a man | 3 | Crocodile Light, Ninth Shaft, Tselan | held urns come to the waist | `wares.jar` | The stair street, The crocodile light |
| **star**: Floor cut with a plan or with stars, with basins in it | 2 | Teku-Sul, Sunken Grove | nothing | `relics.star_table` | The drowned temple |
| **sunstone**: Glowing stones: a sun stone, vakka stones, lit yellow glass | 2 | Sunstone Spire, Teku-Sul | nothing | `relics.vakka` | The drowned temple |
| **bar**: Pull-bar in the wall between carved jaws | 2 | Stone Claws, Ayiin | nothing | `relics.jaw_bar` | The crocodile light |
| **drum**: Round wall and column of coursed stone | 2 | Oxayo, Crocodile Light | nothing | `ruins.drum` | The crocodile light |
| **claw**: Curved claw post | 2 | Stone Claws, Soulrest | nothing | `ruins.claw` | The drowned temple |
| **tilt**: Whole rooms standing at a slope | 2 | Zeshul-Tha, Tumbled Xanmeer | nothing | any set turned as one: not shown | no scene |

**Coverage: 37 of 38 parts are used in a scene, 97 in 100.**

## Rooms and spaces

| Kind of room or space | Who uses it | Places |
| --- | --- | --- |
| Temple hall, half flooded | nobody; dreugh, crocodiles, slaughterfish | Teku-Sul, Stone Claws, Drowned Tree, Ayiin, The Open Hands |
| Sealed chamber: star table, offerings, the dead | the priests who shut it | Teku-Sul, Bucalos, Stone Claws, Drowned Tree, Sunken Grove, Ninth Shaft |
| Rooms on a shaft or stair | smugglers, salvage crews, robbers | Crocodile Light, Va-Seeth, Stone Claws, Bucalos |
| Terrace home | a Stone-Sleeper household | Tselan, Ayiin, Oxayo |
| Shop or store in a terrace room | an elder, a shopkeeper, a boatman | Tselan, Ayiin, Oxayo |
| Quarry, its yard and its cave | quarrymen, and the thieves below | Undercut Hill, Leaning Idols, Tselan |
| Pyramid top, with its altar and lamps | the tree-minder, visitors | Turtle Gate, Sunstone Spire, Tarak Shan, Tsonac |
| Quay and stepped street | everyone | Tselan, Oxayo, Soulrest |

## Left for the place

Soulrest's Palace dome, avenue plinths and ministries (Imperial frontier's stone) and the wraxu cut in its sides; the hill lid and the four legs of Undercut Hill; Oxayo's pointed tie-stones and horn; Turtle Gate's turtle as large as a house; Teku-Sul's stone roots (root-canopy); Va-Seeth's anchor chains and salvage; Tarak Shan's siege ramp and mines; the eleven open floors and onyx bath of Bucalos; the seven poses of The Open Hands; Tumbled Xanmeer's underside with its drains; Broken Spear's fence and mask pegs; Tselan's Velothi street; the root cups of Thtithil-Gah; the bird skeletons and nest of Ninth Shaft; Hixinoag's raft; the sun stone on its four chains (one glowing stone of the kit, at another size, hung on `craft.chain`).

## Missing from the three kits before the deep ruin

The existing pieces make flat quays, a single opening through a floor, ordinary rooms and a still water line. A hoist has its load fixed. A stele has a choice of four subjects. Reuse the masonry, flights, ropes, bronze and paint. Add the following parts to the common stock.

| Need | What the builder must be able to vary |
|---|---|
| Water approach | Mooring and boat steps, tiered lake front, two high leaves with rings, a pierced ornament wide enough to enter, roof catch bowl and rain pipe |
| Deep well | Square opening, return flights and landings on at least three levels, views both ways, barred gallery, two retracting floor halves, a shortcut unlatched from below |
| Water store | Stepped ledges and doors at several heights, marked gauge, sluice and wheel, a round cistern with drain and outlet, water planes at selectable heights |
| Swim | Submerged throat with a breathing well, inverted panel with a clear opening beneath, jointed ridge with projecting humps and a continuous submerged tread |
| Lifting gear | Fluted weights with carved height signs, pulleys, fixed and moving chain, pull stations, four-point suspended stone, tipping trough, push and pull lever, turning marker and linked gate |
| Traps | Replaceable or falling slab, chipped lintel block, smooth and worn steps, masked ports for darts and spears, spike arm. Engines, harm and triggers stay with the game |
| Pictures | A relief wall and a tablet that accept arbitrary outlines, dry and coloured versions in register, six examples, a mirrored subject, a continuous multi-part picture, repeated figures with gaps, branching stripes, five door faces with interchangeable marks, wet print |
| Fittings | Rotatable seat, nest, stoppered pouring vessel and ceremonial collar. Use the shared bench and lamps |

Each moving part needs its own origin, axis, limits, collision and two poses. Scripted changes, characters, plants, water surfaces, script timing and takeable records remain on the game side. The model test uses unrelated subjects and a working reservoir.
