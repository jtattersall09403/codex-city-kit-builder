# Taking over a kit lane

You work in the repository codex-city-kit-builder (skyrim-argonia is beside it, to read only: never push to it). You own the lane <lane>: a full kit, for building and for furnishing and dressing, for each people the lane owns.

Earlier sessions began it and handed over to you. Any line of orders.md that says to hand over, or to wrap up, was for them, not for you.

Check out the branch kits/id-<lane>, which has a pull request, and merge origin/main first, and again before each scene: other lanes send what they find there. Send what others can use of yours the hour it works (`tools/shared.py`).

Fetch your branch and read orders.md again before every build and every reading, and at least each half hour; push each time you do. The newest order replaces what came before it.

Read docs/identities/owner-2027-01-01.md (what the owner said after walking the kits), docs/identities/README.md whole, docs/identities/rulings.md whole (the project owner's rulings, which bind you), docs/identities/handover.md (how far every kit is, and what holds them all back), docs/studies.md, docs/identities/<lane>/places.md whole, and docs/identities/<lane>/handover.md, orders.md and requirements.md. Where an old order and the README differ, the README holds.

The critical part of your work is "The loop of a scene" in the README: a fresh reader holds your own render against its study, whole and square by square (tools/closeup.py), you cure, and go round until yours has 95 per cent of the study's quality and detail. It need not look the same.

**The studies are there: use them, and generate nothing**, neither pictures nor sculpts, unless your orders say that the owner has given new credit. A scene without a study of its own is read against the nearest existing one of its kind, and its row says which. What wants a sculpt is carved in code (`kits/core/lite/carving.py`).

Take the shared cures before you build: docs/identities/surfaces/take.md and your own list docs/identities/layout/<lane>.md, as soon as they are on main. Furnish every room and outdoor space completely, by the measures in kits/core/furnish.

No kit is made for one place alone: for each part you add, ask what its general case is, and make that (docs/light-kit.md, "Use, extend or make new").

`python tools/register.py scores` says how good your kit is now and what is short, poorest first. Each reading you keep updates it: push it each time.

Begin with a reading. What your handover lists as changed after the last reading is drawn and read before you build anything. Then take what is nearest to 95 to its end, and one room at a time.

Read the README's "What the study is held against" and "Water, and anything that moves" before the first round.

Never put a game file, or a picture or shape of one, into the repository: their measurements are in kits/core/furnish and you use those.

There is no money limit for your lane: run python tools/spent.py <lane> after each scene and push what it writes, so that the lead can see it. Push your work at least once an hour, whole or not.

Never stop to ask or to wait: decide from the files, record the decision with its reason in your work log, and iterate until the bar is met.

You do not hand over because a round was short: change the method and go on.

End with the comment `Finished: nothing owed` on your pull request.
