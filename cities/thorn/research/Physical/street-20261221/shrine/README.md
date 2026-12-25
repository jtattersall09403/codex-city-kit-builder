# Velothi portal, third pass

The right panel of the generated study has a blue throat, thin gold lip, a second recessed gilded line between light archivolts, spreading stone feet and a low tiled arcade. Its image SHA-256 is 426a1aca0f35c01b87fde5ce6882719b45865f078e80ffebaabc8c3c8b19a808. The two physical pieces use velothi_return.py SHA-256 7256ba965c218218c0725396c526fe7d5913e6251801f52463f8a2a8724330d3. The two actual lineups have the same 4 m height and widths of 4 m and 3.4 m. The test suite also exercises 3.4 × 3.8 m.

## Native inspection

I opened the Velothi regions at original pixel resolution in Line near, Line forced mid, Back near and the full Portal near frames in both grey and finish for both widths. Receipts bind those 16 files to the camera, geometry, original image, crop rectangle and lossless pixels. This supplementary review does not establish a complete twelve-cell pass or a real game switch.

- Standard Line shows the blue reveal on both jambs. The channel is cleanest on the shaded right. The left slope has fine grey dashes where the profile is nearly edge-on. The fine outer gold line disappears at mid. Three treads spread into the left plinth. The right plinth lands behind the coping. The frame clips the last part of the arcade.
- Narrow Line retains the curved return to its flat end, the opening and all three left steps. The outer stone shoulder has less breathing room. At mid, grey dashes persist and the gold arcade is more angular. In Back the opening remains clear in both widths. The bare rear plane blocks the arcade almost completely on Standard. The narrower return is visible beyond the pier. Neither rear panel has interior dressing or a finished wall junction.
- PortalStandard and PortalNarrow show a thin vertical dark stroke in grey at the left lining, shorter breaks near springing and a fine shadow along the inlay. The coloured blue throat remains readable in both. The gold curves at the bottom of the image are cut off by this close camera. The broad Line view of the narrow specimen resolves their ends. The leftmost gilded bay still meets the projecting foot abruptly. The reference also has a closed end stone, masonry joints, erosion, plants, water and reflected light that remain absent.

## Physical results and open correction

The actual atlas has 2,420 near and 1,400 mid triangles per portal, five shapes per cut and 240 hull triangles. Both widths pass three actor sweeps in each of the three streams. The minimum sampled overhead is 2.431 m for the inner ±0.60 m. The full-height doorway between Z 0.10 and 1.90 m measures about 1.60 m. Toe contact is within 0.00001 mm and the coping stays within 12 mm of the 0.58 m target. The tests also check UV area, geometric winding and finite positions.

All 2,584 sampled jamb rays reach exposed glazed faces. The five front depth samples on both feet recede monotonically. The gilded incision is approximately 31 mm behind its inner ridge. The bright line at the arcade base is consistent with a lit ledge. All 94,636 inward radial samples at Z 0.112–0.170 m struck the base or tile face at a radius above 1.32 m. The sample omits the terminal stones and the initial buried junction.

**Open seam on the left slope.** Of 62,101 frontal rays per stream on the sloped profile, 5 and 18 reached the backing plane for Standard near and mid. Narrow had 93 and 83. No ray missed the portal entirely. This proves there are local breaks in projected relief. The samples alone cannot attribute each oblique dark pixel to a specific seam. Register displacement across neighbouring moulding edges, or form a narrow rebate behind those edges, and rerun for zero bare-wall hits. Repeat the grey and textured close comparisons and check headroom, cost and NIF winding before accepting any change.

## Replay

With tests, prepared workshop src, the trial generator and project dependencies on PYTHONPATH, set KIT_PROFILE=game. BATCH is the parent of Standard and Narrow34 containing both atlases and their render receipts. Run these in a temporary directory with the scripts present. The original PNG crops are reproducible from the JPEGs with Pillow.

```sh
python -B batch_probe.py "$BATCH" > batch-measures.json
python -B details_atlas.py "$BATCH" > atlas-details.json
python -B regions.py "$BATCH" inspected
cmp receipts.json inspected/receipts.json
```
