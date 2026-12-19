# Restart note for a lane taken over from a stopped agent

The agent that had this lane stopped mid-work, and the container may have restarted: every background job
(Blender, rebuilds, sweeps) was killed and may have left partial outputs. You are taking the lane over.
`<lane>` is the lane name, `<checkout>` its worktree, `<City>` the work folder name and `PY` the project's Python.

1. Read the lane brief named in your task in full (method, gate, owner rules), then the guide-delivery section
   "Run parallel lanes".
2. Mount your build view (idempotent; do it first and again if `work/<City>` ever looks empty after a restart):
   `bash tools/lanes/mount_lane.sh <checkout> <lane>`
3. Recover the predecessor's state before doing anything:
   - `PY tools/lanes/last_notes.py <transcript> 60` prints its last notes and the instructions it received.
     Read more (for example 200) if needed.
   - `git -C <checkout> status --short`, `git diff`, `git log --oneline -8`; the uncommitted changes are
     its unfinished work. Understand them, then finish or discard them deliberately, never blindly.
   - The lane's show folder (`status.txt`, `captions.txt`) and its rows in the site's `work.json`.
4. Do not redo finished, recorded work. Verify that the last rebuild in `work/<City>` is complete and matches the
   current source before trusting it (timestamps, logs in work/scratch or Review); rerun only what was interrupted.
5. Commit small and often on the lane branch (the session can stop again). Do not push or merge. Do not regenerate
   a SKILL.md.
6. Be lean: one rebuild where possible, few renders, and every heavy step through `tools/lanes/heavy`.
7. Where your predecessor was waiting on a decision the integrator has not made, take the option that fixes a
   defect without restyling, and report it.
8. Finish by recording your rows honestly with `tools/lanes/lane_record.py` (90 needs measurement, comparison,
   remaining and at least two evidence files), update the status note, and report: scores, what changed, what moved
   for other lanes, shared-file edits, tests, images to show, what is still open.
