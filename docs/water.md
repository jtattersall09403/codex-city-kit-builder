# Water that moves: what you build for it

You build the stone. The water is a held piece of the game's, or one of ours made to your stone, and it goes into the export as a row. Never model a fall, a stream, a drip, foam, spray or a mist, and never leave a still sheet where water would fall. The measurements behind every number here are in [water-measured.md](identities/water/measured/water-measured.md).

## Start here

```
python kits/core/lite/water.py for docs/identities/<lane>/water.json
```

It prints, for each row of your list, the piece that falls there, its scale, and the hole your stone must leave. Then, in your scene's code:

```python
from lite import water, water_own
f = water.fall(drop=3.5, deep=.9, wide=1.2)        # lip to water, water to floor, width at the lip you would like: metres
f.hole                                              # the cut: see below
m.add(f.lip('stone')); m.add(f.basin('stone'))      # the plain faces the water touches. Stand your own courses, coping and wear on them, or build to f.hole
assert not f.through(my_stone, at, turn)            # every place where stone would stand in the water: it must be empty
rows += f.put(at, turn); still += f.pools(at, turn) # its rows. at is the lip; turn is counter-clockwise in degrees; at turn 0 the water falls towards -y
```

Outside: `water.write(draft, rows, anchor)` writes `draft/moving_water.json`. In a room: `room['moving_water'] = rows` and `room['still_water'] = still`, in the room's metres. `python kits/core/lite/water.py check cities/<city>/draft` reads them back. A lamp near a fall inside is right: 94 of 100 small ones in the game have one within 14 m.

## Pick the water first, then cut the stone

A fall is one piece with a size of its own. It can be scaled, never stretched, and it leaves its lip outwards. So choose the drop, the depth and the width, let `water.fall` pick, and cut to what it says.

| Lip to water | Depth | Wide, asked | Notch | Wall stands back | Lands this far out | Basin, wide by long | Metres a second | Draws |
|---|---|---|---|---|---|---|---|---|
| 1.5 | 0.6 | 1.0 | 1.01 | 0.12 | 0.4 to 0.9 | 1.8 by 1.7 | 1.7 | 10 |
| 3.5 | 0.3 to 0.9 | 0.9 to 1.2 | 1.28 | 0.29 | 0.5 to 1.2 | 2.3 by 2.4 | 3.2 | 12 |
| 6 | 1.5 | 2 | 1.54 | 0.43 | 0.6 to 1.5 | 2.8 by 2.9 | 3.4 | 12 |
| 6 | 1.5 | 4 | 3.73 | 0.29 | 0 to 0.5 | 6.1 by 2.9 | 2.8 | 13 |
| 12 | 4 | 6 | 5.99 | 0.55 | 1.6 to 6.6 | 10.5 by 10.8 | 4.1 | 18 |
| 30 | 8 | 4 | 3.06 | 3.3 | 0 to 4.3 | 7.6 by 10.3 | 4.2 | 18 |

A fall under two metres is at least a metre wide, and one of three to five metres at least 1.3: make its channel and its spout that wide. A piece scaled down to fit a narrower slot runs slower by as much, and under half its size it looks like oil. For a thin thread of water take `water.leak`.

The words of `f.hole`, in metres from the lip at (0, 0, 0):

- **`notch`** is the opening. It is a little narrower than the sheet, so that the sheet's two edges end inside your cheeks. **`cheek`** is how far the cheeks stand forward of the wall, **`over`** how high they stand over the lip, **`reach`** how far back the sill is flat. A lip without cheeks shows the bare edge of the sheet.
- **`sill`** is the top of the stone under the water, just below the lip. The water that feeds it stands **`feed`** metres over the lip (0.5 for a wide fall, about 0.1 for a thin one): lay the channel's surface at that height, right up to the lip, so that the sheet rises out of it. A fall that starts lower shows its cut top.
- **`wall`** is where the wall below the lip stands: this far behind it. Nothing of yours may be nearer the water than `keep`, the sheet's left, right, front and back at each height. For a way behind the water leave 1.2 m more.
- **`under`** is how far the foot goes under the water. It is always less than your depth. If you make the basin shallower later, ask again: a foot that comes out under the floor hangs in the room below.
- **`basin`** is the least pool. A wider one is better: the rings then have room.

More than one: `water.curtain(drop, deep, wide)` for a wall of water, `water.tiers([6, 7, 9], deep, wide)` for one run down several ledges, each starting above the last one's foot. Never end one fall where the next begins.

## The other kinds

| Kind | Call | What your stone gives it |
|---|---|---|
| Trickle from a crack, a pipe, a gutter | `water.leak(drop)` | a mouth 0.4 to 0.9 wide that stands 0.3 out of the wall, its front edge at the origin (the sheet begins 0.2 behind it and lies on it; its last tenth is faint and goes under the water, into the stone of the floor), and a small basin or a drain where it lands. `floor=True` makes a puddle, which reads worse |
| Drip | `water.drip(drop, wet, wide)` | clear air under it. It says how far its drops live: usually 5.8 m |
| Spout, a stone mouth | `water.spout(drop, deep)` | a mouth of `mouth`, the origin 0.1 m inside it, 0.3 to 5 m of drop for the light one. Under 1.5 m of drop say `solid=True` where stone or earth, and no room, lies 2.5 m under the basin: the piece is then large enough to run at a true speed, and its end stays in the stone |
| Channel, runnel, ditch | `water_own.channel(path, wide, deep, name)` | `c.trough(stone)`: a bed and two sides, falling 1 in 6 at most. Coping is yours |
| Chute, sluice, weir's face | `water_own.chute(path, wide, deep, name)` | the same trough, steeper. The water quickens on it by itself. End it over a basin |
| Film down a wall or a root | `water_own.wet_wall(path, wide, name, out)` | a face with nothing standing out of it more than 2 cm along the line |
| Brown, green or silted water | `water.fall(...).tinted('peat')`, or `green`, `silt`; the same for a leak, a spout, a drip. `colour='peat'` on a channel | as the clear one. The intake copies the held model in that colour. Foam stays white |
| Sap that runs | `water_own.sap(path, wide, name, out)`; where it lets go, `water.drip(drop, False, .2, slow=True).tinted('sap')` | a groove, or a root's face: lay the line on the skin, 7 cm off it. A pool of sap is the Hist's own plane: `water.pool(outline, level, deep, 'pool', 'sap')` |
| Pool, basin, cistern, well | `water.pool(outline, level, deep)`, `water.cistern(...)` | walls thicker than 0.06 m past the outline |
| Flooded room | `water.flooded(outline, floor, level, ceiling)` | see below |
| Water that rises or drains | `water.rising(outline, floor, low, high, seconds)` | walls watertight up to the high level, and a way out at both. What falls into it needs a ring that moves with it: a ring's row at the low level with `rides=[metres it rises, seconds]`, moved by the same script |

A sluice gate, a weir's boards and a pipe are yours. The water at them is a chute, a curtain of low falls or a spout. A run of water is joined end to end: channel, lip, fall, basin, next channel. Where a level race turns into a slope, make both with one `chute` line: two sheets show their joint. A tank or a pool has something that fills it, in sight, and one that drains has the pipe or the gate it drains by. Sap ends steeply, under the level of its pool, with `level` on its rows; laid flat on the pool it looks like a strip of cloth. A drip lands in one place: hang its drops and its ring over the same puddle. The worked example is `cities/show-water/scene.py`: a great fall with its race and sluice, two runs that step down a terrace, and a hall with a cistern, a dive and a tank that fills.

## Still water, and what makes it wet

1. **Water is level.** One pool, one height, one kind. Two kinds never meet at one height: part them by a lip or a wall.
2. **Draw the outline 0.05 m inside your stone**, so no edge of water shows. A square pool is a plane, a round one our round sheet, any other a sheet cut to the outline.
3. **It is only wet as deep as its box**: 14.6 m times the scale of a plane. The rows say `wet`; `deep_enough: false` is a fault.
4. **A room that one level fills** takes the room's own water (`how: cell`, and `water` in `room.json`). A pool in a dry room is a plane. Both are marked as having water; no room of the game has a plane without the mark.
5. **A way out of every pool** deeper than 0.9 m: a slope or steps, the last no more than 0.45 m under the water, one on each side of a wall that divides it. `water.way_out` makes them.
6. Land stays 0.5 m or more over or under a wide sheet, except at a sloping bank.

## Look at it moving

```
python tools/water/moves.py cities/<city>/draft                     # arithmetic, a second: every loop closes, runs the right way, at the right speed, and like meets like
python tools/water/strip.py <city> <scene> "<view>"                  # one view at nine moments, after tools/explore.py has packed the scene: work/explore/<city>/strips/
```

The strip prints how far the pictures at the start and the end of the loop differ: 0.00. Give the strip, never one still, to your reader, who says what moves, which way and how fast. The explorer shows our own drawing at the held piece's size and speed. Its colour, shine and mist are not the game's.

Our own channels, chutes, films and sap need a game file: `water_own.write(rows, 'draft/Data/meshes/Argonia/Water')`, once, at the export. It reads each file back.

## What must not be

- Foam, spray or a ring with no water under it, or tilted.
- A piece whose row says `shut`: our game's copy of it asks for a sheet nobody ships.
- More than 60 draws at one fall with its surroundings. The rows give the sum.
- A lip, a beam or a statue's hand in the sheet: `f.through(mesh)` finds it.

Something here does not fit your stone? Write one line in `docs/identities/water/questions.md` on main and go on with the nearest row. The water lane answers there.
