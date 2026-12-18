# Start without a city checkout

The portable kit contains the same Python and C++ modules used by the new-site command, material scales, dependency pins, the reference tools and a worked street corner. It excludes the cities directory, finished scenes, maps, installed packages and caches. This bundle targets geometric assembly. For rendering, painted textures and the game exporter use the full workshop.

## Try the Saffron Hook example

Use Python 3.12, the packages in requirements.txt and g++ with C++17 on Linux. For offline checks set RECAST to the absolute path to a local recastnavigation checkout at 6dc1667f580357e8a2154c28b7867bea7e8ad3a7. Without that setting, the walking test uses Git to fetch the pinned source. Give each build a fresh destination.

~~~sh
python -B tools/site_kit.py demo ../Hook
python -B tools/site_kit.py verify ../Hook --current
~~~

The demo copies the source kit before running. It archives a written brief and measured plan with a 12-cell map grid and a 12-cell passage detail. The plan diagram shares the layout inputs and provides a calibration check. It offers no independent visual judgement. The authored layout uses two street axes, four homes, two shop signs and a covered passage. The ledger keeper uses the upper return. Review both geometry levels in site/atlas and site/rooms, and inspect the passage checks in site/Review. Every pending decision still requires review.

Move the entire Hook directory. From another working directory verify a trusted copy without installing the build dependencies. Rebuild independently with those dependencies installed.

~~~sh
python -B ../Hook/kit/tools/site_kit.py verify ../Hook
python -B ../Hook/kit/tools/site_kit.py demo ../Rebuilt
~~~

The verifier checks the source ledger and the demo result files. The --current option also compares the package with the checkout running the command. Keep the ledgers with the bundle. They detect drift and do not authenticate the bundle's author. The optional kit/work dependency cache lies outside the source ledger. Keep generated site folders outside kit. A fresh build measures navigation again and records its own elapsed times.

## Use your own plan

~~~sh
python -B tools/site_kit.py pack ../Starter
python -B tools/site_kit.py verify ../Starter --current
python -B ../Starter/kit/tools/reference.py --input brief.md --output references
KIT_PROFILE=game python -B ../Starter/kit/tools/city.py new-site --input plan.json --reference references --output site --walk --interiors
~~~

Author the layout explicitly. Use kit/examples/saffron-hook.json for the street, frontage and turn fields. The source-only pack verifies the tools, not subsequent user-authored output. A passing walk covers the tested geometry and agent. Review future furniture, lighting, imagery and engine behavior separately.
