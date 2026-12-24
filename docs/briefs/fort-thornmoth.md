# Brief: Fort Thornmoth, outside and inside

You are Claude Opus 5.6 at medium effort, in a cloud session on the public repository `jtattersall09403/codex-city-kit-builder`. You own Fort Thornmoth's models, outside and inside, until the list below is at 90 per cent. You need no game file, and none may ever enter this repository. Decide from this brief and the files; ask nobody and wait for nobody. Every choice of your own goes in your work log with its reason.

## What this is

We are making a game world on Skyrim Special Edition: the whole of Black Marsh, the marsh country of the Argonians. Thorn is its painted harbour city on the east coast, built on the branch `build/thorn-exterior`. Fort Thornmoth stands on its own hill 200 metres west of it, over a channel of the river. The player comes to Thorn by the river and leaves on foot, or comes on foot out of the jungle, and then the road goes in at one gate of the fort and out at the other.

**Why you are here.** The first fort was a small job at the end of the city's list, and it showed: a plain square of wall with four towers on a smooth grass mound, one material everywhere, a bare jetty. The Thorn session has made a second start (commit 52fcc431): a rock bluff, wall stone of its own with red tile courses, four towers no two alike, a roofed gatehouse, a reed gallery, a turning stair to a quay. You take it from there. **The bar is Thorn's own best streets**: Hall, Harbour, the steps and the market in `cities/thorn/progress/gallery`. Stand a picture of the fort beside one of those, and neither may look like the poor relation.

**What it is.** A Legion fort with nobody from the Legion in it. The Empire built it to protect Thorn and its saltrice, and left at the secession, two centuries of mending ago. Argonian families who had managed land for the Empire took the keys. They drill from an old handbook, take the toll and look after a small Imperial shrine in the yard out of habit. Reed-cord pennants hang from the iron that once held the Legion's banners.

**The outline.** Four tiled towers, no two alike, over a battlemented wall on a rock bluff, with one of them broken and roofed in reed: a broken crown against the sky. Gideon's walls are long, level and whole; Giovesse is one great fallen side; Thorn has no battlements anywhere. The fort must be told from all three by its black shape alone.

## What the player gets from each part

| Part | What it is | What it is for |
|---|---|---|
| West gate | the jungle side: older, half drowned in creeper, its arch patched | the first sight of the fort, up a climbing road |
| East gate, roofed gatehouse | the side of Thorn: the toll is taken here | a guard by day and by night, room for a cart to stop, a toll board that faces the guard and not the traveller, and a second spot where one covered cart is let through at night unsearched |
| The room over the east gate | a low room with one lit window on the city side; the road passes under its floor | the captain sleeps here, over the road. It belongs to the captain's house: its own small door opens on the wall walk. The slot is new: `MothCaptain.gate.door` |
| The court | paved by the Legion, mended with cobble and mud brick; a drill square worn into it | drill; a grindstone, an armour workbench, a small Imperial shrine; ducks wander here (the ducks are the game's) |
| Barracks, captain's house, arms store, bond house | four ranges under red-brown tile, against the north and south walls | everyone's bed and work; see the rooms below |
| The wall walk and towers | walked all the way round but for one broken stretch bridged with planks and rope | a second way over the court for a player who keeps out of sight; the view to Thorn's gilt towers |
| The broken tower | open to the sky above its first floor, reed-roofed by the garrison | a lookout, a hidden shelf for a small find |
| The river side: north door, reed gallery, turning stair, river gate, stone quay, boat shed | a steep way from the court to the water that passes no toll gate | the watch boat; the smugglers' way in; the first sight for anybody who comes by boat. **This is the view that looked basic: begin here** |

## What must stand still

All in the city's kit metres, which the fort shares (`plan.FORT`, `fort.py`):

- The wall's outer foot: x −265 to −225, y −55 to −15. The yard at height 10.29. The four ranges' outlines and floors, and their door ids (`MothBarracks.0.door` and the rest).
- The road: in at (−265, −35), out at (−225, −35), then (−220, −35), (−209, −46), (−176, −53) and on to Thorn's west gate at (−162, −59.8). Roads of our world join its two ends. A cart goes the whole way, and no step stands in it.
- Boats lie along the quay, about 1.45 over the water. The mooring is near (−181.5, −19.6).
- What the plan asks (`cities/thorn/PROGRAMME.md`): `fort-toll`, `fort-cells`, `fort-services`, `fort-road`, `fort-jetty` and `fort-garrison`. Every spot of those now in `cities/thorn/build/uses.py` keeps its id.

Kit metres become world units by x * 70 + 213176.3 (east) and y * 70 + 170762.2 (north); height * 70, water at 0.

## The line between you and the Thorn sessions

| Yours | Thorn's |
|---|---|
| Everything in the box x −292 to −176, y −92 to 24, ground included | everything outside it: the road from x −176 to the west gate, the fields, the field Hist at (−181, −92), the south road |
| `cities/fort-thornmoth/`, a folder of your own that you make | `cities/thorn/`, all of it. You change nothing there |
| the four rooms whose slots begin `Moth`, and the new room over the gate | every other room |

- Begin from `build/thorn-exterior` at 52fcc431. Copy `cities/thorn/build/fort.py`, the fort's rows of `uses.py`, its banner spots in `harbour.py`, and its two sheets of `paint.py` (`bond`, `rock`) into your folder, and work there. Import Thorn's other modules (`plan`, `shell`, `skins`, `scene.height`, `props`) as they are. Where one of them has to change for you, copy that function too.
- Your export is a place of its own: `cities/fort-thornmoth/draft`, models named `ARGFtm...` in `Argonia\Thornmoth`. The ids of doors, slots and spots stay as they are now; our side reads the two drafts side by side.
- From 52fcc431 on, the Thorn session makes no change to the fort, and leaves it out of the city's export.
- A cure in `kits/core` is for everybody: a small commit of its own on `main`.

## The rooms

`build/thorn-interior` has the four rooms begun (`cities/thorn/rooms/Moth*.json`, their rows in `cities/thorn/interior/programme.py`, `households.py`, `groups.py`, and how a room is made in `cities/thorn/interior`). Copy the rows and work in `cities/fort-thornmoth/interior`. **Every room gives the player something to do, to learn or to take.** A room with none of these is changed until it has.

| Room | What it is for the player | Who |
|---|---|---|
| Barracks | nine watch bunks and one bed lent to a visitor, a mess table, an arms rack; what each soldier has beside the bed says who it is | the eight soldiers, the gaoler and a guest |
| Captain's house | he teaches the shield here: a drill floor kept clear; the desk, the old handbook, the pay chest. A stair leads to the wall walk and the room over the gate, where he sleeps badly | Captain Tullus Xoth-Mar |
| Arms store | a real counter: the quartermaster sells off the arms the Legion left. Racks in order, crates still with the Legion's rope, a grindstone upstairs, his bed | Dulvas Raviel, a Dunmer |
| Bond house | two cells with a bed each, one dry, the other given over to a family of ducks; the gaoler's desk; the evidence chest and the prisoners' chest; and the locked store of seized moon sugar, with a guard's spot outside it | the gaoler Heshka |
| Room over the gate | a bed, a window on the city, a floor board that lifts, and the sound of carts below | the captain |

The rooms are Imperial shells that Argonian soldiers live in: mats beside old bunks, reed screens in round arches, bone pins in Imperial hooks. Colours: grey stone, marsh green, bone white, iron. Take the shells to the level of the city's best rooms, and furnish them as you build (`docs/furnish-while-building.md`). How full Skyrim's rooms of these kinds are is in `docs/rooms-for-furnishing.md`, "How full a room is": aim at the middle.

## How to make it good

- **Two centuries, plainly to be read.** Three masons: the Legion's squared stone with tile courses; the settlers' rough patching; the Argonians' reed, rope, bone and mud. A wall of one stone from end to end is the fault you were called for.
- **Close up as good as far off.** Deep reveals at gates and slits, voussoirs, worn thresholds, hinges, drains with their stain below, moss where water runs, a parapet that people lean on.
- **The bluff is rock**, not a slope of grass: ledges, fallen blocks at the foot, a bank cut by the road, revetment where it slipped. Every wall foot meets rock, rubble or growth.
- **The quay is worked:** steps with weed to the tide line, a hoist or davit, nets, casks, the watch boat's shed with its slip.
- Draw the same eight stands each round: from the road in the jungle; at the west gate; in the court; at the toll; from Thorn's west rim; from a boat at 60 metres; on the quay looking up; on the wall walk.

## What to reuse, and what is truly new

* Read [every kit](../kits.md) first: levels a, b and c are shared by every kit; levels d and e are not. The fort is of the `imperial-frontier` family, whose parts you may use with the fort's own sheets. Gideon's own towers, gates and wall may not be copied.
* Rocks and cliffs: look in "Rocks and cliffs" of [every kit](../kits.md) first. Where a kit there looks right for this country, use it. Where none does, you may make one: sculpt it with `kits/core/lite/rock.py`, by Skyrim's methods, and give it its own row (kind `rocks`, with a picture, the pieces, the measured cost and how to take it) in the same push.
* Every Hist tree and every loose thing a player takes is held, never made. Furniture: search `kits/core/furnish/table.json` first.
* Banners are held pieces: `reservations.json` says where the garrison's own hangs. Make no emblem and no lettering.

## Cost and rules

- **Looks come first.** The bar is the best of Skyrim's own forts and towns. Cost is brought down by Skyrim's own methods (`docs/cost.md`, `docs/skyrim-asset-methods.md`), never by making a thing plainer.
- **The budget as it stands.** The fort and Thorn's west side are drawn together, and the city's heaviest view is already 699,000 triangles of 700,000. That view reaches the fort's hill, so spend where a player looks: hold the whole outside of the fort under 60,000 triangles, 15 sheets of which at most 4 are its own, and 12 lights. Each room: 7,000 triangles for its shell. A far model for every piece over 7 metres. This budget will be tightened by frame rate work going on now: merge `main` often and read `docs/cost.md` again when it changes.
- **Count as you model:** `python kits/core/lite/cost.py fort-thornmoth <model> ...`, on each piece before the next, and on the whole before each push.
- **No long bakes.** A step takes seconds or a few minutes.
- **Doors** are made with their building as one design, each with its partner inside. Nothing Nordic. Nothing moves: hoist, boat and water stand still.
- Flames are the game's own (`docs/fire-kit.md`). Plants from earth are rows (`docs/plant-kit.md`).
- Place everything by finding the free space first from the real triangles and putting it there, never by choosing a pose and testing it. Walks, stairs and doors stay clear.
- Never a game or mod file, converted or not. No picture from the game and no private name or detail in this repository: it is public.

## What a hand-over carries

One clean picture of every side of the fort, each gate, the court, the wall walk, the quay, the boat shed and all five rooms, without stand-in trees, each read by a reader subagent of your own that is told nothing (`docs/handover.md`), and what it finds basic or broken is cured. `python tools/handover.py check fort-thornmoth` passes. You wait for nobody's verdict: hand over and take your next item.

## Start

1. `git switch -c build/fort-thornmoth 52fcc431`, then merge `origin/main`. Open a pull request to `build/thorn-exterior` titled "Fort Thornmoth, outside and inside". Everything you say to us goes there.
2. Set up as `docs/handover.md` says, Prerequisites. Clone the public repository `jtattersall09403/skyrim-argonia` beside this one and link it at `work/project`. Change nothing there.
3. Give the fort its row in `kits/register.json` (kind `city`, family `imperial-frontier`) and push it first.
4. Read `AGENTS.md`, `docs/light-kit.md`, `docs/cost.md`, `docs/skyrim-asset-methods.md`, `docs/kits.md`, `docs/materials-and-methods.md`, `docs/furnish-while-building.md`, `docs/rooms-for-furnishing.md`, `docs/spaces-for-dressing.md`, `docs/when-to-stop.md`, then `cities/thorn/build/fort.py` and its pictures.

## The order, with a per cent for each

Keep `cities/fort-thornmoth/progress/WORKLOG.md`: one row for each item, the per cent it stands at against 90, what is missing in a few words and the commit; the count at 90 or over at the top. Update it in the commit that does the work. Push often.

1. Your own folder, exporting the fort of 52fcc431 whole, with the eight stands drawn.
2. The river side, from a boat and from the quay: bluff, stair, gate, quay, shed.
3. Walls, towers and the two gates, with the room over the east one.
4. The court and the four ranges.
5. The five rooms.
6. Every outdoor space dressed as you build it: a record for each in the room's form with `world`, `people`, `furnish.json` and `solids.json`.
7. Handover: the files `docs/light-kit.md` lists, with `handover.md`: the commit, the commands, the counts, the cost and what is left. Push the outside as soon as items 2 to 4 stand; do not wait for the rooms.

**When to stop.** `docs/when-to-stop.md`: one sitting by a reader who has had no brief, once the whole stands. Cure what is plainly broken, looks basic, stops a player, breaks a rule here or does not read as what it is. Write the rest under "left at 90" and hand over.
