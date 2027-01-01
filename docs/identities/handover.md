# Taking over the kits: for whoever directs the next stretch

1 January 2027. Start here if you know nothing of this work. This page says how far each kit is, what to do next and where each rule stands.

## What was asked, and what is so

The owner asked for a full kit, for building and for furnishing and dressing, down to the loose things a player picks up, for every people of the marsh that has none. Later, others build some 250 places from them. [The brief](README.md) has his words and the whole recipe.

**The kits are paused, by the owner, on 1 January 2027**: "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)." The same day the owner let two lanes go on in Codex, whose use is counted apart: **xanmeer** (pull request 31) and **stilt-reed** (25), then `floating` (22), because a deep ruin of the old Argonians and the lake city Truowa are built next. Start no other kit session until the owner says so. A session that builds a place the owner has asked for may still work on the kits that place uses: it brings each of them to 95 as part of the place ([use, extend or make new](../light-kit.md#use-extend-or-make-new)).

**How good each kit is stands in the register**: `python tools/register.py scores`, or [the table](../kits.md#how-good-each-kit-is). The tool that keeps a reading writes it there, with what is short, poorest first. Velothi stone is at the bar whole. Every other people's kit is built and furnished and can be drawn; what it lacks is the look of the scenes on that list.

**To start again**, when the owner says so: one session a lane, with the order in [next-session.md](next-session.md), nearest to 95 first. Ayleid and red clay wait with the rest; either may be built in Codex by [codex.md](codex.md). Each lane's newest state is its own hand-over on its branch.

## Each kit

| Lane, pull request | Peoples |
|---|---|
| xanmeer, 31 | Stone-Sleepers; the Argonians before the Duskfall |
| velothi, 28 (Codex) | Cantemiric Velothi; the Dunmer of Thorn |
| ayleid, 26 (Codex) | Barsaebic Ayleids; Orma; Gideon's frontier |
| stilt-reed, 25 | Naka-Desh, Hutan-Tzel, Murkmire coast, Naga, Topal coast, Archon, squatters |
| kothringi, 23 | Kothringi; Chime-Keepers |
| woven-floating, 22 | Three Waters, Agaceph, Tumnatu |
| root-canopy, 32 | Root-Folk; Sedge-Wardens |
| red-clay, 29 | Clay-Mound People, Paatru, Stormhold and the north |
| imperial-workings, 30 | The Empire and its garrisons, below ground and in ruin |
| wreck-timber, 24 | Pirates, smugglers, all who live in a ship |
| wild-deep, 34 | Mine-Burners, Spray-Folk, Sarpa; every country's caves |
| lilmothiit, 27 | Lilmothiit; the lake people of Blackrose |
| imperial-above, 38 | The Empire, above ground |
| water, 35 | for all of them, on main |
| surfaces, 36 | for all of them: the shared sheets |
| explorer, 33 | for all of them: its [own page](explorer/handover.md) |

Each lane's own page, with every score, square, cure and failure, is `docs/identities/<lane>/handover.md` **on its branch**: `git show origin/kits/id-<lane>:docs/identities/<lane>/handover.md`.

## What holds the look back in kit after kit

Each of these is named by readers in at least four kits. Cured once in the shared code, it lifts all of them. That is worth more than another round in one kit.

1. **The wrong surface on a good shape.** Chair caning on withies, the wrong rock scan, smooth earth, one fieldstone sheet, flat planks. Much of this was painted anew on main late on the 30th: merge, paint, draw and read before you change more.
2. **Cloth, bedding and hides that lie like boards or slats.** Stilt-reed, root-canopy, kothringi, red-clay, velothi, wreck-timber. Main has `sheets/soft.py` and woven cloth in relief: use those everywhere.
3. **Hearths and stoves without embers, wood or irons.** Stilt-reed, xanmeer, kothringi, red-clay, wild-deep, wreck-timber. No shared one exists: make it first.
4. **Roots, ropes and lashings that are straight, thin or stuck on.** Root-canopy, xanmeer, kothringi, red-clay, imperial-workings, stilt-reed, woven-floating. Main has `lite/hand.py`.
5. **Carved figures and heads as lumps.** Kothringi's effigy, wreck-timber's heron, lilmothiit's foxes, woven-floating's masks. `lite/carving.py` cured this for xanmeer.
6. **Shelves, niches and benches half empty.** It held xanmeer's rooms at 90 when their stone was as good as the study's.

## What raised scores, and what did not

| Raised them | By |
|---|---|
| Rods in bark in place of chair caning | three rooms of root-canopy, 6 to 12 points each |
| Another rock scan under the same settings | imperial-workings' chalk rooms, from 45 to 55 up to 68 to 70 |
| Uneven fieldstone with deep dark joints and real stones standing out | every room of kothringi, ten or more |
| One picture opened at full size, its one real fault cured | kothringi's gallery, 13 |
| Gods, a snake and heads carved as functions (`carving.py`) | xanmeer: four rounds of more boxes and finer scales had left them at 68; the idol pit now stands at 97 |
| One shared cause cured at a time | stilt-reed's average over all 17, from 70 to 82; xanmeer's over 12, from 74 to 89 |

| Did not | Seen in |
|---|---|
| Small things added to every room at once | kothringi, lilmothiit, wreck-timber, root-canopy, imperial-workings, stilt-reed |
| More triangles or parts on a poor surface | xanmeer, lilmothiit |
| The builder's own verdict | xanmeer: all twelve too kind; wreck-timber: 13 of 13 called short on the day 36 of 38 pictures read well alone |

Two readers of one picture differ by 5 to 10 points, so a smaller change says nothing.

## The order I would take them in

Nearest to done first, because a finished kit is worth more than several half ones, and because each one finished gives the next its shared pieces.

1. **Read before you build**, wherever cures were made after the last reading: the lane's own hand-over says so. Drawing takes minutes and it may pass a few at once.
2. **The order is the register's**: `python tools/register.py scores`, the highest under 95 first; what the owner asks to have built goes before it.
3. **Xanmeer and stilt-reed** are Codex's now: do not start a second builder on them.
4. **The farthest from the bar** (`lilmothiit`, `wild-deep`) lacked good surfaces or leaned on made pictures: take one room of each to its study before the rest.

Three or four lanes at a time are easier to read than twelve, and twelve cost about 150 dollars an hour together.

## How to start and direct it

| For | Go to |
|---|---|
| The machine: Python, Blender, the writer of the game's models | [Prerequisites](../handover.md#prerequisites), [the writer](../site-kit.md), then the lane's own "Start here" |
| A session's prompt | [next-session.md](next-session.md) is the whole text. Start one cloud session a lane, Claude Opus 5.6 at medium effort, with both repositories, and say only: "You own the lane <lane>. Your orders are docs/identities/next-session.md." First copy the sum of its `spent.json` into `before.json` on the branch, or the new session's cost replaces the old |
| A session in Codex | [codex.md](codex.md) |
| Orders to a running session | Write them in `docs/identities/<lane>/orders.md` on its branch and say so in a comment on its pull request that begins `[lead]`. A session reads both before each scene. It must fetch its branch to see them: one that had not fetched for three hours ran 80 minutes past its order to stop. A new order takes the place of the old text; it is not added under it |
| What a session does | [The loop of a scene](README.md#your-work-in-this-order) |
| The bar, and how a picture is read | [Hold your render against it](../studies.md#hold-your-render-against-it), [what is not counted](README.md#what-the-study-is-held-against) |
| Sharing, and the lesson keeper | [How a lesson gets here](../materials-and-methods.md#how-a-lesson-gets-here) |
| Watching the money | `python tools/spent.py` lists every lane's last figure on the branch you are on. Lanes push it late: at the end most were 1.5 to 4 hours behind, and the true sum was about a quarter higher |
| Ending a session | Order it an hour before the money ends, with a time. Ask for a push of everything first and the handover second |

Three things to watch in every return. A session that has pushed nothing for an hour is asked to push at once: what it has not pushed goes with it. Scores fall as well as rise: look at the pairs in `studies/close/*.jpg` yourself. And ask of each pass whether the room is as **full** as its study, not only as well made: two of xanmeer's went back for that.

## Owed besides

- **Two things to settle first in what the lanes left.** Woven-floating's rib hall is read against a study of another people's building, so its score says little. Red-clay's builder took the run glaze on the kiln's walls out of what is counted after a reading had marked it down: look at the pair and say whether that stands.
- **Exports.** None yet: kothringi, root-canopy, imperial-workings. Older than the branch: velothi, ayleid. All the others are drafts to look at, and no place takes one in before its kit passes.
- **Branches to merge**, each when its kit passes `tools/handover.py check`. Imperial-workings' early commits (d0607f80, d29971a0) hold built models: bring it in as one squashed commit (`git merge --squash`), never by a plain merge.
- **The register** (`kits/register.json` on main) still says `planned` for nearly every kit here, and has no row for xanmeer-ruin. The true rows are on the branches. Those of xanmeer-stone, xanmeer-ruin, drowned-xanmeer, ayleid-white say `exported`: make that `in work` until they pass.
- **Water** ([its page](../water.md), [its log](water/worklog.md)): its movement passed with readers, but its two pictures are short of their studies (55 and 48). Only xanmeer calls its code; its brief asks for two kits, and stilt-reed is the one to take next. Six trials in the game are written and not done ([trials](water/trials.md)), and five questions wait for a measurement ([questions](water/questions.md)).
- **The walk check** of `tools/handover.py` finds faults in root-canopy, imperial-workings, wreck-timber and velothi that the explorer's walk through the doors does not. In three rooms of imperial-workings it finds no floor. Look first whether `room.json` says `"ref_frame": "metres-ccw"`: without it such faults are false.
- **Cold readings of all pictures** (`tools/handover.py reader`) are out of date in every lane.
- **The owner's pages**, four private artifacts linked to each other, "The kits of Black Marsh" (an artifact holds at most 256 MiB): `08118fe6-3f44-488e-a37b-9bf383ddd62d` (xanmeer, velothi, ayleid; he starts here), `2c7627de-4737-4ee5-b709-7ae6d49df046` (stilt-reed, woven-floating, kothringi), `49553651-2982-43dd-8ca7-68d3138577da` (root-canopy, wild-deep, imperial-workings), `120ebdca-2b4b-4b42-bd45-97fde47dda73` (red-clay, wreck-timber, lilmothiit). It shows chosen scenes by people, in pictures and to walk in, with a place for his notes. Every kit is on it with all its scenes and rooms as they stand, whatever they score, each with its current score shown (owner, 30 December 2026: "get them in there regardless of what score they're currently at"); it opens by [the explorer](../explorer.md), on a phone too. When a scene or its score changes, it is put on the page again.
- **The game's side**, later: records for each kit's `items.json`, the water of each `water.json`, and the held pieces in place of the explorer's stand-ins.

## The owner's decisions that bind this work

All are of 30 December 2026. His own words are in [rulings.md](rulings.md), in [the brief](README.md) and on the pages linked.

- **No more pictures or sculpts are generated.** The credit is used up. The studies that exist are the bar, at 95 per cent of their quality and detail; a scene without one is read against the nearest of its kind. He said it for that session: a later one generates only if he says that there is credit again.
- **A study is a bar, not a likeness.** Ours may look different on purpose. Every study is read whole and then square by square, always ([studies](../studies.md)).
- **How the viewer draws light, mist, sky and water is not counted.**
- **Water is judged by its movement**, never by a still alone.
- **Whatever looks as if a player could take it, he can take.** No armour is made; a new weapon only on purpose, on a held one's workings ([what a player can take](README.md#what-a-player-can-take)).
- **Hung herbs, fish and game are harvested where they hang**; hung tools and rope may be part of the room.
- **Books are never a building material.** Most on a full shelf are one model; among them are real ones, each chosen by its title.
- **No kit is made for one place alone.** Every part is made for its general case and lent to whoever shares the identity or the material; no building is a copy.
- **What others can use is shared the hour it works.**
- **He is shown complete, furnished, lit scenes**, never single pieces.
- **Velothi and Ayleid are built in Codex.**
- **No lane has a money limit of its own**; whoever directs the work watches the sum and has all wrap up in time.
