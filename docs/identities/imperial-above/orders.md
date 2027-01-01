
## 1 January 2027, 16:50Z: one scene at a time, and a steadier measure

Scores of pictures that changed little have swung by about five points between readings. So whole rounds over every scene no longer tell you whether you are nearer, and a pass can be lost to a reader's mood.

1. **Work one scene or room at a time to its end**, the nearest to 95 first. Cut, draw and read that one alone. Leave the others unread until their turn.
2. **Within three points of the bar, either side, take two more fresh readings of the same pictures** and keep the one whose whole score is the middle of the three. Never the best of them. Cure what two of the three readers say; what only one says is cured if you see it yourself when you open that square.
3. **A scene that has passed is read again only if something in it changed.** Where a shared change reaches it, look at it yourself with `tools/ownlook.py`, and read it again only if you see a difference.
4. A scene that has had three cures in a row without rising is built another way, not touched up: write in your lessons what the study has that your way of making it cannot give, then make that.

## 1 January 2027, 17:25Z: what has passed is not done again

The owner, today, of the order to go over every view: "they don't need to redo ones that have already passed".

- A scene or room that has already reached 95 against its study is done. Do not go over its pictures again, and do not score its other views. Write `"passed": "<the date it passed>"` in its row of `studies.json`; once you have merged main, `tools/studied.py check` then asks nothing more of it.
- If you are in the middle of such a pass, stop it and go to what has not passed yet.
- Look again only at what you change. What has not passed is still gone over square by square, as `docs/studies.md` says.
- Your list in `docs/identities/layout/` still stands: stairs, headroom and loose fittings are cured wherever they are. Look only at the spot you cured.

## 1 January 2027, 17:40Z: push your first export

You have no export, so the owner's page cannot show your kit. Push one as soon as the tree builds and its checks on cost and files pass, short of 95 or not, then again whenever a scene passes, or at least every four hours. Nothing is read again for this.

## 1 January 2027, 18:45Z: PAUSE. Wrap up now and stop. This comes before every other order here

The owner, today: "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)".

1. Start no new round, build or reading. Finish the one cure or reading in your hands if it takes under ten minutes; else take it out.
2. Bring every sub-branch and worktree of yours into `kits/id-<lane>`. Leave a tree that builds, with its checks run. Nothing is left only on your machine.
3. Keep every reading you have (`closeup.py keep`), so that `studies.json` and `close/` say the latest score of each scene and room. What was changed after its last reading is listed in the handover as unread.
4. Send to main what others can use and is tested (`tools/shared.py send`). Push an export of the tree as it stands if your last one is older than your last build.
5. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: each scene and room with its latest score; what is left, worst first, with the cure you would try and what has failed; the commands. Bring your register rows, `USE.md` and `spent.json` up to date.
6. Push all of it, comment `Paused at <time>` with the commit and the export on your pull request, stop your helpers, and end. Be done within 40 minutes. Take no older order up again, and start again only on a newer order from the lead.
