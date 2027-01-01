# fast.sh OUT SCENE:ROOM ... or SCENE ...: the views of those with the quick drawer, three at once. SIZE=2560x1440 for a reading
cd "$(git rev-parse --show-toplevel)"; O=$1; shift; mkdir -p $O; export QUICK=${QUICK:-1} QUICK_THREADS=2 SIZE=${SIZE:-1280x720}
python3 - "$@" <<'P' > $O/todo.txt
import json, sys
J = json.load(open('cities/show-kothringi/scenes.json'))
for a in sys.argv[1:]:
    s, _, r = a.partition(':')
    S = next(q for q in J['scenes'] if q['id'] == s)
    print('\t'.join([s, *(f"{v['room']}:{v['name'].split(': ', 1)[1]}" if v.get('room') else v['name'] for v in S['views'] if (v.get('room') or '') == r)]))
P
tr '\n\t' '\0\1' < $O/todo.txt | xargs -0 -P3 -I{} bash -c 'IFS=$'"'"'\1'"'"' read -ra a <<< "$1"; python3 -W ignore cities/show-kothringi/look.py '$O' "${a[@]}" 2>&1 | grep -v "^quick" | tail -5' _ {}
find $O -name "*.jpg" -newer $O/todo.txt | sort > $O/new.txt; wc -l < $O/new.txt
