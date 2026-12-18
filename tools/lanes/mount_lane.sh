#!/bin/bash
# mount_lane.sh <checkout-root> <lane>: copy-on-write view of a frozen base build at <checkout-root>/work/<City>.
# Each lane writes only its own upper layer, so many lanes share one built city without copying it.
# Needs root (overlayfs). Idempotent: run it again after a restart if work/<City> looks empty.
#   CITY      work folder name                       (default Gideon)
#   BASE      frozen base build to share              (default /home/user/base/$CITY)
#   OVERLAYS  folder for each lane's upper/work layers (default /home/user/ov)
#   MAIN      integration checkout with work/scratch   (default /home/user/codex-city-kit-builder)
#   PROJECT   downstream mod checkout linked as work/project, if it exists (default /home/user/jtattersall09403/skyrim-argonia)
set -eu
root=$1; n=$2
CITY=${CITY:-Gideon}; BASE=${BASE:-/home/user/base/$CITY}; OVERLAYS=${OVERLAYS:-/home/user/ov}
MAIN=${MAIN:-/home/user/codex-city-kit-builder}; PROJECT=${PROJECT:-/home/user/jtattersall09403/skyrim-argonia}
mkdir -p $OVERLAYS/$n/u $OVERLAYS/$n/w $root/work/$CITY
mountpoint -q $root/work/$CITY || mount -t overlay overlay -o lowerdir=$BASE,upperdir=$OVERLAYS/$n/u,workdir=$OVERLAYS/$n/w,redirect_dir=on $root/work/$CITY
[ -e $root/work/scratch ] || cp -a $MAIN/work/scratch $root/work/scratch
[ -e $root/work/project ] || { [ -d $PROJECT ] && ln -s $PROJECT $root/work/project; } || true
