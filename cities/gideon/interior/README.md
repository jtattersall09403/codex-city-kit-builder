# Gideon's rooms

The 61 rooms of Gideon, built by `kits/blackwood`, and their furniture.

- `rooms/<Room>/room.json`: the room's name, door, arrival, checks, routes, views, reserved spots and floors (`zones`). `uses` is written by whoever furnishes it.
- `rooms/<Room>/solids.json`: its solids, which the furnish check stands things against.
- `rooms/<Room>/furnish.json`: its furniture, by relation ([how](../../../docs/furnish-while-building.md)).
- `rooms/<Room>/shell.npz`: the drawn room to the nearest centimetre. 120 MB in all, so it is on the branch `data/gideon-rooms` and git ignores it here. Fetch it once:

```
git fetch origin data/gideon-rooms
git archive FETCH_HEAD cities/gideon/interior/rooms | tar x
python cities/gideon/interior/pack.py --open cities/gideon/interior/rooms/*
```

- `see.py ROOM_FOLDER OUT` draws a room and its furniture from standing eyes, a few seconds a view, with no Blender.
- `pack.py` makes all of the above from a built city (`work/Gideon`), and is needed only after a change to the kit.

Who lives and works in each room is in [the programme](../PROGRAMME.md) and `programme.json`: the need `room-<room>` says what the room must have.
