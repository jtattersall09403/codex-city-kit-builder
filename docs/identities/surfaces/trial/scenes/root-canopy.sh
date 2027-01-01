R=$(git rev-parse --show-toplevel); cd $R/work/scratch/t-root-canopy; source $R/work/scratch/py313/bin/activate; export NIFLY=$R/work/scratch/nifly
LOOSE=1 timeout 400 python cities/show-root-canopy/build.py 2>&1 | tail -4 | cut -c1-300
python tools/explore.py show-root-canopy --all 2>&1 | tail -3 | cut -c1-300
python cities/show-root-canopy/wide.py hung-family crown-village 2>&1 | tail -3 | cut -c1-300; mkdir -p $R/work/scratch/trial/$1; cp work/explore/show-root-canopy/wide/{hung-family,crown-village}.jpg $R/work/scratch/trial/$1/
