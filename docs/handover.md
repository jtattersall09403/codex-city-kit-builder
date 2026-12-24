# Handing over a piece of work

A piece of work is a place's outside, a batch of rooms, or a kit's cost pass. **The session that made it reads it, cures it and hands it over by itself.** It sends nothing to the lead for a verdict and waits for nobody: not for a reading, a count, a yes or a reply. What a brief leaves open, the session decides from the files and writes in its work log with the reason.

## Prerequisites

Linux x86-64 with Python 3.12 in `.venv` (`python3.12 -m venv .venv && . .venv/bin/activate && python -m pip install -r requirements.txt`), Blender 4.3, ImageMagick 6, Git and g++ with C++17. Put the skyrim-argonia checkout or a link to it at `work/project`: it supplies the NIF reader and the furniture library's rules. The NIF writer is built from the repository (`docs/site-kit.md`).

## The steps

1. **Whole.** `python tools/solved.py check <city>` and `python tools/furnished.py check <city>` find nothing: every surface comes from [the library](solved-materials.md) and every built space is furnished, with its loose things chosen by id. The steps below refuse a place that fails either.
2. **Counted.** `python kits/core/lite/cost.py <city>` is inside its limits, and the checks of [the light kit](light-kit.md) find no fault.
3. **Drawn.** These are working pictures, for your reader and for you. The pictures that people are shown are drawn on the game's side, with the game's own pieces in place, from what you push; never send a bare or a stand-in picture to anyone. One clean picture from eye height, without stand-in trees, of every district, outwork, outlying building and room. Record each: `python tools/handover.py add <city> --picture PATH --eye X,Y,Z --look X,Y,Z --what "..."`, or `--room <slot>`. `check` says which big piece or room stands in no picture yet.
4. **Read cold, by a reader of your own.** `python tools/handover.py reader <city>` prints the whole message for it: the pictures nobody has read, with one line saying what kind of place each is, the yardsticks for that kind, and the form of its rows. Two finished pictures stand among them unnamed, to prove the reader's eye. Start one subagent with that message and nothing else: not the place's name, the brief, or what was hard. If the pictures are more than thirty, start one reader for each thirty, together. A session that cannot start a subagent reads them itself in the same way: cut each picture in tiles, write what each tile shows before judging it.
5. **Its rows kept.** Save what it returns as a file and run `python tools/handover.py rows <city> FILE`. Its words stay as it wrote them. Where a finding is about a stand-in for one of the game's own pieces, or a thing the brief wants so, answer it: `meant <city> <picture> "why"`. A finding about a surface, an edge or a join is never "meant", and broken is always cured.
6. **Cured, worst first.** Broken and basic are both faults. **Basic is never left "at 90".** What the reader says makes a thing basic is the work order:
   - **Form:** depth (reveals, overhangs, a thickness at every edge), layers (a frame on a wall, a wall behind a screen), broken and worn edges, real joints (posts that carry, lashings, pegs, sills, treads), and no two neighbours in one pose.
   - **Material:** the shared sheets and painters, by [materials and methods](materials-and-methods.md): the grain runs with the piece, stone has beds and joints, wear and damp sit where hand, foot and water reach.
   Cure it in the kit or the shared code, so that every picture with that fault gets better at once. Look at each cured view yourself beside the best street of Thorn (`docs/images/kits`). Then `python tools/handover.py cured <city> <picture> "what was done" --picture NEW`, and have your reader read the new pictures, only those.
   **A cost limit is no reason to leave a thing basic.** Take the room there is in [cost](cost.md): a small place has far more than it uses.
   **It is enough when** no picture is broken, every plainly wrong thing a reader found is cured, and each mark that remains is either what the brief means, answered with the brief's line (`meant <city> <picture> "brief, 4: the last figure has no face"`), or taste, which is what a second reading says of a thing already cured. How many pictures read as good is no gate. Cost, collision, doors, sheets and files pass as before. Then write what remains, small faults only, under "left at 90".
7. **Handed over.** `python tools/handover.py check <city>` passes (`--rooms` for a branch that builds the insides only). Commit, build, `python tools/export.py push <city>`, and write one comment on the pull request: the commit, the models' count that `export.py` printed (the game's side takes those files by their hashes and builds nothing again), the models and rooms changed since the last hand-over, the counts, and what is left at 90. Our side takes it from there without asking you. If the intake finds a fault, it comes back as a comment, and you put it at the head of your list.
8. **On to the next item at once.** Take the next row of your brief or work log. When every row is at 90, go through this list in order, and take the first that has something in it: comments on your pull request; what stands under "left at 90" that a player would notice; what is new in [cost](cost.md), [the methods](materials-and-methods.md) and [the rooms' measures](rooms-for-furnishing.md) on `main` since you last merged; the shared code your kit needed and others have not got. When all four are empty, write "Finished: nothing owed" on the pull request and end.

## Never

- Show anyone a bare room, a bare yard, a block or a stand-in.
- End a turn with a question, or with "waiting for".
- Send pictures to be judged. The gallery is for people who want to look.
- Hold back finished work because something else is not finished. Rooms go over as they are ready; `check` says which are.
