#!/bin/bash
set -eu
pass=Review/$1
mkdir -p "$pass/grid"
export XDG_CACHE_HOME="$PWD/../scratch/cache"
study=Review/Studies/${2:-Gate}.png
for y in 0 1 2; do
 for x in 0 1 2 3; do
  ix=$((x*256));iy=$((y*256))
  target="$pass/grid/${x}_${y}.jpg"
  montage \( "$study" -resize '1024x768!' -crop 256x256+$ix+$iy +repage -resize 300% \) \( "$pass/${3:-Study}.png" -resize '1024x768!' -crop 256x256+$ix+$iy +repage -resize 300% \) -background '#181918' -tile 2x1 -geometry +3+3 -quality 94 "$target"
 done
done
montage "$study" "$pass/${3:-Study}.png" -geometry 760x570+2+2 -tile 2x1 -background '#141814' "$pass/pair.jpg"
montage \( "$study" -resize '1024x768!' -crop 336x280+344+117 +repage \) \( "$pass/${3:-Study}.png" -resize '1024x768!' -crop 336x280+344+117 +repage \) -geometry 620x520+2+2 -tile 2x1 -background '#141814' "$pass/crown.jpg"
