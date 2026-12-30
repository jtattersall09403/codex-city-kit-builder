# Handover: woven reed and floating villages

30 December 2026. **The kit is built, furnished, drawn and exported. It is not finished: none of its 17 pictures has reached 95 per cent of its study.** It is not merged into main.

## Done

- `kits/woven-reed` and `kits/floating`, each with a `USE.md` and its furnishing sets. They cover 61 of the 64 parts the places ask for ([requirements](requirements.md)).
- `cities/show-woven-floating`: five scenes, twelve rooms, three yards, all furnished. All 24 doors were walked both ways with no fault.
- Every scene and room has a study. Each was held against it by fresh readers, square by square, five times or six.
- The last cold reading, with the eight pictures that changed after it read again: 31 of 40 good, 9 basic, 0 broken.
- The heaviest view is 260,178 triangles and 37 draws once joined, inside the limits.
- `solved.py`, `furnished.py` and `loose.py` pass. `register.py` names no fault of these two kits.
- What other kits can use is on main: strewn straw, painted friezes and faces, hung fish and herbs, creased leather, stitched lit hide, a rounded lashing, wool and fur.

## Owed: the studies

The score of the whole picture and the mean of its squares, of 100. The bar is 95 for both.

| Picture | Whole | Mean | Poorest squares | What would raise it |
| --- | --- | --- | --- | --- |
| BellRoom | 94 | 93.5 | B1 91, C1 91, A2 92 | fringe thick enough to see, paint that has lifted at its edges, a pitted rim on the lashed mouth |
| TowerRoom | 93 | 93.9 | B4 88, A2 90, A4 91 | a framed, slanted desk; a scroll with writing (a stand-in now); thinner reeds at eye height |
| BasketRoom | 92 | 90.3 | B2 76, C4 83, B3 85 | a shelf on ropes with net bags; a fire under the fish |
| RiderRoom | 91 | 90.6 | C2 80, B4 87, A2 89 | carving in the masks deeper than their paint; planks seen in the shields; a stained work table |
| book-bells | 90 | 89.1 | A3 81, B3 83, B4 86 | stitched seams in the painted hides, brackets at the flared top, dry reed fringe under the rafts |
| HomeRoom | 88 | 86.3 | C3 82, A3 83, C2 83 | mats with frayed ends, one stout lashed post, cloth that folds |
| TowerHall | 86 | 82.8 | C3 68, B1 70, C2 73 | bindings of rope on the great posts, a stone hearth, nets and strings of shell |
| HuntersHutRoom | 84 | 78.2 | C2 62, C3 62, C4 65 | sacking and torn mats over the clay, a lashed table rim, a roof that differs from the wall |
| LanternRoom | 83 | 81.0 | B4 73, B2 75, A2 76 | raised stitching in the lit hides (the preview draws their light at 512), a shelf of bottles behind the counter, embers |
| MootRoom | 82 | 80.1 | C2 68, A4 70, C1 76 | round ribs in the vault, twisted rope at each tie, a deep reed floor |
| ShellRoom | 80 | 78.1 | C1 65, B1 66, C4 67 | planks and wet stain on the ledge, rope round its rim, pearl set in the band |
| reed-island | 80 | 78.0 | C3 65, C4 65, B1 78 | seedlings in rows and leaf crops in the planters, ribs and cut ends in the boats, a crossed ridge |
| HullStore | 80 | 75.9 | A4 68, C1 68, C2 70 | split and mossy boards, soft rolls of hide, a rack for the poles |
| tower-and-shell | 78 | 75.4 | C2 50, C1 55, C4 65 | nets, weed and traps on the fence, growth on the stilts and floats |
| lantern-inn | 76 | 73.4 | B2 68, C2 68, A2 72 | rope, moss and weed on posts and landing, a plank door, a rounder cap |
| leviathan-camp | 72 | 73.8 | B2 52, C1 55, C2 65 | bone with seams, cracks and rooted teeth; hides laced in their frames; mud banked at each foot |
| RibHall | 66 | 61.9 | B4 42, A1 45, A4 45 | a study of its own kind; then depth and lashing in its hide walls and roof |

How to read this:

- **The scores have levelled off.** The first cures raised them most, in the moot hall from 75 to about 85 and in the reed house from 87 to about 90. The last two rounds moved them no more than two readers differ over one unchanged room, up to 6 points.
- **The upper five need finish, not new parts.** They are the ones to do first.
- **The rib hall needs its own study.** `woven-hall-inside` came with the brief and shows a hall of wattle and thatch, which these hunters do not build. The Fal account ran out of credit at about 19:30, before one could be made from our own picture.
- **Two causes run through most of the lower ones:** ties that read as flat bands (`craft.bind` and `cover.bundle` draw a strip of the rope row, never a twist), and the want of nets, weed and rope on what stands in water.

## Owed besides

- The pictures called basic (book-bells-6, book-bells-7, book-bells-8, lantern-inn-1, leviathan-camp-1, leviathan-camp-2, leviathan-camp-3, leviathan-camp-4, leviathan-camp-5): the shelves of old books in the bell; clay bells without a lip or clapper; the turf bank, which is one smooth shape; reeds and lily leaves near the eye; the skull and the ribs, smooth and all alike; the camp's mud, whose streaks read as noise; the gallery's roof, one weave from end to end.
- The walk's lines that may meet a player: a solid under each trunk rack and beside the hoods of the family's house and the hunters' hut hangs lower than what is drawn, and one walked point falls through the lean-to's slope.

## Where things are

| For | Open |
| --- | --- |
| A house, outside or in | `kits/woven-reed/woven.py`: `run`, `round_`, and each with `_inside` |
| What fills a corner or a deck | `kits/woven-reed/dress.py` |
| Rafts, islands, boats, moorings | `kits/floating/afloat.py` |
| A scene or a room | `cities/show-woven-floating/<scene>.py`; `place.py` holds `Scene`, `Room`, `Yard` |
| What each reader said | `cities/show-woven-floating/draft/seen.json`; `studies/close/` for the squares |
| What worked after it failed | `cities/show-woven-floating/lessons.md` |

## How to build and draw it

```
cd cities/show-woven-floating
python try.py reed-island            # one scene: counts, limits, furnishing faults; 10 to 30 seconds
python build.py                      # writes only the models that changed
cd ../..
python tools/explore.py show-woven-floating --all --pictures --walk     # 6 to 8 minutes; --scenes a,b for some
python cities/show-woven-floating/hand.py                               # pictures into draft/pictures; clears their readings
python tools/handover.py reader show-woven-floating                     # the message for a cold reader
```

## Learned

- Crop a picture to the thing a reader names before curing it. Each fault had one plain cause that the whole picture hid.
- `place.spin` turns points and gives a matrix; `woven.spin` gives a direction.
- A room's free floor is read off its mesh, so loose reed higher than 3 cm on the floor moves the furniture.
- A fault that three readers name in three rooms has one cause in a shared part. Look at it enlarged before anything else is cured.
- Paint a changed sheet (`paint.py NAME`) before `build.py`, and draw only when the build has ended well.
- A closer render is `node shoot.js` in the explorer's folder at 2560 wide; `tools/closeup.py` cuts it.
