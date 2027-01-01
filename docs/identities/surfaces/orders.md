
## 1 January 2027, 11:30Z: look closely at your own pictures, every round

Merge main now. The owner: "Should also do grid zooming on their own stills to closely examine the look of everything they create, get that into the standard workflow going forward". Each round now begins with `tools/ownlook.py`: every view, by a fresh reader who is told nothing, square by square, and all that is wrong is cured before the reading against the study (`docs/studies.md`, "Look closely at your own"). `tools/studied.py check` asks for it. The studies that exist are the bar, at 95 per cent; buy none.

**How many pictures, and when it ends** (the owner, the same day: "make sure it's done across enough renders per kit to be sure everything meets the 95 bar. But also don't go completely crazy and make it such a huge job that it'll never finish"; "Don't set arbitrary number caps"). Merge main again: `tools/ownlook.py` has changed. Choose enough pictures that everything you built is seen large once, and no more; each is also scored beside the study, at 95. After a cure only the squares that changed are looked at. Lesser things are written down and wait.

## 1 January 2027, 11:50Z: to main now

Your blind readers put the new thatch, timber, roots, cloth, sacks and hearths first against everything we have. Nine kit sessions wait for them. Send them to main now, with `take.md` saying in one short list how a kit takes each, and go on raising them towards the studies afterwards: a later gain reaches the kits by the next merge. Your order from here: `take.md` and main; then turned and carved joinery (the finials the owner remembers) and the check; then 95.

## 1 January 2027, 17:25Z: your three points answered, and where this lane ends

1. **Yes to the close wicker wall.** It is on main and right.
2. Root-canopy has your figures in its orders.
3. **Near the bar, take the middle of three fresh readings** of one picture, as the other kits do. Your rule for a change stands: it goes to main only when both readers prefer it.

**Where it ends.** Mud is yours. Finish the batch in hand (thatch ceiling in round bundles, mud in clods, hides knotted to their posts, the softer pelt edge), then the worst surfaces left. You are finished when no square is short of 95 because of a surface, or when two batches running bring nothing that both readers prefer: then write in `take.md` what each surface reaches and what would raise it, and stop. Form, goods, light and plants in the trial rooms belong to their own kits and do not hold you back. What has passed is not read again.

No kit is made for one place alone: each surface takes its size, colour, wear and seed as arguments, so any people can use it.

## 1 January 2027, 18:45Z: PAUSE. Wrap up now and stop. This comes before every other order here

The owner, today: "cleanly pause all the kits work for now (wrap up all current work on it and get it pushed cleanly then stop it)".

1. Start no new round, build or reading. Finish the one cure or reading in your hands if it takes under ten minutes; else take it out.
2. Bring every sub-branch and worktree of yours into `kits/id-<lane>`. Leave a tree that builds, with its checks run. Nothing is left only on your machine.
3. Keep every reading you have (`closeup.py keep`), so that `studies.json` and `close/` say the latest score of each scene and room. What was changed after its last reading is listed in the handover as unread.
4. Send to main what others can use and is tested (`tools/shared.py send`). Push an export of the tree as it stands if your last one is older than your last build.
5. Write `docs/identities/<lane>/handover.md` whole, for somebody who starts cold: each scene and room with its latest score; what is left, worst first, with the cure you would try and what has failed; the commands. Bring your register rows, `USE.md` and `spent.json` up to date.
6. Push all of it, comment `Paused at <time>` with the commit and the export on your pull request, stop your helpers, and end. Be done within 40 minutes. Take no older order up again, and start again only on a newer order from the lead.
