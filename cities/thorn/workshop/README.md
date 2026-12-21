# Thorn workshop

[Current district](../blocks/) · [Reference images](../CONCEPT.md) · [Review history](../progress/) · [Evidence](../research/Physical/)

The compact city has been retired. The [expanded driver](site/thorn_district.py) reads the [district](../blocks/district.json) and revised terrain. Run the following from the checkout root. Use a fresh --out for older working directories with a compiled city. At L1, build produces a measured scale model in Review/District, interiors writes a programme, and review regenerates and compares the full stream. No game package or final room assembly exists yet.

```sh
python tools/city.py --site thorn plan
python tools/city.py --site thorn build
python tools/city.py --site thorn review
```

| Folder | Work | Entry points |
| --- | --- | --- |
| [market](market/) | Street samples, stair flights, joined shops and cistern | [Market section](market/market_sample.py), [ascent](market/market_climb.py), [merchant corner](market/merchant_corner.py), [stepped shops](market/landing_review.py), [setback](market/setback_fit.py) |
| [palace](palace/) | Occupied terrace, pylons, carved gallery and comparison | [Build/review](palace/palace_review.py), [correspondence](palace/palace_matches.py) |
| [site](site/) | Site driver, plot outlines, warehouse loads, access and quantities | [Driver](site/thorn_district.py), [envelopes](site/envelope.py), [stock count](site/stock_count.py) |
| [construction](construction/) | Joint and roof contact, decks, shields, shutters and doors | [Joints](construction/joint_study.py), [master cut](construction/master_trial.py), [door inspection](construction/door_check.py) |
| [finishes](finishes/) | Mud, materials, small markings, leaf masks and compressed surfaces | [Soil checks](finishes/soil_check.py), [material proof](finishes/material_proof.py) |
| [access](access/) | Occupied spaces, guards, grilles, openings, holds and ladders | [Guards](access/guard_trial.py), [rungs](access/rung_check.py) |
| [export](export/) | Skyrim mesh readback, visibility, light and distance switching | [Mesh audit](export/mesh_audit.py), [switches](export/switch_trial.py) |

## Run a check

From the repository root, prepare the flat Python modules and check the archived receipts.

```sh
python tools/city.py --site thorn prepare
(cd work/Thorn && python src/work.py --audit-archive)
```

The [site manifest](../kit.json) lists each source directory explicitly. Each module keeps its original filename under `work/Thorn/src`. For scripts deriving paths from their own source location, load the authored directories before the prepared module copies. Preparation checks for duplicate names and records its source path in `work/Thorn/sources.json`. A script cited in a historical review at `cities/thorn/NAME.py` now lives in one of the listed folders above. From a prepared folder the original `python src/NAME.py` commands still apply.

For a market sample run the authored script from the checkout root with the prepared modules available. Use a built Thorn materials folder and point `RECAST` at the workshop checkout of recastnavigation for walking checks.

```sh
export PYTHONPATH="$PWD/kits/thornmarsh:$PWD/cities/thorn/workshop/market:$PWD/cities/thorn/workshop/construction:$PWD/cities/thorn/workshop/palace:$PWD/work/Thorn/src:$PWD/tools:$PWD/cities/thorn:$PWD/review"
export KIT_PROFILE=game OPENBLAS_NUM_THREADS=1
export SOIL_PLAN="$PWD/cities/thorn/soil.json"
python cities/thorn/workshop/market/market_sample.py
```

The sample writes its comparisons under [restart](../research/Physical/restart/). Keep the authored scripts, latest comparison and registered evidence. Use temporary directories for scratch renders and full builds.
