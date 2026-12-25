# Detached Skyrim SE mesh readback · Canal25

21 December 2026. Each trial exports the shell and independent leaf twice using the workshop SSE writer, with the same game-profile predecessor. All runs are local to a temporary directory. This measures exported file sizes and geometry. The legacy diagnostic mesh and texture namespace remains isolated. Compressed texture installation, object activation and switching, live lighting, animated clearance, game performance and integration remain untested.

## First seated room

[Indexed readback and navigation](seat.json) · [Re-export, material density and contact](seat-contacts.json)

| Mesh including leaf | Control near | Seated near | Control mid | Seated mid |
| --- | ---: | ---: | ---: | ---: |
| Triangles | 53,254 | 39,713 | 11,242 | 13,324 |
| Indexed vertices | 103,337 | 80,428 | 24,454 | 27,780 |
| Shapes | 17 | 16 | 17 | 16 |
| Collision triangles | 3,072 | 4,020 | 0 | 0 |
| Bytes | 3,255,336 | 2,543,033 | 758,830 | 864,101 |

The door files match the control byte for byte. Near geometry fell by 13,541 triangles, while mid increased by 2,082 and collision by 948. The largest visual position error was below 0.000239 mm and the largest collision vertex error below 0.000244 mm. Layer 1 carries all collision. UV winding is preserved and all physical triangles have positive area. Peak UV phase change is 0.001719 of a repeat after half-float encoding. At a hypothetical 2,048 pixels per tile, median near density is 569 px/m for plaster and 1,024 px/m for the patina. The receipts give the 5th, 50th and 95th percentiles weighted by triangle area.

The [source checks](../README.md) reproduce on the decoded meshes. All four stations and the return to the door are clear, including occupied reservations. Minimum sampled headroom is 2.724 m. The revised 2.736 m collision rib and all eight end contacts are verified by the separate contact replay. The ordinary check still probes the old collision underside at 2.760 m for comparison. No transverse rib seam exceeds the witness limit. Near hidden cap faces remain omitted. Visual projections up to 1.315 mm near and 1.087 mm mid remain outside the room planes.

## Reproduction

Use the [prepared environment](../README.md), and bake both rooms with `KIT_PROFILE=game`. Run the main check with `--writer` and a fresh output path in `PROOF`. Then run the following from the prepared working folder.

```sh
python -B ../../cities/thorn/research/Physical/dres-section/checks/native/contacts.py \
  --room "$NEW" --writer "$NIF_WRITER" --proof "$PROOF" --out Review/contact-replay.json
```

The [replay](contacts.py) rejects changed inputs and requires identical NIF digests from a second export before comparing regenerated decoded streams to the original scans. All witnesses are cast on the decoded bytes. Approval of the detached static, its texture set or the room as a whole requires further review.

## Mitred wall returns

[Production-profile NIF readback](hook.json) · [Independent second export](hook-contacts.json) · [Intermediate geometry](../stone/)

The mitred return saves 3,520 near and 320 mid triangles over the separate boxes with the same paved floor. Against the earlier seated room, it adds the worn material and a shape per cut. The new room and leaf together contain 40,651 near and 14,204 mid triangles, 82,037 and 29,240 indexed vertices, 17 shapes each and 2,594,071 and 910,619 bytes respectively. All 4,020 collision triangles remain on the near mesh. The leaf matches the predecessor, including its independent transform. Three more checks apply to this trial.

- Both visual cuts and collision meet all four boundary planes within 1 µm. The contact replay finds positive bearing at each of eight capitals and all 198 exposed sill columns. No transverse witness exceeds its limit.
- All four stations and the load return pass on the source and decoded meshes, both empty and occupied. Minimum centre headroom is 2.724 m. The game actor, furniture and container activation are outside this test.
- Material groups, shader flags, physical triangles and half-float UV winding pass decoded checks. The worn paving has a median density of about 1,204 px/m at an assumed 2,048 px tile. A measured texel density does not establish final texture quality.

### Mitres and the first join

[Decoded hook probes](mitres.json) · [Reproduction script](hooks.py)

Run `hooks.py` with the same four arguments as `contacts.py`, selecting a fresh output file. The witnesses use the actual packed ochre and madder faces in the game-profile atlas and an independently regenerated, hash-matched native export. The material rays originate on both sides of the wall. Each cut has 20 returns × 5 runs × 5 stations. The local section depths below are measured from the outer wall datum.

| Decoded samples | Near | Mid |
| --- | ---: | ---: |
| Bed probes seated and exposed | 500/500 | 500/500 |
| Embed range, mm | 3.915–10.815 | 4.085–10.826 |
| Reveal range, mm | 3.240–10.112 | 3.227–9.942 |
| Minimum upright overlap at the three depths, mm² | 44.718 | 43.843 |
| Minimum reveal along continuous centre path, mm | 3.018 | 3.005 |

The full centre line lies inside the joined ornament section at 136 and 137 mm. At each depth all 80 mitres contain their 2 mm radius test discs. All 20 upright connections overlap in both cuts at all three depths. Early diagnostic slices clipped the upright ends and then encountered eight removed caps over the corners. The final test cuts across both actual upright sides locally, rejects any region reaching an artificial lateral limit and tests its intersection with the return independently.

**Surface dip.** At the 138 mm slice, one turn on wall 2, bay 0, side −1 falls below the plane in both cuts. A separate centre path at 0.5 mm pitch includes all bends, the first join and the terminal approach. Of 11,460 probes per cut, 38 dip below 138 mm. The shallowest projects 137.752 mm at local u = 84 mm and z = 1,161 mm. Every sample is exposed above the lime. The lower sections are connected through this turn, with no evidence of a break at the investigated depths. The same finding holds in the game-profile buffers before export.
