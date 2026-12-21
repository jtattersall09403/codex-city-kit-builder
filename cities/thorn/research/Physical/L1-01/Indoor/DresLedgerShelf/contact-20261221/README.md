# Seating bronze in the Dres ledger shelf

21 December 2026 · L1-01 · Physical work in progress, ungraded

[Fresh generated joint study](study.png) · [Actual prior Ulvarys rail](../compact/diagnostic/Ulvarys-ShelfJoints.jpg) · [Measured full and packed source](source.json) · [Probe](seating.py)

The 1.08 m compact shelf has three cedar aprons under flat oak boards at 340, 860 and 1,400 mm. The bronze steps and end pins should seat in worked wood without a free gap. The crown and stone base use wider stepped bands. Preserve the visible metal faces, supporting boards, collision, six sockets and 15/9 station routes. Require more than the workshop's 0.25 mm burial margin on every tested contact. Keep the 1.32 m and 1.60 m versions as independent variation checks.

## Study and intervention

The generator received the exact [prompt](prompt.txt) with Ulvarys-LedgerShelf, Ulvarys-ShelfJoints, merchants and overview in that order. [Input hashes](inputs.sha256) were checked before and after generation. Read-only copies were used beneath directory `1e33466b91ef6fb802f2dda5e245b6d3271b8be982f3c1896978e5ef6ba6e2cc`, named for the digest of that file. The original generated PNG is SHA-256 `4be543c01cb043421cb84b4bcd518d7c6833a153707b99d199155f14f1d150b7`.

The study seats narrow twin steps directly in cedar, with a brighter polished raised line and round pegs, framed jade, worn grain and moisture collecting at stone joints. Keep the actual measured support polygons. Change the hidden bronze tail by 8 mm at all three aprons and their pegs, and by 6 mm at the head and base. Hold the outer plane while forming the slab so the UV charts include the returns. The isolated contact experiment leaves the colour, wear and inherited room under review.

## Measured source geometry

Each row samples 885 positions. Five bands × 11 segments × 5 stations × 3 transverse offsets, plus 12 pins × 5 probes. Rays intersect actual weathered geometry in the shelf's XZ projection. Positive gaps are counted before burial on the previous generator at 87f20c5. The last bronze hit and first receiving surface give the signed overlap. Cumulative test totals include repeated samples in the overlapping turns. They represent sample positions, not a count of distinct defects.

| Width | Cut | Old positive samples | Largest old gap, mm | Smallest new embed, mm |
|---|---|---:|---:|---:|
| 1.08 | Near | 361 | 3.230 | 4.738 |
| 1.08 | Mid | 360 | 3.443 | 4.578 |
| 1.32 | Near | 366 | 3.603 | 4.451 |
| 1.32 | Mid | 264 | 1.781 | 6.205 |
| 1.60 | Near | 397 | 3.708 | 4.240 |
| 1.60 | Mid | 134 | 1.174 | 6.754 |

All 5,310 sampled positions are now seated in the source profile. All 2,655 near rear hits are absent after the actual burial operation. The front and receiver hits remain in the packed meshes. The complete pre-cut solid gives the missing terminal face needed to test the hidden bearing. Measuring the distance from the exposed front after culling would overstate gaps. Maximum front travel is under 0.00001 mm. All non-bronze vertex positions, collision boxes and sockets are identical to the prior uncropped stock in both cuts. This test covers the stepped bronze lines and board peg centres and shoulders. It does not certify all jade settings, upright relief plates or full-area intersections.

## Replay

Run from the checkout with site sources prepared from this revision, pinned workshop dependencies, and the prior generator in a temporary file.

```sh
E=cities/thorn/research/Physical/L1-01/Indoor/DresLedgerShelf/contact-20261221
git show 87f20c53ace8a7a4868c0661e938e94f5044e1f3:kits/thornmarsh/dres_ledger_shelf.py > /tmp/pre-seating.py
PYTHONPATH="work/Thorn/src:$PYTHONPATH" KIT_PROFILE=source OPENBLAS_NUM_THREADS=1 python "$E/seating.py" /tmp/pre-seating.py /tmp/source.json
cmp "$E/source.json" /tmp/source.json
```

The first [room import failure](failed-source.log) used the large source-profile Ulvarys comparison room. One of the 3,658 near fired or smoked floor hits lacked an equivalent mid tile. The guard refused the import.

## Game-profile repeat and host replay

The [game-profile measurements](game.json) repeat the test on the actual lower-cost variant used in these interiors. The original had 1,532 positive readings in 5,310 samples, up to 3.482 mm at the compact near cut. All 5,310 pass after the change. Minimum embed is 4.514 mm. All 2,655 near backs are culled and all mid backs retained. Every tested front and receiving surface remains in the packed geometry. The old diagnostic's fixed Y band excludes the new deeper rear plane and its multi-hit test can mistake the central badge or a crossing strip for that plane. The current test examines the full depth of the metal and distinguishes actual burial.

The earlier [paving replay](../../PavingReplay/README.md) identified the appropriate game-profile controls. The [Ulvarys](rooms/HomeThorn_Ulvarys-base.json) and [Riana](rooms/HomeThorn_Riana-base.json) geometry binaries reproduce all four previous near and mid hashes exactly. The isolated house assembly uses its own exterior ordinal and material metadata. The atlas JSON hashes differ from the earlier full-build controls, so these are fresh host receipts. All 3,661 and 2,264 respective near tile samples retain the same fired or smoked tile material at mid.

- The [installed trial](rooms/index.json) uses 5,910 near, 2,412 mid and 768 collision triangles per compact shelf. The earlier near cut used 6,277. More bronze backs are fully buried and removable. The three working boards retain the original 680 × 327 mm clear polygons. Each installed geometry stream passes 459 top rays and 45 foot samples. Minimum measured opening heights are 367.68, 387.50 and 416.09 mm.
- [Recast](rooms/roomcheck/index.json) and [occupied routes](rooms/occupied.json) pass the Ulvarys 15 stations and Riana 9 stations. These are earlier provisional rooms. Refit the fixture to the future region-specific enclosures, retain the service programme, repeat user and surface tests and inspect every changed junction.
- The [near](frames/Ulvarys-ShelfJoints-0-grey.jpg) and [forced mid](frames/Ulvarys-ShelfJoints-1-grey.jpg) grey views show preserved stepped bronze projections and three-tier corbels. The circular near studs become angular and the backboard pin heads disappear in mid. The left window loses its diagonal leading in grey mid. This is a room-level change outside the shelf. The interior viewer uses a manual or constrained-device motion proxy, with no fixed switch distance or exterior world LOD. Actual gameplay transitions remain unverified.

Run from the checkout with the pinned Recast path in RECAST and workshop dependencies installed. The replay uses a fresh working directory. Keep the generated data outside the repository.

```sh
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
export PYTHONPATH="$PWD/work/Thorn/src:$PYTHONPATH"
python "$E/seating.py" /tmp/pre-seating.py /tmp/game.json
cmp "$E/game.json" /tmp/game.json
python -B "$E/rebuild.py" /tmp/shelf-rooms
python cities/thorn/research/Physical/dres-section/fit-20261221/maps.py work/Thorn /tmp/shelf-maps
(cd /tmp/shelf-maps && SIZE=512 python src/fibre.py)
python "$E/render.py" /tmp/shelf-rooms/revised /tmp/shelf-maps/materials /tmp/shelf-frames --grey
python "$E/render.py" /tmp/shelf-rooms/revised /tmp/shelf-maps/materials /tmp/shelf-frames
```

These 512 px colour and normal maps are an isolated visual diagnostic. No native texture, live lighting, NIF, placement adapter, current district fit or runtime credit here. Matching finish comparisons are in progress.

## Grey feature inspection

[Full grey camera metadata](frames/grey.json) · [Assignments](grey/matches.json) · [Verified crop manifest](grey/manifest.json) · [Review hashes](grey/files.sha256) · [B1 native pair](grey/B1.png)

All twelve grey pairs opened with exact native reference and camera crops. Separate camera D3 preserves the foot and lowest end pin at the right edge.

| Cell | Observation |
|---|---|
| A1 | Diagonal glazing and squared crossbar match. Relief on the reveal's vertical strip is almost lost in grey. |
| B1 | Two round pegs and three corbel tiers read independently. Study has broader worn corbel tips. |
| C1 | Two stepped lines terminate short of the right peg heads. Rear boards carry small pin heads. The actual apron edge is much straighter. |
| D1 | The vertical metal return projects cleanly past the course seam. The corner remains sharply squared. |
| A2 | Sill sits on stepped masonry. Its tiny centre is almost invisible in the grey pass, and the lower block transition is abrupt. |
| B2 | Middle pins and step line are visible, with less pronounced rolled edges. The plaque projects from the rail. |
| C2 | Continuous working deck reaches the rear boards. Their spacing is regular. The two right pins are visible over the support. |
| D2 | Two-stage stone and metal frame separates the small square inset from its pier. Study has softer arrises. |
| A3 | Crossing grout joints and a raised perimeter course read. Tile edges are much more evenly spaced and sharp. |
| B3 | Lower left pins and stepped pier survive against the base. The plinth lacks the softened and chipped edge of the study. |
| C3 | Bottom broad shelf and the central rectangular frame interrupting the stepped line read clearly. Board divisions are subdued. |
| D3 | The whole-room view shows the right foot sitting by the skirting. View angle compresses the wall behind the post and one low peg pair. |

The [Riana held-back view](frames/Riana-LedgerShelf-0-grey.jpg) retains the fixture's three working tiers. The surrounding room has a second near-identical pair of straight rectangular glazed windows and a clay grid. This is weak evidence of cultural distinction even though the physical shelf passes the limited contact tests.
