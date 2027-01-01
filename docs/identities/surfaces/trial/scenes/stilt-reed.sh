R=$(git rev-parse --show-toplevel); cd $R/work/scratch/t-stilt-reed; source $R/work/scratch/py313/bin/activate; export NIFLY=$R/work/scratch/nifly
[ "$1" = skip ] || (python cities/show-stilt-reed/rooms.py & python cities/show-stilt-reed/yards.py & wait) 2>&1 | grep -v " 0 faults" | cut -c1-200 | tail -12
python cities/show-stilt-reed/scenes.py > /dev/null; python cities/show-stilt-reed/place.py $2 2>&1 | grep -v shaded | cut -c1-260 | tail -12
python cities/show-stilt-reed/draw.py weir-house bone-post --pack --only 1 2>&1 | tail -3 | cut -c1-200
python cities/show-stilt-reed/wide.py weir WeirHouse ClayCellar 2>&1 | tail -4 | cut -c1-200; mkdir -p $R/work/scratch/trial/$1; cp work/wide/weir*.jpg work/wide/WeirHouse*.jpg work/wide/ClayCellar*.jpg $R/work/scratch/trial/$1/
