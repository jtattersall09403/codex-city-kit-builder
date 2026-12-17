## Compare without distortion

Use the bundled scripts/grid-pairs.sh with Bash, ImageMagick 6, realpath and sha256sum. It accepts a source image, model capture, new directory and optional source and capture rectangles in WxH+X+Y pixel units. The fifth argument selects the capture rectangle. Omit both rectangles for full frames. Use a new directory for each comparison. On a sheet, measure the true panel boundaries first. Include the same physical landmarks at the edges of both rectangles. Do not shear the view or fill missing parts.

~~~sh
bash scripts/grid-pairs.sh study.png render.png compare-01
~~~

Read bounds.tsv, images.sha256 and crops.tsv. Each row in crops.tsv is role, zero-based column_row, left, top, width and height in the original pixels. Inspect pair.jpg and each grid/0_0.jpg through grid/3_2.jpg at native magnification. Use row0.jpg through row2.jpg for orientation. Columns 0 to 3 correspond to A through D and row 0 starts at the top. Capture a second rectangle across important joins. When a detail fills a different area of the two images record the framing mismatch and compare separately registered close shots. A solid colour in the background can hide missing ground design.

Record inspections by stable subject and station ID. Use a row per capture and link observations by hash. A minimal list of columns is subject, kind, placement IDs, parent assembly, neighbours, station, camera, revision, geometry hash, material hash, image hash, source, region, measurement with units, discrepancy, status, issue, retest and reviewer. Keep a separate row for every observation. Compute completeness from the planned inventory, including items that have no recorded views yet. Treat changed geometry, light, ground or neighbours as stale until reviewed again. Publish the count of unseen, captured, inspected, failed, stale and approved views separately.

## Check a raised street section

Use a local finished carriageway level, then set out gutter invert, kerb face, pavement, tread and threshold in that order. As a starting section for a low Nibenese street, use a 92 mm pavement at the kerb rising 16 mm per metre away from the wheel path, kerb tops around 107–130 mm and a house datum 359 mm above the carriageway. Hold building terrain pads at the original formation. Set two independently worn treads at −134 mm and +4 mm from the house datum. Fit the sill, stone jambs and both cheeks to the stair. Make the door swing and activation position work before increasing decorative projection. Test the deck and tread without a hidden ramp. Keep permanent seats on the footway level.

Lay a hollow fired shoe at the end of the downpipe. Confirm its mouth clears the actual pavement and discharges over the grate. A 67 mm raised iron surface on a 29 mm recessed base is hidden by a 92 mm pavement. Inspect its dark openings, frame and stone bedding from directly overhead and from a low grazing view. Use the final assembled and exported heights. Fit a lower channel along the carriageway and keep clear walking width past the lowest step. Inspect the surface of the entire gap up to the party line, from behind and above as well as at eye level.

For sloping collision, sample the upper face of each transformed slab at the actual foot position. Over the actor footprint bound the maximum by the local plane height plus the actor radius times the slope magnitude, capped by the highest corner. The maximum corner alone can report a phantom step at the low end. If the inside lane still conflicts with a higher return, regrade the approach so both have reached the same level before the overlap. Test the centre and both sides of the walk before and after the turn. Keep the character dimensions fixed.
