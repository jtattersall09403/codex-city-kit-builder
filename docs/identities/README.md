# A kit for every people: the brief every lane works from

You are Claude Opus 5.6 at medium effort, in a cloud session on `jtattersall09403/codex-city-kit-builder`, with `jtattersall09403/skyrim-argonia` beside it for reading. You own one lane of the table below until its bar is met. Decide from the files, write each decision and its reason in your work log, and wait for nobody. You work alone in your lane; other lanes run beside you.

**How far each kit is, what to do next and how to direct the lanes: [the handover](handover.md).** A new session on a lane starts from [next-session.md](next-session.md).

## What this is

We are making the whole of Black Marsh as a game world on Skyrim Special Edition. Each people of the marsh, living and dead, builds in its own way: the settled table is `identities.json` here. Some already have a kit. This work makes the rest: for each, a set of flexible, combinable parts for **building**, and for **furnishing and dressing** indoors and out, down to the loose things a player picks up. Later, other agents build some 250 places from these kits. Nothing you make goes into the game now.

The owner's words for it (30 December 2026):

> "fully develop a kit for building *and* furnishing & dressing (including loose items to pick up) every architectural identity that we don't yet have a kit for."
> "have the agents read the descriptions of every place that will require their architectural kit in full, and write out from them what the requirements are and therefore what they need to develop, (b) use them to choose the smallest number of buildings/things/scenes from them to build that will collectively cover the large majority of the pieces that will ever be required by any place of that architectural identity [you'll never cover *everything*, e.g. I am sure *some* custom dressing will need to be done later when we build the specific places, and that's fine] - remember you are aiming to develop flexible, reusable, combinable kits so that we can have a manageable number of pieces that can be flexibly combined to create a very large number of outputs, and (c) choose a smaller subset selection of scenes/buildings/things to include in my artifact for review."
> "I don't want to go into the level of reviewing every individual piece, what I want is to see examples of complete buildings and scenes (runs of buildings, parts of dungeons/caves/caverns/sinkholes/cliff dwellings/root dwellings etc etc) with matched linked interiors and exteriors that I can see images of from various angles (with correct lighting as designed) and walk around in a 3D explorer with WASD and feed back on. Don't build whole places from the Atlas".
> "you must give those cloud session agents access to the specific measurements for our owned skyrim assets and mod assets ... so they can factor them into furnishing, dressing and loose item placement."

What he said after walking the kits on 1 January 2027 is in [owner-2027-01-01.md](owner-2027-01-01.md): read it first. His other rulings that bind you are in [rulings.md](rulings.md), in his own words. Read it whole. They outrank every other page, this one too.

## The lanes

| Lane | Kits of the register it makes | Peoples it owns |
|---|---|---|
| `stilt-reed` | argonian-stilt-reed | Naka-Desh, Hutan-Tzel, Lilmoth and the Murkmire coast, Naga, Soulrest and the Topal coast, Archon Harbour Folk, bandits and squatters |
| `woven-floating` | woven-reed, floating | Three Waters Tribe, Agaceph, Tumnatu |
| `red-clay` | red-clay-mound | Clay-Mound People, Paatru, Stormhold and the northern border |
| `kothringi` | kothringi-stone, kothringi-deep | Kothringi, Chime-Keepers |
| `xanmeer` | xanmeer-stone (towns that are lived in), xanmeer-ruin (wild and broken ones), drowned-xanmeer (what is swum) | Stone-Sleepers; the Argonians before the Duskfall |
| `root-canopy` | root-and-sap, canopy, spore-tree | Root-Folk, Sedge-Wardens |
| `lilmothiit` | lilmothiit-den | Lilmothiit, the lake people of Blackrose |
| `velothi` | velothi-stone | Cantemiric Velothi, and what the Dunmer of Thorn add |
| `ayleid` | ayleid-white | Barsaebic Ayleids, Orma, Gideon's frontier (what stands on Ayleid stone) |
| `wild-deep` | wild-deep | caves, caverns, sinkholes and cliff dwellings of every country; Mine-Burners, Spray-Folk, Sarpa |
| `imperial-workings` | imperial-workings | the Empire and its garrisons, below ground and in ruin |
| `imperial-above` | imperial-frontier: its fort, ruin and drowned sets | the Empire and its garrisons, above ground ([its brief](imperial-above/brief.md)) |
| `wreck-timber` | wreck-timber | pirates, smugglers, and everyone who lives in a ship |
| `water` | the water of every kit: what falls, runs, drips, fills and rises | for all of them ([its brief](water/brief.md)) |

A people is made by its **set**: a handful of its own pieces, a colour, a pattern, a way of standing. The set goes over the lane's shared parts, so that a stranger tells two peoples of one lane apart at a glance. Where another lane's kit meets yours in one place, make the joint (a plinth, a sill, a post foot) and leave their part to them. A people that already has a taken-in kit (Gideon, Thorn, Tsonac, Helstrom) gets only what its places still lack: extend that kit and never rebuild it.

**No kit is made for one place alone, and kits lend to each other** ([use, extend or make new](../light-kit.md#use-extend-or-make-new)). For every part you add, ask what its general case is before you model it. A place in the same region or of the same style as a finished one shares its look by using its parts: Gideon's (`kits/blackwood`, `cities/gideon`) for Imperial building in its region, Thorn's (`cities/thorn`, branch `build/thorn-interior` for its rooms) for places written to share its style or a part of it, Tsonac's for the Stone-Sleepers' towns. The buildings are different everywhere, put together in new ways; no place is a copy of another. Every part you make takes its sizes and colours as arguments, so that another place can combine it anew. Say in `USE.md` which places could borrow which of your parts.

All lanes are paused since 1 January 2027, until the owner says so ([handover](handover.md)), but for two that go on in Codex: `xanmeer` and `stilt-reed`. `ayleid` was built there before the pause, by [codex.md](codex.md). `velothi` was built there and is finished.

## Your work, in this order

**0. Start.** Branch `kits/id-<lane>` from `origin/main`, pushed, with a draft pull request to `main` titled with your kit's name. `pip install -r requirements.txt`. `git log origin/main -5` before each push: merge main when it has moved. Read: this page, `rulings.md`, your `places.md`, the root `CLAUDE.md`, `docs/light-kit.md`, `docs/solved-materials.md`, `docs/materials-and-methods.md`, `docs/cost.md`, `docs/owner-taste.md`, `docs/furnish-while-building.md`, `docs/spaces-for-dressing.md`, `docs/when-to-stop.md`. Read nothing else until you need it. From skyrim-argonia, use the skills as the recipes they are, for the parts you do: `.claude/skills/place-kit-session`, `place-kit-structures`, `place-kit-rooms` for anything underground, `place-interiors` with its one reference for the kind of room you furnish, `place-light`. `docs/design/dungeon-design.md` there has the sizes and the shapes of levels; its puzzles and machines are **not settled**, so you make none. Leave the room and the plain sockets for them.

**The studies.** `docs/identities/<lane>/studies/` holds two or three pictures of the feeling, the materials and the light to reach. They are studies, not plans: where one differs from `places.md` or `identities.json`, the words win. Known wrong in them: the crossed gable ends and steep plank gables of `stilt-reed/town-on-the-sunken` (Nordic), the pines of `lilmothiit/den-field` (our trees are swamp trees), the pointed cathedral arches in `velothi` and `kothringi/deep-galleries`. Read each once, small. **The rest exist or are made once**, only within [an allowance](../studies.md#credit) (in Codex, with your own picture maker), by [studies.md](../studies.md): the key views that cover each people's areas, then up to one for each room and each outdoor scene.

**1. Requirements.** Read `places.md` whole, every place. Write `docs/identities/<lane>/requirements.md`: one table of the parts the places ask for, each with how many places need it and which; what is held already (the game's or a mod's piece that already looks right), what the library, `cities/dressing`, `cities/shared-pieces`, `cities/rocks` or another city's code already gives, and what you make. Then the kinds of room and space with who uses them. A part asked by one place alone, which nothing else will ever use, is listed as "left for the place".

**2. The kit's plan.** From that table, the **fewest** pieces that combine into the most: a snap rule, a small set of lengths, turns and heights, ends that meet, a whole, a worn and a broken state by a setting and not by a second model where it can be. Show with a line each how the pieces make at least six places of your list with six different outlines. Then choose the **fewest scenes** that use most of the pieces, about four to seven: complete buildings, a run of buildings with its outdoor space, a stretch of a cave or a dungeon. Each has its insides joined to its outside by its doors. State the share of the required parts they cover, counted: at least 85 in 100. Mark two to four `"review": true`: the ones the owner should see, one at least for each people you own that has no kit today, unless one scene shows two peoples side by side. Write `cities/show-<lane>/order.json` and `scenes.json`.

**The loop of a scene. Studies are its critical part**: they are how the owner's level of detail and look is reached, and no scene or room goes without. For each scene, before any of it is modelled:

1. **Make the study** of its outside, and as you come to each room, of that room, as [studies.md](../studies.md) says. One picture may stand for two rooms only when it shows both. Judge it by `docs/owner-taste.md`; at most three tries.
2. **Read it as a benchmark.** Write down what it has that you would not have thought of: how deep the relief is, where the edges are worn, how many layers of things lie on a shelf, how the light falls, what hangs, what is mended. It sets the level of detail, the finish and the composition. It is no list of what must be there, and where it differs from the place's words, the words win.
3. **Build, furnish and dress** to that level at the first go.
4. **Have it held against the study, whole and square by square**, by a fresh reader with `tools/closeup.py`, as [studies.md](../studies.md#hold-your-render-against-it) says. The reader takes each of the study's twelve squares, says what it shows, finds that thing in your picture and compares the two enlarged. It scores quality and detail, never likeness; 95 per cent over all is the bar. The tool writes the verdict; you never do.
5. **Have your own pictures gone over square by square too**, enough of them to show everything you built and no more, by a fresh reader with `tools/ownlook.py`, as [studies.md](../studies.md#look-closely-at-your-own) says. It finds what is badly made or placed wherever the study shows nothing of it: what floats, sinks or passes through another, a plain or blocky thing, a stretched surface, stiff cloth, nonsense. Do it before step 4 in each round, and go on only when nothing is wrong.
6. **Cure at the lowest level that owns it and go back to 4**, until yours is the study's equal. If two rounds bring it no nearer, change the method and not the numbers.

Each study is a row of `docs/identities/<lane>/studies/studies.json`; `python tools/studied.py check show-<lane>` names every scene and room without a study or still short of it, and `tools/handover.py check` fails on them. Something already built without a study gets one now, and goes through steps 4 to 6.

**3. Build, scene by scene, each finished before the next.** Shell, doors, inside, furniture, dressing, lights, loose things, looked at. Kit parts live in `kits/<kit id>/`, listed beside `cities/show-<lane>` in the `folders` of the kit's row in `kits/register.json` (the checks read the code of both), in functions with measured arguments that the next builder calls; the scenes in `cities/show-<lane>/` only call them. Surfaces come from the solved library in your people's own colours; a material that Thorn, Tsonac, Gideon, the fort, Coldbrine or Ysan has already made well (their branches are listed in `docs/kits.md`) is adapted and not invented again. What the library lacks is made once and put into the library in the same push. The built models and sheets (`draft/Data`) are never committed, only pushed by `tools/export.py`: what is once in a branch's history weighs on every copy of the repository.

**4. Furnish and dress with what is held, by its real measure.** Furniture by its word from `kits/core/furnish/table.json` (263 pieces with their outlines), loose things by id from `held.json` (323, chosen) and, where none there serves, from `measures.jsonl`: every piece the game and our mods hold, 13,960 with their sizes in metres. `python kits/core/furnish/measures.py <words> --kind weapon` looks one up. A shelf, a niche, a rack, a table, a peg or a boat's locker you make is **sized to the things that will lie in it**. Loose things are never modelled, nor a Hist tree. Furniture that sets a people apart and that nobody holds you make, in the kit, with a line saying what was tried. Outdoor spaces are furnished as rooms are. Write the people's **furnishing set** too, `kits/<kit id>/furnish.json`: for each kind of room and space its places have, the pieces, loose things, colours, amounts and habits of that people, as groups the next builder calls, so that a hundred rooms can be furnished from it with no two alike.

**5. Light as designed.** Every fire, lamp, window, opening and glowing thing is a row with its colour, reach and strength, and each scene says the hour it is best seen at. No outdoor lamp casts a shadow. A cave is lit by its own mouths, water, sap, fungus or people, and is never black where a player must walk.

**6. Judge it, once a scene,** after its loop above has ended. Draw it from eye height, from at least four sides, inside and out. Read the pictures yourself as a stranger, then send one fresh reader subagent all of your scenes' pictures in one sitting by `python tools/handover.py reader show-<lane>`. Cure what is broken or basic at the lowest level that owns it. Stop by `docs/when-to-stop.md`.

**What others can use is sent at once**, not at the end: a covering, a painter, a method, a cure of shared code, a better step of a recipe. `python tools/shared.py send "what it is" FILE...` puts it on main; `owed` lists what you still hold back. Parts for your own family stay in `kits/<kit>` with their use page. The levels and the whole recipe: [how a lesson gets here](../materials-and-methods.md#how-a-lesson-gets-here).

**7. Hand over.** `python tools/shared.py owed` is empty, and the checks pass: `tools/register.py check`, `tools/solved.py check`, `tools/furnished.py check`, `tools/handover.py check`, for `show-<lane>`. `python tools/export.py push show-<lane>`. `python tools/explore.py show-<lane>` packs the review scenes for the owner's page and draws their pictures (another session is making this tool now; merge main for it when you reach this step. If it is not there yet, go on and hand over without it: we run it). The kit's row in `kits/register.json` is filled: state `exported`, pieces, measured cost, places, how to take it, picture. Write `kits/<kit id>/USE.md`, one page: the pieces, how they join, six outlines they make, what is left for a place to make itself. Lessons another kit will meet go into the shared page that owns the subject, as a clean recipe, never as history. Then merge into `main` yourself (`git push origin HEAD:main` with its check) and comment `Finished: nothing owed` with the export's sha on the pull request.

## What a player can take

The owner, 30 December 2026: "all loose items must be able to be picked up by a player. Anything any agent places that looks like it should be possible for a player to pick up and get in inventory must be."

So what lies about loose (on a table, a shelf, a bed, a floor, in a basket or an open chest) is an item laid by a `goods` row, never cast into the model under it. Three things are otherwise:

- **Hung herbs, garlic, fish and game are harvested where they hang**, like Skyrim's own: the player takes the food or the herb and the stalk stays. Skyrim holds `Skyrim.esm:034D30` garlic braid, `034D2D` dried elves ear, `034D2C` dried frost mirriam, `038B0F` and `038B0E` rabbit, `038B0D` and `038B0C` pheasant. For another herb or fish make the hanging bunch as a small model of its own, its zero at the hook, with a row of kind `harvest` in `kits/<kit>/items.json` that says in `gives` which held ingredient or food it yields.
- **Tools, rope, nets and the like that hang on a wall, a peg or a beam may be part of the room**, as the owner said the same day ("that's probably fine").

- **Books.** The owner, the same day: "it will be impractical for them *all* to be loose items, but we should definitely have some proper loose books (appropriate specific books intentionally chosen, a variety) scattered throughout." So most of a full shelf or a heap is one model, and among them, in every room and scene that has books, real ones stand and lie where a hand would reach. Choose each by its title, for who lived there and what the place is about, from [books.jsonl](../../kits/core/furnish/books.jsonl): 885 titles with their sort, value and what they teach. `grep -i marsh kits/core/furnish/books.jsonl` finds the ones on a subject. No title over and over, a spell tome or a skill book only where the place's words give one.

What is truly part of the building (a skull built into a gable, a jar walled in), or too big to carry, is made so that it looks it: a small lamp hollowed out of a squared stone and bedded where it stands, not a dish on a foot. A thing that hangs or stands on what you built leaves only its place in the mesh, the hook or the peg, and the small model is stood there when the scene is whole.

1. **A held thing first**: `python tools/furnished.py held WORD`, `python kits/core/furnish/measures.py WORD --kind loose`. There are 1,494.
2. **A new item, sometimes,** where a people needs a thing nobody holds. It is a small model of its own, lying on its own zero, with a simple closed solid, and a row in `kits/<kit>/items.json`: name, kind, size, weight, value, the held things it is like, and what was tried. Its weight and value lie within those of its kin (`python tools/loose.py like WORD`). skyrim-argonia makes the item and its database row from yours when the kit is taken in.
3. **A new weapon only on purpose**, because this people needs one of its own. It works as one held weapon, its `base`: the same class, grip, length, reach, speed, damage and keywords, so that the game's movements and hits fit it. Only its look is new.
4. **No armour and no clothes** are made. Use the held ones.

Then a reader who is shown each room and scene, and told nothing, names every thing it would expect to put in its bag. Each goes in `cities/show-<lane>/takeable.json` with the item that lies or hangs there, or why it is fixed. Write each answer by hand from the goods rows of that very space: ids filled in by a rule over the reader's words pass the check and are false. `python tools/loose.py check show-<lane>` holds the list, the new items and the hand-over to this.

## Water, and anything that moves

The owner, 30 December 2026: "waterfalls and anything else to do with water is going to need particular care in terms of how to implement and deliver in the Skyrim engine, and examination of like animation or movement beyond just stills". So one lane, `water` ([its brief](water/brief.md)), makes and proves all moving water for every kit, from measurements of how the game does it.

You build what holds the water: the lip it leaves, the chute, the wall behind it, the basin, the cistern, the bank. You never model a fall, a stream, a drip, spray, foam or a rising level yourself, and never leave a still sheet standing where water would fall. Write a row for each spot in `docs/identities/<lane>/water.json`: `{"scene", "room", "kind": "fall|chute|trickle|drip|spout|pool|channel|flooded|rising|sap", "top": [x,y,z], "foot": [x,y,z], "wide", "deep", "colour", "why"}` in the metres of the scene or room. When the page `docs/water.md` is on main, shape your lips and basins by it and take its pieces.

## What the study is held against

The owner, 30 December 2026, of the explorer's milky water, missing mist, flat light and empty horizon: "this is fine, don't make that part of the bar, the lighting and mist and water will look different in-game anyway". So your render is held to its study for what is the kit's: form, detail, depth of the modelling, material, wear, growth on the pieces, how full and how lived in a place is, and that each lamp, fire and window stands where the design needs it. Water, haze, mist, sky, far edge, bare ground, how bright or flat the picture is, and the plain stand-ins for held things are not counted, whoever finds them. Tell your readers so, and strike out of an older verdict what it says of them. Never darken, brighten, haze or crop a scene to come nearer to a study, and change nothing in `viewer/explorer/`.

`equal` is that nothing of yours is short of the study. It is not that every object of the study is there.

When two rounds of cures over all scenes have not moved the verdicts, stop doing all of them: take the one worst room to its study by itself, find what made the difference, and carry that to the rest.

## scenes.json

```json
{"kit": "<lane>", "scenes": [
 {"id": "weir-house", "title": "A weir-keeper's house", "peoples": ["naka-desh"], "review": true,
  "line": "One plain sentence: who lives here and what the player finds.",
  "centre": [0, 0], "radius": 35, "rooms": ["WeirHouse", "WeirLoft"], "start": [12.0, -8.0, 0.4, 200],
  "hour": "dusk",
  "views": [{"name": "from the water", "eye": [x, y, z], "look": [x, y, z], "lens": 28}, {"name": "at the hearth", "room": "WeirHouse", "eye": [x, y, z], "look": [x, y, z], "lens": 22}],
  "stands_for": ["place ids it serves"], "covers": ["parts of requirements.md"]}]}
```

Metres; `start` is where the visitor stands and the way they face, in degrees clockwise from north. `rooms` are folders of `draft/rooms`. Scenes of one lane lie at least 150 metres apart on one ground. Six to ten views a scene, from several sides and in every room. `title` and `line` are read by the owner: plain, full sentences, no names of tools, no code words.

## Money

No lane has a limit of its own. The lead watches the whole and tells every lane when to wrap up. Run `python tools/spent.py <lane>` after each scene and before each push, and commit what it writes: it is how the lead sees the sum. Never leave out or thin a study, a round or a finish to save money. Do not waste it either. What costs most is a long context read again at each call, so: write scripts that do many things in one run, print little, open a picture small first, never print a whole file, and hand a big reading to a subagent (Sonnet for reading, Opus for building) that returns a few lines. No agent may be a teammate that only watches. Do not run anything twice that has not changed.

If the money ends before the list does: two scenes finished are worth more than six begun. Whatever happens, before you end: everything pushed, the row's state true, and `docs/identities/<lane>/handover.md` written: what is done, what is half done and where, what is not begun, in the order you would do it, and what you learned that is not yet in a shared page.

## The bar

90 in 100 for how the buildings, rooms, furnishing and dressing look and work, by your own reader's sitting; 100 in 100 for what is promised here: the coverage, the furnishing set, the joined insides, the measured cost, the rows. A player who walks in should know whose place it is, want to look further, and find something worth taking. Nothing in it Nordic. Nothing that could stand in any other game.
