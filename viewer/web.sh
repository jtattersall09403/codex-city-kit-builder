set -eu
cp survey/views.json atlas/
for t in '16Gate gate' '16 court' '18 lodge' '21 hamlet' '24 coaster' '26 twin' '28 wharf' '28s shop' '30 terraces' '35L house' '36 cloister' '41 finial' '42 footway';do
 set -- $t
 test -f Review/$1/pair.jpg || continue
 mkdir -p atlas/studies/$2
 cp -R Review/$1/{grid,pair.jpg,crown.jpg} atlas/studies/$2/
done
for dir in 09 10 11 16 18 19 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60;do
 for f in Review/$dir/*.png;do
  test -f "$f" || continue
  target="atlas/$(basename "$f" .png).jpg"
  if [[ ! -f "$target" || "$f" -nt "$target" ]];then convert "$f" -quality 93 "$target"; fi
 done
done
if [[ -f Review/nav-collision.json && -f Review/nav-render.json ]];then cp Review/nav-{collision,render}.json atlas/;fi
python src/viewer_manifest.py
