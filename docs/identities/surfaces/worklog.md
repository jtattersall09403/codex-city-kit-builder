# Work log of the surfaces lane

Newest last. Each decision with its reason.

- **1 January 2027.** Branch from main at 4e2f34a. The whole fetch of the repository is over 4 GB, so branches are fetched by name, one commit deep.
- **Where the fault lies, first reading.** In the code of five kits the made things are nearly all `craft.member` (a straight bar with four flat faces), `works.pole` and `craft.turned` (straight, 10 sides or fewer), `craft.rope`: 200, 143 and 145 calls in stilt-reed alone. Gideon's finials, turned balusters, swelled posts and worn beams are in `kits/core/worked.py`, `polish.py`, `crown_stock.py` and `kits/blackwood`, written for the heavy Fabric, and no row of `solved.json` leads to them. So for joinery it is cause 1 (never brought into the library), with cause 3 (plain bars beside it).
- **Decision.** Cures come as new calls in `kits/core/lite`, and the old calls stay as they are, because the taken-in places are built with them.
