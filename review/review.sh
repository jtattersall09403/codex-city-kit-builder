set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=../scratch/pkgs:../project:${PYTHONPATH:-}
# Run a check only when the site holds the data it measures, and say so when it does not.
# A site without a fleet, arena, curtain plan or outbound roads gets a printed skip, never a silent pass.
when(){ if test -e "$1"; then shift; "$@"; else echo "skip ${3:-$2}: this site has no $1"; fi; }
python src/build.py
python src/surveycams.py
python src/craftcams.py
python src/quality.py
python src/support.py
python src/headroom.py --strict
python src/signfit.py
when survey/fleet.json python src/berths.py
when survey/fleet.json python src/moorings.py --strict
if test -f atlas/rooms/index.json; then when survey/fleet.json python src/vesselfit.py --strict; fi
when survey/fleet.json python src/waterline.py
python src/fit_test.py
python src/navigate.py
when survey/outbound.json python src/route_walk.py --out Review/route-walk.json
for plan in $(grep -l '"recipe": *"roadway"' plans/*.json || true); do python -B src/road_cost.py "$plan" > "Review/$(basename "$plan" .json)-cost.json"; done
when plans/arena.json python src/seat_reach.py --strict
when plans/curtain.json python src/curtain_gap.py . --out Review/curtain-gap
when plans/open-yards.json python src/open_band.py
# Report only: terrain a visitor sees in each named ground domain, and each open space against its programme.
when plans/ground-intent.json python src/landhits.py atlas plans/ground-intent.json --out Review/ground
when survey/spaces.json python src/realm.py
python src/outfall_check.py --out Review/outfalls.json
python src/register_review.py
python src/sight.py
python src/budget.py
python src/pack.py --check
python src/scrutiny.py
python src/grain.py
python src/grain.py --far
grains=(--grain Review/grain.csv --grain Review/grain-far.csv)
if test -f atlas/rooms/index.json; then
  python src/grain.py --rooms atlas/rooms --rooms-only --output Review/rooms.csv
  python src/grain.py --rooms atlas/rooms --rooms-only --far --output Review/rooms-far.csv
  grains+=(--grain Review/rooms.csv --grain Review/rooms-far.csv)
fi
python src/material_review.py "${grains[@]}"
python src/material_page.py
when plans/work.json python src/work.py --publish
when ../project/newworld/story/data/db/place_give.jsonl python src/services.py ../project
when atlas/rooms/index.json python src/daylight.py
python src/almanac.py
# Report only: map pins, gates, traces, ridges, skylines, frontage and remote approaches against the plan.
when plans/macro.json python src/macro.py
python src/recipes.py
python src/verify_recipes.py
bash src/web.sh
