#!/bin/bash
# close.sh: cut every study against the newest wide renders, one folder a study
cd "$(git rev-parse --show-toplevel)"; S=docs/identities/imperial-workings/studies; R=work/wide/show/pictures; mkdir -p work/close
c() { n=$1; shift; f=(); for q in "$@"; do f+=("$R/$q.jpg"); done; python3 tools/closeup.py cut work/close/$n $S/$n.jpg "${f[@]}" | tail -1; }
c prison-gate drowned-prison-1 drowned-prison-2 drowned-prison-3 & c failing-prison drowned-prison-5 drowned-prison-4 drowned-prison-6 & c prison-mess drowned-prison-7 drowned-prison-8 & c watchtower sunken-watchtower-1 sunken-watchtower-3 sunken-watchtower-2 & c sinking-fort sunken-watchtower-2 sunken-watchtower-1 & c watchtower-hearth sunken-watchtower-4 & c buried-stable sunken-watchtower-8 & wait
c burnt-mine burnt-gold-mine-1 burnt-gold-mine-3 burnt-gold-mine-2 & c burnt-gallery burnt-gold-mine-5 burnt-gold-mine-4 & c broken-seal burnt-gold-mine-6 burnt-gold-mine-7 & c winch-house burnt-gold-mine-8 & c cut-fort cut-fort-1 cut-fort-2 cut-fort-3 & c cut-barracks cut-fort-4 cut-fort-5 & c cut-street cut-fort-6 cut-fort-7 & wait
