#!/bin/bash
# Usage: grid-pairs.sh source actual output-dir [source geometry] [actual geometry]
set -euo pipefail
test "$#" -ge 3 && test "$#" -le 5 || { echo "Need source, actual and new directory. Optional two image geometries WxH+X+Y." >&2; exit 2; }
ref=$(realpath "$1")
shot=$(realpath "$2")
out=$3
test "$ref" != "$shot"
mkdir "$out"
mkdir "$out/grid"
sha256sum "$ref" "$shot" > "$out/images.sha256"
function capture_rectangle() {
 local base=$1 input=$2 focus=$3
 local iw ih w h u v
 read -r iw ih < <(identify -format '%w %h\n' "$input")
 if [[ -z $focus ]]; then focus="${iw}x${ih}+0+0"; fi
 [[ $focus =~ ^([1-9][0-9]*)x([1-9][0-9]*)\+([0-9]+)\+([0-9]+)$ ]] || exit 3
 w=${BASH_REMATCH[1]}; h=${BASH_REMATCH[2]}; u=${BASH_REMATCH[3]}; v=${BASH_REMATCH[4]}
 ((w+u<=iw && h+v<=ih && w>=4 && h>=3)) || exit 4
 printf '%s\t%s\t%s\n' "$base" "$input" "$focus" >> "$out/bounds.tsv"
 convert "$input" -crop "$focus" +repage "$out/$base.png"
 for y in 0 1 2; do
  for x in 0 1 2 3; do
   a=$((x*w/4)); b=$((y*h/3))
   rect="$(((x+1)*w/4-a))x$(((y+1)*h/3-b))+$a+$b"
   printf '%s\t%s_%s\t%s\t%s\t%s\t%s\n' "$base" "$x" "$y" "$((a+u))" "$((b+v))" "$(((x+1)*w/4-a))" "$(((y+1)*h/3-b))" >> "$out/crops.tsv"
   convert "$out/$base.png" -crop "$rect" +repage -resize 300% "$out/grid/$base-$x-$y.png"
  done
 done
}
capture_rectangle reference "$ref" "${4:-}"
capture_rectangle render "$shot" "${5:-}"
montage "$out"/{reference,render}.png -geometry 790x592+2+2 -tile 2x1 -background '#121512' "$out/pair.jpg"
for y in 0 1 2; do
 for x in 0 1 2 3; do
  montage "$out/grid/"{reference,render}"-$x-$y.png" -geometry +2+2 -tile 2x1 -background '#121512' -quality 95 "$out/grid/${x}_$y.jpg"
 done
 montage "$out"/grid/*_$y.jpg -geometry 522x267+2+2 -tile 2x2 -background '#121512' "$out/row$y.jpg"
done
