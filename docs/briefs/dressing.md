# Brief: the pieces that rooms and streets still lack

You are Claude Opus 5.6 at medium effort, in a cloud session on the public repository `jtattersall09403/codex-city-kit-builder`. You own this furnishing kit until the list below is at 90 per cent. You need no game file, and none may ever enter this repository. Decide from this brief and the files; ask nobody and wait for nobody. Every choice of your own goes in your work log with its reason.

## What this is

We are making a game world on Skyrim Special Edition: the whole of Black Marsh, the marsh country of the Argonians. Its cities are built from kits and their rooms are filled by code, which puts each piece where its row says, by relation to a wall, a window or another piece. In 88 finished rooms the same gaps came back: a piece was missing, or the one we had was too wide for the wall it was meant for. Too many of those rooms read as sparse. You make the pieces that close those gaps, for every place at once.

The player's eye is the judge. A shop has to look as if it has more to sell than it can show. A workshop has to look as if somebody put a tool down a minute ago. A home has to say who lives there. How full Skyrim's rooms are, by kind, is in `docs/rooms-for-furnishing.md`.

## The one line that must not be crossed

**What a player takes is always the game's own item, and never made here.** A cup, a book, a tool, a loaf, a hide, a herb: a `goods` row lays the real one, and the player can pick it up. You make what **stands or hangs fixed**: the rack, the shelf, the board, the stand, the frame, and the stock that no player collects (rope coils on a rail, bolts of cloth, offcuts, shavings, kindling, reed bundles). Each made piece that is meant to carry goods has flat bays sized to them: `kits/core/furnish/loose.json` gives the size of every held item by kind. Where you doubt which side a thing falls on, search `loose.json`: if it is there, it is an item.

## What to make

**A. The narrow ones.** Most walls between two posts or windows are 0.8 to 1.6 metres long, and the held furniture is wider. Counted from the rooms: how often the held piece was left out, its size, and the size that is wanted, in metres.

| Piece | Left out | Held size | Wanted |
|---|---|---|---|
| Wall candle holder | 11 | 0.21 x 0.17 x 0.62 | 0.12 wide, flush, for a post 0.15 wide |
| Lidded basket | 9 | 0.41 across | 0.25 to 0.30, under a table or by a bed |
| Wide basket | 8 | 0.47 across | 0.25 to 0.30 |
| Wall map | 5 | 1.95 x 1.43 | 0.9 x 0.65 |
| Cloak pegs | 5 | 1.01 wide | 0.5 |
| Night table | 5 | 0.73 x 0.53 x 0.90 | 0.45 x 0.40 x 0.60 |
| Tall jar on a foot, standing by a wall | 5 | 0.52 across, 1.04 high | 0.30 x 0.60 |
| Crate | 5 | 0.65 x 0.45 | 0.40 x 0.30 |
| Firewood stack | 5 | 1.0 x 0.44 | 0.5 x 0.35, against a wall |
| Chest of drawers | 4 | 1.27 x 0.53 | 0.80 x 0.42 |
| Wall shelf | 4 | 1.40 | 0.70 |
| Low cupboard, in place of a household chest that opens | 4 | 1.10 x 0.60 | 0.80 x 0.45 |

A chest or box that opens is the game's own container and is not made here: make the cupboard, the stand or the plinth, never a lid that a player expects to lift.

**B. Fixed sets**, asked for by builders and answered by nothing we hold: rope coils on a peg rail (asked 10 times); twine and cord on spools (10); a shelf of folded cloth, a rack of cloth bolts (5); a table board for charts, with weights and a rolled one in its trough (4); a spice stand with bays for the held pots (2); a net and snare rail; and a tool rail for each trade (joiner, mason, cobbler, smith, potter, netmaker): the board, hooks and worn outlines are made, and the tools that hang from it are held items on their `goods` spots.

**C. What makes a room its trade.** Each is a small family that fits together: end pieces, a middle piece that repeats, a narrow one of 0.6 and a wide one of 1.2.

| Room | Make |
|---|---|
| Shop | shelf runs to stand behind a counter, with bays for pots, cloth, rope or baskets; a hanging rail over the counter; an open sack stand |
| Bookshop, and any scholar's room | tall and low shelf runs with bays cut to the held books' heights, so that a run stands full; a scroll rack; a map case; a reading slope; a book ladder |
| Herbalist | a drying frame and a ceiling rail of small hooks 0.25 apart. Bunches under 0.5 metre, as dried stock hanging too high to reach |
| Workshop | half-made work by trade, on its bench or trestle: a boat's rib, a chair with no seat, an unfinished basket, a block half carved; offcuts, shavings and dust as low heaps that sit flat |
| Tavern | a barrel stand with taps, a rack of pegs for cups, a plate rail, a settle for a corner, a serving hatch shelf |
| Temple and shrine | an offering stand with bays, a lamp stand, a rail for tokens and cords |
| Home | a corner set (broom, bucket and basket on one peg board), a clothes line with washing, a low shelf for crockery, a cradle, a mending seat |

**D. Streets.** Pieces that hug a wall within 0.4 metre, so that a walk stays clear: casks, jars and crates in small stacks; a bench 1.0 long; a drying line between two posts; rope and net on a pier post; a short fence of reed; a handcart, standing on its legs; back shelves for a stall, to the stalls' own depth.

**E. Looks, by whose room it is.** The same shapes, with a different body and sheet, in four makes: **Argonian** (lashed reed, bark, bone pins, clay, carved root, shell; no nail to be seen), **marsh Imperial** (pegged oak, wicker, worn paint), **Dunmer** (dark red timber, bent feet, bronze, lacquer), and **poor and patched** (driftwood, rope, crate boards). Argonian first: we hold the least for them, and most of the country is theirs. Make each shape so that its make is a setting, and never a second model by hand. Nothing Nordic: no knotwork, no antler, no heavy carved pine.

## What to reuse, and what is truly new

* Read [every kit](../kits.md) first: the rows `furniture`, `town-ware` and `outdoor-dressing` are the furnishing that exists. Then search `kits/core/furnish/table.json` by word and width. Make nothing that is there and fits. For each piece say in `made` what was tried and what was wrong with it, in one line.
* `kits/core/lite` has the mesh, the writer, joinery, ropes and lashings (`craft.py`, `parts.py`, `hoist.py`, `ironwork.py`), shade and wear; `kits/core/sheets` has the painters. No second of any of these.
* Look at the made furniture of `build/thorn-interior`, `build/tsonac-interior` and `build/gideon-interiors` before you begin. A good piece there that every place could use is moved into the shared kit with its author's row kept, not made again.
* A plant that grows from earth is a `plants` row, a flame is a `fires` row. Neither is ever modelled.

## How it is made

`docs/furnish-while-building.md`, "A piece you make", is the method; follow it whole. Above all: model it as its maker made it, with thickness, joints, ends and wear; seen from an arm's length; enlarge every picture and read it tile by tile. A thing that hangs shows what it hangs from.

## Cost and rules

- **Looks come first.** Cost is brought down by Skyrim's own methods (`docs/cost.md`, `docs/skyrim-asset-methods.md`), never by making a thing plainer.
- **The budget as it stands:** a small piece 100 to 600 triangles; one a person stands beside 600 to 2,500; a filled run of shelves to 2,500 for each 1.2 metres. One sheet a piece, two at most: all four makes share four sheet pairs of 1024, because each sheet in a room is one more thing to draw. A room may hold thirty of these. This budget will be tightened by frame rate work going on now: merge `main` often and read `docs/cost.md` again when it changes.
- **Count as you model:** `python kits/core/lite/cost.py <folder> <model> ...`, on each piece before the next.
- Each piece stands flat on its foot or hangs from its own peg, with its back to the wall at 0. No piece is wider than its row says.
- **No plain faces of one colour.** Every surface has its joints, edges, grain and wear.
- **No long bakes.** A step takes seconds or a few minutes.
- No sign, banner or lettering. Nothing about tallies, tolls, records or weighing in any shape or caption.
- Never a game or mod file, converted or not, and no picture from the game. The repository is public: no private name or detail in it.

## What a hand-over carries

The pieces written to `cities/dressing/draft` in the files `docs/light-kit.md` lists, their names beginning `ARGDre`; `pieces.json`, a row for each: its word, make, size, which side is its front, where a person stands to use it, its flat tops and bays with the room over each, what may go in them by `goods` kind, and which rooms want it; and the kit's row in `kits/register.json` (kind `furnishing`, id `dressing`), pushed with the first good piece. Our side measures them into the table that every builder uses, so hand over in batches of ten and do not wait for the whole.

One clean picture of every piece beside a person, and of six rooms and two street corners filled with them, each read by a reader subagent of your own that is told nothing (`docs/handover.md`), and what it finds basic or broken is cured: `python tools/handover.py check dressing` passes. You wait for nobody's verdict: hand over and take your next item.

Rocks and cliffs are another session's work (`docs/briefs/rocks.md`): make none here.

## Start

1. `git switch -c build/dressing origin/main`. Open a pull request to `main` titled "The pieces rooms and streets still lack". Everything you say to us goes there.
2. Set up as `docs/handover.md` says, Prerequisites. Clone the public repository `jtattersall09403/skyrim-argonia` beside this one and link it at `work/project`. Change nothing there.
3. Read `AGENTS.md`, `docs/light-kit.md`, `docs/furnish-while-building.md`, `docs/rooms-for-furnishing.md`, `docs/spaces-for-dressing.md`, `docs/cost.md`, `docs/kits.md`, `docs/materials-and-methods.md`, `docs/when-to-stop.md`.

## The order, with a per cent for each

Keep `cities/dressing/progress/WORKLOG.md`: one row for each piece in each make, the per cent it stands at against 90, what is missing in a few words and the commit; the count at 90 or over at the top. Update it in the commit that does the work. Push often.

1. Three pieces to 90, to prove the method and the four makes: the narrow wall shelf, the rope rail and the bookshop's shelf run.
2. A, the narrow ones, Argonian and marsh Imperial.
3. Shop, bookshop and workshop of C, with the sets of B that they use.
4. Herbalist, tavern, temple and home of C.
5. D, the streets.
6. The other makes of everything above.
7. Six rooms and two street corners filled, and their pictures.

**When to stop.** `docs/when-to-stop.md`: one sitting by a reader who has had no brief, for each batch once it stands. Cure what is plainly broken, looks basic, stops a player or breaks a rule here. Write the rest under "left at 90" and hand over.
