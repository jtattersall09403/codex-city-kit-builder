# Wreck timber: hand-over

**Done.** The kit (`kits/wreck-timber`), its furnishing set and its page; five scenes with seven rooms and five yards (`cities/show-wreck-timber`), four of them for the owner; requirements with all 55 parts covered; hull planking, a boarded wall, net and sand in the library.

**Make it again.** `python kits/wreck-timber/wt_stock.py cities/show-wreck-timber/draft/maps`, then the sand and rock sheets (`place.sand_sheet`, `place.rock_sheet`), then `NIFLY=<nifly> python cities/show-wreck-timber/build.py` (45 seconds), then `python tools/explore.py show-wreck-timber --all --pictures --walk`.

**Edit it.** Views and starts are in `views.json`, about each scene's own middle. `build.py` writes `scenes.json` from it. `python cities/show-wreck-timber/try.py <scene>` checks one scene in seconds without writing a model.

**Not made, and why.** What one place alone asks for (requirements.md). Upright casks, three floors high: Salaxul's.

**Next, in order.** Chasepoint and Alten Corimont stand nearly whole in these scenes. Seafalls needs only its stacking. The Silt Bride needs a room whose decks are walls: `inside` posed at a right angle, with ladders between the bulkheads.
