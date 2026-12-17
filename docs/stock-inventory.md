# Construction stock inventory

Run the commands from a built working copy with its kit and Python dependencies available.

```sh
python src/stock_inventory.py Review/stock.db --profile game
python src/stock_inventory.py Review/stock.db --profile game --trace --limit 100
python src/stock_inventory.py Review/stock.db --profile game --trace
python src/stock_inventory.py Review/stock.db --profile source --trace
python src/stock_inventory.py Review/stock.db --profile source --pack --piece Plinth --piece Home21 --piece SessionBell --bindings Review/material-review/bindings.csv
python src/stock_audit.py Review/stock.db --profile game --lod 0
python src/stock_audit.py Review/stock.db --profile source --lod 1
python src/stock_audit.py Review/stock.db --profile game --scope Exterior --ordinal 100
```

The first command records the placement denominator. Each job covers one registry, piece key, profile and LOD. The exterior and room registries are separate even for Leaf. A reused interior entry is traced once and weighted across its installed copies. The database preserves each scope, ordinal, section, transform and scale. Counts include stock installed in the planning atlas. A planned replacement still needs its own game export check.

Repeated commands resume one committed job at a time. The optional limit caps new jobs, with the most repeated pieces first. A broader request promotes traced jobs to packed. New placement and material offsets require no rebuild of the constructors. Changes to kit source, plan inputs and relevant settings invalidate the recipe conservatively. A persistent database was estimated at 18 MiB per full pre-extension profile. Timing includes rebuild of the isolated district registry. Keep a stable source snapshot during tracing. The inventory regenerates temporary district reports in the database parent directory and skips texture generation. It never bakes the atlas.

The coverage view distinguishes pending, error, traced, unchecked, matched, different and empty. Each invocation recomputes packed comparisons from current local byte ranges. Only a match of every named material group, vertex attributes, triangle order and winding binds a generated carrier. Different installed counts or any byte differences leave it unbound. Empty foliage at distance has its own state. A binding applies to the carrier. Burial, displacement and fragment survival still require individual inspection.

Use stock_audit.py with --family and a family ID to locate all placements of a design. Use --scope and --ordinal to trace the inverse. Queries with --detail accept material-review detail IDs. Pass --bindings on each inventory run that needs these links. The exact scaled variant digest and material must agree with the CSV and the carrier must match. The output is a shortlist of candidate constructors. Surface receipts and observations remain in the material register.

Profile families use the existing stable nominal geometry descriptions. Different profiles can share family identifiers. Always filter on profile and LOD. Read ranked_stock for placed operation counts. The bound column counts those operations on matching carriers. The placed_stock view retains callers, generator counts, cut histograms and polygon counts per generated unit. Multiplying by copies gives the installed quantities. Raw triangle fields are independent from directly emitted unclassified polygons. Treat neither as a component count.
