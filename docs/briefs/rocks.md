# Brief: rocks, cliffs and banks for the whole of Black Marsh

You are Claude Opus 5.6 at medium effort, in a cloud session on the public repository `jtattersall09403/codex-city-kit-builder`. You own the shared rock kits until the list below is at 90 per cent. You need no game file, and none may ever enter this repository. Decide from this brief and the files; ask nobody and wait for nobody. Every choice of your own goes in your work log with its reason.

## What this is

We are making a game world on Skyrim Special Edition: the whole of Black Marsh, the marsh country of the Argonians. Some 260 places are being built from kits, each by its own session. Most of them stand against a bank, a cliff, a shore or a hill, and none of those has rock of its own country yet: only Tsonac has. You make the ground's own bones for every one of them, as kits that any place takes in minutes. There is no town here and no people. What you hand over is pieces, sheets, and a page that says how to use them.

A player should know which country he is in from the rock alone. That is the test of each kit.

## The seven countries

What each region is made of comes from our own records of it. Where a record does not say, the choice is yours; write it down.

| Kit (register id) | Where | What the records say | What sets it apart |
|---|---|---|---|
| `rocks-mesa` | Chixathe Mesa | flat mesa tops 60 to 110 metres over the lowland, pale cliffs on the edges, river gorges, white chalk dust, stone cuts | tall, pale, straight joints, flat ledges, overhangs under a hard cap; chalk that crumbles at the foot |
| `rocks-red-clay` | Okuwun-Rahei, the clay rises of Hatandros Bight, the mounds of Nushara Bayou | low red clay mounds, red-brown over grey-green marsh, ending in sea cliffs and a falls at the coast | not stone: clay cut by rain into flutes and gullies, undercut banks, hard red bands, slumps |
| `rocks-black-coast` | the headlands of Hatandros Bight, Skeith Isle | headlands of dark stone; dark grey-green rock in sea-worn crags, a central crag, a spire, grey shingle beaches | sea stacks, a spire, wave-cut ledges, pillars, gullies with shingle, weed and barnacles to the tide line |
| `rocks-ridge` | Aunike Ridge, the mountainside and ravines of the Valley of Storms, the hills of Aphon Isle | firm ground out of marsh, rock outcrops, two summits, steep faces on the north, shelving slopes on the south | grey, lichened, tilted beds: a steep broken side and a long shelving one; ravine walls; summit rock |
| `rocks-root-bank` | Murkwood, the Arnesian Jungle, Blackwood | black-green gloom, terraced ground among tall hardwoods, muddy banks | banks and low cliffs gripped by living roots, dripping, moss and fern on every shelf. The roots are part of the bank |
| `banks-mud` | Kotherra Mangroves, Topal Bay, the Althii isles, the bights | mudflats, mangrove channels, a few raised banks, tangled roots, red delta clay | wet mud banks with a slick shine at the water, cut steps, stranded roots, crab holes, drift lines; low (0.3 to 1.5 metres) |
| `banks-river` | Nha-Enasa, the Tulmek Washes, the river gorges | low river banks and reed flats cut by channels, black rivers, white falls | the cut bank of a bend with turf hanging over it, a point bar of gravel, a stony ford, a waterfall's lip, face and plunge rocks |

**Order.** `rocks-mesa`, `banks-mud`, `rocks-black-coast`, `banks-river`, `rocks-root-bank`, `rocks-red-clay`, `rocks-ridge`. The early roads of the game and the places being built now want the first four.

## The pieces of a kit

The same family of parts for every country, so that a place can change its rock by changing its word. Leave out what the country does not have, and say so.

| Part | Sizes | For |
|---|---|---|
| Cliff run | 6, 10 and 16 metres wide; 5 and 10 high, and one that stacks on them for the mesa | the face of a hill |
| Corner out, corner in, and a run's end that dies into a slope | to match each height | so that a face can turn and stop |
| Cap | an overhanging lip with turf or bare rock | the top edge, walked on |
| Foot | a scree fan, a fallen slab, a talus of blocks | the seam between face and ground |
| Outcrop | low, middle, tall; to be sunk to any depth | hillsides, roadsides |
| Boulders | about 0.5, 1.2, 2.5 and 5 metres, at least two shapes each | everywhere |
| Slab and ledge | flat enough to stand, camp or fish on | a camp, a shrine, a lookout |
| Bank run | 4 and 8 metres; 0.8, 1.5 and 3 high, both ends dying into the ground | rivers, channels, roads in cuttings |
| Revetment | the same bank held up by people: stakes and wattle, laid stone, logs | landings, paddies, roads. Made as an Argonian would |
| Stepped approach | cut steps, a ramp and a landing up a bank and up a cliff | the way to a place. No step over 0.4 metre |
| Landmark | one great piece a country (a stack, a spire, an arch, a leaning mesa pillar), 10 to 30 metres | seen from far off, climbed |
| Hollow | a shallow overhang or cave mouth, 3 to 5 metres deep | shelter, a find |

**How they join.** A run's two ends have the same outline, so any run meets any other at any turn up to 20 degrees, and a corner covers more. Prove it: draw a mesa edge 60 metres long, a river bend and a cove, each from your own pieces, with no gap, no floating foot and no two neighbours alike. Give each piece `seat`: how deep it may be sunk, from the ground line it is made for.

Players climb with their hands on anything big. A face over 3 metres therefore has ledges a hand and a foot can rest on, and no crack where a body sticks.

## What to reuse, and what is truly new

* Read [every kit](../kits.md) first: levels a, b and c are shared by every kit; levels d and e are not.
* `kits/core/lite/rock.py` (`carve`) is the shared sculptor: seconds a rock, with wear, beds, joints, cuts, roughness, moss and sides to set. `kits/core/sheets/stone.py` (`rock`) paints its sheet. Extend both where a country asks for something they cannot do (flutes in clay, hanging turf, roots in a bank, a run whose ends match). Put the extension in the shared file with a test, on `main`, in a small commit of its own.
* `tsonac-rocks` is made and in the game: ten rocks of grey-brown bedded stone (`cities/tsonac/exterior/ts_rocks.py` on `build/tsonac-exterior`). Count and draw it first. Its boulders already serve the Arnesian river country: do not make them again.
* Highwater (`build/highwater`) and Ysan (`build/ysan`) have rock and block pieces of their own. Look before you make.
* Water, plants from earth, trees and Hist trees are never made here. Turf, moss, fern and root that are part of a rock's own surface are. A plant that should stand on a ledge is a spot in the piece's row: `grows: [x, y, z, kind]`.

## Cost and rules

- **Looks come first.** The bar is the best cliffs of Skyrim, seen from 2 metres and from 200. Cost is brought down by Skyrim's own methods (`docs/cost.md`, `docs/skyrim-asset-methods.md`), never by making a thing plainer.
- **The budget as it stands**, measured on Skyrim's own rocks and cliffs: 1,260 triangles at the middle and 3,968 for the heavy end; 2 sheets at the middle and 4 at most. Ours: a small boulder 60 to 260, a big one to 900, a run or an outcrop to 1,500, a landmark to 4,000. One pair of 2048 sheets a country, at most one more shared by all seven. A far model for anything over 7 metres. This budget will be tightened by frame rate work going on now: merge `main` often and read `docs/cost.md` again when it changes.
- **Count as you model:** `python kits/core/lite/cost.py <folder> <model> ...`, on each piece before you go on to the next.
- **No flat faces of one colour, no noise.** Rock breaks along beds and joints. A lump with bumps on it is not a rock. Colour comes from beds, wet, lichen, dust and the hollows.
- **No long bakes.** A step takes seconds or a few minutes.
- Solid enough to stand on: collision by convex hulls that follow the shape, no lip where a walker catches.
- Nothing Nordic: no snow, no frost, no grey tundra stone.
- Never a game or mod file, converted or not, and no picture from the game. The repository is public: no private name or detail in it.

## What a hand-over carries

For each country: its row in `kits/register.json` (kind `rocks`: look in one line, picture, `models`, the pieces, the measured cost, and `take`, which says how a place uses it), pushed in the same commit as its first good piece, so that others can start with it; the pieces written to `cities/rocks/draft` in the files `docs/light-kit.md` lists, their names beginning `ARGRok` and the country (`ARGRokMesaRun10`); one sheet pair; and `use.md`, half a page with three pictures: the pieces in a row with a person beside them, a stretch of country made from them, and the same stretch from 200 metres.

One clean picture of every piece in use, read by a reader subagent of your own that is told nothing (`docs/handover.md`), and what it finds basic or broken is cured: `python tools/handover.py check rocks` passes. You wait for nobody's verdict: hand over and take your next item.

## Start

1. `git switch -c build/rocks origin/main`. Open a pull request to `main` titled "Rocks, cliffs and banks of Black Marsh". Everything you say to us goes there.
2. Set up as `docs/handover.md` says, Prerequisites. Clone the public repository `jtattersall09403/skyrim-argonia` beside this one and link it at `work/project`. Change nothing there. Each region's own words are in its `newworld/story/data/db/region_note.jsonl` (`look`, `terrain`, `ecology`).
3. Read `AGENTS.md`, `docs/light-kit.md`, `docs/cost.md`, `docs/skyrim-asset-methods.md`, `docs/kits.md`, `docs/materials-and-methods.md`, `docs/when-to-stop.md`, then `kits/core/lite/rock.py` and `cities/tsonac/exterior/ts_rocks.py`.
4. Python needs `scipy`, `scikit-image`, `fast-simplification` and `embreex`.

## The order, with a per cent for each

Keep `cities/rocks/progress/WORKLOG.md`: one row for each country and each part, the per cent it stands at against 90, what is missing in a few words and the commit; the count at 90 or over at the top. Update it in the commit that does the work. Push often.

1. One cliff run, one corner, one foot and one boulder of the mesa, to 90: the method is proved here. Draw real chalk and limestone cliffs from memory in words first: how they break, what lies at the foot, where the water stains.
2. The rest of the mesa, its register row, and the 60 metre edge.
3. Then country by country in the order above. Hand each over when it stands; do not wait for the rest.
4. The seven set side by side, in one light: no two may be taken for each other.

**When to stop.** `docs/when-to-stop.md`: one sitting by a reader who has had no brief, for each country once it stands. Cure what is plainly broken, looks basic, stops a player or breaks a rule here. Write the rest under "left at 90" and hand over.
