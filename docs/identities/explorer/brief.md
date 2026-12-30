# The explorer: every review scene walked in a browser, and its pictures

You are Claude Opus 5.6 at medium effort, in a cloud session on this repository. Your lane is `explorer`, branch `kits/id-explorer`. Twelve kit lanes are building scenes now (`docs/identities/README.md`: read "scenes.json", "Money" and "The lanes"); in two to three hours the first needs your tool. Put a working version on `main` early (`git push origin HEAD:main`, with its check), then better ones. Wait for nobody; ask nobody; decide from the files and write the reason in your work log, `docs/identities/explorer/worklog.md`.

**First of all, before anything else:** run `python tools/spent.py explorer` and `echo $CLAUDE_CONFIG_DIR; ls ~/.claude/projects`, push the branch with what it wrote, so that the lead knows the meter works in a cloud session.

## What the owner asked for

> "I want to see examples of complete buildings and scenes ... with matched linked interiors and exteriors that I can see images of from various angles (with correct lighting as designed) and walk around in a 3D explorer with WASD and feed back on."

## What you make

**1. `python tools/explore.py <city> [--scenes a,b] [--pictures]`** packs every scene with `"review": true` in `cities/<city>/scenes.json` into `work/explore/<city>/`:

- `<scene>/world.bin` + `world.json`: the outdoor geometry inside the scene's circle, the land (`draft/land.npz` or what the light kit writes) and the water; `<scene>/<Room>.bin` + `.json` for each room. Read the made models (`draft/Data/**.nif`) with the light kit's own reader (extend `kits/core/lite/readback.py` for UV, normals, vertex colour, sheet names and cut-out flags) and the placements (`draft/refs.jsonl`, `rooms/*/room.json` with its `refs`). Quantise (16-bit positions, 8-bit normals and colours) and instance repeated models. Nothing over 24 MB a file; a whole scene under about 30 MB, sheets included.
- `sheets/*.jpg|webp`: colour (and alpha where cut out) and normal sheets from the `.dds`, 1024 at most.
- `lights` in each json: position, colour, reach, strength, flicker, from the scene's fires, lamps and windows (`docs/fire-kit.md`, `draft/fires.json`, `room.json`), the hour's sun, sky and haze.
- `solid`: the collision boxes and hulls, so that a walker stands on floors and stairs, meets walls, and does not fall through.
- `doors`: outside to inside and back, from the doors by slot, with where a person arrives.
- `views`: from scenes.json.
- With `--pictures`: each view drawn by the same page in headless Chromium (software WebGL is enough), 1600 by 900 JPEG, to `pictures/<scene>-<n>.jpg`, with the light as designed. These are what the owner sees first, so they must look good: shadows from the sun, warm pools of light from fires and lamps falling off with distance, the corner shade that is in the vertex colours, haze over water, soft tone mapping, a sky. Nothing black, nothing blown out.

**2. `viewer/explorer/explorer.js`** (an ES module; three.js from `cdnjs.cloudflare.com` or `cdn.jsdelivr.net/npm/`, one exact version) with one export, `open(element, baseUrl, sceneId, options)`, that the review page calls, and `viewer/explorer/try.html` to run it alone. The page is a claude.ai artifact: strict content policy (scripts from those two hosts or the artifact's own files; `fetch` of its own files by relative path only; no other host; `.bin` files are served and can be fetched), a sandboxed frame (pointer lock only from a click and may be refused, so dragging must turn the view as well), desktop and phone.

- W A S D and arrows walk, Shift runs, Space jumps, mouse or drag looks, E or a click opens the door in front. On a phone: a stick at the left thumb, drag to look, a tap on a door. Eye height 1.72 m, steps up to 0.45 m, slides along walls. F lifts off to fly, for a look from above.
- A door shows what it leads to. Through it the inside loads (preloaded when near) and the walker stands at its arrival, facing in; the same way back. It must feel joined.
- Hour of day: the scene's own hour first, and a switch to day, dusk and night, with lamps coming up as the sun goes.
- A list of the scene's views, each jumping there.
- `options.onSpot(spot)`: a "Leave a note here" key (N) and button give the page the scene, the room, the position and the way it faces, and a small JPEG of what is on the screen. `open` returns `{goTo(spot), close(), snapshot()}` so that a note opens again where it was left.
- 60 frames a second on an ordinary laptop: merge by sheet, cull rooms not entered, at most 8 real-time lights near the walker, the rest baked into vertex colours or faked.

**3. Things of the game itself.** Furniture and loose things are held pieces of Skyrim and mods: no game file, picture or shape of one may be in this repository or on the page. In the explorer each stands as **our own simple, good-looking model of that kind of thing at its true measured size**: a small library, `viewer/explorer/props.py`, of about 60 kinds drawn from scratch with the light kit's code (bottle, bowl, cup, jug, plate, loaf, cheese, fish, fruit, root, mushroom, herb bunch, candle, lantern, book, scroll, quill, purse, coin, gem, ingot, ore, hide, bone, knife, sword, axe, spear, bow, arrows, shield, cuirass, helmet, boots, folded cloth, basket, sack, barrel, crate, chest, pot, kettle, ladle, hammer, tongs, saw, rope, net, chair, stool, bench, table, bed, bedroll, shelf, cupboard, rug, hanging, brazier, cooking pot, anvil, forge, loom, tanning rack, flower, reed, fern, broadleaf, vine, tree, and a stand-in Hist with its great trunk), about 100 to 800 triangles each, in the solved materials. Pick one by the held thing's name and kind (`kits/core/furnish/held.json`, `measures.jsonl`, `table.json`) and scale it to its measured box. For a goods row that gives an amount and no positions, lay the things on the surface it names, sized from `measures.jsonl`, never overlapping. A grey box is never shown; an unknown kind gets the nearest prop and is listed on the terminal.

**4. Prove it** on a place that is already built and has insides: Fort Thornmoth (`build/fort-thornmoth`, `export/fort-thornmoth`, `export/fort-thornmoth-rooms`) and Coldbrine (`build/coldbrine-marshgate`). Write a small `scenes.json` for each. Walk every door both ways in headless Chromium by script. Open the pictures and judge them as a stranger. Then write `docs/explorer.md`, one page: how a lane runs it, what `scenes.json` must hold, what the common errors say.

Then merge, and look every so often at `git fetch; git branch -r | grep kits/id-` for a lane that has a `scenes.json` and an export: run your tool on it, cure what fails in the tool, and tell the lane's pull request in one line when a fault is the lane's. Stop when the money says so, or when three lanes have run through clean. End with `Finished: nothing owed` on your pull request and `docs/identities/explorer/handover.md`.

Quality bar: 90 in 100 for how the pictures and the walk look, 100 for what is listed above working.

**The page's limit.** The owner's page holds 512 files in all, for about 35 scenes. So one scene is at most 5 files for the walk (sheets and rooms packed into `.bin` files with an index, none over 24 MB; the inside of a room loaded by its part of the file or by its own pack), and at most 8 pictures. A sheet two scenes of one city share may be a pack of the city's.
