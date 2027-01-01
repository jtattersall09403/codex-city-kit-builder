# Kothringi: where it stands, 1 January 2027, 18:45Z

**Not finished.** The bar is 95 for the whole and for the mean of the squares; no scene or room is there yet. Furnishing, loose things, surfaces, doors (22 crossings) and cost pass their checks. Exports go to `export/show-kothringi`; the last is of 18:06Z. Nothing but shared code has gone to main.

## How far it is

Whole / mean of squares, by a fresh reader, 18:10Z. The table of the day's four readings is at the end of [the work log](worklog.md).

| 85 and over | | Under 85 | |
|---|---|---|---|
| HillHouse | 89 / 91 | seam | 81 / 83 |
| NeighbourHouse | 90 / 90 | knights | 82 / 84 |
| CaptainsTomb | 87 / 89 | Mine | 80 / 78 |
| RelicSmith | 86 / 89 | hill | 77 / 82 |
| GuestHouse | 87 / 89 | deep | 78 / 82 |
| WetCellar | 87 / 88 | CairnHall | 80 / 78 |
| pool | 85 / 88 | ChimeGallery | 66 / 66 |
| Barracks | 85 / 86 | | |
| FounderHouse | 86 / 86 | | |

Readers of one picture differ by up to six points: take the middle of three.

## What made the difference

The stone. A sheet with joints painted on it reads as paper beside a player, in relief or not. `lite/fieldwall.py` builds every stone as a body; `lite/rockwall.py` carves living rock. How to call them is in `kits/kothringi-stone/USE.md`, "The stone". Changed since the last reading and not yet read: the gallery's split courses and window arches, the singers and the rock behind them, the calmer sheet of dressed stone, the hill house's hearth, leaves and carved face, the racks, the kilns, the royal hall's wall.

## Start here

```
export NIFLY=$PWD/work/scratch/nifly          # built as docs/site-kit.md says
python kits/kothringi-stone/ko_paint.py cities/show-kothringi/draft/maps [KoStone ...]      # sheets; not committed
python kits/kothringi-stone/ko_sculpt.py [OUT] [KoCaptain|KoFigures|KoGuard]                # the sculpted figures, then paint the same names
python cities/show-kothringi/bench/view.py hill pool      # heaviest view of a scene: 404,000 at most. bench/limits.py: each model
python tools/solved.py check show-kothringi               # before a build: it stops the export
ONLY=hill,deep bash cities/show-kothringi/bench/full.sh   # build, room records, pack, pictures 2560 wide. Without ONLY: all, 15 minutes. Log: work/scratch/go6.log
python cities/show-kothringi/bench/ready.py; python cities/show-kothringi/bench/ownready.py      # empties the scores, cuts the new pictures. The readers' brief: bench/ask.txt
python kits/core/lite/layout.py show-kothringi            # stairs, headroom, what floats
```

The build takes the last commit, in a tree of its own.

## Left, by scene

1. **ChimeGallery, CairnHall**: read them again first. Then real hand prints on the grave slabs, chains on the chimes, fallen stones at the breach, a pool rim without gaps.
2. **Mine**: the lamp ledges glow without a lamp; the floor patch in the side chamber; tools and ore.
3. **deep**: the bank over the tomb is bare earth with blocks on it: great roots and rock ledges. The stair on its side leads nowhere.
4. **hill**: the way needs earth, moss and litter between its stones; growth and fallen stones at the wall's foot; ivy.
5. **knights**: collars of the swords deeper; ribs that meet in a joint; wire and straps that hold nothing.
6. **seam**: the forge's cave, the spare beam, the kilns, awnings through stone, vines on the cliff.
7. **The rooms at 85 to 90**: more on shelves, benches and racks. The explorer draws few loose things; what is fixed must carry the room.

## Owed by others

- The explorer draws books, cloaks, skulls, bedding and chests as plain stand-ins. Each study's `leave` says so.
- The intake lays the held Ayleid pieces at the breach in the cairn hall (`draft/reservations.json`) and moving water by `water.json`.
- No Fal: the sixteen studies that exist are the bar.
