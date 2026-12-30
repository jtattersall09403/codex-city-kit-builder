# Handover: lilmothiit

Written on 30 December 2026, 21:00 UTC, by the lead's order to wrap up. **The lane is not finished.** The kit is built, furnished, walks without a fault and builds clean, but no scene or room has met the bar of 95 per cent of its study. Its best is 82, its poorest 45. Nothing of the kit is merged into main; its shared code is.

## What stands

- **Kit**, `kits/lilmothiit-den/`: read `USE.md` first, then `den_stock.py` (sheets and skins), `den_form.py` (chambers and passages, the snap rule), `den_fit.py`, `den_room.py`, `den_rich.py` (what breaks out of walls), `den_turf.py`, `den_lake.py`, `den_wild.py`, `den_green.py`, `den_paint.py`. Furnishing sets: `den_sets.py`, `furnish.json`. Things of its own that a player takes: `items.json`.
- **Show**, `cities/show-lilmothiit/`: five scenes with six rooms: `s_den.py` (Warren), `s_kites.py` (KiteHall), `s_shell.py` (ShellPits), `s_lake.py` (LakeTavern, HalfShop), `s_mould.py` (MouldHalls).
- **Export**: 279 models, 2,202,669 triangles, 77 far models. The heaviest view is 263,359 triangles in 34 draws, inside the limits of `cost.py`.
- **Checks that pass** on this commit: the walk of all five scenes (20 doors, 0 faults), `solved.py`, `furnished.py`, `loose.py`, `shared.py owed`. **That do not**: `studied.py` (all 15 studies short) and `handover.py` (the same, and the strangers' sitting, below).
- **On main**, for every kit: `lite/hand.py` (root masses, lashings, grown logs, cut-stone arches, a spine, a canoe), `sheets/soil.py` (dug earth, trodden floor, lime wash, soft mould, bone), with rows, pictures and tests.

## Scores

By fresh readers with `tools/closeup.py`, the whole / the mean of the counted squares. There were two readings. The last was drawn before 20:00 UTC.

| Scene or room | Study | First | Last |
| --- | --- | --- | --- |
| lake-tavern, the landing | lake-landing | 65 / 62 | 82 / 78 |
| kite-hall, the hollow way | kite-hill | 72 / 71 | 78 / 72 |
| KiteHall | kite-hall | 60 / 51 | 74 / 65 |
| Warren | warren | 70 / 58 | 70 / 57 |
| LakeTavern | lake-tavern | 60 / 59 | 68 / 64 |
| ShellPits | shell-pit | 45 / 40 | 68 / 62 |
| den-village | den-village | 65 / 63 | 65 / 62 |
| KiteHall, the school | school | 58 / 56 | 62 / 50 |
| KiteHall, the sickroom | sickroom | 52 / 48 | 60 / 48 |
| HalfShop | half-shop | 55 / 51 | 55 / 53 |
| LakeTavern, the drowned room | drowned-room | 50 / 48 | 55 / 58 |
| shell-pits, the bank | shell-bank | 48 / 44 | 50 / 51 |
| MouldHalls | mould-hall | 45 / 36 | 45 / 38 |
| MouldHalls, under the backbone | backbone | 40 / 32 | 45 / 38 |
| mould-halls, the bone hill | bone-hill | 35 / 24 | 45 / 44 |

Every square, with what it lacks, is in `studies/close/<name>.json`.

## Changed after the last reading, and read by nobody

Read again before you build more: several of the faults in those files may be gone. I looked at the pictures myself and thought them better, which is no verdict.

- Earth, floor, lime, mould and bone are painted anew. The old ones went smooth and orange by firelight, and the mould had an edge like cut paper.
- The school's drawing is painted anew and larger, and nothing grows over it. The wall paintings had a mottle that `field.develop` put there; they are now laid with depth 0.
- Timber is planed, not adzed: the adze marks read as rings round every log.
- Corner shade by `lite/shade.py` in every room and outside. It had never been run.
- Lashings of single turns, smoother roots and ribs, gathered curtains, earth ledges in the pits, a stepped ladder, herbs from `sheets/hung.py`, a lantern over the school and the sickroom.
- In the last build of all the relief of earth and lime was lowered, because it read as crocodile skin and dimples. No picture has been drawn since.

## What is left, worst first

1. **MouldHalls** (B3 25, C1 25, C3 30, C4 30). The map's lines are too thin and faint: widen `den_room.coast`, `mould_line`. A bench and jars stand in the pool (`R.by`, `st(C_, ...)` in `s_mould.py`): take them out. `den_room.fur` takes its picture from five bright spots of the OLD mould sheet, so its cushions are now dark: find the spots again in `LmMould_g.png`. The bank wants stones, sherds and sticks. More roots at the crown.
2. **Under the backbone** (A3, B4, C4 30). The spine is one form mirrored: `hand.vertebra` wants knobs, sockets and a difference from left to right. Lamps in the hollows, a tooth string, a lantern on a crate, boulders at the ribs' feet.
3. **Bone hill** (B2, C2 30, B1 35). Low mossed plates at the near end, stones and ferns at the bank's foot, a deeper dark behind the bones. The view is too far off: come nearer to the slide.
4. **Shell bank** (A3 25, B3 28, C2 35). The bank's caps are flat slabs and its face is folded: more points in `den_wild.shell_cliff`. The heaps before the broken pit hide its foot: lower the `drift`s in `outside`. Loose clams, fallen jars.
5. **HalfShop** (B3 30, A4 35, B2 35). The relief foxes cannot be read, since they wear the wall's own stone: darken the band behind them (`carved_band(plain=True)`), lighten the foxes (`den_rich.relief`). The board shelves have goods rows marked full and look nearly empty in the picture; I had begun to look in `viewer/explorer/goods.py: spread` and have not found why.
6. **Drowned room** (B3 35, A3, B4 40). The same foxes. The round niches look like hoops on the wall, perhaps because their backs are as bright as it: try `back=.45` in `den_room.niches`. The cornice reads as broken sticks: smaller gaps, one tone. The mat skirt stands where the study has a stone dome.
7. **School and sickroom** (A3 20, B1 30; A3 25, A2 30). Toy beasts on the bench, straw and pillows in the beds, vessels in the clay cases, thin torn cloth.
8. **Warren** (A1 35). Roots and a second set of ribs over the dome.
9. **den-village** (A4 45). More huts round the pool; the left hut's crown is bare of leaves; the rear hut needs a nearer view.
10. **Tavern, great pit, hall, landing, hollow way**: single squares, in their files.

Then the strangers' sitting: `progress/seen` holds round 3 of older drawings. Draw all 57 views, run `again.py`, two fresh readers, `handover.py rows`. The `saw` lists must be made again with `sitting.py`, whose origin was wrong for four scenes. Then the lines that the walk prints about solids in the way outside, the kit's picture, `export.py push` again, the register's row to `exported`, the merge.

## What failed, so that you need not try it

- More parts on a poor surface. The second round added roots, ribs and stones to every room and the means of the inside rooms hardly moved. Laying the study and the render one over the other at one size showed at once that surface and corner shade were the lack. Start with that.
- Mould as polygons of light on the wall: cut paper. As modelled cushions they need the sheet's brightest places.
- A root mass at every joint: 60,000 triangles in one dome. About eleven round a hole are enough.
- An export that is refused leaves the old pictures standing, and I read old ones twice. Look for the line `N models, M triangles` before you draw.

## Build, draw, read

```
python kits/lilmothiit-den/den_paint.py cities/show-lilmothiit/draft/maps            # sheets, once; add names to paint some again
python tools/solved.py check show-lilmothiit && python cities/show-lilmothiit/build.py export      # 4 min; must print "N models, M triangles"
python cities/show-lilmothiit/scenes_make.py && python kits/core/lite/cost.py show-lilmothiit
python tools/explore.py show-lilmothiit --scenes den-village --all --walk             # each scene: kite-hall shell-pits lake-tavern mould-halls
python cities/show-lilmothiit/one.py OUT "mould:the first hall,the second hall"   # the quick loop, one scene alone (den kites shell lake mould)
WIDE=2560 python cities/show-lilmothiit/shots.py OUT "den-village:from the path"      # the pictures a reader gets; the views are in hold.py, SEE
python cities/show-lilmothiit/hold.py OUT BRIEF [study ...]                           # writes a brief for every three studies: one fresh reader each
```

## Owed by others

- **Intake**: nothing yet. The last build is on `export/show-lilmothiit` at 6d309327, made at commit a0939a7a, so that nobody builds it twice. No place should take the kit before it is read again.
- **Fal**: no more pictures; the 15 studies are the bar.
