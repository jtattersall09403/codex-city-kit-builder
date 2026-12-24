# Handing over a piece of work

A piece of work is a place's outside, a batch of rooms, or a kit's cost pass. **The session that made it reads it, cures it and hands it over by itself.** It sends nothing to the lead for a verdict and waits for nobody: not for a reading, a count, a yes or a reply. What a brief leaves open, the session decides from the files and writes in its work log with the reason.

## Prerequisites

Linux x86-64 with Python 3.12 in `.venv` (`python3.12 -m venv .venv && . .venv/bin/activate && python -m pip install -r requirements.txt`), Blender 4.3, ImageMagick 6, Git and g++ with C++17. Put the skyrim-argonia checkout or a link to it at `work/project`: it supplies the NIF reader and the furniture library's rules. The NIF writer is built from the repository (`docs/site-kit.md`).

## The steps

1. **Counted.** `python kits/core/lite/cost.py <city>` is inside its limits, and the checks of [the light kit](light-kit.md) find no fault.
2. **Drawn.** One clean picture from eye height, without stand-in trees, of every district, outwork, outlying building and room. Record each: `python tools/handover.py add <city> --picture PATH --eye X,Y,Z --look X,Y,Z --what "..."`, or `--room <slot>`. `check` says which big piece or room stands in no picture yet.
3. **Read cold, by a reader of your own.** `python tools/handover.py reader <city>` prints the whole message for it: the pictures nobody has read, with one line saying what kind of place each is, the yardsticks for that kind, and the form of its rows. Start one subagent with that message and nothing else: not the place's name, the brief, or what was hard. If the pictures are more than thirty, start one reader for each thirty, together. A session that cannot start a subagent reads them itself in the same way: cut each picture in tiles, write what each tile shows before judging it.
4. **Its rows kept.** Save what it returns as a file and run `python tools/handover.py rows <city> FILE`. Its words stay as it wrote them. Where you know it to be wrong (a stand-in, a thing meant so), say so in the cure: `cured <city> <picture> "meant: ..."`.
5. **Cured once.** What is plainly broken, looks basic, stops a player or does not read as what it is, by [when a piece of work is finished](when-to-stop.md). Cure it in the kit or the shared code, look that the cure took, and write it: `python tools/handover.py cured <city> <picture> "what was done" --picture NEW`. No second sitting.
6. **Handed over.** `python tools/handover.py check <city>` passes. Commit, push, and write one comment on the pull request: the commit, the models and rooms changed since the last hand-over, the counts, and what is left at 90. Our side takes it from there without asking you. If the intake finds a fault, it comes back as a comment, and you put it at the head of your list.
7. **On to the next item at once.** Take the next row of your brief or work log. When every row is at 90, go through this list in order, and take the first that has something in it: comments on your pull request; what stands under "left at 90" that a player would notice; what is new in [cost](cost.md), [the methods](materials-and-methods.md) and [the rooms' measures](rooms-for-furnishing.md) on `main` since you last merged; the shared code your kit needed and others have not got. When all four are empty, write "Finished: nothing owed" on the pull request and end.

## Never

- End a turn with a question, or with "waiting for".
- Send pictures to be judged. The gallery is for people who want to look.
- Hold back finished work because something else is not finished. Rooms go over as they are ready; `check` says which are.
