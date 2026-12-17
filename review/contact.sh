set -eu
for y in 0 1 2; do
 montage Review/$1/grid/*_$y.jpg -tile 2x2 -geometry 490x245+2+2 -background '#121512' Review/$1/row$y.jpg 2>/dev/null
done
