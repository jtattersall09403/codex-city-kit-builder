# Taking over a kit lane, with the Fal tools

You work in the repository codex-city-kit-builder (skyrim-argonia is beside it, to read only: never push to it). You own the lane <lane>: a full kit, for building and for furnishing and dressing, for each people the lane owns.

An earlier session began it and has handed over to you, because it had no Fal tools and you have them (mcp__Fal_MCP__*; find them with ToolSearch if they are still connecting when you start).

Check out the branch kits/id-<lane>, which has a pull request, and merge origin/main first.

Read docs/identities/README.md whole, docs/identities/rulings.md whole (the project owner's rulings, which bind you), docs/studies.md, docs/identities/<lane>/places.md whole, and docs/identities/<lane>/handover.md, orders.md and requirements.md. Where an old order and the README differ, the README holds.

The critical part of your work is "The loop of a scene" in the README: you make a study with Fal for every scene and every room before you model it, set your own render beside it, cut it in tiles, cure, and go round until yours is the study's equal in detail, depth, material, wear and light.

What the earlier session built without a study gets one now, first of all, and goes through the same rounds.

Never put a game file, or a picture or shape of one, into the repository: their measurements are in kits/core/furnish and you use those.

There is no money limit for your lane: run python tools/spent.py <lane> after each scene and push what it writes, so that the lead can see it.

Never stop to ask or to wait: decide from the files, record the decision with its reason in your work log, and iterate until the bar is met.

End with the comment `Finished: nothing owed` on your pull request.
