cd "$(git rev-parse --show-toplevel)"; export NIFLY=$PWD/work/scratch/nifly
python3 -W ignore cities/show-kothringi/build.py --only=deep > work/scratch/b.log 2>&1; tail -1 work/scratch/b.log > work/scratch/go7.log
python3 cities/show-kothringi/build.py --sheets | tail -1 | cut -c1-100 >> work/scratch/go7.log
python3 tools/explore.py show-kothringi --all --pictures >> work/scratch/go7.log 2>&1
O=$PWD/work/explore/show-kothringi; node cities/show-kothringi/bench/big.js $O hill,pool,seam pictures > work/scratch/big1.log 2>&1 & node cities/show-kothringi/bench/big.js $O deep,knights pictures > work/scratch/big2.log 2>&1 & wait; echo finished >> work/scratch/go7.log
