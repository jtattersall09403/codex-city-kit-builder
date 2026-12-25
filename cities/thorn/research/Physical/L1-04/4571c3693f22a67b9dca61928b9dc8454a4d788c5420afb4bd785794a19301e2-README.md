# Fort Thornmoth — measured local wall LOD trial · 21 Dec 2026

**Physical trial, grade unchanged.** The isolated actual fort masonry stock is the subject. The wide approved hill-fort art informs architecture; terrain, city/fort placement, gameplay, banners and service buildings are outside this trial. The fort remains on its separately authored western rise. The photos show the empty yard display used only to compare the actual perimeter, 36 structural rows, plus the separate gate bar and seven other fitting rows in budget calculations (44 rows total).

## Actual built comparison

| Existing default k-DOP massing (all apertures occluded) | Revised explicit profile candidate from exported NIF readback |
| --- | --- |
| ![Default](default-primary-near.jpg) | ![LOD4](lod4-primary-near.jpg) |

The candidate preserves open gates and separate merlons. It uses measured horizontal source profiles and separate plan projections for crown segments, constrained triangulation of openings, conservative measured depths, and opt-in material-island priority. The first silhouette trial retained the holes but swept crown merlons all the way across each tower or wall; the second fixed the crown and exposed a new finish defect. The existing full-depth ashlar occluded the lower wet splash band. The final trial subtracts the measured visible splash island from the occluding ashlar profile, restoring the strong wet base through joined wall runs.

- [Rejected first projection](trial1-primary-near.jpg) · [segmented crown with missing wet base, rejected second trial](pre-splash-primary-near.jpg) · [final actual grey LOD4](lod4-primary-grey.jpg)
- [Actual original mid](mid-primary-near.jpg) · [actual original mid grey](mid-primary-grey.jpg) · [actual lower-cost LOD8](lod8-primary-near.jpg) · [grey LOD8](lod8-primary-grey.jpg)
- [Held-back view mid](mid-alternate.jpg) · [LOD4](lod4-alternate.jpg) · [LOD8](lod8-alternate.jpg) · [default](default-alternate.jpg)
- [Identical-lens distant mid](mid-far.jpg) · [LOD4](lod4-far.jpg) · [LOD8](lod8-far.jpg) · [default](default-far.jpg)

The corrected candidate is recognisable in low reverse view and at the farther fixed lens. Near and mid geometry, collision, clearance and functional sockets remain the exact original stock from the prior [physical stock review](../README.md) and readback. The test does not replace physically navigable geometry with a render proxy.

## Fresh generator study and reviewed matching crops

![Generated development study](study-original.png)

Inputs: the actual game-profile assembled [mid](study-input-mid.jpg) and [near](study-input-near.jpg) stock display at identical physical camera, [the owner-approved separated hill-fort](../../../../concepts/rain-inlet.png), and [daylight material guide](../../../../concepts/day-market.png). [Frozen hashes and complete prompt](study.txt). The generated art retains the same gate/corner positions and wet material bands; it adds small architectural trim details and brightens stone compared with actual game-profile materials. It is visual guidance only.

The correspondence tool produced and verified both 12-cell archives. Each native crop pair was explicitly opened and inspected at full source resolution (24 checks), with clipped background tiles reassigned to actual empty background and notes corrected. Five study tiles A1/C1/D1/A3/D3 contain only sky; they establish background agreement alone. The seven architecture-containing cells compare the actual crown, faces, arches and foot details. Flat grey reveals simplified depth transitions at material boundaries; the textured pair shows restored wet band and coarser stone. Full trimmed gate arch, tower openings, timber canopy relief and corner repairs belong to near/mid stock; many do not survive the world cuts.

| Rows | Textured actual correspondence | Grey actual correspondence |
| --- | --- | --- |
| 1 | [A1–D1](near-row-1.jpg) | [A1–D1](grey-row-1.jpg) |
| 2 | [A2–D2](near-row-2.jpg) | [A2–D2](grey-row-2.jpg) |
| 3 | [A3–D3](near-row-3.jpg) | [A3–D3](grey-row-3.jpg) |

[Texture matches](matches-near.json) · [texture manifest](near-pair-manifest.json) · [grey matches](matches-grey.json) · [grey manifest](grey-pair-manifest.json). Native and enlarged archives verified before retaining their manifest, checksum list and compact rows. Source study and full actual cameras are retained for recreation.

## Independent actual NIF readback and geometric results

44 rows (36 fort masonry, 8 fitting rows); actual full game-profile model counts 233,959 near triangles / 24,984 mid triangles. Twelve exported Skyrim world NIFs represent the six masonry stock keys at LOD4 and LOD8. Actual independent Argonia NIF decoder projected real triangle corners and checked 70 units/m, bounded UVs, bounds and shape counts. Recorded actual output hashes and camera parameters in [receipt.json](receipt.json). Mid triangles compared against decoded world NIFs; no runtime measurements implied.

| Stock | LOD4 tris | LOD8 tris | Actual front silhouette IoU (4 / 8) | Aperture filled rays across both cuts |
|---|---:|---:|---:|---:|
| MothBay | 58 | 58 | 99.7 / 99.7% | — |
| MothReturn | 58 | 58 | 99.6 / 99.6% | — |
| MothTower | 326 | 302 | 99.5 / 99.4% | — |
| MothWatch | 706 | 404 | 99.5 / 99.2% | 0 / 2494 |
| MothEast | 334 | 248 | 99.4 / 99.2% | 0 / 2494 |
| MothWater | 270 | 202 | 99.2 / 99.1% | 0 / 2494 |

Each gate uses 43 × 29 measured straight-through aperture points at each world cut. The pure default k-DOP filled the entire opening in the previous measurement. The explicit policy fits the conservative one-block budget: 4,296 / 9,327 triangles LOD4 and 3,744 / 14,263 LOD8, same in the modular and packing plan. This proves model/readback and block plan costs for a detached fort control; a placed packed world export, DynDOLOD atlas, actual LOD transition, and engine frame time are still owed.

The bar remains an independent reference in the consolidation plan, and the explicit policy excludes its moving geometry from static world LOD. Actual native raised/closed reference, record binding, navmesh and runtime behavior remain required. Existing default packing has no explicit knowledge of this native integration, hence this trial policy is deliberately inactive in city pack.json.

Default compatibility was tested on every detached fort stock key with all old options and again after candidate configuration/reset. Six genuine Gideon stock generators (Curtain, Throat, Bastion, Belvedere, CurtainTrimL, Causeway; actual generated game-profile cuts using the compatible material index) produced identical default old/new arrays at 66 distinct stock/option pairs. [Gideon comparison hashes](gideon-default.json). Three profile tests and 27 packing tests fully passed with actual compiled writer. This proves the default code path on these stock and tests, without a full Gideon city rebuild.

## Acceptance gaps and next experiment

No 90% score, no policy activation. The side-on projection (axis 0) only reaches 80.9% on curtain pieces, 89.5–89.9% on gate pieces and 93.8–93.9% on tower. Worst curtain overfill is 3.09 m²; MothWatch side overfill is 5.46 m². The front and plan projections, held-back views, and all apertures pass the targeted silhouette correction, but the profile body extrudes full maximum depth. The next experiment must split depths at source band heights with measured side contours while retaining a common shared interface. Acceptance: at least 95% source side IoU, retain >99% front silhouette, all 1247 aperture rays clear per gate per cut, no newly unsupported crown parts, resolve visible grey material seams without changing near/mid or collision, retain one-block cost limits and exact Gideon default arrays. Inspect identical primary/held-back/distant cameras again. The final installed export must verify actual packed group readback and unique independent native references with the city and terrain.

## Reproduce

Prepare Thorn and its game-profile material cache through the workshop; compile the normal NIF writer and have the Argonia checkout available for independent readback. Run from the workshop root using actual prepared Thorn source, target operators, and Argonia decoder on PYTHONPATH. Use a new empty directory.

    E="cities/thorn/research/Physical/fort-stock/world-lod"
    C="cities/thorn/workshop/construction"
    PYTHONPATH="targets/skyrim-se:work/Thorn/src:/path/to/skyrim-argonia" python "$C/fort_world_trial.py" --out /tmp/fort-world-proof --policy "$E/policy.json" --writer work/scratch/nifwrite --prior "$E/prior-objectlod.py" --trial1 "$E/trial1.py"
    PYTHONPATH="targets/skyrim-se:work/Gideon/src" python "$C/fort_world_default_check.py" --out /tmp/gideon-default-proof --prior "$E/prior-objectlod.py"

Create full correspondence archives from within this evidence folder:

    python /path/to/workshop/review/correspondence.py study-original.png matches-near.json /tmp/fort-world-texture
    python /path/to/workshop/review/correspondence.py --verify /tmp/fort-world-texture
    python /path/to/workshop/review/correspondence.py study-original.png matches-grey.json /tmp/fort-world-grey
    python /path/to/workshop/review/correspondence.py --verify /tmp/fort-world-grey

The comparison source copies, matches, manifest hashes, full renders and rejected trial remain in this evidence folder. NIF files and intermediate atlases remain reproducible local build products and are omitted.
