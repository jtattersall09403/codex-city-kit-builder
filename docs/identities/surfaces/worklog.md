# Work log of the surfaces lane

Newest last. Each decision with its reason.

- **1 January 2027.** Branch from main at 4e2f34a. The whole fetch of the repository is over 4 GB, so branches are fetched by name, one commit deep.
- **Where the fault lies, first reading.** In the code of five kits the made things are nearly all `craft.member` (a straight bar with four flat faces), `works.pole` and `craft.turned` (straight, 10 sides or fewer), `craft.rope`: 200, 143 and 145 calls in stilt-reed alone. Gideon's finials, turned balusters, swelled posts and worn beams are in `kits/core/worked.py`, `polish.py`, `crown_stock.py` and `kits/blackwood`, written for the heavy Fabric, and no row of `solved.json` leads to them. So for joinery it is cause 1 (never brought into the library), with cause 3 (plain bars beside it).
- **Decision.** Cures come as new calls in `kits/core/lite`, and the old calls stay as they are, because the taken-in places are built with them.
- **Thatch.** Cause 1 and 2. The best straw (`strand.shag`, from stilt-reed) was laid by a shape with ruled steps and one thickness. `lite/reed.py` lays round bundles whose lips wander. A reader told nothing scored the library before 48, Fort Thornmoth 32, the new one 72 and 68 (old and mossed). Bar met. He named a scallop that came again in each course: cured after (each course has its own rhythm, and here and there a bundle has slipped or gone).
- **Timber.** First reading: stilt-reed's bunk 70, ours hewn 66 and 50, planed 58, the fort 32. Named: razor edges, ends without grain, the same axe mark stamped again and again. Cured: edges worn two to three times deeper, paler ends with their rings, a stop cut only here and there. Read again with the next batch.
- **How kits take it.** Each kit declares its timber and its straw once, so the cure is an argument of that stock (`hewn=`, `coat=`), off by default. All their hundreds of bars and boards change with it, and no place that is in the game does.
