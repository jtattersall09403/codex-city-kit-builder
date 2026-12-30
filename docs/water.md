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

| Lip to water | Depth | Wide, asked | Notch | Wall stands back | Lands this far out | Basin, wide by long | Draws |
|---|---|---|---|---|---|---|---|
| 1.5 | 0.6 | 1.0 | 1.01 | 0.12 | 0.4 to 0.9 | 1.8 by 1.7 | 10 |
| 3.5 | 0.3 | 0.9 | 0.78 | 0.24 | 0.3 to 0.8 | 1.7 by 1.7 | 10 |
| 3.5 | 0.9 | 1.2 | 1.28 | 0.29 | 0.5 to 1.3 | 2.3 by 2.4 | 12 |
| 6 | 1.5 | 2 | 1.54 | 0.43 | 0.6 to 1.5 | 2.8 by 2.9 | 12 |
| 6 | 1.5 | 4 | 3.73 | 0.29 | 0 to 0.5 | 6.1 by 2.9 | 13 |
| 12 | 4 | 6 | 5.99 | 0.55 | 1.6 to 6.6 | 10.5 by 10.8 | 18 |
| 30 | 8 | 4 | 3.06 | 3.3 | 0 to 4.3 | 7.6 by 10.3 | 18 |

The words of `f.hole`, in metres from the lip at (0, 0, 0):

- **`notch`** is the opening. It is a little narrower than the sheet, so that the sheet's two edges end inside your cheeks. **`cheek`** is how far the cheeks stand forward of the wall, **`over`** how high they stand over the lip, **`reach`** how far back the sill is flat. A lip without cheeks shows the bare edge of the sheet.
- **`sill`** is the top of the stone under the water, just below the lip. Under a wide fall the river above stands **`feed`** metres over the lip, so the sheet begins under it.
- **`wall`** is where the wall below the lip stands: this far behind it. Nothing of yours may be nearer the water than `keep`, the sheet's left, right, front and back at each height. For a way behind the water leave 1.2 m more.
- **`under`** is how far the foot goes under the water. It is always less than your depth. If you make the basin shallower later, ask again: a foot that comes out under the floor hangs in the room below.
- **`basin`** is the least pool. A wider one is better: the rings then have room.

More than one: `water.curtain(drop, deep, wide)` for a wall of water, `water.tiers([6, 7, 9], deep, wide)` for one run down several ledges, each starting above the last one's foot. Never end one fall where the next begins.

## The other kinds

| Kind | Call | What your stone gives it |
|---|---|---|
| Trickle from a crack, a pipe, a gutter | `water.leak(drop)` | a mouth 0.4 to 0.9 wide. It may end in the air |
| Drip | `water.drip(drop, wet, wide)` | clear air under it. It says how far its drops live: usually 5.8 m |
| Spout, a stone mouth | `water.spout(drop, deep)` | a mouth of `mouth`, the origin 0.1 m inside it, 0.3 to 5 m of drop for the light one |
| Channel, runnel, ditch | `water_own.channel(path, wide, deep, name)` | `c.trough(stone)`: a bed and two sides, falling 1 in 6 at most. Coping is yours |
| Chute, sluice, weir's face | `water_own.chute(path, wide, deep, name)` | the same trough, steeper. The water quickens on it by itself. End it over a basin |
| Film down a wall or a root | `water_own.wet_wall(path, wide, name, out)` | a face with nothing standing out of it more than 2 cm along the line |
| Brown, green or silted fall | `water_own.coloured_fall(drop, wide, deep, name, colour)` | as a fall. A clear one is always the held piece |
| Sap that runs | `water_own.sap(path, wide, name, out)`, `sap_drip` | a groove, or a root's face. A pool of sap is the Hist's own plane: a still row of type `sap` |
| Pool, basin, cistern, well | `water.pool(outline, level, deep)`, `water.cistern(...)` | walls thicker than 0.06 m past the outline |
| Flooded room | `water.flooded(outline, floor, level, ceiling)` | see below |
| Water that rises or drains | `water.rising(outline, floor, low, high, seconds)` | walls watertight up to the high level, and a way out at both |

A sluice gate, a weir's boards and a pipe are yours. The water at them is a chute, a curtain of low falls or a spout. A run of water is joined end to end: channel, lip, fall, basin, next channel. Start the lower channel at least 0.3 m under the fall's foot of foam.

## Still water, and what makes it wet

1. **Water is level.** One pool, one height, one kind. Two kinds never meet at one height: part them by a lip or a wall.
2. **Draw the outline 0.05 m inside your stone**, so no edge of water shows. A square pool is a plane, a round one our round sheet, any other a sheet cut to the outline.
3. **It is only wet as deep as its box**: 14.6 m times the scale of a plane. The rows say `wet`; `deep_enough: false` is a fault.
4. **A room that one level fills** takes the room's own water (`how: cell`, and `water` in `room.json`). A pool in a dry room is a plane. Both are marked as having water; no room of the game has a plane without the mark.
5. **A way out of every pool** deeper than 0.9 m: a slope or steps, the last no more than 0.45 m under the water, one on each side of a wall that divides it. `water.way_out` makes them.
6. Land stays 0.5 m or more over or under a wide sheet, except at a sloping bank.

## What must not be

- Foam, spray or a ring with no water under it, or tilted.
- A piece whose row says `shut`: our game's copy of it asks for a sheet nobody ships.
- More than 60 draws at one fall with its surroundings. The rows give the sum.
- A lip, a beam or a statue's hand in the sheet: `f.through(mesh)` finds it.

Something here does not fit your stone? Write one line in `docs/identities/water/questions.md` on main and go on with the nearest row. The water lane answers there.
