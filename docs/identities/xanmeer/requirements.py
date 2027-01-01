"""python docs/identities/xanmeer/requirements.py     Writes requirements.md from the table below and counts what the scenes cover."""
from pathlib import Path
N = dict(soul='Soulrest', ayi='Ayiin', und='Undercut Hill', tur='Turtle Gate', oxa='Oxayo', tek='Teku-Sul', cla='Stone Claws', zes='Zeshul-Tha', dro='Drowned Tree', sun='Sunstone Spire', vas='Va-Seeth',
         cro='Crocodile Light', tar='Tarak Shan', buc='Bucalos', gro='Sunken Grove', tum='Tumbled Xanmeer', spe='Broken Spear Camp', tse='Tselan', hix='Hixinoag', tht='Thtithil-Gah', han='The Open Hands', nin='Ninth Shaft', lea='Leaning Idols')
# id, part, places, held or already made, what is made here, scenes that show it
P = [
('tier', 'Stepped tier: battered foot, framed band, coping; run, outer and inner corner, any height', 'soul ayi tur tek zes dro sun vas tar buc tum spe tse lea nin', "Tsonac's terrace has no batter and belongs to its streets", '`tier`', 'WHL'),
('stair', 'Stair flight with sloped cheeks, dry or running down into water', 'soul ayi tur tek cla dro sun cro tar buc tum spe tse han lea nin tht', "Tsonac's `stair` and `cheek`, redrawn on the shared mesh", '`flight`', 'WHCL'),
('ruin', 'A breach in any of these, with its core showing and its blocks on the ground', 'tek zes dro vas tar buc tum cro sun tht nin', 'none held: Nordic rubble is the wrong stone', '`ruins.breach`, `tumble`', 'WCL'),
('house', 'House of one or two rooms on a tier: walls, door, window, crown, flat roof', 'ayi tur sun tar nin tse soul oxa', "Tsonac's house fronts", '`house`', 'WHL'),
('gate', 'Carved gateway with a lintel of fangs, a turtle or a reptile', 'tur tum gro tek tar ayi soul', "Tsonac's two gates are for streets", '`ruins.portal`', 'W'),
('head', 'Reptile head, from the size of a post to the size of a house', 'cro hix gro tur tek soul', 'mod Argonian heads are statues a metre high', '`carved.head`', 'WC'),
('figure', 'Carved stone figure larger than a house door: seated, or bearing', 'han lea soul', 'none held', '`carved.idol`', 'L'),
('band', 'Carved and painted bands, panels and reliefs', 'soul ayi tur tek dro sun cro tar buc tum spe nin gro', "Tsonac's sheets, in this age's bleached colours", 'sheets `XanTrim`, `XanRelief`', 'WHCL'),
('hall', 'High hall with piers and a stepped vault', 'tek dro cla tar buc han lea spe tht ayi tum sun', "Tsonac's rooms are one storey", '`halls.vault`, `gable` on `inside.wall`', 'WL'),
('room', 'Square rooms one over another on a stair', 'cro cla vas zes buc tum oxa', '', '`inside.chamber`', 'C'),
('way', 'Passage: run, turn, steps, end', 'buc tar tek ayi dro nin cro vas', '', '`halls.passage`', 'W'),
('flood', 'Flooded floors, doorways under water, and the line the water leaves', 'tek cla zes dro cro vas hix tht han buc tum ayi', '', '`drowned.drown`, `silt`, `egg_tier`', 'W'),
('shaft', 'Shaft through floors, a floor that has dropped', 'cla vas buc tum ayi', '', '`halls.shaft_floor`', 'C'),
('seal', 'Stone slab that seals a room, with sockets for stones', 'tek buc ayi cla dro', '', '`relics.slab_door`', 'W'),
('altar', 'Altar and offering shelves', 'tur sun tar tum dro gro nin lea cla', 'the game\'s altars are Nordic or of the Nine', '`relics.altar`, `offering_shelf`', 'WL'),
('niche', 'Wall niche: for a lamp, an egg, a jar, a body or a sleeper', 'oxa tht cro vas tur ayi soul', '', '`inside.wall(niches=...)`', 'WHCL'),
('star', 'Floor cut with a plan or with stars, with basins in it', 'tek gro', '', '`relics.star_table`', 'W'),
('dead', 'Benches and shelves for the dead', 'dro vas tar', 'held skeletons lie on them', '`relics.bier`', 'W'),
('lamp', 'Bowl for fire on a foot, and the great lamp', 'cro tum sun tek tar buc cla dro han lea', 'held braziers are Nordic or Imperial', '`fittings.firebowl`, `outside.lamp`, `relics.great_lamp`', 'WHCL'),
('sunstone', 'Glowing stones: a sun stone, vakka stones, lit yellow glass', 'sun tek', '', '`relics.vakka`', 'W'),
('bronze', 'Bronze: a disc, chains, a gate', 'ayi sun vas tar', '', '`relics.sun_disc`, `craft.chain`', 'WH'),
('bar', 'Pull-bar in the wall between carved jaws', 'cla ayi', '', '`relics.jaw_bar`', 'C'),
('water', 'Stone channel, spout and a fall over a step', 'ayi tur tse', 'the falling water is the game\'s', '`outside.channel`, `basin`, `crossing`', 'H'),
('pool', 'Sunk stone basin', 'buc gro tek', '', '`halls` round a floor laid lower', 'W'),
('home', 'Terrace house whose roof is the street above', 'tse ayi soul', '', '`house` on `tier`', 'H'),
('paving', 'Paved court, road and causeway', 'dro tum tht tek soul tse sun cla', '', '`paving`', 'WHCL'),
('quay', 'Quay edge with steps, mooring stones and a stone crane', 'tse oxa ayi', "Tsonac's crane; `works.boat`", '`quay`, `mooring`', 'H'),
('quarry', 'Quarry: sawn benches, wedge holes, ramp, cut blocks', 'und lea tse oxa', "Tsonac's quarried rock face is one piece", '`outside.quarry`, `ramp`, `blocks`', 'L'),
('drum', 'Round wall and column of coursed stone', 'oxa cro', '', '`ruins.drum`', 'C'),
('claw', 'Curved claw post', 'cla soul', '', '`ruins.claw`', 'W'),
('cave', 'Room cut in living rock', 'lea oxa ayi', "Tsonac's cut-rock wall panels", '`inside.wall(kind="rock")`', 'L'),
('heap', 'Heaps: fallen blocks, silt, bones', 'zes buc tum tur lea tar', '', '`ruins.tumble`, `drowned.silt`', 'WCL'),
('green', 'Roots, creepers and slime on stone', 'tek dro tht tar buc tur zes', 'roots as thick as houses are root-canopy\'s', '`outside.wall_creeper`, `ruins.roots`, `lianas`, `curtain`', 'WHL'),
('daylight', 'Light well', 'sun cla buc nin tek', '', '`halls.vault(open_=True)`', 'WL'),
('jars', 'Oil and store jars as tall as a man', 'cro nin tse', 'held urns come to the waist', '`wares.jar`', 'HC'),
('sleeper', "A Stone-Sleeper's furniture: neck-stone, bed ledge, hearth, bench, shelf", 'tse ayi oxa lea', "Tsonac's `bench`, `oven`, `tier` are for a town", '`fittings.bed_ledge`, `hearth`, `counter`', 'HL'),
('tilt', 'Whole rooms standing at a slope', 'zes tum', '', 'any set turned as one: not shown', ''),
('hollow', 'Steps going down round a court or water', 'sun spe tht lea', '', '`tier(corner="in")`, `quarry(corner="in")`', 'L'),
]
LEFT = """Soulrest's Palace dome, avenue plinths and ministries (Imperial frontier's stone) and the wraxu cut in its sides; the hill lid and the four legs of Undercut Hill; Oxayo's pointed tie-stones and horn; Turtle Gate's turtle as large as a house; Teku-Sul's stone roots (root-canopy); Va-Seeth's anchor chains and salvage; Tarak Shan's siege ramp and mines; the eleven open floors and onyx bath of Bucalos; the seven poses of The Open Hands; Tumbled Xanmeer's underside with its drains; Broken Spear's fence and mask pegs; Tselan's Velothi street; the root cups of Thtithil-Gah; the bird skeletons and nest of Ninth Shaft; Hixinoag's raft; the sun stone on its four chains (one glowing stone of the kit, at another size, hung on `craft.chain`)."""
ROOMS = """| Kind of room or space | Who uses it | Places |
| --- | --- | --- |
| Temple hall, half flooded | nobody; dreugh, crocodiles, slaughterfish | Teku-Sul, Stone Claws, Drowned Tree, Ayiin, The Open Hands |
| Sealed chamber: star table, offerings, the dead | the priests who shut it | Teku-Sul, Bucalos, Stone Claws, Drowned Tree, Sunken Grove, Ninth Shaft |
| Rooms on a shaft or stair | smugglers, salvage crews, robbers | Crocodile Light, Va-Seeth, Stone Claws, Bucalos |
| Terrace home | a Stone-Sleeper household | Tselan, Ayiin, Oxayo |
| Shop or store in a terrace room | an elder, a shopkeeper, a boatman | Tselan, Ayiin, Oxayo |
| Quarry, its yard and its cave | quarrymen, and the thieves below | Undercut Hill, Leaning Idols, Tselan |
| Pyramid top, with its altar and lamps | the tree-minder, visitors | Turtle Gate, Sunstone Spire, Tarak Shan, Tsonac |
| Quay and stepped street | everyone | Tselan, Oxayo, Soulrest |
"""
DEEP = """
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
"""
SC = dict(W='The drowned temple', H='The stair street', C='The crocodile light', L='The idol pit')


def main():
    o = ['# What the xanmeer kits must make', '', '*Written by `python docs/identities/xanmeer/requirements.py` from its own table. Change that, not this page.*', '',
         'Read from all 23 places of `places.md` that are still to be built. Loose things, plants and flames are always the game\'s own. Every part two or more places ask for is here.', '',
         '| Part | Places | Which | Already held or made | Made here as | Shown in |', '| --- | --- | --- | --- | --- | --- |']
    got = 0
    for i, w, pl, held, made, s in sorted(P, key=lambda r: -len(r[2].split())):
        got += bool(s); o.append(f"| **{i}**: {w} | {len(pl.split())} | {', '.join(N[k] for k in pl.split())} | {held or 'nothing'} | {made} | {', '.join(SC[k] for k in s) or 'no scene'} |")
    o += ['', f'**Coverage: {got} of {len(P)} parts are used in a scene, {round(100*got/len(P))} in 100.**', '', '## Rooms and spaces', '', ROOMS, '## Left for the place', '', LEFT, DEEP]
    Path(__file__).with_name('requirements.md').write_text('\n'.join(o)); print(got, len(P))


main()
