# Start a site from source material

Use a separate folder for each new site. Keep its original material, derived measurements and review decisions together. The reference intake needs Python 3.12. Install Pillow from the repository requirements to process images. A written brief works with the standard library alone.

## Start with writing

A text or Markdown file can stand on its own. The tool preserves the exact bytes and makes the brief available in `summary.json`. Supply a fresh output path on every run.

~~~sh
python tools/reference.py --input new/brief.md --output new/written
python tools/reference.py --verify new/written
~~~

## Include artwork or a map

For one sheet, supply the image directly. Use `--kind map` for a plan. Artwork is the default.

~~~sh
python tools/reference.py --input new/plan.png --kind map --output new/map
~~~

For a collection, panel boundaries or calibration, place a JSON manifest next to the local image files. Paths resolve relative to the manifest. Include a written brief if available. The example assumes a sheet at least 1600 by 800 pixels and a map at least 700 by 500 pixels.

~~~json
{
  "name": "Mill Ford",
  "brief": "A weekly market on the higher east bank. Keep the spring channel open.",
  "sources": [
    {
      "id": "ford-sheet",
      "path": "ford.png",
      "kind": "artwork",
      "credit": "Site team",
      "authority": "Building silhouettes and street materials",
      "panels": [
        {"id": "landing", "rect": [0, 0, 790, 800], "direction": "looking west"},
        {"id": "mill", "rect": [810, 0, 790, 800], "direction": "looking east"}
      ]
    },
    {
      "id": "survey",
      "path": "plan.png",
      "kind": "map",
      "northUp": true,
      "authority": "Plan distances and river alignment",
      "controls": [
        {"a": [100, 100], "b": [600, 100], "metres": 250},
        {"a": [500, 100], "b": [500, 300], "metres": 100},
        {"a": [200, 400], "b": [300, 400], "metres": 52, "holdout": true}
      ],
      "anchors": [
        {"id": "bridge", "pixel": [100, 300], "metres": [0, 0]},
        {"id": "market", "pixel": [500, 100], "metres": [197, 104], "holdout": true}
      ]
    }
  ]
}
~~~

~~~sh
python tools/reference.py --input new/references.json --output new/reference
python tools/reference.py --verify new/reference
~~~

Use short, unique identifiers with letters, digits, hyphens or underscores. Each image must be a single raster frame. Give map, artwork, original screenshot and generated study files distinct IDs and kinds. The input manifest retains any additional notes and provenance. Use only materials you have rights to work with. Keep the reference folder outside the served viewer and game package.

## Read the grid

Read `summary.json` first. It lists the copied originals, SHA-256 digests, stored and displayed dimensions, EXIF orientation, source authority, directions, measurements and file paths. Preserve `files.sha256` separately for comparison after a move. The verification command checks for new, missing and modified files against this list.

* `sources/` contains the exact original bytes. The tool applies EXIF orientation when producing the working crops.
* `grid/ford-sheet/` contains the complete sheet in twelve native-size PNG tiles. Columns A through D run left to right. Rows 1 through 3 run down. Adjacent cells share edges and cover every pixel exactly once, even with odd dimensions.
* `panels/ford-sheet/mill/` contains the selected panel and its own complete grid. Give each rectangle as left, top, width and height in displayed pixels. Use actual gutters. The whole-sheet grid preserves anything omitted between panels. Every source and panel must be at least four by three pixels.

Pixel coordinates start at the top left, with x increasing right and y increasing down. Saved boxes use left, top, right and bottom edges of the oriented source, excluding the right and bottom edges. A panel inherits its source's viewing direction unless the panel supplies its own. A viewing direction is a label. It never flips a picture. Check the order of visible landmarks from the specified viewing position.

## Calibrate a plan

Use measurements on a common plane with uniform scale. A perspective painting can inform appearance while leaving plan coordinates unknown. Panel measurements are local to that panel and require their own scale and north settings.

* Supply `northUp` as true for a north-up map. Otherwise use `north` as a pixel direction vector. For example, `[1, 0]` puts north to the right and east down the image. Without a north vector the tool leaves the world transformation unset.
* Give each known distance as two pixel points and a positive length in metres. Fit at least two independent baselines where possible. The tool estimates a single scale by least squares through the origin. An explicit positive `metresPerPixel` takes precedence. Without a scale or fitting baseline the measurements remain uncalibrated.
* Each anchor gives an observed pixel point and a known east and north position in metres. Once north and scale are known, the mean translation across fitting anchors fixes the origin. Multiply the two rows of `pixelToEastNorth` by the column `[x, y, 1]` to project a point.
* Set `holdout` to true to reserve a landmark or baseline for an independent check. A residual is projected value minus measured value. In the example the held-out length differs by −2 m and the market has a +3 m east, −4 m north residual, giving a 5 m positional error. Investigate disagreement before tracing buildings or roads.

The output records source evidence and estimates. Decide geometry, street layout and dimensions independently in the site plan. Use a different fresh folder for the build and preserve source IDs beside the decisions that rely on them.
