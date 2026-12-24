# Writing a brief for a place

A brief says why the place is there, what a player finds, its outline, its spots, its people and its limits. Copy the headings of the newest brief here. Under "What to reuse, and what is truly new" every brief has these lines:

* Read [every kit](../kits.md) first: levels a, b and c are shared by every kit; levels d and e are not.
* Rocks and cliffs: look in "Rocks and cliffs" of [every kit](../kits.md) first. Where a kit there looks right for this country, use it. Where none does, you may make one: sculpt it with `kits/core/lite/rock.py`, by Skyrim's methods, and give it its own row (kind `rocks`, with a picture, the pieces, the measured cost and how to take it) in the same push.
* The hand-over carries one clean picture of every district, outwork, outlying building and room, without stand-in trees, each read by a reader subagent of your own that is told nothing (`docs/handover.md`), and what it finds basic or broken is cured: `python tools/handover.py check <place>` passes. You wait for nobody's verdict: hand over and take your next item.
* Every Hist tree and every loose thing a player takes is held, never made.
* **Studies before modelling**, as [studies](../studies.md) says: look in `cities/<place>/concept/` for the owner's own art, which outranks every study. Then make the four key studies with Fal (the whole from afar, the main approach, the one great thing, one inside), each judged in writing by [what the owner likes](../owner-taste.md). At most three tries for each, 8 pictures and 0.50 dollars for the place, counted in the work log. One that is still not good enough is dropped, and that part is designed from scratch.
