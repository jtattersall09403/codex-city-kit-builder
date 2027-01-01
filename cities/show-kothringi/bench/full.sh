# ONLY=hill full.sh: one scene alone, the rest of the export stays as it is.
# full.sh: build, pack and draw the last commit in a tree of its own, so that work goes on beside it. Pictures 2560 wide in work/explore/show-kothringi/big; records come back into draft/
R="$(git rev-parse --show-toplevel)"; cd "$R"; B=$R/work/scratch/bw; C=cities/show-kothringi
[ -d $B ] || git worktree add -q --detach $B HEAD
git -C $B checkout -q -f --detach $(git rev-parse HEAD); mkdir -p $C/draft/Data; for d in maps Data; do [ -L $B/$C/draft/$d ] || { rm -rf $B/$C/draft/$d; ln -s $R/$C/draft/$d $B/$C/draft/$d; }; done; [ -L $B/work ] || ln -s $R/work $B/work
cd $B; export NIFLY=$R/work/scratch/nifly; L=$R/work/scratch/go6.log; date +%H:%M:%S > $L
python3 -W ignore $C/build.py ${ONLY:+--only=$ONLY} > $R/work/scratch/b.log 2>&1; tail -1 $R/work/scratch/b.log >> $L; grep -q " models," $R/work/scratch/b.log || { tail -12 $R/work/scratch/b.log >> $L; echo finished badly >> $L; exit 1; }
python3 -W ignore $C/rec.py ${ONLY//,/ } > $R/work/scratch/rec.log 2>&1; grep -c ' 0 faults' $R/work/scratch/rec.log >> $L; grep -E ' [1-9][0-9]* faults|Error' $R/work/scratch/rec.log >> $L          # the rooms' own records: what stands in them, their lamps and goods
python3 $C/build.py --sheets | tail -1 | cut -c1-100 >> $L; date +%H:%M:%S >> $L
python3 tools/explore.py show-kothringi ${ONLY:+--scenes $ONLY} $([ -n "$ONLY" ] || echo --all) --out $R/work/explore/show-kothringi 2>&1 | cut -c1-300 >> $L; date +%H:%M:%S >> $L
tar -C $C/draft --exclude=./maps --exclude=./Data -cf - . | tar -C $R/$C/draft -xf -; cp $C/scenes.json $R/$C/
O=$R/work/explore/show-kothringi; [ -n "$ONLY" ] || rm -rf $O/big; for s in ${ONLY:-hill,seam pool deep,knights}; do node $C/bench/big.js $O $s pictures > $R/work/scratch/big-$s.log 2>&1 & done; wait; date +%H:%M:%S >> $L; echo finished >> $L
