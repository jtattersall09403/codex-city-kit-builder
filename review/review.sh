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
python src/fit_test.py
python src/navigate.py
python src/register_review.py
python src/sight.py
python src/budget.py
python src/scrutiny.py
python src/grain.py
python src/grain.py --far
if test -f ../project/newworld/story/data/db/place_give.jsonl; then python src/services.py ../project; fi
if test -f atlas/rooms/index.json; then python src/daylight.py; fi
python src/almanac.py
python src/recipes.py
python src/verify_recipes.py
bash src/web.sh
