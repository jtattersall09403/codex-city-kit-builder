#!/bin/bash
# cut.sh ROUND [name...]: the wide pictures put by in work/ROUND, cut for the readers: work/close/<name> against its study, work/own/<name> for our own look
cd "$(git rev-parse --show-toplevel)"; R=work/$1; shift; ONLY="$*"; mkdir -p $R work/close work/own; cp work/wide/show/pictures/*.jpg $R/; S=docs/identities/imperial-above/studies
c() { n=$1; [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $n "* ]] && return; st=$2; s=$3; shift 3; f=(); for q in "$@"; do f+=("$R/$s-$q.jpg"); done; python3 tools/closeup.py cut work/close/$n $S/$st.jpg "${f[@]}" | tail -1; python3 tools/ownlook.py cut work/own/$n "${f[@]}" | tail -1; }
c cage-watch prison-gate cage-watch 1 2 3 4 5 & c BeastPit FeedingPit cage-watch 6 7 8 & c flooded-fort sinking-fort flooded-fort 2 3 4 5 1 & c GateRoom archhouse flooded-fort 6 7 & wait
c GateBarracks prison-mess flooded-fort 8 9 & c reef-light watchtower reef-light 1 3 2 4 5 & c LampTower watchtower-hearth reef-light 6 7 8 & c drowned-street harbour drowned-street 2 1 3 4 5 6 & c VillaRooms RoseHouse drowned-street 7 8 9 & wait
