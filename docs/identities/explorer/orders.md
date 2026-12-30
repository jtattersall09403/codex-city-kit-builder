# The explorer, second round: it must do the kits justice

30 December 2026, from the lead. You own `viewer/explorer/` and `tools/explore.py`, on the branch `kits/id-explorer-2` (open a pull request for it). You are Opus 5.6 at medium effort, and you have Fal.

## Why

Every kit lane now sets its renders beside a study. Over a hundred pairs, nearly all read `short`, and the same lacks come back in every lane, whatever the kit. They are the explorer's, not the kits'. Look at `cities/show-*/progress/pairs/*.jpg` on the branches `kits/id-<lane>`: the study is on the left, the explorer on the right. What the lead saw there:

1. **Water** is a pale, milky, opaque sheet. In the studies it is dark, clear at the edge, and mirrors what stands over it.
2. **No depth in the air**: no mist on the water at dusk, no haze between near and far trees, no shafts in a dark room with one opening.
3. **The far edge is empty**: a flat horizon under a bright sky where the studies have the marsh's forest closing in behind.
4. **The light is flat and too bright**: weak shade where things meet, under eaves, in corners and between boards; interiors lit all over where the study has dark walls and pools of lamplight; fires and pans burnt out to white.
5. **The ground is one smooth colour**: no mud, puddles, litter, roots, stones, reeds or grass at the feet of things.
6. **Stand-ins for held things are too plain** and too few: smooth bed covers, blank cloth, pale discs, plain slabs for books.

## Do

- First, within your first half hour: move all the water's code out of `explorer.js` into `viewer/explorer/water.js`, with nothing changed in what is drawn, and merge that into main. From then on the lane `water` owns that file and you do not touch it. It cures 1.
- Then 2 to 6, the ones that most pairs show first. Choose five pairs of five different lanes, inside and out, as your own measure. For each, get our side to the study's light, air and depth with the kit's models unchanged.
- It stays a page that a person walks with W, A, S and D at an even rate on a middling laptop and opens on a tablet: write the frame's cost before and after. Prefer light worked out when the scene is packed to light worked out in each frame.
- It must stay honest: the owner judges the kits by it. Nothing that hides a fault of a kit, no paint-over, no light that a scene's rows do not give, apart from the sun, the sky and what they throw back.
- Merge into main as soon as each cure stands, small and often, because eleven lanes are waiting to draw with it. Never break a scene's packing: draw one scene of three lanes before each merge.
- Read the lanes' `docs/identities/<lane>/viewer.md` at every merge: that is where they write what is still yours.

## The bar

A reader who sees only your five pairs, before and after, finds none of 2 to 6 in the after pictures, and the walk is still smooth. Then the comment `Finished: nothing owed` with the pictures' paths. Read `docs/identities/rulings.md` and `docs/explorer.md` first. Never put a game file or a picture of one in the repository. Run `python tools/spent.py explorer` after each cure and push what it writes. Never stop to ask or to wait.
