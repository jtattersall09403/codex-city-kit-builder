# go.sh scene[,scene]: build, pack and draw
cd "$(git rev-parse --show-toplevel)"; export NIFLY=$PWD/work/scratch/nifly
python3 -W ignore cities/show-kothringi/build.py  > work/scratch/b.log 2>&1 || { tail -12 work/scratch/b.log; exit 1; }
tail -1 work/scratch/b.log; grep -q " models," work/scratch/b.log || { tail -12 work/scratch/b.log; exit 1; }
python3 cities/show-kothringi/build.py --sheets | tail -1 | cut -c1-100
python3 tools/explore.py show-kothringi --scenes $1 --pictures 2>&1 | grep -v "have no picture\|\.jpg" | cut -c1-300
P=work/explore/show-kothringi/pictures; for s in ${1//,/ }; do python3 cities/show-kothringi/bench/sheet.py work/scratch/s-$s.jpg 2 800 $P/$s-[1-8].jpg; done
