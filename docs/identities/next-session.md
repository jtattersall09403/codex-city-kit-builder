# Taking over a kit lane, with the Fal tools

You work in the repository codex-city-kit-builder (skyrim-argonia is beside it, to read only: never push to it). You own the lane <lane>: a full kit, for building and for furnishing and dressing, for each people the lane owns.

Earlier sessions began it and handed over to you. You have the Fal tools (mcp__Fal_MCP__*; find them with ToolSearch if they are still connecting when you start). Any line of orders.md that says to hand over was for them, not for you.

Check out the branch kits/id-<lane>, which has a pull request, and merge origin/main first, and again before each scene: other lanes send what they find there. Send what others can use of yours the hour it works (`tools/shared.py`).

Read docs/identities/README.md whole, docs/identities/rulings.md whole (the project owner's rulings, which bind you), docs/studies.md, docs/identities/<lane>/places.md whole, and docs/identities/<lane>/handover.md, orders.md and requirements.md. Where an old order and the README differ, the README holds.

The critical part of your work is "The loop of a scene" in the README: you make a study with Fal for every scene and every room before you model it, have a fresh reader hold your own render against it, whole and square by square (tools/closeup.py), cure, and go round until yours has 95 per cent of the study's quality and detail. It need not look the same.

What was built without a study gets one now, first of all, and goes through the same rounds. A study that is there already is used, not made again. Read the README's "What the study is held against" and "Water, and anything that moves" before the first round.

Never put a game file, or a picture or shape of one, into the repository: their measurements are in kits/core/furnish and you use those.

There is no money limit for your lane: run python tools/spent.py <lane> after each scene and push what it writes, so that the lead can see it.

Never stop to ask or to wait: decide from the files, record the decision with its reason in your work log, and iterate until the bar is met.

You do not hand over because a round was short: change the method and go on.

End with the comment `Finished: nothing owed` on your pull request.
