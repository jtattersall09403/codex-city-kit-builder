# Handover: woven reed and floating villages

30 December 2026. The kit is built, furnished, drawn and exported. **It is not finished: 14 studies are owed, and 3 are not yet equalled.** The session that built it had no Fal tools.

## Done

- `kits/woven-reed` and `kits/floating`, each with a `USE.md` and its furnishing sets. They cover 61 of the 64 parts the places ask for ([requirements](requirements.md)).
- `cities/show-woven-floating`: five scenes, thirteen rooms, two yards, all furnished. Every door was walked both ways by the explorer with no fault.
- The heaviest view is 185,422 triangles and 22 draws once joined, inside the limits.
- `register.py`, `solved.py` and `furnished.py` pass.

## Owed, in this order

1. **Studies.** `python tools/studied.py check show-woven-floating` lists them.
   - Outsides: book-bells, leviathan-camp, lantern-inn, tower-and-shell.
   - Rooms: HomeRoom, TowerRoom, BellRoom, RiderRoom, HuntersHutRoom, LanternRoom, HullStore, TowerHall, BasketRoom, ShellRoom.
   - A study would help most for RiderRoom, whose use a stranger could not tell, then for the hide hall's outside, BellRoom and tower-and-shell.
2. **The three studies held so far.** All stand at `short` in [studies.json](studies/studies.json), with what is missing. The reed island wants growth up to the eye. The moot hall wants a darker, wetter floor and smoke. The hall in the ribs wants wear and patches of day.
3. **One picture still reads as broken: `reed-island-7`,** for its black doorway. The door is in the export. `viewer/explorer/pack.py` reads the `position` of a room's `refs` as metres, and every kit writes them in game units, so no inner leaf is drawn. Whoever owns the explorer can cure it for all kits; [its page](../../explorer.md) says a lane changes nothing there.
4. **What readers called basic** and is not cured: the hide wall of the hall has few seams, the reed lining is one sheet all round, a few held things (a green jar, a white jar) are the explorer's stand-ins and not ours.
5. **The walk's one line that may meet a player:** a solid of `ARGWfFamilyHome` hangs lower than its hood is drawn, beside its door. The two floors nobody can see lie under houses.
6. **`tools/handover.py check` fails on 1 to 3.** Merge into main when it passes.

## Where things are

| For | Open |
| --- | --- |
| A house, outside or in | `kits/woven-reed/woven.py`: `run`, `round_`, and each with `_inside` |
| Rafts, islands, boats, moorings | `kits/floating/afloat.py` |
| A scene or a room | `cities/show-woven-floating/<scene>.py`; `place.py` holds `Scene`, `Room`, `Yard` |
| What each reader said | `cities/show-woven-floating/draft/seen.json` |

## How to build and draw it

```
cd cities/show-woven-floating
python try.py reed-island            # one scene: counts, limits, furnishing faults; 10 to 30 seconds
python build.py                      # writes only the models that changed
cd ../..
python tools/explore.py show-woven-floating --all --pictures --walk     # 6 to 8 minutes; --scenes a,b for some
python cities/show-woven-floating/hand.py                               # pictures into draft/pictures; clears their readings
python tools/handover.py reader show-woven-floating                     # the message for a cold reader
```

## Learned

- Crop a picture to the thing a reader names before curing it. Each fault had one plain cause that the whole picture hid.
- `place.spin` turns points and gives a matrix; `woven.spin` gives a direction.
- A room's free floor is read off its mesh, so loose reed higher than 3 cm on the floor moves the furniture.
- `orders.md` asked the first session to stop early. It went on, because the order stood in a file and not in its task, and it did not merge into main.
