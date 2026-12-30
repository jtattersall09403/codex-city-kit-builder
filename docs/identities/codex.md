# A kit lane in Codex

You take over a lane that another builder began. The brief is [README.md](README.md), whole. This page says only what differs for you.

1. **Set up**: `bash tools/codex_setup.sh` (it needs the internet), then in every new shell the line that it prints last. If `../skyrim-argonia` cannot be cloned, go on without it and say so.
2. **Where you stand**: work from the branch `kits/id-<lane>`. Read `docs/identities/<lane>/handover.md` if it is there, `requirements.md`, and `git log origin/main..`. What stands is yours to keep, change or replace. Look at it drawn before you decide. Delete `docs/identities/<lane>/STOP.md` in your first commit: it was for the builder before you.
3. **Where you push**: to `kits/id-<lane>` when you can. Where your session makes a branch of its own, open a pull request to `main` whose title begins `[<lane>]`, and say so on the lane's first pull request if you can. Push after every finished scene and at least once an hour of work. Do not merge into `main`: the lead does. `tools/main_check.py` must pass on what you hand over.
4. **Money**: `tools/spent.py` and the section "Money" do not count for you. The order of work does: two scenes finished are worth more than six begun.
5. **Studies**: the critical part of the loop, "The loop of a scene" in the brief, and it binds you whole. Make them yourself with your own picture maker, by [studies.md](../studies.md): the key views that cover each people's areas, then up to one for each room and each outdoor scene. Look at the two in `docs/identities/<lane>/studies/` first. Judge each by `docs/owner-taste.md`. Never copy a picture of the game.
6. **Your readers**: where the brief says a reader subagent, use a fresh agent of yours that has not seen your reasoning, or, if you cannot start one, read the pictures again yourself from the message that `python tools/handover.py reader show-<lane>` prints.
7. **The lead's orders** come as comments that begin `[lead]` on the lane's pull request, and as `docs/identities/<lane>/orders.md` on its branch. Read both before each scene and before you end. If you cannot read comments, the file is enough. Never wait for an answer.
8. **Never** put a game file, or a picture or shape of one, or any personal detail of the owner, into this repository. It is public.
9. **The end**: everything of the brief's step 7 but the merge, then the comment `Finished: nothing owed` on the pull request with the commit. If you cannot comment, make it the last line of `docs/identities/<lane>/handover.md` and push.
