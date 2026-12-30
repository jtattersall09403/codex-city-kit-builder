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
