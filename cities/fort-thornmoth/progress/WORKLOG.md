# Fort Thornmoth: work log

**Items at 90 or over: 0 of 7.** Begun from `52fcc431` with `origin/main` merged.

| # | Item | Per cent | What is missing | Commit |
| --- | --- | --- | --- | --- |
| 1 | Own folder, the fort of 52fcc431 exported whole, eight stands drawn | 5 | the build itself | |
| 2 | River side: bluff, stair, gate, quay, shed | 0 | everything after 52fcc431 | |
| 3 | Walls, towers, two gates, the room over the east gate | 0 | everything after 52fcc431 | |
| 4 | The court and the four ranges | 0 | everything after 52fcc431 | |
| 5 | The five rooms | 0 | everything | |
| 6 | Every outdoor space dressed | 0 | everything | |
| 7 | Hand-over | 0 | everything | |

## The rules that bind this work

Checked again before every hand-over; the date of the last check stands at the foot of the list.

**The line**
- [ ] Mine: the box x -292 to -176, y -92 to 24, and `cities/fort-thornmoth/`. Nothing in `cities/thorn/` changes. A Thorn function that must change is copied here.
- [ ] A cure in `kits/core` is a small commit of its own on `main`.
- [ ] The wall's outer foot x -265 to -225, y -55 to -15; the yard at 10.29; the outlines, floors and door ids of the four ranges; the road's line; the quay about 1.45; the mooring near (-181.5, -19.6). None of them moves.
- [ ] A cart goes the whole road: 3.0 clear, no step in it.
- [ ] Every spot of `fort-toll`, `fort-cells`, `fort-services`, `fort-road`, `fort-jetty`, `fort-garrison` keeps its id. New slot: `MothCaptain.gate.door`.
- [ ] Models `ARGFtm...` in `Argonia\Thornmoth`; draft in `cities/fort-thornmoth/draft`.

**What may be used**
- [ ] Levels a, b and c are shared. d: `imperial-frontier` parts, with the fort's own sheets. e: nobody else's. Gideon's towers, gates and wall are not copied.
- [ ] Every Hist and every loose thing a player takes is held, never made. Furniture: the table first, and `made` says what was tried.
- [ ] No game or mod file, no picture from the game, no private name or detail: the repository is public.
- [ ] No emblem, no lettering, no banner of ours: `reservations.json` says where the garrison's hangs. No sign. No invented people.
- [ ] Nothing Nordic (crossed gable boards, stacked steep roofs, knotwork, antlers, round shields).
- [ ] Nothing moves: hoist, boat and water stand still.
- [ ] Flames are rows of `fires`; plants from earth are rows of `plants`; only climbers are modelled.

**Cost**
- [ ] Looks first. The outside under 60,000 triangles, 15 sheets of which at most 4 its own, 12 lights; a room's shell 7,000 triangles; a far model for every piece over 7 m.
- [ ] `cost.py` on each piece before the next, and on the whole before each push. Lights 8.4 m apart or more, 6 to a spot, 4 to a shape.
- [ ] No long bakes.

**Form**
- [ ] Three masons to be read: the Legion's squared stone with tile courses, the settlers' rough patching, the Argonians' reed, rope, bone and mud.
- [ ] Deep reveals, voussoirs, worn thresholds, hinges, drains with their stain, moss where water runs. Every wall foot meets rock, rubble or growth.
- [ ] Each door is one design with its building and has its partner inside.
- [ ] Things are placed by finding the free space from the real triangles first. Walks, stairs and doors stay clear.
- [ ] One side: no back to be seen. Closed is closed.
- [ ] Rooms: each gives the player something to do, learn or take; aim at the middle of "How full a room is".

**Working**
- [ ] Fetch before every push; never force. One line on the pull request at every push, and `[lead]` messages read and acted on.
- [ ] Stop: `docs/when-to-stop.md`, one sitting by a reader who is told nothing; the rest under "left at 90".

Last checked: not yet.

## Choices of my own

| Choice | Why |
| --- | --- |

## Left at 90
