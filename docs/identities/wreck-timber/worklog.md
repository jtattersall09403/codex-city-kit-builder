# Wreck timber: work log

Each decision with its reason.

- **One hull form for everything.** Every place of the list asks for a ship cut, turned, opened or broken. The held ship models are closed shells, so nothing can be sawn from them and no room fits them. The lines of the retired Pale Harvest (`build/wreck`) were made general in `kits/core/lite/hull.py`; outside and inside are cut from the same numbers.
- **Sawn at frames, 1.2 m.** It is how a ship is built, and it gives every cut one face, deck and lining.
- **Laying over is a last step** (`pose`). A placed model turns only about the upright, so a hull that is keel up, heeled or on a slope is laid over in its own mesh, solids too.
- **Two sets.** Freebooters: tar, red sail with a black stripe, a veiled woman. Boat families: salt grey, blue band, a heron. The wreck-cutters show that a third set is one line.
- **Five scenes, four for the owner.** The sawn street is left out of the owner's page: its two hulls are the same ship's as the berth's.
- **Peoples.** The lane owns the pirates and smugglers, and everyone who lives in a ship. Three review scenes are theirs or the boat families'; the fourth is a wreck, because fifteen of the places are wrecks.
- **Held pieces.** Tables, stools, chests, pallets and all stores are held. Bunks, the ship's stove, chart table, lipped shelves, lockers, counter and arms racks are made: farm furniture stands off a round side.
- **A hammock is made.** The held one is 3.84 m long and does not hang between frames.
- **No machines.** The cage has an open gate and the bulkheads are open, with room for what is settled later.
- **Lamps.** One light to 8.5 m of ground outdoors. The other lamps glow by their glass.
- **Things on a slope stand on dunnage** in the broken ship. The game lays a held piece level, so each has a small level frame under it.
- **Stores find their own place.** `Room.fill` in `cities/show-wreck-timber/place.py` lays small stores on the free floor along what is built, clear of doors, beds, seats and chests, and moves one that does not fit.
- **The show's kit answers for its sheets.** `tools/solved.py` reads `kits` in scenes.json, so a show whose painters are in its kit passes the check that a city passes.

## The reader's sitting, 30 December

One fresh reader saw all 38 pictures: 4 good, 8 basic, 26 broken (and called both finished cities good). **The scenes are not at the bar.** None of it is cured: the lead's order to hand over came while the reader was at work. The findings are in `draft/seen.json`, grouped by cause in [handover.md](handover.md).

## Second session, with Fal, 30 December

- **Thirteen studies, 0.69 dollars.** Each was made from our own working picture, so that study and render share a camera. Prices: `studies/studies.json`. All kept at the first try.
- **The plank sheets were cured first**, because every hull, deck and wall wears them: tar in the joints and pairs of bled nails, the bright orange out of the oak, and planking dealt out in several tones with old paint on one plank in seven. That one change brought more likeness than any model.
- **`wt_dress.py` is new**: what finishes a hull and a room. Hooks, curtains on poles, shelves cut to the side, made-up berths, ports with lids, channels, shell and weed, the tide's line, yard gear.
- **Goods in the air had one cause.** A built surface's reserve is the solid up to its top (`position` + `extent[2]`), and ours were written the other way round. Cured in `Room.spot`, and the form is now in `docs/rooms-for-furnishing.md`.
- **A storey is not a dais.** The furnishing check took an upper berth for the floor below the captain's cabin and called the cabin unreachable. Cured in `kits/core/furnish/check.py`.
- **The great boat hangs from a mast** laid from rock to rock, in rope slings with blocks. The rocks are three metres taller for it.
- **Stairs in the great hall moved half a metre**, so that a person can turn at their head.
- **Curtains stop nobody** indoors; the two sail walls of the camp do.
- **A wood behind every scene**, as rows of plants: the studies showed how much a bare skyline cost us.
- **Nine views were drawn as eight**, so the views are ordered and the ninth is left to the walker.

## The readers' sittings, 30 December, second session

| Sitting | Pictures of ours | Good | Basic | Broken |
|---|---|---|---|---|
| First session's reader | 38 | 4 | 8 | 26 |
| Two readers, after the study rounds | 38 | 7 | 17 | 14 |
| Two readers, after the first cure | 38 | 23 | 6 | 9 |
| One reader, the cured ones only | 14 | 3 | 9 | 2 |
| One reader, the cured ones only | 11 | 4 | 7 | 0 |

One of the two readers of the third row opened few of its tiles, so its half (12 good, 5 basic, 2 broken) is the kinder one. The last two readers saw every picture in tiles.

What the cures taught:

- **Weed, sails and shell are form, not a picture.** Cut-out cards were named in ten pictures. Weed is now narrow straps, sails hang in uneven folds with a hem, seams and patches, shell grows in dense clumps.
- **No two breaks alike.** A plank's end is a slanting split, one splinter left standing, or a few uneven teeth, and has its thickness seen from within too.
- **A thing hung is seen to be carried.** Hangers from the beam to irons on the rail, and props under it.
- **A brace over a shelf reads as a fault.** `hull.beams` can leave a knee out.
- **What a player takes** (the owner's rule of 30 December): coats, bags and cushions are no longer modelled, and shells are gone from the tide's line. Held rope coils on open floors were replaced by stores too big to carry. Smoked fish is a new harvested thing in `kits/wreck-timber/items.json`.
- **The hold of the wreck had no solid sides.** The line that lays them stood behind a comment mark. The door walk found it; no picture could.
- `viewer/explorer/goods.py` is main's own again. My change to it (the free height over a built board) was undone by the rule that no lane changes the explorer.

## The scores against the studies, 30 December, evening

After those sittings a fresh reader scored each render against its study, whole and by twelve squares, with `tools/closeup.py`. Three rounds; the bar is 95 and nothing reached it. The table is in [handover.md](handover.md).

- Round 1 was cured with weathered plank, flames in the lamps, coopered staves, mats of weed, driftwood and bales. Round 2 was cured with blocks, a pole rack, bins, coils, deeper shelf boards and a quieter plank sheet.
- The rounds levelled off. Eleven of the thirteen wholes ended 1 to 7 points higher than they began, one was level and one was 2 lower. The same room moves by ten points or more between readers (cask shop 48, 66, 55), so a gain under ten proves little.
- Read alone, 36 of our 38 pictures were good in the last sitting. The same pictures are short of the studies. The two readings answer different questions, and the study is the bar.
- After the third round: cask heads closed behind, so that no sky shows through; the iron straps of the doors, which burned white in lamplight, are now battens of wood. Neither has a score. The last single picture read, before the battens, was `basic`: the strap, and the net heap's flat facets.
