# Lessons of the wreck-timber show

What worked after it first failed.

| What failed | What works | Where it is kept |
|---|---|---|
| Weed and wrack as cut-out cards: named in ten pictures | Narrow opaque straps in locks and heaps, each with its own length and bend | `ribbon`, `weedy`, `wrack` in `kits/wreck-timber` |
| Goods floating beside shelves | A built board's reserve is the solid up to its top: `position` + `extent[2]` | `docs/rooms-for-furnishing.md` |
| Knees of deck beams coming down through shelves | `hull.beams(knees=lambda x, side: ...)` leaves one out | `kits/core/lite/hull.py` |
| Every broken plank ending in the same teeth | Three kinds of break dealt out: a slanting split, one splinter standing, a few uneven teeth | `hull.planking` |
| A hull hung on ropes read as floating | Hangers to irons on the rail, and props under it | `hung` in `wt_parts.py` |
| The wreck's hold had no solid sides: the line stood behind a comment mark | Walk every door after the last build | `tools/explore.py --walk` |
| A study from words alone would not share our camera | Give the model our own working picture and ask for it finished | `docs/identities/wreck-timber/studies/README.md` |
| My own word for `equal` | A fresh reader found all thirteen short on the day 38 single pictures read as good | `tools/closeup.py` |
| Stores laid by hand in a full room pinched the ways | `Room.fill` finds free floor along what is built, clear of doors, beds and seats | `cities/show-wreck-timber/place.py` |
| Open plank walls read as one flat brown | Several tones and one old paint dealt out plank by plank | `tints` of `hull.planking` |
