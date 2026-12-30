# Handover, 30 December 2026

Written by the first session of this lane when the lead asked it to hand over to one that has the Fal tools. Nothing is merged into main and nothing is called finished.

## Done

- `requirements.md`: 61 parts counted over the thirty places, by `python cities/show-imperial-workings/requirements.py`. The four planned scenes would show 60 of them. **The fourth scene is not built**, so what stands today shows fewer: count again when it does.
- The kit's code in `kits/imperial-workings/` (see its `USE.md`), with thirteen sheets, every one from a library painter.
- The furnishing set, `furnish.json` and `sets.py`: eleven groups.
- Shared code: `kits/core/lite/hollow.py` (say an empty space, get its skin); the furnishing check reads only the solids near what it asks about, with the same answers (`put.py`); `tools/solved.py` follows a `show-` city into the kit its code names.
- **The drowned prison**: built, furnished with no fault inside, packed and drawn once. I looked at it once and made changes since.

## Half done

All three scenes are built, exported (253 models, 223,931 triangles) and packed, and the explorer reports nothing wrong. I looked at eight pictures of each, once. No reader has sat. What I saw and did not cure:

**The drowned prison** (`cities/show-imperial-workings/prison.py`). The nearest to finished.
- The heirs' mess has no table: `sets.settle` left it out. The warden's desk is there.
- A light hangs in the sky beside the great drum. It is the fire row `top-1`, which was set for the drum's old, whole top; the top is now broken and lower.
- Both rows named `top-` say `held brazier`, and no brazier stands under them.
- The front is still tidy for a fort the marsh is winning. The lower walk is very dark.

**The sunken watchtower** (`tower_.py`).
- The door on the leaning drum is in none of the pictures: the view of it faces the wrong part of the drum. Find it, and see that the landing meets it.
- The three drums lean too little to be read as leaning, and the ring of loose stones between them looks set out by hand.
- The hood over the hearth is two thin blades: the faces of its front are turned about.
- The water in the drowned guardroom ends in straight edges. The explorer takes one level for a room and cuts it to the room's `bounds`, which come from the zones: give the zones the whole ring.
- A tread of the well stair is as wide as a landing where the turn begins.

**The burnt gold mine** (`mine.py`).
- Two views stand inside something: `into the first drift` in the cart, `through the broken seal` in a timber. So **the seal and the cavern behind it have not been seen by anybody**.
- A tree stands before the trestle, and `the trestle that stops` does not show where it stops.
- The mouth of the adit shows a sheet of dark mud with bright specks. It wants a door or a real length of drift.
- The land lies over parts of the cut benches, so their steps are half buried.
- The rack for tools stands empty.

`SunkenStable` has 20 things where the check wants 21; every other space passes the furnishing check.

**A mistake of mine in this branch's history.** The built models and sheets (`cities/show-imperial-workings/draft/Data`, our own work and no game file) went into two of its commits (d0607f80 and d29971a0). They are out of the tree now and ignored, but the history still carries them. Bring the branch into main as one squashed commit, or that weight goes into main for good.

## Not begun, in the order I would do it

1. Cure what is listed above, the unseen cavern first.
2. `hill.py`, the fort cut from the hill: rooms `CutBarracks` and `CutStreet`, the trench, the bridge of uncut rock, the quarry with its crane. `cut.py` has the pieces; `chamber` was drawn once, before its bunks were given backs, and not since. `order.json` lists the scene already.
3. The kit's plan as a page (the brief's step 2). Its rule and outlines are in `USE.md`.
4. One reader's sitting over all scenes, then cures (step 6).
5. The register row, `export.py push`, a picture for the register, the handover check, the merge into main (step 7).
6. Held arms and picks: `held.json` has only a dagger and an axe, so the racks stand empty. The sizes are in `measures.jsonl`.

## How to build and draw it

```
uv venv -p 3.11 .venv-bpy && uv pip install -p .venv-bpy/bin/python bpy==4.3.0 numpy==1.26.4 scipy shapely==2.* mapbox_earcut embreex pillow scikit-image fast-simplification
git clone https://github.com/ousnius/nifly    # at 108d7d6, built to build/libnifly.a as targets/skyrim-se/compile.sh does, linked at work/scratch/nifly
.venv-bpy/bin/python cities/show-imperial-workings/build.py [prison tower_ mine]     # one to two minutes for all three
python tools/explore.py show-imperial-workings --scenes drowned-prison --pictures    # wants Python 3.12 or later
```

`kits/imperial-workings/view.py` draws a space in Blender with its lamps and without furniture, for looking at form.

## What I learned that is in no shared page

- A zone must reach the wall itself, or nothing can be put against that wall.
- `middle` in a small room stands in the way of its door. `sets.settle` tries the long wall next.
- Settle each zone by itself, then check the room once whole: a room of 93 things came down from several minutes to under one.
- Make the sheet's repeat equal to the kit's square and no joint between two pieces shows.
- The ward is furnished as a `hall`. It has about 680 square metres of floor, and the figures for `guard` were counted in much smaller rooms. That is my reading: judge it again.
- `tests/test_furnish.py::test_a_bed_is_got_into_from_the_floor_it_stands_on` failed before I touched `put.py`, and still does.

## Where a study would help most

1. The fort cut from the hill, from outside: how worn chalk reads beside laid stone.
2. A room cut from the rock, lived in by soldiers.
3. The watchtower's hearth room, curved, with the well arch behind it.
4. The broken seal with the cavern beyond.
5. The burnt mine from the track, for how black timber and wet green sit together.
