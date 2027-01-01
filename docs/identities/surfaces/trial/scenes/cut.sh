# cut.sh ROUND STUDY PICTURE NEW OLD LABELNEW LABELOLD
S=work/scratch
cp $S/trial/$4/$3.jpg $R/src/room-$6.jpg; cp $S/trial/$5/$3.jpg $R/src/room-$7.jpg
for v in $6 $7; do python tools/closeup.py cut $R/room-$v $2 $R/src/room-$v.jpg > /dev/null; done; echo "$1: $3 new($4)=$6 old($5)=$7" >> $S/keys.txt
