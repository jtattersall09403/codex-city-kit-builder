set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONPATH=../scratch/pkgs:../project:${PYTHONPATH:-}
python src/build.py
python src/surveycams.py
python src/craftcams.py
python src/quality.py
python src/support.py
python src/headroom.py --strict
python src/signfit.py
python src/berths.py
python src/moorings.py --strict
if test -f atlas/rooms/index.json; then python src/vesselfit.py --strict; fi
python src/waterline.py
python src/fit_test.py
python src/navigate.py
if test -f survey/outbound.json; then python src/route_walk.py --out Review/route-walk.json; fi
for plan in $(grep -l '"recipe": *"roadway"' plans/*.json); do python -B src/road_cost.py "$plan" > "Review/$(basename "$plan" .json)-cost.json"; done
if test -f plans/arena.json; then python src/seat_reach.py --strict; fi
if test -f plans/curtain.json; then python src/curtain_gap.py . --out Review/curtain-gap; fi
if test -f plans/open-yards.json; then python src/open_band.py; fi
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
if test -f plans/work.json; then python src/work.py --publish; fi
if test -f ../project/newworld/story/data/db/place_give.jsonl; then python src/services.py ../project; fi
if test -f atlas/rooms/index.json; then python src/daylight.py; fi
python src/almanac.py
python src/recipes.py
python src/verify_recipes.py
bash src/web.sh
