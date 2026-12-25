# Combined merchant distance cut · 21 December 2026

**L1-01/L1-02/L1-04 physical correction trial. No grade awarded.**
The actual physical court [prior proof](../combined/README.md) lost the narrow
round roof rolls and the stair nosing at the forced middle cut. Two new
subject-specific generator studies, their native twelve-cell grey and
textured reviews, held-back views and measured repairs are archived at
[clay roof](../roof-mid/review.md) and [stair](../stair-mid/README.md).
This is the joint regression check using the same underlying assembly and
cameras. The roof correction is opt-in. The cistern remains the carved
variant; the buried overflow is reviewed independently.

| Actual near | Forced mid at identical lens |
| --- | --- |
| ![street](street.jpg) | ![street](street-mid.jpg) |
| ![roof and coping](upper.jpg) | ![roof and coping](upper-mid.jpg) |
| ![water court](water.jpg) | ![water court](water-mid.jpg) |

The three full grey views were opened alongside all six textured views.
At street height the roof rib rhythm and stair risers survive the switch.
The upper camera shows the stepped coping bearing, and rounded rolls retain
dark side shadows; fine transverse pan seams remain simplified. The water
camera shows the near/mid bore and lower belt, rear silhouette and clear
court. The fine gable timber struts and arch voussoir seams remain less
distinct in mid. The distant sky behind the stair is still empty because
this is an isolated physical trial. Actual installed skyline, running water,
authored grade, actual runtime switch, and lighting/rendering in Skyrim are
outstanding. [Street grey](street-grey.jpg), [upper grey](upper-grey.jpg),
[water grey](water-grey.jpg).

## Independent measured checks

The near atlas at 567,368 instanced triangles is byte-identical to the prior
combined proof. Mid increases from 78,224 to 96,688 (+16,928 roof, +1,536 stair),
17.04% of near. Collision and functional sockets are unchanged. The decoded
geometry again clears all 17 unoccupied, 13 occupied destinations, four user
boxes, 3,744 finite sight rays in each stream, 48 opening checks and the
west bearing and clearance checks. Actual projection 573.991834 m²,
conservative reservation 694.795384 m²; no protected-ground intersection.
The prior exact reservation differences remain. Export pack readback keeps
all 173 sockets, 12 fitted lamps, 13,860 collision triangles; shapes near
655→366, mid 617→372. No packed box or vertex shapes exceed four lights,
9/8 sphere warnings remain. The opt-in grid-six cut retains all measurements.
15 candidate world-LOD models, 30 files read back; actual switch and full
city world-LOD assembly are open.

[Actual geometry, camera and contact receipt](combined.json) ·
[Packed readback](packed.json) · [reservation](reservation.json).

From the checkout root after preparation and material generation, with the
authored market and construction folder first on PYTHONPATH (see workshop
guide), replay using:

    python cities/thorn/workshop/market/combined_lod_review.py --link kits/thornmarsh/factor_link.py --out /tmp/combined-mid-fresh

The initial receipt names the isolated stock source path used by the trial.
A [fresh replay](replay.json) against the merged sources (including the
optional overflow) reproduced all three atlas hashes, all nine stills, the
packed receipt and reservation byte-for-byte, and all geometric checks. The
carved default remains unchanged. No complete
quality review is inferred from a passing script or from a study.
